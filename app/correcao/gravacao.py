"""Abrir, calcular e gravar um formulário de correção (F4a-T2, F4a-T5 a F4a-T7, F4a-T9, F4a-T10).

`abrir` e `calcular` mostram o que o formulário daria; `gravar` cria uma versão nova `CORRECAO` (SHA-256, arquivo
endereçado pelo conteúdo, nome oficial), uma linha de alteração por campo que muda, a auditoria `correcao`, põe o ficheiro
em `CORRIGIDO` e revalida a versão nova com a função da revalidação a pedido, tudo dentro do bloqueio da receção. O
original do SAP nunca se toca. Nada aqui conhece um perfil, um ano ou um tipo de ficheiro em concreto.
"""
from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Mapping

from lxml import etree
from sqlalchemy import select

from app.core.auditoria import autor_atual, registar
from app.core.config import Config
from app.core.modelos import (
    CORRIGIDO,
    ESTADOS_DE_VALIDACAO,
    Alteracao,
    Ficheiro,
    ResultadoValidacao,
    Versao,
    agora,
)
from app.correcao.definicao import Formulario, carregar_formularios
from app.correcao.grelha import (
    Celula,
    EstruturaIncompativel,
    Valores,
    acrescentar_soma,
    aplicar_entradas,
    campo_xml,
    diferencas,
    editaveis,
    ler,
    recalcular,
    resolver_entradas,
    valores_editaveis,
)
from app.correcao.xml import FormaNaoReproduzivel, gerar, texto_do_valor
from app.normas.catalogo import carregar_catalogo, motivo_nao_verificada
from app.normas.perfis import PERFIS, Perfil
from app.rececao.leitura import BLOQUEIO, ErroArquivo, ErroArquivoNaoConfere, arquivar, revalidar_sem_bloqueio
from app.rececao.nomes import IdentificacaoNome, identificar
from app.validacao.niveis import RelatorioValidacao, validar
from app.validacao.ocorrencias import Ocorrencia

_LOG = logging.getLogger(__name__)

EDITADO = "editado"
CALCULADO = "calculado"
REVERTIDO = "revertido"

NAO_VERIFICADA = "nao_verificada"


@dataclass(frozen=True)
class Recusa:
    """Motivo, em português, de o formulário não abrir ou não gravar; `codigo_http`: 404 ficheiro inexistente, 409 estado
    ou versão que já não permite, 422 valores ou justificação inválidos."""

    motivo: str
    codigo_http: int = 409
    detalhes: tuple[str, ...] = ()


@dataclass(frozen=True)
class CelulaVista:
    valor: Decimal
    sap: Decimal | None  # o valor da última versão SAP; None se não há
    difere: bool  # o valor atual é diferente do do SAP
    editavel: bool
    tipo: str = "calculada"  # "editavel" | "calculada" | "leitura" (F4a-T15)
    erro: str | None = None
    texto: str | None = None  # o que a equipa escreveu, só se deu erro


@dataclass(frozen=True)
class RegraVista:
    codigo: str
    descricao: str
    resultado: str  # passou | passou_parcial | erro | aviso | nao_verificada | nao_aplicavel
    motivo: str | None
    mensagens: tuple[str, ...] = ()


@dataclass
class Vista:
    ficheiro_id: int
    nome: str
    tipo: str
    perfil: str
    formulario: Formulario
    versao_base: int  # a versão de partida (a última do ficheiro)
    origem_base: str
    versao_sap: int  # a versão SAP de referência (a última de origem SAP)
    celulas: dict[Celula, CelulaVista]
    erros: dict[Celula, str]
    diferencas_sap: list[tuple[Celula, Decimal, Decimal]]  # (célula, valor do SAP, valor atual)
    diferencas_partida: list[tuple[Celula, Decimal, Decimal]]  # (célula, valor da versão de partida, valor atual)
    regras: list[RegraVista] | None  # None se há valores inválidos
    ocorrencias_estrutura: list[Ocorrencia]  # níveis 1 e 2 do ficheiro que se gravaria
    estado_previsto: str | None


@dataclass
class Resultado:
    recusa: Recusa | None = None
    erros: dict[Celula, str] = field(default_factory=dict)
    numero_versao: int | None = None
    estado: str | None = None  # o estado do ficheiro no fim
    revalidacao_por_fazer: bool = False
    editados: int = 0
    calculados: int = 0
    revertidos: int = 0

    @property
    def gravado(self) -> bool:
        return self.numero_versao is not None


@dataclass
class _Contexto:
    ficheiro_id: int
    perfil: Perfil
    formulario: Formulario
    ident: IdentificacaoNome
    ultima: Versao
    sap: Versao
    dados_ultima: bytes
    dados_sap: bytes
    valores_ultima: Valores
    valores_sap: Valores


def _ler_arquivo(config: Config, versao: Versao) -> bytes | Recusa:
    try:
        dados = (config.pasta_arquivo / versao.caminho_arquivo).read_bytes()
    except OSError:
        return Recusa(f"Não foi possível ler o original arquivado da versão {versao.numero} ({versao.nome}).")
    lido = hashlib.sha256(dados).hexdigest()
    if lido != versao.sha256:
        return Recusa(
            f"O original arquivado da versão {versao.numero} não confere com o SHA-256 registado "
            f"(registado {versao.sha256}, lido {lido})."
        )
    return dados


def _arvore(dados: bytes) -> etree._ElementTree:
    return etree.ElementTree(etree.fromstring(dados, etree.XMLParser(resolve_entities=False, no_network=True)))


def _carregar(config: Config, fabrica_sessoes, ficheiro_id: int) -> _Contexto | Recusa:
    """As condições para o formulário abrir e gravar (F4a-T7, F4a-T9) e o que é preciso para o calcular."""
    with fabrica_sessoes() as sessao:
        ficheiro = sessao.get(Ficheiro, ficheiro_id)
        if ficheiro is None or not ficheiro.versoes:
            return Recusa(f"Não existe o ficheiro {ficheiro_id}.", 404)
        perfil = PERFIS.get(ficheiro.perfil or "")
        if perfil is None:
            return Recusa("O ficheiro ainda não tem perfil de norma atribuído: não há formulário de correção.")
        formularios = carregar_formularios(perfil)
        if not formularios or ficheiro.tipo not in formularios:
            return Recusa(f"O perfil {perfil.codigo} não tem formulário de correção para o ficheiro {ficheiro.tipo}.")
        formulario = formularios[ficheiro.tipo]
        if ficheiro.estado not in ESTADOS_DE_VALIDACAO:
            return Recusa(
                f"O ficheiro está no estado {ficheiro.estado}: o formulário só abre e grava nos estados da validação "
                "(RECEBIDO, COM_ERROS, COM_AVISOS e VALIDO). Em CORRIGIDO, revalide primeiro a versão gravada. Em "
                "PRONTO ou VALIDADO_PARA_TDC, revalide primeiro o ficheiro: volta ao estado da validação e deixa de "
                "estar preparado para envio."
            )
        versoes = list(ficheiro.versoes)
        ultima = versoes[-1]
        sap = next((v for v in reversed(versoes) if v.origem == "SAP"), None)
        if sap is None:
            return Recusa("O ficheiro não tem nenhuma versão de origem SAP: não há valor do SAP para comparar.")
        estrutura = sessao.scalars(
            select(ResultadoValidacao).where(
                ResultadoValidacao.versao_id == ultima.id,
                ResultadoValidacao.nivel.in_((1, 2)),
                ResultadoValidacao.tipo == "erro",
            )
        ).first()
        if estrutura is not None:
            return Recusa(
                f"A versão {ultima.numero} tem erros de nomenclatura, de cabeçalho ou de esquema: corrija-os na origem "
                "antes de usar o formulário."
            )
        ident = identificar(ultima.nome)
        if not isinstance(ident, IdentificacaoNome):
            return Recusa(f"O nome {ultima.nome} já não é o de um reporte.")

    dados_ultima = _ler_arquivo(config, ultima)
    if isinstance(dados_ultima, Recusa):
        return dados_ultima
    dados_sap = dados_ultima if sap.id == ultima.id else _ler_arquivo(config, sap)
    if isinstance(dados_sap, Recusa):
        return dados_sap
    try:
        arvore = _arvore(dados_ultima)
        valores_ultima = ler(formulario, perfil, arvore)
        valores_sap = valores_ultima if sap.id == ultima.id else ler(formulario, perfil, _arvore(dados_sap))
    except EstruturaIncompativel as erro:
        return Recusa(
            "O ficheiro não tem a estrutura da tabela de rubricas: o formulário não insere linhas, por isso corrija-o "
            "na origem.",
            409,
            tuple(erro.problemas),
        )
    except etree.XMLSyntaxError:
        return Recusa("O ficheiro arquivado não é um XML legível.")
    try:  # F4a-T4: a forma da versão de partida tem de se reproduzir byte a byte mudando só o texto das células
        gerar(dados_ultima, formulario, valores_ultima, valores_ultima)
    except FormaNaoReproduzivel as erro:
        return Recusa(
            "A aplicação não consegue gravar uma correção deste ficheiro mudando só os valores corrigidos "
            f"(a forma do XML não se reproduz byte a byte: {erro.motivo}). Corrija-o na origem, como até agora."
        )
    return _Contexto(
        ficheiro_id, perfil, formulario, ident, ultima, sap, dados_ultima, dados_sap, valores_ultima, valores_sap
    )


def _aplicar(ctx: _Contexto, entradas: Mapping[Celula, str]) -> tuple[dict[Celula, str], Valores]:
    """Aplica o que a equipa escreveu aos valores da versão de partida e recalcula tudo; devolve os erros por célula
    e os valores (as células inválidas ficam com o valor da partida)."""
    entradas = resolver_entradas(ctx.formulario, entradas)
    atuais = valores_editaveis(ctx.formulario, ctx.valores_ultima)
    novos, erros = aplicar_entradas(ctx.formulario, atuais, entradas)
    return erros, recalcular(ctx.formulario, ctx.perfil, novos, ctx.valores_ultima)


def _regras_em_tempo_real(ctx: _Contexto, relatorio: RelatorioValidacao) -> list[RegraVista]:
    catalogo = carregar_catalogo(ctx.perfil)
    resultados = {r.codigo: r for r in relatorio.resultados_regras or []}
    saida: list[RegraVista] = []
    for codigo in ctx.formulario.regras_tempo_real:
        regra = catalogo.por_codigo[codigo]
        calculado = resultados.get(codigo)
        saida.append(
            RegraVista(
                codigo=codigo,
                descricao=regra.descricao or regra.resumo,
                resultado=calculado.resultado if calculado else NAO_VERIFICADA,
                motivo=calculado.motivo if calculado else "A validação não chegou a esta regra",
                mensagens=tuple(o.mensagem for o in relatorio.ocorrencias if o.codigo == codigo),
            )
        )
    for codigo in ctx.formulario.regras_cruzadas:
        regra = catalogo.por_codigo[codigo]
        saida.append(
            RegraVista(codigo, regra.descricao or regra.resumo, NAO_VERIFICADA, motivo_nao_verificada(regra))
        )
    return saida


def _vista(ctx: _Contexto, entradas: Mapping[Celula, str]) -> Vista:
    formulario = ctx.formulario
    entradas = resolver_entradas(formulario, entradas)
    erros, valores = _aplicar(ctx, entradas)
    sap = acrescentar_soma(formulario, ctx.valores_sap)
    celulas_editaveis = editaveis(formulario)
    celulas_so_leitura = frozenset(formulario.so_leitura)
    celulas = {
        celula: CelulaVista(
            valor=valor,
            sap=sap.get(celula),
            difere=celula in sap and sap[celula] != valor,
            editavel=celula in celulas_editaveis,
            tipo="editavel" if celula in celulas_editaveis else "leitura" if celula in celulas_so_leitura else "calculada",
            erro=erros.get(celula),
            texto=entradas.get(celula) if celula in erros else None,
        )
        for celula, valor in valores.items()
    }
    regras = None
    estrutura: list[Ocorrencia] = []
    estado_previsto = None
    if not erros:
        relatorio = validar(gerar(ctx.dados_ultima, formulario, ctx.valores_ultima, valores), ctx.ident)
        regras = _regras_em_tempo_real(ctx, relatorio)
        estrutura = [o for o in relatorio.ocorrencias if o.nivel in (1, 2)]
        estado_previsto = relatorio.estado
    return Vista(
        ficheiro_id=ctx.ficheiro_id,
        nome=ctx.ultima.nome,
        tipo=formulario.tipo,
        perfil=ctx.perfil.codigo,
        formulario=formulario,
        versao_base=ctx.ultima.numero,
        origem_base=ctx.ultima.origem,
        versao_sap=ctx.sap.numero,
        celulas=celulas,
        erros=erros,
        diferencas_sap=diferencas(sap, valores),
        diferencas_partida=diferencas(ctx.valores_ultima, valores),
        regras=regras,
        ocorrencias_estrutura=estrutura,
        estado_previsto=estado_previsto,
    )


def abrir(config: Config, fabrica_sessoes, ficheiro_id: int) -> Vista | Recusa:
    """O formulário do ficheiro com os valores da última versão, ou o motivo de não abrir."""
    with BLOQUEIO:
        ctx = _carregar(config, fabrica_sessoes, ficheiro_id)
        return ctx if isinstance(ctx, Recusa) else _vista(ctx, {})


def calcular(
    config: Config, fabrica_sessoes, ficheiro_id: int, numero_base: int, entradas: Mapping[Celula, str]
) -> Vista | Recusa:
    """O mesmo com os valores que a equipa escreveu; um valor inválido ou de uma célula calculada dá erro nessa
    célula (F4a-T2). `numero_base` é a versão que o navegador abriu."""
    with BLOQUEIO:
        ctx = _carregar(config, fabrica_sessoes, ficheiro_id)
        if isinstance(ctx, Recusa):
            return ctx
        if ctx.ultima.numero != numero_base:
            return Recusa(_MENSAGEM_DESATUALIZADO)
        return _vista(ctx, entradas)


_MENSAGEM_DESATUALIZADO = "O ficheiro mudou entretanto; reabra o formulário."


def gravar(
    config: Config,
    fabrica_sessoes,
    ficheiro_id: int,
    numero_base: int,
    entradas: Mapping[Celula, str],
    justificacao: str,
    autor: str | None = None,
) -> Resultado:
    """Grava uma versão `CORRECAO` e revalida-a (F4a-T5, F4a-T7). Recusado, não grava nada."""
    with BLOQUEIO:
        return _gravar(config, fabrica_sessoes, ficheiro_id, numero_base, entradas, justificacao, autor or autor_atual())


def _tipo_da_alteracao(ctx: _Contexto, celula: Celula, antes: Decimal, depois: Decimal) -> str:
    if celula not in editaveis(ctx.formulario):
        return CALCULADO
    do_sap = ctx.valores_sap.get(celula)
    return REVERTIDO if do_sap is not None and depois == do_sap and antes != do_sap else EDITADO


def _gravar(
    config: Config, fabrica_sessoes, ficheiro_id: int, numero_base: int, entradas: Mapping[Celula, str],
    justificacao: str, autor: str,
) -> Resultado:
    ctx = _carregar(config, fabrica_sessoes, ficheiro_id)
    if isinstance(ctx, Recusa):
        return Resultado(recusa=ctx)
    if ctx.ultima.numero != numero_base:
        return Resultado(recusa=Recusa(_MENSAGEM_DESATUALIZADO))
    justificacao = (justificacao or "").strip()
    if not justificacao:
        return Resultado(recusa=Recusa("Indique a justificação da correção: sem ela nada se grava.", 422))
    erros, valores = _aplicar(ctx, entradas)
    if erros:
        return Resultado(recusa=Recusa("Há valores inválidos: nada foi gravado.", 422), erros=erros)
    mudancas = diferencas(ctx.valores_ultima, valores)
    if not mudancas:
        return Resultado(recusa=Recusa("Não há diferenças face à versão de partida: nada a gravar.", 422))

    # F4a-T5: tudo igual ao SAP -> os bytes do original SAP, não XML gerado
    dados = ctx.dados_sap if not diferencas(ctx.valores_sap, valores) else gerar(
        ctx.dados_ultima, ctx.formulario, ctx.valores_ultima, valores
    )
    relatorio = validar(dados, ctx.ident)
    estrutura = [o for o in relatorio.ocorrencias if o.nivel in (1, 2) and o.tipo == "erro"]
    if estrutura:
        return Resultado(
            recusa=Recusa(
                "O ficheiro que se gravaria tem erros de estrutura: nada foi gravado.",
                422,
                tuple(o.mensagem for o in estrutura),
            )
        )

    sha = hashlib.sha256(dados).hexdigest()
    instante = agora()
    with fabrica_sessoes() as sessao:
        ficheiro = sessao.get(Ficheiro, ficheiro_id)
        ultimo = max(v.numero for v in ficheiro.versoes)
        if ultimo != numero_base:  # outro processo gravou entretanto; antes de arquivar, para não deixar um órfão (E-128)
            return Resultado(recusa=Recusa(_MENSAGEM_DESATUALIZADO))
        try:
            caminho = arquivar(dados, sha, ctx.ident, config.pasta_arquivo)
        except ErroArquivoNaoConfere as erro:  # antes de `ErroArquivo`, que a inclui (P-56; E-178)
            registar(sessao, "arquivo_nao_confere", erro.detalhe, autor=autor, ficheiro=ficheiro)
            sessao.commit()
            return Resultado(recusa=Recusa(f"{erro} Nenhuma versão foi gravada."))
        except ErroArquivo as erro:
            return Resultado(recusa=Recusa(f"{erro} Nada foi gravado."))
        except OSError:
            return Resultado(recusa=Recusa("Não foi possível gravar no arquivo. Nada foi gravado."))
        versao = Versao(
            ficheiro_id=ficheiro.id,
            numero=ultimo + 1,
            origem="CORRECAO",
            nome=ctx.ultima.nome,
            sha256=sha,
            tamanho=len(dados),
            caminho_arquivo=caminho.as_posix(),
            autor=autor,
        )
        sessao.add(versao)
        sessao.flush()
        contagem = {EDITADO: 0, CALCULADO: 0, REVERTIDO: 0}
        for celula, antes, depois in mudancas:
            tipo = _tipo_da_alteracao(ctx, celula, antes, depois)
            contagem[tipo] += 1
            sessao.add(
                Alteracao(
                    versao_id=versao.id,
                    versao_base_id=ctx.ultima.id,
                    campo=campo_xml(ctx.formulario, celula),
                    valor_anterior=texto_do_valor(antes),
                    valor_novo=texto_do_valor(depois),
                    tipo=tipo,
                    autor=autor,
                    data_hora=instante,
                    justificacao=justificacao,
                )
            )
        registar(
            sessao,
            "correcao",
            f"{ctx.ultima.nome}: versão {versao.numero} (CORRECAO) a partir da versão {ctx.ultima.numero}; "
            f"SHA-256 {sha}; {len(mudancas)} campos ({contagem[EDITADO]} editados, {contagem[CALCULADO]} calculados, "
            f"{contagem[REVERTIDO]} revertidos); justificação: {justificacao}",
            autor=autor,
            ficheiro=ficheiro,
            versao=versao,
        )
        ficheiro.estado = CORRIGIDO
        sessao.commit()
        numero_novo = versao.numero

    por_fazer = False
    try:
        revalidar_sem_bloqueio(config, fabrica_sessoes, ficheiro_id, autor)
    except Exception:  # a versão já está gravada; fica CORRIGIDO e a equipa revalida a pedido (F4a-T7)
        _LOG.exception("Revalidação da versão %s do ficheiro %s por fazer.", numero_novo, ficheiro_id)
        por_fazer = True
    with fabrica_sessoes() as sessao:
        estado = sessao.get(Ficheiro, ficheiro_id).estado
    return Resultado(
        numero_versao=numero_novo,
        estado=estado,
        revalidacao_por_fazer=por_fazer,
        editados=contagem[EDITADO],
        calculados=contagem[CALCULADO],
        revertidos=contagem[REVERTIDO],
    )
