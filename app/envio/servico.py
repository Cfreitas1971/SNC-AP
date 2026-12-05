"""Confirmação e submissão de um ficheiro `PRONTO` ao S3CP (T5.4; F5-T5, F5-T8, F5-T9, F5-T11).

Um ficheiro por confirmação, sempre com confirmação humana; nunca há reenvio automático. Envia-se exatamente a cópia
em `validados` da versão pronta, conferida pelo SHA-256 (restrição 4); os períodos 013 e 014 nunca se enviam
(restrição 11). Antes da chamada, a linha `envio` grava-se `A_SUBMETER`; a resposta grava-se numa transação própria,
antes da auditoria e da página (F5-T9); se a resposta não se gravar depois de três tentativas, fica no log, na
auditoria e na página (E-184). Nos modos `simulado` e `pre_producao` o estado do ficheiro não muda: o ciclo
fica no `envio` (F5-T5). Os envios fazem-se um de cada vez (`BLOQUEIO_ENVIOS`).

Lote 5 (T5.5; F5-T7, F5-T9, F5-T10): a consulta do relatório (`consultar_envio`, `consultar_pendentes`), com
intervalos crescentes e sem limite; consultar nunca submete. No arranque, um envio que ficou `A_SUBMETER` passa a
`FALHA_COMUNICACAO` (`fechar_submissoes_interrompidas`).
"""
from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from lxml import etree
from sqlalchemy import func, select

from app.core.auditoria import autor_atual, registar
from app.core.config import Config
from app.core.modelos import (
    A_SUBMETER,
    EM_VALIDACAO_S3CP,
    ENVIADO,
    FALHA_COMUNICACAO,
    Alteracao,
    Envio,
    Ficheiro,
    ResultadoRegra,
    ResultadoValidacao,
    Versao,
)
from app.envio.cliente import Cliente, EnvioProibido, FalhaComunicacao, ResultadoSubmissao
from app.envio.contrato import ErroDoServico, ler_relatorio
from app.envio.credenciais import CredencialEmFalta
from app.envio.fila import (
    NOTA_OUTROS_PC,
    NaoEnviavel,
    dependencias_nao_aceites,
    envio_em_curso,
    ler_pronto,
    prazo_do_ficheiro,
    rotulo_periodo,
)
from app.normas.prazos import AVISO_FORA_DE_PRAZO, Prazo

log = logging.getLogger(__name__)

BLOQUEIO_ENVIOS = threading.Lock()

AVISO_FALHA_COMUNICACAO = "o S3CP pode ter recebido o ficheiro: confirme no portal antes de voltar a enviar"

# E-184 (I-117): pausas antes da segunda e da terceira tentativa de gravar a resposta do S3CP (o SQLite já espera 5 s
# por um bloqueio em cada tentativa).
PAUSAS_GRAVACAO_RESPOSTA_S = (1, 3)


class ErroEnvio(Exception):
    """Motivo, em português, de o envio não se fazer; nada foi enviado. `codigo_http`: 404 ou 409."""

    def __init__(self, mensagem: str, codigo_http: int = 409):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo_http = codigo_http


@dataclass(frozen=True)
class Parametros:
    """Os parâmetros de `Submeter_Ficheiro` (D-45): `Ano` do cabeçalho, tipo do elemento raiz, `Periodo` com 3
    dígitos, nome oficial."""

    ano: int
    tipo: str
    periodo: str
    designacao: str


def parametros_do_documento(dados: bytes, ficheiro: Ficheiro, designacao: str) -> Parametros:
    """Lê o `Ano` e o `Periodo` do cabeçalho e o tipo do elemento raiz; têm de ser os do ficheiro."""
    try:
        raiz = etree.fromstring(dados, etree.XMLParser(resolve_entities=False, no_network=True))
    except etree.XMLSyntaxError:
        raise ErroEnvio("O ficheiro em validados não é XML legível. Nada foi enviado.") from None
    ano = (raiz.findtext("Cabecalho/Ano") or "").strip()
    periodo = (raiz.findtext("Cabecalho/Periodo") or "").strip()
    tipo = raiz.tag if isinstance(raiz.tag, str) else ""
    if not (ano.isascii() and ano.isdigit() and periodo.isascii() and periodo.isdigit() and len(periodo) == 3):
        raise ErroEnvio(
            "O cabeçalho do ficheiro em validados não tem um Ano e um Periodo de 3 dígitos. Nada foi enviado."
        )
    if (int(ano), tipo, periodo) != (ficheiro.ano, ficheiro.tipo, ficheiro.periodo):
        raise ErroEnvio(
            f"O ficheiro em validados (tipo {tipo}, ano {ano}, período {periodo}) não corresponde ao ficheiro "
            f"{ficheiro.tipo} {ficheiro.periodo}/{ficheiro.ano}. Nada foi enviado."
        )
    return Parametros(int(ano), tipo, periodo, designacao)


def _verificar(sessao, config: Config, ficheiro_id: int, modo: str):
    """As guardas comuns à página de confirmação e à submissão. Devolve (ficheiro, pronto, parâmetros)."""
    ficheiro = sessao.get(Ficheiro, ficheiro_id)
    if ficheiro is None or not ficheiro.versoes:
        raise ErroEnvio(f"Não existe o ficheiro {ficheiro_id}.", 404)
    try:
        pronto = ler_pronto(sessao, config, ficheiro)
    except NaoEnviavel as erro:
        raise ErroEnvio(f"{erro.mensagem} Nada foi enviado.") from None
    parametros = parametros_do_documento(pronto.dados, ficheiro, pronto.versao.nome)
    em_curso = envio_em_curso(sessao, pronto.versao.id, modo)
    if em_curso is not None:
        raise ErroEnvio(
            f"Já há um envio desta versão em curso no modo {modo} (envio {em_curso.id}, estado {em_curso.estado}): "
            "espere pelo resultado. Nada foi enviado."
        )
    return ficheiro, pronto, parametros


# --- página de confirmação ---------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Tentativa:
    id: int
    criado_em: object
    modo: str
    versao_numero: int | None
    estado: str
    identificador: str | None
    mensagem: str | None


@dataclass(frozen=True)
class Confirmacao:
    modo: str
    ficheiro_id: int
    tipo: str
    ano: int
    rotulo_periodo: str
    nome: str
    versao_id: int
    versao_numero: int
    versao_origem: str
    sha256: str
    tamanho: int
    parametros: Parametros
    estado: str
    n_erros: int
    n_avisos: int
    n_nao_verificadas: int
    alteracoes: tuple[Alteracao, ...]
    prazo: Prazo
    fora_de_prazo: bool
    dependencias: tuple[str, ...]
    tentativas: tuple[Tentativa, ...]
    ultima_tentativa: int
    aviso_fora_de_prazo: str = AVISO_FORA_DE_PRAZO
    aviso_falha: str = AVISO_FALHA_COMUNICACAO
    nota: str = NOTA_OUTROS_PC


def confirmacao(config: Config, fabrica_sessoes, ficheiro_id: int, hoje: date) -> Confirmacao:
    """O que a página de confirmação mostra (T5.4). Levanta `ErroEnvio` se o ficheiro não se pode enviar."""
    modo = config.modo_envio
    with fabrica_sessoes() as sessao:
        ficheiro, pronto, parametros = _verificar(sessao, config, ficheiro_id, modo)
        versao = pronto.versao
        n_erros, n_avisos = (
            sessao.scalar(
                select(func.count())
                .select_from(ResultadoValidacao)
                .where(ResultadoValidacao.versao_id == versao.id, ResultadoValidacao.tipo == tipo)
            )
            for tipo in ("erro", "aviso")
        )
        n_nao_verificadas = sessao.scalar(
            select(func.count())
            .select_from(ResultadoRegra)
            .where(
                ResultadoRegra.versao_id == versao.id,
                ResultadoRegra.resultado == "nao_verificada",
                ~ResultadoRegra.codigo.startswith("APP-"),
            )
        )
        alteracoes = tuple(
            sessao.scalars(select(Alteracao).where(Alteracao.versao_id == versao.id).order_by(Alteracao.id)).all()
        )
        numeros = {v.id: v.numero for v in ficheiro.versoes}
        tentativas = tuple(
            Tentativa(e.id, e.criado_em, e.modo, numeros.get(e.versao_id), e.estado, e.identificador, e.mensagem)
            for e in sessao.scalars(
                select(Envio).where(Envio.ficheiro_id == ficheiro.id).order_by(Envio.id.desc())
            ).all()
        )
        prazo = prazo_do_ficheiro(config, ficheiro)
        return Confirmacao(
            modo=modo,
            ficheiro_id=ficheiro.id,
            tipo=ficheiro.tipo,
            ano=ficheiro.ano,
            rotulo_periodo=rotulo_periodo(ficheiro.periodo, ficheiro.periodicidade),
            nome=versao.nome,
            versao_id=versao.id,
            versao_numero=versao.numero,
            versao_origem=versao.origem,
            sha256=pronto.preparacao.sha256,
            tamanho=len(pronto.dados),
            parametros=parametros,
            estado=ficheiro.estado,
            n_erros=n_erros,
            n_avisos=n_avisos,
            n_nao_verificadas=n_nao_verificadas,
            alteracoes=alteracoes,
            prazo=prazo,
            fora_de_prazo=prazo.fora_de_prazo(hoje),
            dependencias=tuple(dependencias_nao_aceites(sessao, ficheiro, modo)),
            tentativas=tentativas,
            ultima_tentativa=tentativas[0].id if tentativas else 0,
        )


# --- submissão ---------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class ResultadoEnvio:
    envio_id: int
    estado: str
    identificador: str | None
    mensagem: str | None
    auditoria_gravada: bool
    resposta_gravada: bool


def _gravar_resposta(fabrica_sessoes, envio_id: int, resultado: ResultadoSubmissao) -> bool:
    """F5-T9, E-184: grava a resposta do serviço (estado, identificador, mensagem e, nas falhas com resposta, o corpo,
    na `resposta_bruta`; I-128) na linha do envio; se falhar, tenta de novo depois de cada pausa. Devolve se gravou.
    Se nenhuma tentativa gravar, o estado, o identificador e a mensagem vão para o log (o corpo não)."""
    for tentativa, pausa in enumerate((0, *PAUSAS_GRAVACAO_RESPOSTA_S), start=1):
        if pausa:
            time.sleep(pausa)
        try:
            with fabrica_sessoes() as sessao:
                envio = sessao.get(Envio, envio_id)
                envio.estado = resultado.estado
                envio.identificador = resultado.identificador
                envio.mensagem = resultado.mensagem
                if resultado.corpo is not None:
                    envio.resposta_bruta = _texto_da_resposta(resultado.corpo)
                sessao.commit()
            return True
        except Exception as erro:  # só o tipo: a mensagem de um erro da base pode trazer o SQL
            log.warning(
                "A resposta do envio %s não se gravou (tentativa %d: %s)", envio_id, tentativa, type(erro).__name__
            )
    log.error(
        "A resposta do envio %s não se gravou na base: estado %s, identificador %s, mensagem %s. A linha ficou %s; "
        "%s.",
        envio_id, resultado.estado, resultado.identificador, resultado.mensagem, A_SUBMETER, AVISO_FALHA_COMUNICACAO,
    )
    return False


def submeter_envio(
    config: Config,
    fabrica_sessoes,
    cliente: Cliente,
    ficheiro_id: int,
    versao_id: int,
    sha256: str,
    autor: str | None = None,
    *,
    ultima_tentativa: int,
) -> ResultadoEnvio:
    """Submete a versão pronta do ficheiro que a equipa confirmou (`versao_id`, `sha256`). Levanta `ErroEnvio` sem
    enviar nada quando uma guarda falha; uma resposta do serviço ou uma falha de comunicação ficam no `envio`.
    `ultima_tentativa` é o `id` da tentativa mais recente que a página de confirmação mostrou (0 se nenhuma): se houver
    outra mais recente, recusa (F5-T8, E-185)."""
    if cliente.modo != config.modo_envio:
        raise ValueError(f"o cliente é do modo {cliente.modo!r} e a aplicação do modo {config.modo_envio!r}")
    with BLOQUEIO_ENVIOS:
        return _submeter(
            config, fabrica_sessoes, cliente, ficheiro_id, versao_id, sha256, autor or autor_atual(), ultima_tentativa
        )


def _submeter(
    config: Config,
    fabrica_sessoes,
    cliente: Cliente,
    ficheiro_id: int,
    versao_id: int,
    sha256: str,
    autor: str,
    ultima_tentativa: int,
) -> ResultadoEnvio:
    modo = config.modo_envio
    with fabrica_sessoes() as sessao:
        ficheiro, pronto, p = _verificar(sessao, config, ficheiro_id, modo)
        if versao_id != pronto.versao.id or sha256 != pronto.preparacao.sha256:
            raise ErroEnvio(
                "A versão ou o SHA-256 confirmados já não são os da versão pronta deste ficheiro (a página de "
                "confirmação estava desatualizada). Nada foi enviado: abra de novo a confirmação."
            )
        ultima = sessao.scalars(
            select(Envio).where(Envio.ficheiro_id == ficheiro.id).order_by(Envio.id.desc())
        ).first()
        if (ultima.id if ultima is not None else 0) != ultima_tentativa:  # F5-T8, E-185: confirmação nova
            if ultima is not None and ultima.id > ultima_tentativa:
                motivo = (
                    f"Houve uma tentativa de envio deste ficheiro que a página de confirmação não mostrava (envio "
                    f"{ultima.id}, estado {ultima.estado})."
                )
            else:
                motivo = "A página de confirmação não corresponde às tentativas de envio deste ficheiro."
            raise ErroEnvio(
                f"{motivo} Nada foi enviado: abra de novo a confirmação, que mostra as tentativas anteriores."
            )
        dados = pronto.dados
        envio = Envio(
            ficheiro_id=ficheiro.id,
            versao_id=pronto.versao.id,
            modo=modo,
            autor=autor,
            ano=p.ano,
            tipo_ficheiro=p.tipo,
            periodo=p.periodo,
            designacao=p.designacao,
            sha256=pronto.preparacao.sha256,
            tamanho=len(dados),
            estado=A_SUBMETER,
            n_consultas=0,
        )
        sessao.add(envio)
        sessao.commit()  # F5-T9: a tentativa fica registada antes da chamada
        envio_id = envio.id

    nada_enviado = None
    try:
        resultado = cliente.submeter(p.ano, p.tipo, p.periodo, p.designacao, dados)
    except (CredencialEmFalta, EnvioProibido) as erro:  # recusados antes de montar o pedido: nada saiu do PC
        nada_enviado = str(erro)
    except Exception as erro:  # resultado desconhecido; só o tipo vai para o log (nunca o pedido nem a senha)
        log.error("Erro inesperado na submissão do envio %s (%s)", envio_id, type(erro).__name__)
        resultado = ResultadoSubmissao(
            FALHA_COMUNICACAO,
            mensagem=f"erro inesperado na aplicação durante a submissão ({type(erro).__name__})",
        )
    if nada_enviado is not None:
        with fabrica_sessoes() as sessao:
            sessao.delete(sessao.get(Envio, envio_id))
            registar(
                sessao,
                "envio_nao_feito",
                f"{p.designacao}: SHA-256 {sha256}; modo {modo}; nada enviado: {nada_enviado}",
                autor=autor,
                ficheiro=sessao.get(Ficheiro, ficheiro_id),
                versao=pronto.versao,
            )
            sessao.commit()
        raise ErroEnvio(f"{nada_enviado} Nada foi enviado.")

    resposta_gravada = _gravar_resposta(fabrica_sessoes, envio_id, resultado)  # F5-T9, E-184

    auditoria_gravada = True
    try:
        with fabrica_sessoes() as sessao:
            versao = pronto.versao
            desfecho = (
                f"identificador {resultado.identificador}"
                if resultado.identificador is not None
                else f"mensagem: {resultado.mensagem}"
            )
            registar(
                sessao,
                "envio",
                f"{p.designacao}: versão {versao.numero} ({versao.origem}), SHA-256 {sha256}, {len(dados)} bytes; "
                f"modo {modo}; envio {envio_id}; Ano {p.ano}, TipoFicheiro {p.tipo}, Periodo {p.periodo}; "
                f"resultado {resultado.estado}, {desfecho}"
                + ("" if resposta_gravada else f"; a resposta não se gravou na linha do envio (ficou {A_SUBMETER})"),
                autor=autor,
                ficheiro=sessao.get(Ficheiro, ficheiro_id),
                versao=versao,
            )
            sessao.commit()
    except Exception:
        log.exception("A auditoria do envio %s não se gravou (o envio está gravado)", envio_id)
        auditoria_gravada = False
    return ResultadoEnvio(
        envio_id, resultado.estado, resultado.identificador, resultado.mensagem, auditoria_gravada, resposta_gravada
    )


# --- consulta do relatório (lote 5; T5.5; F5-T7, F5-T9, F5-T10) ---------------------------------------------------

# F5-T10: a tarefa de segundo plano corre ao arrancar e depois a cada `CICLO_CONSULTA_S` segundos; depois de cada
# consulta sem relatório final, a seguinte espera o intervalo da lista (o último repete-se, sem limite).
CICLO_CONSULTA_S = 15
INTERVALOS_CONSULTA_S = (30, 60, 120, 300, 600, 1800)
ESTADOS_A_CONSULTAR = (ENVIADO, EM_VALIDACAO_S3CP)

MENSAGEM_SUBMISSAO_INTERROMPIDA = (
    "a resposta da submissão não ficou gravada: a aplicação parou durante a submissão ou a base de dados não a "
    "gravou; veja a auditoria do envio e o registo do servidor"
)


def intervalo_seguinte(n_consultas: int) -> int:
    """Segundos até à consulta seguinte, depois de `n_consultas` (≥ 1) consultas sem relatório final (F5-T10)."""
    return INTERVALOS_CONSULTA_S[min(max(n_consultas, 1), len(INTERVALOS_CONSULTA_S)) - 1]


def motivo_sem_consulta(envio: Envio, modo: str) -> str | None:
    """`None` se o envio se consulta numa aplicação no `modo`; senão o porquê, em português."""
    if envio.modo != modo:
        return (
            f"Este envio foi feito no modo {envio.modo} e a aplicação está no modo {modo}: só se consulta numa "
            f"aplicação no modo {envio.modo} (um envio nunca se consulta com o transporte de outro modo)."
        )
    if envio.estado not in ESTADOS_A_CONSULTAR or not envio.identificador:
        return f"Este envio está no estado {envio.estado}: não há relatório a consultar."
    return None


def fechar_submissoes_interrompidas(fabrica_sessoes) -> int:
    """F5-T9: no arranque, um envio que ficou `A_SUBMETER` (a aplicação parou durante a submissão ou a resposta não
    se gravou, E-184) passa a `FALHA_COMUNICACAO`, com a mensagem e a auditoria. Nada se submete. Devolve quantos."""
    with BLOQUEIO_ENVIOS, fabrica_sessoes() as sessao:
        envios = sessao.scalars(select(Envio).where(Envio.estado == A_SUBMETER).order_by(Envio.id)).all()
        for envio in envios:
            envio.estado = FALHA_COMUNICACAO
            envio.mensagem = MENSAGEM_SUBMISSAO_INTERROMPIDA
            registar(
                sessao,
                "envio_interrompido",
                f"{envio.designacao}: envio {envio.id} (modo {envio.modo}) passou de {A_SUBMETER} a "
                f"{FALHA_COMUNICACAO} no arranque: {MENSAGEM_SUBMISSAO_INTERROMPIDA}; {AVISO_FALHA_COMUNICACAO}",
                ficheiro=sessao.get(Ficheiro, envio.ficheiro_id),
                versao=sessao.get(Versao, envio.versao_id),
            )
        sessao.commit()
        return len(envios)


@dataclass(frozen=True)
class ResultadoConsulta:
    envio_id: int
    consultado: bool
    estado: str
    motivo: str | None = None  # porque não se consultou


def _verificar_modo_do_cliente(config: Config, cliente: Cliente) -> None:
    if cliente.modo != config.modo_envio:
        raise ValueError(f"o cliente é do modo {cliente.modo!r} e a aplicação do modo {config.modo_envio!r}")


def consultar_envio(config: Config, fabrica_sessoes, cliente: Cliente, envio_id: int, agora: datetime) -> ResultadoConsulta:
    """Uma consulta do relatório do envio (F5-T7, F5-T10), com o bloqueio dos envios. Nunca submete.

    Envio inexistente → `ErroEnvio` 404; de outro modo → `ErroEnvio` 409 (não se consulta); já final → não consulta.
    """
    _verificar_modo_do_cliente(config, cliente)
    with BLOQUEIO_ENVIOS:
        return _consultar(config, fabrica_sessoes, cliente, envio_id, agora)


def _texto_da_resposta(bruta: bytes) -> str:
    """O corpo da resposta para a `resposta_bruta`: UTF-8 com os carateres inválidos e o NUL substituídos por U+FFFD
    (a base é compatível com PostgreSQL, que recusa NUL em texto; E-191, I-125)."""
    return bruta.decode("utf-8", "replace").replace("\x00", "\ufffd")


def _consultar(config: Config, fabrica_sessoes, cliente: Cliente, envio_id: int, agora: datetime) -> ResultadoConsulta:
    with fabrica_sessoes() as sessao:
        envio = sessao.get(Envio, envio_id)
        if envio is None:
            raise ErroEnvio(f"Não existe o envio {envio_id}.", 404)
        motivo = motivo_sem_consulta(envio, config.modo_envio)
        if envio.modo != config.modo_envio:
            raise ErroEnvio(f"{motivo} Nada foi consultado.")
        if motivo is not None:
            return ResultadoConsulta(envio_id, False, envio.estado, motivo)
        identificador = envio.identificador

    linha = bruta = falha = None
    try:
        linha, bruta = cliente.consultar_com_resposta(identificador)
    except CredencialEmFalta as erro:  # nada saiu do PC: não há resposta
        falha = str(erro)
    except FalhaComunicacao as erro:  # E-191: o corpo da resposta recebida, se houve (nunca o pedido)
        falha = str(erro)
        bruta = erro.corpo
    except ErroDoServico as erro:
        falha = f"o S3CP recusou a consulta: {erro.mensagem}"
        bruta = erro.corpo
    except Exception as erro:  # só o tipo vai para o log e para a mensagem (nunca o pedido nem a senha)
        log.error("Erro inesperado na consulta do envio %s (%s)", envio_id, type(erro).__name__)
        falha = f"erro inesperado na aplicação durante a consulta ({type(erro).__name__})"

    with fabrica_sessoes() as sessao:
        envio = sessao.get(Envio, envio_id)
        anterior = envio.estado
        envio.n_consultas = (envio.n_consultas or 0) + 1
        envio.ultima_consulta_em = agora
        final = False
        if bruta is not None:  # E-191: a última resposta recebida, mesmo ilegível ou de erro (nunca vai para o log)
            envio.resposta_bruta = _texto_da_resposta(bruta)
        if falha is not None:  # F5-T10: regista e continua no intervalo seguinte
            envio.mensagem = f"consulta {envio.n_consultas} sem resposta: {falha}"
        else:
            envio.estado_s3cp = linha.estado_do_ficheiro
            resultado = (linha.resultado or "").strip()
            if resultado == "1" and linha.relatorio:  # F5-T7: relatório final (ou por ler)
                relatorio = ler_relatorio(linha.relatorio)
                envio.estado = relatorio.estado
                envio.relatorio_xml = linha.relatorio.decode("utf-8", "replace")
                envio.mensagem = relatorio.motivo or linha.mensagem
                final = True
            elif resultado == "1":  # `Relatorio` vazio (ou ausente): ainda em validação
                envio.estado = EM_VALIDACAO_S3CP
                envio.mensagem = linha.mensagem
            elif resultado == "0":  # F5-T10: guarda a `Mensagem` e continua
                envio.mensagem = f"Resultado 0: {linha.mensagem or '(sem Mensagem)'}"
            else:
                envio.mensagem = (
                    f"Resultado desconhecido ({linha.resultado!r}): {linha.mensagem or '(sem Mensagem)'}"
                )
        envio.proxima_consulta_em = None if final else agora + timedelta(seconds=intervalo_seguinte(envio.n_consultas))
        if envio.estado != anterior:
            registar(
                sessao,
                "envio_consulta",
                f"{envio.designacao}: envio {envio.id} (modo {envio.modo}, identificador {envio.identificador}) "
                f"passou de {anterior} a {envio.estado} na consulta {envio.n_consultas}"
                + (f"; EstadoDoFicheiro {envio.estado_s3cp}" if envio.estado_s3cp else "")
                + (f"; {envio.mensagem}" if envio.mensagem else ""),
                ficheiro=sessao.get(Ficheiro, envio.ficheiro_id),
                versao=sessao.get(Versao, envio.versao_id),
            )
        estado = envio.estado
        sessao.commit()
    return ResultadoConsulta(envio_id, True, estado)


def envios_a_consultar(config: Config, fabrica_sessoes, agora: datetime) -> list[int]:
    """Os envios do modo atual `ENVIADO` ou `EM_VALIDACAO_S3CP`, com identificador, cuja próxima consulta já passou
    (ou ainda não tem data: a primeira consulta é logo a seguir à submissão)."""
    with fabrica_sessoes() as sessao:
        envios = sessao.scalars(
            select(Envio)
            .where(Envio.modo == config.modo_envio, Envio.estado.in_(ESTADOS_A_CONSULTAR), Envio.identificador.is_not(None))
            .order_by(Envio.id)
        ).all()
        return [e.id for e in envios if e.proxima_consulta_em is None or e.proxima_consulta_em <= agora]


def consultar_pendentes(config: Config, fabrica_sessoes, cliente: Cliente, agora: datetime) -> list[ResultadoConsulta]:
    """F5-T10: consulta os envios pendentes do modo atual cuja próxima consulta já passou. Um erro num envio não
    impede os outros. Nunca submete."""
    _verificar_modo_do_cliente(config, cliente)
    resultados = []
    for envio_id in envios_a_consultar(config, fabrica_sessoes, agora):
        try:
            resultados.append(consultar_envio(config, fabrica_sessoes, cliente, envio_id, agora))
        except Exception as erro:
            log.error("A consulta do envio %s falhou (%s)", envio_id, type(erro).__name__)
    return resultados
