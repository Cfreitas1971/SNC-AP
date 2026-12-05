"""Receção: leitura da pasta de entrada, arquivo com SHA-256 e versões (T1.6; DT-07, F1-D3, F1-D4).

A leitura nunca escreve, move nem apaga nada na pasta de entrada. O original arquiva-se tal como
chegou, num caminho endereçado pelo conteúdo, e nunca se sobrescreve. A leitura e a revalidação retiram de
`validados` a cópia de um ficheiro que deixa de estar `PRONTO`, se for a da preparação (P-54; F5-T15).
"""
from __future__ import annotations

import hashlib
import os
import threading
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import delete, select

from app.core.auditoria import autor_atual, registar
from app.core.config import Config
from app.core.modelos import (
    COM_AVISOS,
    COM_ERROS,
    CORRIGIDO,
    ESTADOS_REVALIDAVEIS,
    PRONTO,
    RECEBIDO,
    VALIDADO_PARA_TDC,
    VALIDO,
    Ficheiro,
    Preparacao,
    ResultadoRegra,
    ResultadoValidacao,
    Versao,
)
from app.rececao.nomes import MOTIVO_PASTA, IdentificacaoNome, Ignorado, identificar
from app.validacao.niveis import RelatorioValidacao, validar

# Os estados de `ESTADOS_REVALIDAVEIS` pela ordem do ciclo de vida, para a mensagem da guarda da revalidação
# (E-100; F4a-T7; F5-T12).
ESTADOS_ORDENADOS = tuple(
    e
    for e in (RECEBIDO, COM_ERROS, COM_AVISOS, VALIDO, CORRIGIDO, PRONTO, VALIDADO_PARA_TDC)
    if e in ESTADOS_REVALIDAVEIS
)

# A leitura a pedido e a periódica passam pelo mesmo bloqueio (F1-D6).
_BLOQUEIO = threading.Lock()
# Para o formulário de correção, que lê, grava e revalida sem largar o bloqueio (F4a-T7).
BLOQUEIO = _BLOQUEIO


@dataclass
class ResultadoLeitura:
    data_hora: datetime
    novos: list[str] = field(default_factory=list)
    versoes_novas: list[str] = field(default_factory=list)
    sem_alteracao: list[str] = field(default_factory=list)
    ignorados: list[Ignorado] = field(default_factory=list)
    erros: list[tuple[str, str]] = field(default_factory=list)  # (nome, mensagem)


MENSAGEM_LEITURA = (
    "Não foi possível ler o ficheiro da pasta de entrada. Nenhuma versão foi criada; tenta-se de novo na "
    "próxima leitura. Verifique se o ficheiro está aberto noutro programa e se há permissão para o ler."
)
MENSAGEM_REGISTO = (
    "Erro inesperado ao registar o ficheiro. Nenhuma versão foi criada; tenta-se de novo na próxima leitura. "
    "O detalhe técnico ficou na auditoria da leitura."
)


# MAX_PATH (260) menos o carácter nulo final: o limite do Windows sem caminhos longos. Fixo, e não o
# do PC, porque o arquivo é comum a vários PC (D-55; E-061).
LIMITE_CAMINHO = 259


class ErroArquivo(OSError):
    """Erro do arquivo com mensagem da aplicação, em português."""


class ErroArquivoNaoConfere(ErroArquivo):
    """A cópia gravada no arquivo não confere com o SHA-256 lido (P-56; E-178). `detalhe` é o texto da linha de
    auditoria `arquivo_nao_confere`, que quem chama `arquivar` regista."""

    def __init__(self, mensagem: str, detalhe: str):
        super().__init__(mensagem)
        self.detalhe = detalhe


def _detalhe_tecnico(exc: BaseException) -> str:
    """O tipo da exceção e a primeira linha do texto (o SQL e as ligações da SQLAlchemy ficam de fora)."""
    primeira = next((linha.strip() for linha in str(exc).splitlines() if linha.strip()), "")
    return f"{type(exc).__name__}: {primeira}" if primeira else type(exc).__name__


def _sha256(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _comprimento(caminho: Path) -> int:
    """Carateres do caminho absoluto como o Windows os conta (unidades UTF-16); não toca na rede."""
    return len(os.path.abspath(caminho).encode("utf-16-le")) // 2


def arquivar(dados: bytes, sha256: str, ident: IdentificacaoNome, pasta_arquivo: Path) -> Path:
    """Grava os bytes em `<arquivo>\\<ano>\\<período>\\<sha256>\\<nome>` e devolve o caminho relativo.

    Se o destino já existe com o mesmo SHA-256, não grava; se existe com outro, não sobrescreve
    e levanta `OSError`. Grava num temporário na mesma pasta, faz `os.replace` e confere o hash.
    Se o caminho passar de `LIMITE_CAMINHO` carateres, levanta `ErroArquivo` sem criar nada.
    Se a cópia gravada não conferir, apaga-a (só ela, e só a que esta chamada gravou) e levanta
    `ErroArquivoNaoConfere`; se não a conseguir apagar, levanta-o também, com a mensagem que manda apagá-la
    à mão (P-56).
    """
    relativo = Path(str(ident.ano)) / ident.periodo / sha256 / ident.nome
    destino = pasta_arquivo / relativo
    temporario = destino.with_name(f".{uuid.uuid4().hex}.tmp")
    maior = max(_comprimento(destino), _comprimento(temporario))
    if maior > LIMITE_CAMINHO:
        pasta = _comprimento(pasta_arquivo)
        raise ErroArquivo(
            f"O caminho no arquivo ficaria com {maior} carateres e o Windows só aceita {LIMITE_CAMINHO}: "
            f"a pasta do arquivo ({pasta_arquivo}) tem {pasta} carateres e pode ter, no máximo, "
            f"{pasta - (maior - LIMITE_CAMINHO)}. Configure SNCAP_PASTA_ARQUIVO com um caminho mais curto. "
            "Nada foi gravado no arquivo."
        )
    if destino.exists():
        if _sha256(destino.read_bytes()) == sha256:
            return relativo
        raise ErroArquivo(
            f"O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: {destino}"
        )
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        temporario.write_bytes(dados)
        os.replace(temporario, destino)
    finally:
        if temporario.exists():
            temporario.unlink()
    lido = _sha256(destino.read_bytes())
    if lido != sha256:
        # P-56 (E-178): apaga-se este destino e só ele. Esta chamada acabou de o gravar: antes não existia (os ramos
        # de cima devolvem ou levantam sem escrever) e o `os.replace` desta chamada correu sem erro.
        inicio = f"O ficheiro arquivado não confere com o SHA-256 lido: {destino}."
        registo = (
            f"{ident.nome}: a cópia gravada no arquivo ({relativo.as_posix()}) não confere com o SHA-256 {sha256} "
            f"(lido {lido})"
        )
        try:
            os.remove(destino)
        except OSError as exc:
            raise ErroArquivoNaoConfere(
                f"{inicio} Não foi possível apagar a cópia errada: enquanto estiver no arquivo, este conteúdo não se "
                "pode arquivar. Apague-a à mão; a tentativa seguinte volta a gravar o ficheiro.",
                f"{registo}; não foi possível apagá-la ({_detalhe_tecnico(exc)}): ficou no arquivo",
            ) from None
        raise ErroArquivoNaoConfere(
            f"{inicio} A cópia errada foi apagada do arquivo; a tentativa seguinte volta a gravar o ficheiro.",
            f"{registo}; apagada do arquivo",
        )
    return relativo


def _listar(pasta: Path) -> list[os.DirEntry]:
    with os.scandir(pasta) as it:
        return sorted(it, key=lambda e: e.name)


def _identidade(ident: IdentificacaoNome) -> tuple[str, int, str, str]:
    return (ident.tipo, ident.ano, ident.periodo, ident.periodicidade)


def ler_entrada(config: Config, fabrica_sessoes, autor: str | None = None) -> ResultadoLeitura:
    with _BLOQUEIO:
        return _ler_entrada(config, fabrica_sessoes, autor or autor_atual())


def _ler_entrada(config: Config, fabrica_sessoes, autor: str) -> ResultadoLeitura:
    resultado = ResultadoLeitura(data_hora=datetime.now(timezone.utc))
    tecnicos: dict[str, str] = {}  # nome -> detalhe técnico, só para a auditoria (E-050)
    nao_conferem: list[str] = []  # auditoria `arquivo_nao_confere` (P-56)
    config.pasta_entrada.mkdir(parents=True, exist_ok=True)

    reportes: list[tuple[os.DirEntry, IdentificacaoNome]] = []
    for entrada in _listar(config.pasta_entrada):
        if entrada.is_dir():
            resultado.ignorados.append(Ignorado(entrada.name, MOTIVO_PASTA))
            continue
        ident = identificar(entrada.name)
        if isinstance(ident, Ignorado):
            resultado.ignorados.append(ident)
            continue
        reportes.append((entrada, ident))

    # Dois nomes ou mais com a mesma identidade (F1-D4) na mesma leitura: nenhum é recebido (E-046).
    grupos: dict[tuple, list[str]] = {}
    for entrada, ident in reportes:
        grupos.setdefault(_identidade(ident), []).append(entrada.name)

    for entrada, ident in reportes:
        nomes_do_grupo = grupos[_identidade(ident)]
        if len(nomes_do_grupo) > 1:
            resultado.erros.append(
                (
                    entrada.name,
                    f"Há mais de um ficheiro na pasta de entrada para o mesmo reporte ({ident.tipo} {ident.ano}, "
                    f"período {ident.periodo}, periodicidade {ident.periodicidade}): {', '.join(nomes_do_grupo)}. "
                    "Nenhum foi recebido nesta leitura; deixe na pasta só o que deve ser recebido.",
                )
            )
            continue
        try:
            dados = Path(entrada.path).read_bytes()
        except OSError as exc:
            resultado.erros.append((entrada.name, MENSAGEM_LEITURA))
            tecnicos[entrada.name] = _detalhe_tecnico(exc)
            continue
        sha = _sha256(dados)
        try:
            with fabrica_sessoes() as sessao:
                estado = _registar_ficheiro(sessao, config, ident, dados, sha, autor)
                sessao.commit()
        except ErroArquivo as exc:  # o texto já é da aplicação, em português
            resultado.erros.append((entrada.name, str(exc)))
            if isinstance(exc, ErroArquivoNaoConfere):
                nao_conferem.append(exc.detalhe)
            continue
        except Exception as exc:  # um ficheiro com problemas não pára a leitura dos outros
            resultado.erros.append((entrada.name, MENSAGEM_REGISTO))
            tecnicos[entrada.name] = _detalhe_tecnico(exc)
            continue
        {
            "novo": resultado.novos,
            "versao_nova": resultado.versoes_novas,
            "sem_alteracao": resultado.sem_alteracao,
        }[estado].append(entrada.name)

    with fabrica_sessoes() as sessao:
        ignorados = "; ".join(f"{i.nome} ({i.motivo})" for i in resultado.ignorados) or "nenhum"
        erros = (
            "; ".join(
                f"{nome} ({mensagem}; detalhe técnico: {tecnicos[nome]})"
                if nome in tecnicos
                else f"{nome} ({mensagem})"
                for nome, mensagem in resultado.erros
            )
            or "nenhum"
        )
        for detalhe in nao_conferem:
            registar(sessao, "arquivo_nao_confere", detalhe, autor=autor)
        registar(
            sessao,
            "leitura_entrada",
            f"novos: {len(resultado.novos)}; versões novas: {len(resultado.versoes_novas)}; "
            f"sem alteração: {len(resultado.sem_alteracao)}; erros ({len(resultado.erros)}): {erros}; "
            f"ignorados ({len(resultado.ignorados)}): {ignorados}",
            autor=autor,
        )
        sessao.commit()
    return resultado


def _registar_ficheiro(sessao, config: Config, ident: IdentificacaoNome, dados: bytes, sha: str, autor: str) -> str:
    """Cria o `Ficheiro` e/ou a `Versao` se o conteúdo for novo; devolve o resultado da leitura."""
    ficheiro = sessao.scalars(
        select(Ficheiro).where(
            Ficheiro.tipo == ident.tipo,
            Ficheiro.ano == ident.ano,
            Ficheiro.periodo == ident.periodo,
            Ficheiro.periodicidade == ident.periodicidade,
        )
    ).first()
    ultima = None
    if ficheiro is not None:
        ultima = sessao.scalars(
            select(Versao)
            .where(Versao.ficheiro_id == ficheiro.id, Versao.origem == "SAP")
            .order_by(Versao.numero.desc())
        ).first()
        if ultima is not None and ultima.sha256 == sha:
            return "sem_alteracao"

    caminho = arquivar(dados, sha, ident, config.pasta_arquivo)

    novo = ficheiro is None
    if novo:
        ficheiro = Ficheiro(
            tipo=ident.tipo,
            ano=ident.ano,
            periodo=ident.periodo,
            periodicidade=ident.periodicidade,
            estado=RECEBIDO,
        )
        sessao.add(ficheiro)
        sessao.flush()
    numero = (
        sessao.scalar(select(Versao.numero).where(Versao.ficheiro_id == ficheiro.id).order_by(Versao.numero.desc()))
        or 0
    ) + 1
    versao = Versao(
        ficheiro_id=ficheiro.id,
        numero=numero,
        origem="SAP",
        nome=ident.nome,
        sha256=sha,
        tamanho=len(dados),
        caminho_arquivo=caminho.as_posix(),
        autor=autor,
    )
    sessao.add(versao)
    sessao.flush()
    registar(
        sessao,
        "rececao",
        f"{ident.nome}: versão {numero}, SHA-256 {sha}",
        autor=autor,
        ficheiro=ficheiro,
        versao=versao,
    )

    estado_antes = ficheiro.estado
    _gravar_relatorio(sessao, ficheiro, versao, validar(dados, ident))
    _retirar_copia_de_validados(
        sessao,
        config,
        ficheiro,
        estado_antes,
        f"versão {numero} recebida da entrada",
        "Nenhuma versão foi criada; tenta-se de novo na próxima leitura.",
        autor,
    )
    return "novo" if novo else "versao_nova"


def _gravar_relatorio(sessao, ficheiro: Ficheiro, versao: Versao, relatorio: RelatorioValidacao) -> None:
    """Grava as ocorrências, o resultado de cada regra do catálogo e de cada verificação `APP-` e o estado do ficheiro
    (F2-T3; E-092). Escreve o estado sem olhar ao anterior: a revalidação só chega aqui nos estados de
    `ESTADOS_REVALIDAVEIS` (E-100; F4a-T7; F5-T12). Uma versão nova recebida dá o estado da validação dela, o que
    tira o `PRONTO` (T5.7); quem chama retira depois a cópia de `validados` (`_retirar_copia_de_validados`, P-54)."""
    for o in relatorio.ocorrencias:
        sessao.add(
            ResultadoValidacao(
                versao_id=versao.id,
                nivel=o.nivel,
                codigo=o.codigo,
                tipo=o.tipo,
                mensagem=o.mensagem,
                caminho=o.caminho,
                linha=o.linha,
                id_registo=o.id_registo,
                detalhe_tecnico=o.detalhe_tecnico,
            )
        )
    for r in relatorio.resultados_regras or []:
        sessao.add(
            ResultadoRegra(
                versao_id=versao.id,
                codigo=r.codigo,
                resultado=r.resultado,
                motivo=r.motivo,
                catalogo=relatorio.catalogo_sha256,
            )
        )
    ficheiro.estado = relatorio.estado
    ficheiro.perfil = relatorio.perfil


def _retirar_copia_de_validados(
    sessao, config: Config, ficheiro: Ficheiro, estado_antes: str, motivo: str, consequencia: str, autor: str
) -> None:
    """Um ficheiro que deixa de estar `PRONTO` sai de `validados` (P-54, decisão 1; F5-T15).

    Chama-se como último passo antes do `commit`. Só se apaga o nome da última `preparacao` em `validados` e só se
    tiver o SHA-256 dela; com outro conteúdo fica como está. Cada caso fica na auditoria (`retirada_validados`). Se
    ler ou apagar falhar, levanta `ErroArquivo` e quem chama não grava nada. A entrada e o arquivo não se tocam.
    """
    if estado_antes != PRONTO:
        return
    preparacao = sessao.scalars(
        select(Preparacao).where(Preparacao.ficheiro_id == ficheiro.id).order_by(Preparacao.id.desc())
    ).first()
    if preparacao is None or preparacao.destino is None:
        return
    destino = config.pasta_validados / preparacao.destino
    versao = sessao.get(Versao, preparacao.versao_id)
    try:
        if not destino.exists():
            resultado = "já não estava em validados: nada retirado"
        else:
            lido = _sha256(destino.read_bytes())
            if lido != preparacao.sha256:
                resultado = (
                    f"não retirada: o ficheiro tem o SHA-256 {lido}, que não é o da preparação (outro PC ou outro "
                    "programa: D-55); fica como está"
                )
            else:
                os.remove(destino)
                resultado = "retirada"
    except OSError:
        raise ErroArquivo(
            f"Não foi possível retirar de validados a cópia preparada para envio ({destino}): verifique se o ficheiro "
            "está aberto noutro programa ou noutro PC e se há permissão para o ler e apagar na pasta validados. "
            f"{consequencia}"
        ) from None
    registar(
        sessao,
        "retirada_validados",
        f"validados/{preparacao.destino}: cópia da versão {versao.numero}, SHA-256 {preparacao.sha256}: {resultado}; "
        f"motivo: {motivo}; estado anterior {PRONTO}, agora {ficheiro.estado}",
        autor=autor,
        ficheiro=ficheiro,
        versao=versao,
    )


# --- revalidação a pedido (F2-T8) -------------------------------------------------------------------------------


class ErroRevalidacao(Exception):
    """Motivo, em português, de a revalidação não se fazer; `codigo_http` diz se o ficheiro não existe (404) ou não
    se pode revalidar (409)."""

    def __init__(self, mensagem: str, codigo_http: int = 409):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo_http = codigo_http


def _contagem_por_codigo(ocorrencias) -> str:
    """`CODIGO tipo ×n` por código e tipo, para a auditoria (nunca valores dos ficheiros)."""
    contagem: dict[tuple[str, str], int] = {}
    for o in ocorrencias:
        contagem[(o.codigo, o.tipo)] = contagem.get((o.codigo, o.tipo), 0) + 1
    return "; ".join(f"{codigo} {tipo} ×{n}" for (codigo, tipo), n in sorted(contagem.items())) or "nenhuma"


def revalidar(config: Config, fabrica_sessoes, ficheiro_id: int, autor: str | None = None) -> RelatorioValidacao:
    """Revalida a última versão do ficheiro a partir do arquivo, com o catálogo e os verificadores de agora.

    Confere o SHA-256 do arquivado com o da versão (se não conferir, não revalida) e substitui os resultados dessa
    versão. A auditoria regista o estado anterior e as ocorrências por código antes e depois. O original arquivado
    não se toca. Usa o mesmo bloqueio da leitura (F1-D6). Só se revalida um ficheiro num dos estados de
    `ESTADOS_REVALIDAVEIS`; noutro, `ErroRevalidacao` (409) e nada se altera (E-100; F4a-T7).
    """
    with _BLOQUEIO:
        return _revalidar(config, fabrica_sessoes, ficheiro_id, autor or autor_atual())


def _revalidar(config: Config, fabrica_sessoes, ficheiro_id: int, autor: str) -> RelatorioValidacao:
    """Revalida sem tomar o bloqueio: quem a chama já o tem (`revalidar`; o formulário de correção, F4a-T7)."""
    with fabrica_sessoes() as sessao:
        ficheiro = sessao.get(Ficheiro, ficheiro_id)
        if ficheiro is None or not ficheiro.versoes:
            raise ErroRevalidacao(f"Não existe o ficheiro {ficheiro_id}.", 404)
        if ficheiro.estado not in ESTADOS_REVALIDAVEIS:
            raise ErroRevalidacao(
                f"O ficheiro está no estado {ficheiro.estado}: a revalidação a pedido só se faz nos estados que a "
                f"validação dá, em CORRIGIDO e nos da preparação para envio ({', '.join(ESTADOS_ORDENADOS)}). "
                "Nada foi alterado."
            )
        versao = ficheiro.versoes[-1]
        ident = identificar(versao.nome)
        if not isinstance(ident, IdentificacaoNome):
            raise ErroRevalidacao(f"O nome {versao.nome} já não é o de um reporte: não se revalida.")
        caminho = config.pasta_arquivo / versao.caminho_arquivo
        try:
            dados = caminho.read_bytes()
        except OSError:
            raise ErroRevalidacao(
                f"Não foi possível ler o original arquivado da versão {versao.numero} ({versao.nome}). "
                "Nada foi alterado."
            ) from None
        lido = _sha256(dados)
        if lido != versao.sha256:
            raise ErroRevalidacao(
                f"O original arquivado da versão {versao.numero} não confere com o SHA-256 registado "
                f"(registado {versao.sha256}, lido {lido}). Não se revalida e nada foi alterado."
            )

        antes = list(
            sessao.scalars(
                select(ResultadoValidacao).where(ResultadoValidacao.versao_id == versao.id).order_by(ResultadoValidacao.id)
            )
        )
        catalogo_antes = sessao.scalars(
            select(ResultadoRegra.catalogo).where(ResultadoRegra.versao_id == versao.id)
        ).first()
        estado_antes = ficheiro.estado
        relatorio = validar(dados, ident)

        sessao.execute(delete(ResultadoValidacao).where(ResultadoValidacao.versao_id == versao.id))
        sessao.execute(delete(ResultadoRegra).where(ResultadoRegra.versao_id == versao.id))
        sessao.expire(versao, ["resultados", "resultados_regras"])
        _gravar_relatorio(sessao, ficheiro, versao, relatorio)
        registar(
            sessao,
            "revalidacao",
            f"{versao.nome}: versão {versao.numero}; estado anterior {estado_antes}, agora {relatorio.estado}; "
            f"catálogo {(catalogo_antes or '—')[:12]} -> {(relatorio.catalogo_sha256 or '—')[:12]}; "
            f"ocorrências antes: {_contagem_por_codigo(antes)}; depois: {_contagem_por_codigo(relatorio.ocorrencias)}",
            autor=autor,
            ficheiro=ficheiro,
            versao=versao,
        )
        try:
            _retirar_copia_de_validados(
                sessao, config, ficheiro, estado_antes, "revalidação", "Não se revalida e nada foi alterado.", autor
            )
        except ErroArquivo as erro:
            raise ErroRevalidacao(str(erro)) from None
        sessao.commit()
        return relatorio


# Para o formulário de correção, que revalida dentro do bloqueio que já tem (F4a-T7).
revalidar_sem_bloqueio = _revalidar
