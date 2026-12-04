"""Cliente SOAP do S3CP (Fase 5, lote 2; T5.2; F5-T1 a F5-T4, F5-T8).

O mesmo código serve os dois modos: no `simulado`, o transporte é o simulador local (`httpx.MockTransport`, sem
sockets, com um endereço fictício `.invalid`); no `pre_producao`, o endereço da configuração (`https://`, anfitrião
da pré-produção) com a verificação TLS da F5-T3, sempre ligada. O modo de produção não existe nesta versão (P-53).

A credencial lê-se a cada operação e só entra no envelope: nunca num atributo, log, mensagem ou exceção.
Não há reenvio automático (F5-T8): cada chamada faz um só pedido.
"""
from __future__ import annotations

import re
import ssl
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

import httpx

from app.core.modelos import ENVIADO
from app.envio import ANFITRIAO_PRE_PRODUCAO
from app.envio.contrato import (
    OPERACAO_CONSULTAR,
    OPERACAO_SUBMETER,
    ErroDoServico,
    LinhaDataSet,
    RespostaIlegivel,
    cabecalhos,
    envelope_consultar,
    envelope_submeter,
    ler_consulta,
    ler_submissao,
)
from app.envio.credenciais import NOME_CREDENCIAL, ler_credencial
from app.envio.simulador import Simulador

# Estados do envio que o cliente devolve (F5-T8). Passam para `app/core/modelos.py` com as outras constantes do
# envio no lote 3.
ERRO_SUBMISSAO = "ERRO_SUBMISSAO"
FALHA_COMUNICACAO = "FALHA_COMUNICACAO"

# Endereço fictício do simulador: `.invalid` nunca resolve (RFC 2606) e o MockTransport nem o tenta.
ENDERECO_SIMULADOR = "https://simulador.invalid/catalogoEE3A77.asmx"

# Utilizador e senha fictícios do simulador: no `simulado` não se lê credencial nenhuma (F5-T2).
CREDENCIAL_SIMULADA = ("simulado", "simulado")

TEMPO_LIGACAO_S = 30
TEMPO_SUBMISSAO_S = 300
TEMPO_CONSULTA_S = 60

MENSAGEM_CERTIFICADO = "o certificado do servidor não foi validado: confirme o SNCAP_S3CP_CA"


class EnvioProibido(Exception):
    """Períodos 013 e 014: validam-se e nunca se enviam por webservice (restrição 11)."""


class FalhaComunicacao(Exception):
    """Resultado desconhecido numa consulta: ligação, TLS, tempo esgotado, HTTP ou resposta ilegível."""


@dataclass(frozen=True)
class ResultadoSubmissao:
    """`estado`: `ENVIADO` (com `identificador`), `ERRO_SUBMISSAO` ou `FALHA_COMUNICACAO` (com `mensagem`)."""

    estado: str
    identificador: str | None = None
    mensagem: str | None = None


def periodo_proibido(periodo) -> bool:
    """013 e 014 (também "13", "014T", " 014"): os algarismos do início valem 13 ou 14."""
    inicio = re.match(r"\d+", str(periodo).strip())
    return inicio is not None and int(inicio.group()) in (13, 14)


def _dados_ca(caminho: Path) -> str | bytes:
    dados = caminho.read_bytes()
    return dados.decode("ascii") if b"-----BEGIN" in dados else dados


def contexto_tls(ca: Path | None) -> ssl.SSLContext:
    """F5-T3: verificação do certificado e do nome sempre ligadas.

    Sem `ca`, o armazém do sistema (`ssl.create_default_context()`); com `ca`, confia só nesse certificado.
    """
    if ca is None:
        contexto = ssl.create_default_context()
    else:
        contexto = ssl.create_default_context(cadata=_dados_ca(ca))
    contexto.verify_mode = ssl.CERT_REQUIRED
    contexto.check_hostname = True
    return contexto


def _causas(exc: BaseException):
    vistos = set()
    while exc is not None and id(exc) not in vistos:
        vistos.add(id(exc))
        yield exc
        exc = exc.__cause__ or exc.__context__


def _descrever_falha(exc: httpx.HTTPError) -> str:
    """Texto da falha, sem o pedido (que leva a senha no envelope)."""
    if any(isinstance(c, ssl.SSLCertVerificationError) for c in _causas(exc)):
        return MENSAGEM_CERTIFICADO
    if isinstance(exc, httpx.TimeoutException):
        motivo = "tempo de espera esgotado"
    elif isinstance(exc, httpx.ConnectError):
        motivo = "falha na ligação"
    else:
        motivo = "falha de comunicação"
    detalhe = str(exc).strip()[:300]
    return f"{motivo} ({type(exc).__name__}{': ' + detalhe if detalhe else ''})"


class Cliente:
    """Cliente do webservice. `credencial()` devolve (utilizador, senha) e é chamada a cada operação."""

    def __init__(
        self, http: httpx.Client, endereco: str, credencial: Callable[[], tuple[str, str]], modo: str
    ):
        self._http = http
        self.endereco = endereco
        self._credencial = credencial
        self.modo = modo

    def fechar(self) -> None:
        self._http.close()

    def __enter__(self) -> "Cliente":
        return self

    def __exit__(self, *_):
        self.fechar()

    def _pedir(self, operacao: str, corpo: Callable[[str, str], bytes], tempo_s: int) -> tuple[int, bytes]:
        """Um só pedido. Levanta `FalhaComunicacao` sem encadear a exceção do `httpx` (o pedido leva a senha)."""
        falha = None
        try:
            resposta = self._http.post(
                self.endereco,
                content=corpo(*self._credencial()),
                headers=cabecalhos(operacao),
                timeout=httpx.Timeout(tempo_s, connect=TEMPO_LIGACAO_S),
            )
            estado, dados = resposta.status_code, resposta.content
        except httpx.HTTPError as exc:
            falha = _descrever_falha(exc)
        if falha is not None:
            raise FalhaComunicacao(falha)
        return estado, dados

    def submeter(self, ano: int, tipo: str, periodo: str, designacao: str, documento: bytes) -> ResultadoSubmissao:
        """`Submeter_Ficheiro`. Recusa 013 e 014 antes de ler a credencial e de construir o envelope."""
        if periodo_proibido(periodo):
            raise EnvioProibido(
                f"O período {periodo} (prestação de contas) não se envia por webservice: segue pelo eContas."
            )
        try:
            estado, dados = self._pedir(
                OPERACAO_SUBMETER,
                lambda u, s: envelope_submeter(u, s, ano, tipo, periodo, designacao, documento),
                TEMPO_SUBMISSAO_S,
            )
        except FalhaComunicacao as exc:
            return ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=str(exc))
        try:
            identificador = ler_submissao(dados)
        except ErroDoServico as exc:
            return ResultadoSubmissao(ERRO_SUBMISSAO, mensagem=exc.mensagem)
        except RespostaIlegivel as exc:
            return ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=f"resposta ilegível (HTTP {estado}): {exc}")
        if estado != 200:
            return ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=f"resposta HTTP {estado} inesperada")
        return ResultadoSubmissao(ENVIADO, identificador=identificador)

    def consultar(self, identificador: str) -> LinhaDataSet:
        """`Obter_RelatorioDoFicheiroSubmetido`. SOAP Fault → `ErroDoServico`; o resto → `FalhaComunicacao`."""
        estado, dados = self._pedir(
            OPERACAO_CONSULTAR, lambda u, s: envelope_consultar(u, s, identificador), TEMPO_CONSULTA_S
        )
        falha = None
        try:
            linha = ler_consulta(dados)
        except RespostaIlegivel as exc:
            falha = f"resposta ilegível (HTTP {estado}): {exc}"
        if falha is None and estado != 200:
            falha = f"resposta HTTP {estado} inesperada"
        if falha is not None:
            raise FalhaComunicacao(falha)
        return linha


def criar_cliente(config, leitor_credenciais=ler_credencial, simulador: Simulador | None = None) -> Cliente:
    """Cliente do modo da configuração. No `simulado` não lê credencial nenhuma; no `pre_producao` lê-a a cada
    operação com `leitor_credenciais(NOME_CREDENCIAL["pre_producao"])`."""
    modo = config.modo_envio
    if modo == "simulado":
        if simulador is None:
            simulador = Simulador(config.simulador_cenario, config.simulador_atraso_s)
        http = httpx.Client(transport=httpx.MockTransport(simulador.tratar))
        return Cliente(http, ENDERECO_SIMULADOR, lambda: CREDENCIAL_SIMULADA, modo)
    if modo == "pre_producao":
        endereco = config.s3cp_endereco or ""
        partes = urlsplit(endereco)
        if partes.scheme != "https" or partes.hostname != ANFITRIAO_PRE_PRODUCAO:
            raise ValueError(f"o modo pre_producao só envia para https://{ANFITRIAO_PRE_PRODUCAO}")
        nome = NOME_CREDENCIAL[modo]
        http = httpx.Client(verify=contexto_tls(config.s3cp_ca))
        return Cliente(http, endereco, lambda: leitor_credenciais(nome), modo)
    raise ValueError(f"modo de envio sem cliente nesta versão: {modo!r}")
