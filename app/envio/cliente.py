"""Cliente SOAP do S3CP (Fase 5, lote 2; T5.2; F5-T1 a F5-T4, F5-T8).

O mesmo código serve os dois modos: no `simulado`, o transporte é o simulador local (`httpx.MockTransport`, sem
sockets, com um endereço fictício `.invalid`); no `pre_producao`, o endereço da configuração (`https://`, anfitrião
da pré-produção) com a verificação TLS da F5-T3, sempre ligada. O modo de produção não existe nesta versão (P-53).

A credencial lê-se a cada operação e só entra no envelope: nunca num atributo, log, mensagem ou exceção.
Na consulta e na submissão que falham com resposta, a exceção (consulta) ou o `ResultadoSubmissao` (submissão) leva
o corpo da resposta (só `bytes`, limitado), nunca o pedido (E-191, I-125, I-128).
Não há reenvio automático (F5-T8): cada chamada faz um só pedido.
"""
from __future__ import annotations

import re
import ssl
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

import httpx

# Estados do envio que o cliente devolve (F5-T8): as constantes de `app/core/modelos.py` (I-96, I-105).
from app.core.modelos import ENVIADO, ERRO_SUBMISSAO, FALHA_COMUNICACAO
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

# Endereço fictício do simulador: `.invalid` nunca resolve (RFC 2606) e o MockTransport nem o tenta.
ENDERECO_SIMULADOR = "https://simulador.invalid/catalogoEE3A77.asmx"

# Utilizador e senha fictícios do simulador: no `simulado` não se lê credencial nenhuma (F5-T2).
CREDENCIAL_SIMULADA = ("simulado", "simulado")

TEMPO_LIGACAO_S = 30
TEMPO_SUBMISSAO_S = 300
TEMPO_CONSULTA_S = 60

MENSAGEM_CERTIFICADO = "o certificado do servidor não foi validado: confirme o SNCAP_S3CP_CA"
# Mensagens por `verify_code` do OpenSSL (F5-T17, P-57): texto fixo, nunca o pormenor da exceção.
MENSAGEM_CERTIFICADO_NAO_CONFERE = (
    "o certificado do servidor não é o que está em SNCAP_S3CP_CA (ou esse ficheiro não está configurado). Se a eSPap "
    "o renovou, obtenha o certificado novo, confirme a impressão SHA-256 com a eSPap e substitua o ficheiro."
)
MENSAGEM_CERTIFICADO_EXPIRADO = (
    "o certificado do servidor expirou. Se a eSPap já o renovou, obtenha o novo e substitua o ficheiro de "
    "SNCAP_S3CP_CA; se não, avise a eSPap."
)
MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO = (
    "o certificado do servidor ainda não é válido: confira a data e a hora do PC."
)
MENSAGEM_CERTIFICADO_NOME = "o certificado do servidor não é para o anfitrião de SNCAP_S3CP_ENDERECO."
_MENSAGENS_POR_CODIGO = {
    20: MENSAGEM_CERTIFICADO_NAO_CONFERE,  # UNABLE_TO_GET_ISSUER_CERT_LOCALLY
    21: MENSAGEM_CERTIFICADO_NAO_CONFERE,  # UNABLE_TO_VERIFY_LEAF_SIGNATURE
    18: MENSAGEM_CERTIFICADO_NAO_CONFERE,  # DEPTH_ZERO_SELF_SIGNED_CERT
    19: MENSAGEM_CERTIFICADO_NAO_CONFERE,  # SELF_SIGNED_CERT_IN_CHAIN
    2: MENSAGEM_CERTIFICADO_NAO_CONFERE,  # UNABLE_TO_GET_ISSUER_CERT
    10: MENSAGEM_CERTIFICADO_EXPIRADO,  # CERT_HAS_EXPIRED
    9: MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO,  # CERT_NOT_YET_VALID
    62: MENSAGEM_CERTIFICADO_NOME,  # HOSTNAME_MISMATCH
    64: MENSAGEM_CERTIFICADO_NOME,  # IP_ADDRESS_MISMATCH
}

# Limite do corpo da resposta que uma falha de consulta leva (E-191, I-125): cabe qualquer Fault ou página de erro.
LIMITE_CORPO_BYTES = 262_144


def limitar_corpo(dados: bytes) -> bytes:
    """`dados` até `LIMITE_CORPO_BYTES`; acima, cortado em bytes e seguido do marcador com o tamanho total."""
    if len(dados) <= LIMITE_CORPO_BYTES:
        return dados
    return dados[:LIMITE_CORPO_BYTES] + b"\n[truncado: %d bytes no total]" % len(dados)


class EnvioProibido(Exception):
    """Períodos 013 e 014: validam-se e nunca se enviam por webservice (restrição 11)."""


class FalhaComunicacao(Exception):
    """Resultado desconhecido numa consulta: ligação, TLS, tempo esgotado, HTTP ou resposta ilegível.

    `corpo`: bytes da resposta recebida (limitados por `limitar_corpo`), ou `None` se não houve resposta; nunca o
    pedido (E-191, I-125). Só por palavra-chave: os argumentos posicionais ficam em `args`.
    """

    def __init__(self, *args, corpo: bytes | None = None):
        super().__init__(*args)
        self.corpo = corpo


@dataclass(frozen=True)
class ResultadoSubmissao:
    """`estado`: `ENVIADO` (com `identificador`), `ERRO_SUBMISSAO` ou `FALHA_COMUNICACAO` (com `mensagem`).

    `corpo`: bytes da resposta recebida, limitados por `limitar_corpo`, só nas falhas da submissão com resposta; nunca
    o pedido (E-191, I-128). Fora do `repr`.
    """

    estado: str
    identificador: str | None = None
    mensagem: str | None = None
    corpo: bytes | None = field(default=None, repr=False)


def periodo_proibido(periodo) -> bool:
    """013 e 014 (também "13", "014T", " 014"): os algarismos do início valem 13 ou 14."""
    inicio = re.match(r"\d+", str(periodo).strip())
    return inicio is not None and int(inicio.group()) in (13, 14)


def _dados_ca(caminho: Path) -> str | bytes:
    dados = caminho.read_bytes()
    return dados.decode("ascii") if b"-----BEGIN" in dados else dados


def contexto_tls(ca: Path | None) -> ssl.SSLContext:
    """F5-T3: verificação do certificado e do nome sempre ligadas.

    Sem `ca`, o armazém do sistema (`ssl.create_default_context()`); com `ca`, confia só nos certificados desse
    ficheiro, de autoridade ou do próprio servidor (fixação).
    """
    if ca is None:
        contexto = ssl.create_default_context()
    else:
        contexto = ssl.create_default_context(cadata=_dados_ca(ca))
        # F5-T3, P-57: o certificado fixado pode ser o final do servidor.
        contexto.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
    contexto.verify_mode = ssl.CERT_REQUIRED
    contexto.check_hostname = True
    return contexto


def _causas(exc: BaseException):
    vistos = set()
    while exc is not None and id(exc) not in vistos:
        vistos.add(id(exc))
        yield exc
        exc = exc.__cause__ or exc.__context__


def mensagem_do_certificado(exc: BaseException) -> str:
    """A mensagem de um erro de certificado, escolhida só pelo `verify_code` (F5-T17): texto fixo, sem a mensagem
    do OpenSSL, o nome do anfitrião nem o caminho do ficheiro. Sem código (exceção construída à mão) ou com um código
    não previsto, `MENSAGEM_CERTIFICADO`."""
    return _MENSAGENS_POR_CODIGO.get(getattr(exc, "verify_code", None), MENSAGEM_CERTIFICADO)


def _descrever_falha(exc: httpx.HTTPError) -> str:
    """Texto da falha, sem o pedido (que leva a senha no envelope)."""
    certificado = next((c for c in _causas(exc) if isinstance(c, ssl.SSLCertVerificationError)), None)
    if certificado is not None:
        return mensagem_do_certificado(certificado)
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
        """`Submeter_Ficheiro`. Recusa 013 e 014 antes de ler a credencial e de construir o envelope.

        Na falha com resposta (erro do serviço, resposta ilegível, HTTP ≠ 200), o resultado leva o corpo da resposta,
        limitado (`limitar_corpo`), nunca o pedido; sem resposta ou no êxito, sem corpo (E-191, I-128)."""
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
            return ResultadoSubmissao(ERRO_SUBMISSAO, mensagem=exc.mensagem, corpo=limitar_corpo(dados))
        except RespostaIlegivel as exc:
            return ResultadoSubmissao(
                FALHA_COMUNICACAO, mensagem=f"resposta ilegível (HTTP {estado}): {exc}", corpo=limitar_corpo(dados)
            )
        if estado != 200:
            return ResultadoSubmissao(
                FALHA_COMUNICACAO, mensagem=f"resposta HTTP {estado} inesperada", corpo=limitar_corpo(dados)
            )
        return ResultadoSubmissao(ENVIADO, identificador=identificador)

    def consultar(self, identificador: str) -> LinhaDataSet:
        """`Obter_RelatorioDoFicheiroSubmetido`. SOAP Fault → `ErroDoServico`; o resto → `FalhaComunicacao`.

        Se houve resposta, a exceção leva o corpo da resposta (`corpo`), nunca o pedido (E-191)."""
        return self.consultar_com_resposta(identificador)[0]

    def consultar_com_resposta(self, identificador: str) -> tuple[LinhaDataSet, bytes]:
        """Como `consultar`, mais o corpo da resposta (para a coluna `resposta_bruta`; nunca o pedido).

        Na falha com resposta, a exceção leva o corpo da resposta, limitado (`limitar_corpo`), nunca o pedido;
        levanta-se fora do `except`, sem encadear exceções (E-191, I-125)."""
        estado, dados = self._pedir(
            OPERACAO_CONSULTAR, lambda u, s: envelope_consultar(u, s, identificador), TEMPO_CONSULTA_S
        )
        falha = servico = None
        try:
            linha = ler_consulta(dados)
        except ErroDoServico as exc:
            servico = (exc.mensagem, exc.codigo)
        except RespostaIlegivel as exc:
            falha = f"resposta ilegível (HTTP {estado}): {exc}"
        if servico is not None:
            raise ErroDoServico(*servico, corpo=limitar_corpo(dados))
        if falha is None and estado != 200:
            falha = f"resposta HTTP {estado} inesperada"
        if falha is not None:
            raise FalhaComunicacao(falha, corpo=limitar_corpo(dados))
        return linha, dados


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
