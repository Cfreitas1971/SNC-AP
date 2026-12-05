"""F5, lote 2 (T5.2): cliente, credencial e TLS (testes 17 a 22 do plano, mais casos do cliente).

Sem rede: o cliente fala só com o simulador (`httpx.MockTransport`) ou com transportes de teste. Nenhum teste lê
uma credencial real nem escreve no Gestor de Credenciais.
"""
import ast
import ctypes
import dataclasses
import logging
import re
import ssl
import sys
import traceback
import types
import uuid
from decimal import Decimal
from pathlib import Path

import certifi
import httpcore
import httpx
import pytest

from app.core.modelos import ENVIADO
from app.envio import ANFITRIAO_PRE_PRODUCAO, credenciais
from app.envio.cliente import (
    ERRO_SUBMISSAO,
    FALHA_COMUNICACAO,
    LIMITE_CORPO_BYTES,
    MENSAGEM_CERTIFICADO,
    Cliente,
    EnvioProibido,
    FalhaComunicacao,
    ResultadoSubmissao,
    contexto_tls,
    criar_cliente,
    limitar_corpo,
    periodo_proibido,
)
from app.envio.contrato import ErroDoServico, envelope_consultar, ler_relatorio
from app.envio.credenciais import CredencialEmFalta, ler_credencial
from app.envio.simulador import Simulador
from conftest import (
    SENHA_SENTINELA,
    UTILIZADOR_TESTE,
    LeitorFalso,
    RelogioFalso,
    cliente_simulado,
    config_temporaria,
    leitor_que_falha,
)

RAIZ = Path(__file__).resolve().parents[1]
PARAMETROS = (2026, "DTAS", "011", "5034501892026011DTAS.xml", b"<DTAS/>")
ENDERECO_PPR = f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"


# 17 ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("periodo", ["013", "014", "13", "14", " 014", "014T", "0014"])
def test_periodos_13_e_14_nunca_se_enviam(periodo):
    simulador = Simulador("aceite")
    leitor = LeitorFalso()
    cliente = cliente_simulado(simulador, leitor)
    with pytest.raises(EnvioProibido):
        cliente.submeter(2026, "BA", periodo, "x.xml", b"<x/>")
    assert simulador.pedidos == 0
    assert simulador.submissoes == []
    assert leitor.nomes == []  # recusa antes de ler a credencial e de construir o envelope


@pytest.mark.parametrize("periodo", ["001", "012", "003", "130", "140"])
def test_outros_periodos_nao_sao_proibidos(periodo):
    assert not periodo_proibido(periodo)


# 18 ----------------------------------------------------------------------------------------------


def _textos_da_excecao(exc: BaseException) -> str:
    partes = ["".join(traceback.format_exception(exc))]
    vistos = set()
    atual = exc
    while atual is not None and id(atual) not in vistos:
        vistos.add(id(atual))
        partes += [str(atual), repr(atual), repr(vars(atual)) if hasattr(atual, "__dict__") else ""]
        atual = atual.__cause__ or atual.__context__
    return "\n".join(partes)


# E-173: percurso do que é alcançável a partir de uma exceção ou de um resultado (plano E-173, secção 3.1).
_LIMITE_OBJETOS = 20_000
_MARCAS_DA_SENHA = (SENHA_SENTINELA.encode("utf-8"), SENHA_SENTINELA.encode("utf-16-le"))
_ACHADOS_HTTP = (httpx.HTTPError, httpx.Request, httpx.Response)
_PASTAS_HTTP = tuple(Path(m.__file__).resolve().parent for m in (httpx, httpcore))
_MODULOS_OPACOS = {"httpx", "httpcore", "ssl", "_ssl", "h11", "anyio", "sniffio", "certifi"}
_ATOMOS = (type(None), bool, int, float, complex, Decimal)
_SEM_DESCIDA = (
    types.FunctionType,
    types.LambdaType,
    types.MethodType,
    types.BuiltinFunctionType,
    types.BuiltinMethodType,
    types.MethodWrapperType,
    types.WrapperDescriptorType,
    types.MethodDescriptorType,
    types.ClassMethodDescriptorType,
    types.ModuleType,
    types.CodeType,
    types.FrameType,
    type,
)


def _dentro_de(frame, pasta: Path) -> bool:
    try:
        Path(frame.f_code.co_filename).resolve().relative_to(pasta)
    except ValueError:
        return False
    return True


def _frame_da_app(frame) -> bool:
    """Frame de código de `app/` (os dois lados resolvidos: unidade e UNC dariam sempre falso)."""
    return _dentro_de(frame, (RAIZ / "app").resolve())


def _frames(tb) -> list:
    frames = []
    while tb is not None:
        frames.append(tb.tb_frame)
        tb = tb.tb_next
    return frames


def _fugas(raiz, frame_da_app=_frame_da_app) -> list[str]:
    """Achados (com o caminho) no que é alcançável a partir de `raiz`, sem chamar código dos objetos.

    Achado: uma instância de `httpx.HTTPError`, `httpx.Request` ou `httpx.Response`; um `str` com a senha
    sentinela; `bytes`, `bytearray` ou `memoryview` com a sentinela em UTF-8 ou UTF-16-LE; um frame do traceback
    de dentro do `httpx` ou do `httpcore`; mais de 20 000 objetos visitados. Desce em: exceções (`args`, `vars`,
    que inclui `__notes__`, `__cause__`, `__context__`, `__traceback__`); tracebacks (as variáveis locais dos
    frames que `frame_da_app` reconhece); `dict` (chaves e valores); `list`, `tuple`, `set`, `frozenset`; outros
    objetos (`vars` e `__slots__`). Não desce em atómicos, funções, métodos, módulos, classes, código, frames fora
    de tracebacks nem em objetos dos módulos `httpx`, `httpcore`, `ssl`, `_ssl`, `h11`, `anyio`, `sniffio` e
    `certifi` (o `Cliente` guarda legitimamente um `httpx.Client`).

    Limites (plano E-173, secção 3.3) — não apanha:
    1. o que fica fora do grafo da exceção: variáveis globais de módulo, atributos de classe, registos, caches;
    2. o que fica dentro de funções (fechos, valores por omissão, `functools.partial`) ou de objetos sem
       `__dict__` nem `__slots__` em Python, como os elementos do `lxml`;
    3. a senha transformada (base64, cortada, invertida, cifrada, com entidades XML): só o texto literal em UTF-8
       e UTF-16-LE;
    4. os objetos do `httpx` e afins que não são os três tipos de achado (não se percorrem);
    5. os frames do traceback que não são da app nem do `httpx`/`httpcore` (não se percorrem);
    6. os caminhos que os testes não exercitam.
    A garantia é sobre o que um registo, um relatório de erros ou um depurador conseguem serializar a partir da
    exceção, não sobre a memória do processo.
    """
    achados = []
    vistos = set()
    pilha = [(raiz, type(raiz).__name__)]
    while pilha:
        obj, caminho = pilha.pop()
        if id(obj) in vistos:
            continue
        vistos.add(id(obj))
        if len(vistos) > _LIMITE_OBJETOS:
            achados.append(f"mais de {_LIMITE_OBJETOS} objetos visitados")
            break
        if isinstance(obj, _ACHADOS_HTTP):
            achados.append(f"{caminho}: {type(obj).__module__}.{type(obj).__name__}")
            continue
        if isinstance(obj, str):
            if SENHA_SENTINELA in obj:
                achados.append(f"{caminho}: str com a senha")
            continue
        if isinstance(obj, (bytes, bytearray, memoryview)):
            dados = bytes(obj)
            if any(marca in dados for marca in _MARCAS_DA_SENHA):
                achados.append(f"{caminho}: {type(obj).__name__} com a senha")
            continue
        if isinstance(obj, _ATOMOS) or isinstance(obj, _SEM_DESCIDA):
            continue
        if isinstance(obj, types.TracebackType):
            for frame in _frames(obj):
                nome = f"{caminho}.frame[{frame.f_code.co_name}]"
                if frame_da_app(frame):
                    for local, valor in frame.f_locals.items():
                        pilha.append((valor, f"{nome}.f_locals[{local!r}]"))
                elif any(_dentro_de(frame, pasta) for pasta in _PASTAS_HTTP):
                    achados.append(f"{nome}: frame do httpx/httpcore ({frame.f_code.co_filename})")
            continue
        if type(obj).__module__.split(".")[0] in _MODULOS_OPACOS:
            continue
        if isinstance(obj, BaseException):
            for i, arg in enumerate(obj.args):
                pilha.append((arg, f"{caminho}.args[{i}]"))
            pilha.append((vars(obj), f"{caminho}.__dict__"))
            pilha.append((obj.__cause__, f"{caminho}.__cause__"))
            pilha.append((obj.__context__, f"{caminho}.__context__"))
            pilha.append((obj.__traceback__, f"{caminho}.__traceback__"))
            continue
        if isinstance(obj, dict):
            for chave, valor in obj.items():
                rotulo = repr(chave) if isinstance(chave, str) else f"<chave {type(chave).__name__}>"
                pilha.append((chave, f"{caminho}.chave{rotulo}"))
                pilha.append((valor, f"{caminho}[{rotulo}]"))
            continue
        if isinstance(obj, (list, tuple, set, frozenset)):
            for i, elemento in enumerate(obj):
                pilha.append((elemento, f"{caminho}[{i}]"))
            continue
        dicionario = getattr(obj, "__dict__", None)
        if isinstance(dicionario, dict):
            pilha.append((dicionario, f"{caminho}.__dict__"))
        for classe in type(obj).__mro__:
            slots = classe.__dict__.get("__slots__", ())
            for slot in (slots,) if isinstance(slots, str) else slots:
                if slot in ("__dict__", "__weakref__"):
                    continue
                try:
                    valor = getattr(obj, slot)
                except AttributeError:
                    continue
                pilha.append((valor, f"{caminho}.{slot}"))
    return achados


def test_senha_sentinela_nao_aparece_em_logs_nem_excecoes(caplog, capsys):
    for nome in (None, "httpx", "httpcore", "app"):
        caplog.set_level(logging.DEBUG, logger=nome)
    relogio = RelogioFalso()
    leitor = LeitorFalso()
    textos = []

    # Ciclo completo: o simulador só aceita a senha sentinela, por isso o êxito prova que foi enviada.
    simulador = Simulador("aceite_com_avisos", atraso_s=20, relogio=relogio, senha_esperada=SENHA_SENTINELA)
    cliente = cliente_simulado(simulador, leitor)
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ENVIADO
    assert simulador.submissoes[0].utilizador == UTILIZADOR_TESTE
    textos.append(repr(cliente.consultar(resultado.identificador)))
    relogio.avancar(20)
    linha = cliente.consultar(resultado.identificador)
    textos += [repr(resultado), repr(linha), repr(ler_relatorio(linha.relatorio)), repr(vars(cliente))]
    textos.append(repr(simulador.submissoes))  # o que o simulador guarda de cada submissão
    assert len(leitor.nomes) == 3  # lida a cada operação

    # Falhas: nem as mensagens nem as exceções levam a senha.
    for cenario in ("falha_rede", "falha_depois_de_receber", "erro_submissao"):
        falhado = cliente_simulado(Simulador(cenario, senha_esperada=SENHA_SENTINELA), leitor)
        resultado_falhado = falhado.submeter(*PARAMETROS)
        assert _fugas(resultado_falhado) == []  # E-173
        textos.append(repr(resultado_falhado))
    with pytest.raises(FalhaComunicacao) as e:
        cliente_simulado(Simulador("falha_rede"), leitor).consultar("SIMULADO-aceite-1-0123abcd")
    textos.append(_textos_da_excecao(e.value))
    assert _fugas(e.value) == []  # E-173
    with pytest.raises(ErroDoServico) as e:
        cliente_simulado(Simulador("aceite", senha_esperada="outra"), leitor).consultar("x")
    textos.append(_textos_da_excecao(e.value))
    assert _fugas(e.value) == []  # E-173

    saida = capsys.readouterr()
    textos += [caplog.text, saida.out, saida.err]
    textos += [r.getMessage() + repr(r.args) for r in caplog.records]
    assert caplog.records  # o httpx registou os pedidos: o registo foi mesmo verificado
    for texto in textos:
        assert SENHA_SENTINELA not in texto


# 19 ----------------------------------------------------------------------------------------------


def test_no_simulado_nunca_se_le_a_credencial(tmp_path):
    config = config_temporaria(tmp_path)
    assert config.modo_envio == "simulado"
    cliente = criar_cliente(config, leitor_credenciais=leitor_que_falha)
    assert cliente.modo == "simulado"
    assert cliente.endereco.startswith("https://") and ".invalid/" in cliente.endereco
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ENVIADO
    assert cliente.consultar(resultado.identificador).resultado == "1"
    cliente.fechar()

    simulador = Simulador("rejeitado", atraso_s=0, relogio=RelogioFalso())
    with criar_cliente(config, leitor_credenciais=leitor_que_falha, simulador=simulador) as cliente:
        resultado = cliente.submeter(*PARAMETROS)
        assert ler_relatorio(cliente.consultar(resultado.identificador).relatorio).estado == "REJEITADO"
    assert len(simulador.submissoes) == 1


def test_o_simulado_usa_o_cenario_e_o_atraso_da_configuracao(tmp_path):
    config = dataclasses.replace(config_temporaria(tmp_path), simulador_cenario="erro_submissao")
    with criar_cliente(config, leitor_credenciais=leitor_que_falha) as cliente:
        assert cliente.submeter(*PARAMETROS).estado == ERRO_SUBMISSAO
    config = dataclasses.replace(config_temporaria(tmp_path), simulador_atraso_s=0)
    with criar_cliente(config, leitor_credenciais=leitor_que_falha) as cliente:
        identificador = cliente.submeter(*PARAMETROS).identificador
        assert ler_relatorio(cliente.consultar(identificador).relatorio).estado == "ACEITE"


def _config_ppr(tmp_path, endereco=ENDERECO_PPR, ca=None):
    return dataclasses.replace(
        config_temporaria(tmp_path), modo_envio="pre_producao", s3cp_endereco=endereco, s3cp_ca=ca
    )


def test_pre_producao_le_a_credencial_ppr_a_cada_operacao_e_nao_ao_criar(tmp_path):
    leitor = LeitorFalso()
    cliente = criar_cliente(_config_ppr(tmp_path), leitor_credenciais=leitor)
    assert cliente.modo == "pre_producao"
    assert cliente.endereco == ENDERECO_PPR
    assert leitor.nomes == []
    # Sem rede: troca-se o transporte do cliente pelo simulador antes de qualquer pedido.
    cliente.fechar()
    simulador = Simulador("aceite", senha_esperada=SENHA_SENTINELA)
    cliente._http = httpx.Client(transport=httpx.MockTransport(simulador.tratar))
    identificador = cliente.submeter(*PARAMETROS).identificador
    cliente.consultar(identificador)
    cliente.fechar()
    assert leitor.nomes == ["SNCAP_S3CP_PPR", "SNCAP_S3CP_PPR"]


@pytest.mark.parametrize(
    "endereco",
    [None, "", f"http://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx", "https://exemplo.invalid/catalogoEE3A77.asmx"],
)
def test_pre_producao_recusa_outro_endereco(tmp_path, endereco):
    with pytest.raises(ValueError):
        criar_cliente(_config_ppr(tmp_path, endereco), leitor_credenciais=leitor_que_falha)


@pytest.mark.parametrize("modo", ["producao", "real", "x"])
def test_modo_sem_cliente_recusado(tmp_path, modo):
    config = dataclasses.replace(config_temporaria(tmp_path), modo_envio=modo, s3cp_endereco=ENDERECO_PPR)
    with pytest.raises(ValueError):
        criar_cliente(config, leitor_credenciais=leitor_que_falha)


# 20 ----------------------------------------------------------------------------------------------


def _verifica(contexto: ssl.SSLContext) -> None:
    assert contexto.verify_mode == ssl.CERT_REQUIRED
    assert contexto.check_hostname is True


def test_contexto_tls_sem_e_com_certificado(tmp_path):
    _verifica(contexto_tls(None))

    pem = Path(certifi.where())
    contexto = contexto_tls(pem)
    _verifica(contexto)
    assert contexto.get_ca_certs()
    # Confia só no ficheiro dado: tantas autoridades como certificados no ficheiro.
    assert len(contexto.get_ca_certs()) == pem.read_bytes().count(b"-----BEGIN CERTIFICATE-----")

    primeiro = re.search(rb"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", pem.read_bytes(), re.S)
    der = tmp_path / "autoridade.cer"
    der.write_bytes(ssl.PEM_cert_to_DER_cert(primeiro.group().decode("ascii")))
    contexto = contexto_tls(der)
    _verifica(contexto)
    assert len(contexto.get_ca_certs()) == 1


def test_criar_cliente_pre_producao_com_certificado_nao_faz_pedidos(tmp_path):
    cliente = criar_cliente(_config_ppr(tmp_path, ca=Path(certifi.where())), leitor_credenciais=leitor_que_falha)
    assert cliente.endereco == ENDERECO_PPR
    cliente.fechar()


_CLIENTE_HTTPX = httpx.Client  # o construtor verdadeiro, guardado antes de o espião o substituir (E-172)


def _der_do_primeiro_certificado() -> bytes:
    primeiro = re.search(
        rb"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", Path(certifi.where()).read_bytes(), re.S
    )
    return ssl.PEM_cert_to_DER_cert(primeiro.group().decode("ascii"))


@pytest.mark.parametrize("com_ca", [False, True], ids=["sem_ca", "der"])
def test_criar_cliente_pre_producao_liga_o_contexto_tls_da_configuracao(tmp_path, monkeypatch, com_ca):
    """E-172: o `criar_cliente` do `pre_producao` liga ao `httpx.Client` o contexto da F5-T3 com o `SNCAP_S3CP_CA`.

    Sem rede: o espião regista os argumentos e devolve um cliente com o simulador (`MockTransport`)."""
    simulador = Simulador("aceite")
    chamadas = []

    def espiao(*args, **kwargs):
        chamadas.append((args, kwargs))
        return _CLIENTE_HTTPX(transport=httpx.MockTransport(simulador.tratar))

    monkeypatch.setattr(httpx, "Client", espiao)
    ca = der = None
    if com_ca:
        der = _der_do_primeiro_certificado()
        ca = tmp_path / "autoridade.cer"
        ca.write_bytes(der)
    leitor = LeitorFalso()

    cliente = criar_cliente(_config_ppr(tmp_path, ca=ca), leitor_credenciais=leitor)
    assert len(chamadas) == 1
    args, kwargs = chamadas[0]
    assert args == ()
    assert "transport" not in kwargs and "mounts" not in kwargs
    contexto = kwargs["verify"]
    assert isinstance(contexto, ssl.SSLContext)
    _verifica(contexto)
    if der is not None:
        assert contexto.get_ca_certs(binary_form=True) == [der]

    # O cliente registado é o que o `Cliente` usa.
    assert cliente.submeter(*PARAMETROS).estado == ENVIADO
    assert len(simulador.submissoes) == 1
    assert leitor.nomes == ["SNCAP_S3CP_PPR"]
    cliente.fechar()


def _cliente_com(tratar) -> Cliente:
    http = httpx.Client(transport=httpx.MockTransport(tratar))
    return Cliente(http, ENDERECO_PPR, lambda: (UTILIZADOR_TESTE, SENHA_SENTINELA), "pre_producao")


def test_erro_de_certificado_da_falha_de_comunicacao_com_a_mensagem_do_certificado():
    def tratar(pedido):
        try:
            raise ssl.SSLCertVerificationError(1, "certificate verify failed")
        except ssl.SSLCertVerificationError as exc:
            raise httpx.ConnectError("falha TLS", request=pedido) from exc

    cliente = _cliente_com(tratar)
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert resultado.mensagem == MENSAGEM_CERTIFICADO
    with pytest.raises(FalhaComunicacao, match="certificado do servidor não foi validado"):
        cliente.consultar("x")


@pytest.mark.parametrize("excecao", [httpx.ConnectError, httpx.ReadTimeout])
def test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx(excecao):
    """I-96: a exceção do `httpx` guarda o pedido, com a senha no envelope; a `FalhaComunicacao` não a leva."""

    def tratar(pedido):
        raise excecao("x", request=pedido)

    with pytest.raises(FalhaComunicacao) as e:
        _cliente_com(tratar).consultar("x")
    assert e.value.__cause__ is None
    assert e.value.__context__ is None


def _origem_connect(pedido):
    raise httpx.ConnectError("x", request=pedido)


def _origem_timeout(pedido):
    raise httpx.ReadTimeout("x", request=pedido)


def _origem_certificado(pedido):
    try:
        raise ssl.SSLCertVerificationError(1, "certificate verify failed")
    except ssl.SSLCertVerificationError as exc:
        raise httpx.ConnectError("falha TLS", request=pedido) from exc


def _origem_http_503(pedido):
    return httpx.Response(503, content=b"<html>Service Unavailable</html>")


def _origem_corpo_vazio(pedido):
    return httpx.Response(200, content=b"")


@pytest.mark.parametrize(
    "origem",
    [_origem_connect, _origem_timeout, _origem_certificado, _origem_http_503, _origem_corpo_vazio],
    ids=["ConnectError", "ReadTimeout", "certificado", "http_503", "corpo_vazio"],
)
def test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha(origem):
    """E-173: nada alcançável a partir da `FalhaComunicacao` nem do `ResultadoSubmissao` é um pedido, uma resposta
    ou uma exceção do `httpx`, nem contém a senha (limites na docstring de `_fugas`)."""

    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content  # o pedido (e a exceção que o guarda) leva a senha
        return origem(pedido)

    with pytest.raises(FalhaComunicacao) as e:
        _cliente_com(tratar).consultar("x")
    assert _fugas(e.value) == []
    assert any(_frame_da_app(frame) for frame in _frames(e.value.__traceback__))  # a regra dos frames não é vazia

    resultado = _cliente_com(tratar).submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert _fugas(resultado) == []


# E-191: a consulta que falha com resposta leva o corpo da resposta (só `bytes`), nunca o pedido.
_NS_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
CORPO_DATASET_OUTRA_FORMA = (
    f'<?xml version="1.0" encoding="utf-8"?><soap:Envelope xmlns:soap="{_NS_SOAP}"><soap:Body>'
    '<Obter_RelatorioDoFicheiroSubmetidoResponse xmlns="http://unileotempuri.org/">'
    "<Obter_RelatorioDoFicheiroSubmetidoResult><Outro/></Obter_RelatorioDoFicheiroSubmetidoResult>"
    "</Obter_RelatorioDoFicheiroSubmetidoResponse></soap:Body></soap:Envelope>"
).encode("utf-8")
CORPO_FAULT = (
    f'<?xml version="1.0" encoding="utf-8"?><soap:Envelope xmlns:soap="{_NS_SOAP}"><soap:Body><soap:Fault>'
    "<faultcode>soap:Server</faultcode><faultstring>Erro interno (teste)</faultstring>"
    "</soap:Fault></soap:Body></soap:Envelope>"
).encode("utf-8")
# caso → (estado HTTP, corpo, exceção esperada)
RESPOSTAS_COM_CORPO = {
    "http_503": (503, b"<html>Service Unavailable</html>", FalhaComunicacao),
    "corpo_vazio": (200, b"", FalhaComunicacao),
    "dataset_outra_forma": (200, CORPO_DATASET_OUTRA_FORMA, FalhaComunicacao),
    "fault_500": (500, CORPO_FAULT, ErroDoServico),
}


def _resposta_fixa(estado: int, corpo: bytes):
    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content  # o pedido leva a senha; a exceção não
        return httpx.Response(estado, content=corpo)

    return tratar


@pytest.mark.parametrize("caso", list(RESPOSTAS_COM_CORPO))
def test_a_falha_de_comunicacao_e_o_erro_do_servico_levam_o_corpo_da_resposta(caso):
    estado, corpo, excecao = RESPOSTAS_COM_CORPO[caso]
    with pytest.raises(excecao) as e:
        _cliente_com(_resposta_fixa(estado, corpo)).consultar("x")
    assert isinstance(e.value.corpo, bytes)
    assert e.value.corpo == corpo
    assert _fugas(e.value) == []
    assert e.value.__cause__ is None and e.value.__context__ is None
    if excecao is ErroDoServico:
        assert e.value.mensagem == "Erro interno (teste)"
        assert e.value.codigo == "soap:Server"


@pytest.mark.parametrize(
    "origem", [_origem_connect, _origem_timeout, _origem_certificado], ids=["ConnectError", "ReadTimeout", "certificado"]
)
def test_sem_resposta_nao_ha_corpo(origem):
    with pytest.raises(FalhaComunicacao) as e:
        _cliente_com(origem).consultar("x")
    assert e.value.corpo is None


def test_limitar_corpo_nos_limites():
    abaixo = b"a" * (LIMITE_CORPO_BYTES - 1)
    no_limite = b"b" * LIMITE_CORPO_BYTES
    acima = b"c" * (LIMITE_CORPO_BYTES + 1)
    assert limitar_corpo(abaixo) == abaixo
    assert limitar_corpo(no_limite) == no_limite
    assert limitar_corpo(acima) == acima[:LIMITE_CORPO_BYTES] + b"\n[truncado: %d bytes no total]" % (
        LIMITE_CORPO_BYTES + 1
    )


def test_o_corpo_grande_vai_limitado_na_falha_e_inteiro_no_exito():
    grande = b"x" * (LIMITE_CORPO_BYTES + 1000)
    marcador = b"\n[truncado: %d bytes no total]" % len(grande)
    with pytest.raises(FalhaComunicacao) as e:
        _cliente_com(_resposta_fixa(503, grande)).consultar("x")
    assert len(e.value.corpo) == LIMITE_CORPO_BYTES + len(marcador)
    assert e.value.corpo.endswith(marcador)

    simulador = Simulador("aceite", 0, RelogioFalso())
    identificador = _cliente_com(simulador.tratar).submeter(*PARAMETROS).identificador
    corpos = []

    def tratar(pedido, acrescento=b""):
        resposta = simulador.tratar(pedido)
        corpos.append(resposta.content + acrescento)
        return httpx.Response(200, content=corpos[-1])

    linha, dados = _cliente_com(tratar).consultar_com_resposta(identificador)
    assert linha.resultado == "1" and dados == corpos[-1] and b"[truncado:" not in dados
    # Também acima do limite: no êxito o corpo vem inteiro (um comentário depois do envelope).
    comentario = b"<!--" + b"y" * (LIMITE_CORPO_BYTES + 1000) + b"-->"
    linha, dados = _cliente_com(lambda pedido: tratar(pedido, comentario)).consultar_com_resposta(identificador)
    assert linha.resultado == "1" and dados == corpos[-1] and len(dados) > LIMITE_CORPO_BYTES
    assert b"[truncado:" not in dados


def test_os_argumentos_da_falha_continuam_a_ser_args():
    assert FalhaComunicacao("m", "x", corpo=b"y").args == ("m", "x")
    assert FalhaComunicacao("m", "x", corpo=b"y").corpo == b"y"
    assert ErroDoServico("m", "c", corpo=b"y").args == ("m",)
    assert ErroDoServico("m", "c", corpo=b"y").corpo == b"y"


# I-128 (D2 do E-191): a submissão que falha com resposta leva o corpo da resposta (só `bytes`), nunca o pedido.
def _do_simulador(cenario: str, estado_http: int | None = None):
    """Resposta do `Simulador(cenario)` ao pedido, com o estado HTTP trocado se `estado_http` for dado."""
    simulador = Simulador(cenario, 0, RelogioFalso())

    def origem(pedido):
        resposta = simulador.tratar(pedido)
        return httpx.Response(estado_http or resposta.status_code, content=resposta.content)

    return origem


# caso → (origem da resposta, estado esperado do resultado)
SUBMISSOES_COM_CORPO = {
    "http_503": (lambda pedido: httpx.Response(503, content=b"<html>Service Unavailable</html>"), FALHA_COMUNICACAO),
    "corpo_vazio": (lambda pedido: httpx.Response(200, content=b""), FALHA_COMUNICACAO),
    "sem_resultado": (lambda pedido: httpx.Response(200, content=CORPO_DATASET_OUTRA_FORMA), FALHA_COMUNICACAO),
    "fault_500": (lambda pedido: httpx.Response(500, content=CORPO_FAULT), ERRO_SUBMISSAO),
    "erro_no_texto": (_do_simulador("erro_submissao"), ERRO_SUBMISSAO),
    "identificador_com_http_202": (_do_simulador("aceite", 202), FALHA_COMUNICACAO),
}


def _que_regista(origem, devolvidos: list):
    """Transporte que afirma que o pedido leva a senha e regista os bytes de cada resposta devolvida."""

    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content  # o pedido leva a senha; o resultado não
        resposta = origem(pedido)
        devolvidos.append(resposta.content)
        return resposta

    return tratar


@pytest.mark.parametrize("caso", list(SUBMISSOES_COM_CORPO))
def test_a_submissao_que_falha_com_resposta_leva_o_corpo(caso):
    origem, estado = SUBMISSOES_COM_CORPO[caso]
    devolvidos = []
    resultado = _cliente_com(_que_regista(origem, devolvidos)).submeter(*PARAMETROS)
    assert resultado.estado == estado
    assert isinstance(resultado.corpo, bytes)
    assert len(devolvidos) == 1 and resultado.corpo == devolvidos[0]
    assert _fugas(resultado) == []
    if caso == "http_503":
        assert resultado.mensagem.startswith("resposta ilegível (HTTP 503)")
    elif caso == "corpo_vazio":
        assert resultado.corpo is not None and resultado.corpo == b""
    elif caso == "sem_resultado":
        assert resultado.mensagem.startswith("resposta ilegível (HTTP 200)")
    elif caso == "fault_500":
        assert resultado.mensagem == "Erro interno (teste)"
    elif caso == "erro_no_texto":
        assert resultado.mensagem.startswith("Erro:")
    elif caso == "identificador_com_http_202":
        assert resultado.identificador is None
        assert resultado.mensagem == "resposta HTTP 202 inesperada"
        assert b"SIMULADO-aceite-" in resultado.corpo


@pytest.mark.parametrize(
    ("origem", "estado"),
    [
        (_origem_connect, FALHA_COMUNICACAO),
        (_origem_timeout, FALHA_COMUNICACAO),
        (_origem_certificado, FALHA_COMUNICACAO),
        (_do_simulador("aceite"), ENVIADO),
        (_do_simulador("falha_depois_de_receber"), FALHA_COMUNICACAO),
    ],
    ids=["ConnectError", "ReadTimeout", "certificado", "aceite", "falha_depois_de_receber"],
)
def test_a_submissao_sem_resposta_ou_com_exito_nao_leva_corpo(origem, estado):
    resultado = _cliente_com(origem).submeter(*PARAMETROS)
    assert resultado.estado == estado
    assert resultado.corpo is None
    if estado == ENVIADO:
        assert resultado.identificador


def test_o_corpo_grande_da_submissao_vai_limitado():
    grande = b"x" * (LIMITE_CORPO_BYTES + 1000)
    marcador = b"\n[truncado: %d bytes no total]" % len(grande)
    resultado = _cliente_com(_resposta_fixa(503, grande)).submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert len(resultado.corpo) == LIMITE_CORPO_BYTES + len(marcador)
    assert resultado.corpo.endswith(marcador)


def test_o_resultado_da_submissao_tem_o_corpo_por_ultimo_e_fora_do_repr():
    assert [f.name for f in dataclasses.fields(ResultadoSubmissao)] == ["estado", "identificador", "mensagem", "corpo"]
    assert ResultadoSubmissao("e", "i", "m").corpo is None
    assert "CORPO-NO-REPR" not in repr(ResultadoSubmissao("e", corpo=b"CORPO-NO-REPR"))


def _falha_com_local(origem):
    raise FalhaComunicacao("m")  # `origem` fica como variável local do frame


def _apanhada(funcao, *args):
    try:
        funcao(*args)
    except Exception as exc:
        return exc
    raise AssertionError("não levantou")


def _levanta_com_causa(origem):
    raise FalhaComunicacao("m") from origem


def _levanta_com_contexto(origem):
    try:
        raise origem
    except httpx.ConnectError:
        raise FalhaComunicacao("m")


def _com_frames_do_httpx(pedido):
    def tratar(_):
        raise httpx.ConnectError("x", request=pedido)

    try:
        httpx.Client(transport=httpx.MockTransport(tratar)).post(ENDERECO_PPR, content=pedido.content)
    except httpx.ConnectError as exc:
        return FalhaComunicacao("m").with_traceback(exc.__traceback__)
    raise AssertionError("não levantou")


def _com_atributo(nome, valor):
    erro = FalhaComunicacao("m")
    setattr(erro, nome, valor)
    return erro


def _com_nota(texto):
    erro = FalhaComunicacao("m")
    erro.add_note(texto)
    return erro


_CASOS_APANHADOS = {
    "atributo": lambda pedido, origem: (_com_atributo("origem", origem), None),
    "atributo_outro_nome": lambda pedido, origem: (_com_atributo("_dados_internos", origem), None),
    "lista": lambda pedido, origem: (_com_atributo("causas", [origem]), None),
    "dicionario_valor": lambda pedido, origem: (_com_atributo("detalhe", {"excecao": origem}), None),
    "dicionario_chave": lambda pedido, origem: (_com_atributo("detalhe", {origem: "x"}), None),
    "objeto_qualquer": lambda pedido, origem: (
        _com_atributo("detalhe", types.SimpleNamespace(cadeia=(origem,))), None
    ),
    "so_o_pedido": lambda pedido, origem: (_com_atributo("pedido", pedido), None),
    "so_a_resposta": lambda pedido, origem: (_com_atributo("resposta", httpx.Response(500, request=pedido)), None),
    "excecao_em_args": lambda pedido, origem: (FalhaComunicacao("m", origem), None),
    "senha_em_args": lambda pedido, origem: (FalhaComunicacao("m", SENHA_SENTINELA), None),
    "envelope_em_args": lambda pedido, origem: (FalhaComunicacao("m", pedido.content), None),
    "senha_utf16": lambda pedido, origem: (_com_atributo("b", SENHA_SENTINELA.encode("utf-16-le")), None),
    "nota": lambda pedido, origem: (_com_nota(pedido.content.decode("utf-8")), None),
    "cause": lambda pedido, origem: (_apanhada(_levanta_com_causa, origem), None),
    "context": lambda pedido, origem: (_apanhada(_levanta_com_contexto, origem), None),
    "frame_da_app": lambda pedido, origem: (
        _apanhada(_falha_com_local, origem),
        lambda frame: frame.f_code.co_name == "_falha_com_local",
    ),
    "frames_do_httpx": lambda pedido, origem: (_com_frames_do_httpx(pedido), None),
    "corpo_com_o_envelope": lambda pedido, origem: (FalhaComunicacao("m", corpo=pedido.content), None),
    "erro_do_servico_com_o_envelope": lambda pedido, origem: (ErroDoServico("m", "c", corpo=pedido.content), None),
    "resultado_com_o_envelope": lambda pedido, origem: (
        ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m", corpo=pedido.content), None
    ),
}


def _pedido_e_origem():
    pedido = httpx.Request("POST", ENDERECO_PPR, content=envelope_consultar(UTILIZADOR_TESTE, SENHA_SENTINELA, "x"))
    return pedido, httpx.ConnectError("x", request=pedido)


@pytest.mark.parametrize("caso", list(_CASOS_APANHADOS))
def test_o_percurso_apanha_o_que_guarda_o_pedido_ou_a_senha(caso):
    pedido, origem = _pedido_e_origem()
    raiz, frame_da_app = _CASOS_APANHADOS[caso](pedido, origem)
    if frame_da_app is None:
        assert _fugas(raiz) != []
    else:
        assert _fugas(raiz, frame_da_app=frame_da_app) != []


_CASOS_NAO_APANHADOS = {
    "falha_so_com_mensagem": lambda origem: FalhaComunicacao("falha na ligação (ConnectError: x)"),
    "erro_do_servico": lambda origem: ErroDoServico("m", "c"),
    "resultado_submissao": lambda origem: ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m"),
    "cliente": lambda origem: _cliente_com(lambda pedido: httpx.Response(200)),
    "frame_dos_testes": lambda origem: _apanhada(_falha_com_local, origem),
    "falha_com_corpo": lambda origem: FalhaComunicacao("m", corpo=b"<html/>"),
    "erro_do_servico_com_corpo": lambda origem: ErroDoServico("m", "c", corpo=b"<f/>"),
    "resultado_com_corpo": lambda origem: ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m", corpo=b"<html/>"),
}


@pytest.mark.parametrize("caso", list(_CASOS_NAO_APANHADOS))
def test_o_percurso_nao_apanha_o_que_nao_guarda_o_pedido(caso):
    _, origem = _pedido_e_origem()
    assert _fugas(_CASOS_NAO_APANHADOS[caso](origem)) == []


@pytest.mark.parametrize(
    ("estado", "corpo"),
    [(503, b"<html>Service Unavailable</html>"), (200, b""), (302, b""), (500, b"<x/>")],
)
def test_resposta_http_inesperada_da_falha_de_comunicacao(estado, corpo):
    cliente = _cliente_com(lambda pedido: httpx.Response(estado, content=corpo))
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert resultado.identificador is None
    with pytest.raises(FalhaComunicacao):
        cliente.consultar("x")


def test_identificador_com_http_diferente_de_200_nao_conta_como_enviado():
    simulador = Simulador("aceite")

    def tratar(pedido):
        resposta = simulador.tratar(pedido)
        return httpx.Response(202, content=resposta.content)

    resultado = _cliente_com(tratar).submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO


# 21 ----------------------------------------------------------------------------------------------

PROIBIDOS_EM_APP = [
    r"verify\s*=\s*False",
    r"CERT_NONE",
    r"CERT_OPTIONAL",
    r"check_hostname\s*=\s*False",
    r"_create_unverified_context",
    r"(?i)(?<!ppr-)ws\.s3cp",  # anfitrião de produção, em qualquer grafia (o lote 8 admite só a constante de produção)
]


def _ficheiros(pasta: Path, excluir=()) -> list[Path]:
    return [
        p
        for p in sorted(pasta.rglob("*"))
        if p.is_file() and "__pycache__" not in p.parts and not any(x in p.parts for x in excluir)
    ]


# Detetor da leitura do `soap:address` do WSDL (E-170): regras A, B e C do plano de correção, sobre o Python de
# `app/` pela `ast`. Não apanha texto montado aos bocados nem uma mudança dentro do próprio `esquema_do_wsdl`.
_REGRA_A = re.compile(r"(?i)\b(?:address|location|port|service)\b|wsdl/soap")  # endereço
_REGRA_B = re.compile(r"(?i)\.wsdl\b|^webservice$")  # ficheiro do WSDL
SIMULADOR_PY = RAIZ / "app" / "envio" / "simulador.py"


def _constantes_fora_das_docstrings(arvore: ast.AST) -> list[tuple[ast.Constant, str]]:
    """(nó, texto) das constantes `str` e `bytes` (estas em `latin-1`) fora das docstrings, incluindo as partes
    literais das f-strings."""
    docstrings = set()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            primeiro = no.body[0]
            if isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Constant):
                docstrings.add(id(primeiro.value))
    return [
        (no, no.value.decode("latin-1") if isinstance(no.value, bytes) else no.value)
        for no in ast.walk(arvore)
        if isinstance(no, ast.Constant) and isinstance(no.value, (str, bytes)) and id(no) not in docstrings
    ]


def _constantes_que_leem_o_endereco(fonte: str) -> list[str]:
    """Regra A: textos (fora das docstrings) que serviriam para ler o `soap:address` do WSDL."""
    return [texto for _, texto in _constantes_fora_das_docstrings(ast.parse(fonte)) if _REGRA_A.search(texto)]


def _usos_do_wsdl(fonte: str, e_o_simulador: bool) -> list[str]:
    """Regras B (constantes com o ficheiro do WSDL) e C (o nome `WSDL`). No simulador, admite-se a atribuição de
    módulo `WSDL = …` (com as constantes do valor) e as leituras de `WSDL` dentro de `esquema_do_wsdl`."""
    arvore = ast.parse(fonte)
    admitidos = set()
    if e_o_simulador:
        for no in arvore.body:
            if isinstance(no, ast.Assign) and any(isinstance(a, ast.Name) and a.id == "WSDL" for a in no.targets):
                admitidos.update(id(a) for a in no.targets if isinstance(a, ast.Name) and a.id == "WSDL")
                admitidos.update(id(n) for n in ast.walk(no.value) if isinstance(n, ast.Constant))
            elif isinstance(no, ast.FunctionDef) and no.name == "esquema_do_wsdl":
                admitidos.update(
                    id(n)
                    for n in ast.walk(no)
                    if isinstance(n, ast.Name) and n.id == "WSDL" and isinstance(n.ctx, ast.Load)
                )
    usos = [
        f"constante {texto!r}"
        for no, texto in _constantes_fora_das_docstrings(arvore)
        if id(no) not in admitidos and _REGRA_B.search(texto)
    ]
    for no in ast.walk(arvore):
        if id(no) in admitidos:
            continue
        if (isinstance(no, ast.Name) and no.id == "WSDL") or (isinstance(no, ast.Attribute) and no.attr == "WSDL"):
            usos.append(f"nome WSDL na linha {no.lineno}")
        elif isinstance(no, ast.alias) and "WSDL" in (no.name, no.asname):
            usos.append(f"importação de WSDL na linha {no.lineno}")
    return usos


_FUNCAO_ENDERECO = "\n\ndef _endereco():\n    return etree.parse(str(WSDL)).getroot()[-1][0][0].values()[0]\n"


@pytest.mark.parametrize(
    ("fonte", "e_o_simulador", "regra"),
    [
        ('e = w.xpath("string(//@location)")', False, "A"),
        ("e = w.xpath(\"//*[local-name()='address']\")[0].values()[0]", False, "A"),
        ("e = re.search(r'location=\"([^\"]+)\"', t).group(1)", False, "A"),
        ("e = re.search(rb'location=\"([^\"]+)\"', b).group(1)", False, "A"),
        ('e = list(w.find(".//{http://schemas.xmlsoap.org/wsdl/}port")[0].attrib.values())[0]', False, "A"),
        ('e = w.find("wsdl:service/wsdl:port", NS)[0].values()[0]', False, "A"),
        ('w.find("{http://schemas.xmlsoap.org/wsdl/soap/}address")', False, "A"),
        ('a.get("location")', False, "A"),
        ('e = etree.parse("docs/webservice/catalogoEE3A77.wsdl").getroot()[-1][0][0].values()[0]', False, "B"),
        ('p = Path("docs") / "webservice" / "catalogoEE3A77_ppr.wsdl"', False, "B"),
        ("from app.envio.simulador import WSDL\nx = etree.parse(str(WSDL))", False, "C"),
        ("from app.envio import simulador\nx = simulador.WSDL.read_bytes()", False, "C"),
        (None, True, "C"),  # o simulador real com a função `_endereco`
    ],
    ids=[
        "xpath_location", "xpath_address", "re_location", "re_bytes_location", "find_port", "find_service_port",
        "find_soap_address", "get_location", "parse_wsdl_posicional", "caminho_wsdl_ppr", "importa_WSDL",
        "atributo_WSDL", "simulador_com_endereco",
    ],
)
def test_o_detetor_apanha_as_leituras_do_endereco(fonte, e_o_simulador, regra):
    if fonte is None:
        fonte = SIMULADOR_PY.read_text(encoding="utf-8") + _FUNCAO_ENDERECO
    if regra == "A":
        assert _constantes_que_leem_o_endereco(fonte)
    else:
        assert _usos_do_wsdl(fonte, e_o_simulador)


@pytest.mark.parametrize(
    ("fonte", "e_o_simulador"),
    [
        (None, True),  # o simulador real
        ('"""O `soap:address` do WSDL nunca se lê; ver `catalogoEE3A77.wsdl` e o atributo location."""\nx = 1', False),
        ('ENDERECO = "https://simulador.invalid/catalogoEE3A77.asmx"', False),
        ('m = f"O período {p} não se envia por webservice: segue pelo eContas."', False),
        ('c.load_verify_locations(cadata=d)\nx = partes.port\nnome = "porta"', False),
    ],
    ids=["simulador", "docstring", "endereco_simulador", "fstring_webservice", "identificadores"],
)
def test_o_detetor_nao_apanha_o_que_nao_le_o_endereco(fonte, e_o_simulador):
    if fonte is None:
        fonte = SIMULADOR_PY.read_text(encoding="utf-8")
    assert _constantes_que_leem_o_endereco(fonte) == []
    assert _usos_do_wsdl(fonte, e_o_simulador) == []


def test_nada_em_app_desliga_o_tls_nem_aponta_para_a_producao():
    ficheiros = _ficheiros(RAIZ / "app")
    assert any(p.name == "cliente.py" for p in ficheiros)
    assert any(p.name == "simulador.py" for p in ficheiros)
    for caminho in ficheiros:
        texto = caminho.read_bytes().decode("utf-8", "replace")
        for padrao in PROIBIDOS_EM_APP:
            assert not re.search(padrao, texto), f"{caminho.relative_to(RAIZ)}: {padrao}"
        if caminho.suffix == ".py":
            assert _constantes_que_leem_o_endereco(texto) == [], caminho.relative_to(RAIZ)
            assert _usos_do_wsdl(texto, caminho == SIMULADOR_PY) == [], caminho.relative_to(RAIZ)


def test_padroes_do_anfitriao_nao_distinguem_maiusculas():
    padrao = PROIBIDOS_EM_APP[-1]
    for texto in ("https://WS.S3CP.exemplo/x", "https://Ws.S3cp.exemplo/x"):
        assert re.search(padrao, texto), texto
    for texto in ("https://PPR-WS.S3CP.exemplo/x", "https://ppr-ws.s3cp.exemplo/x"):
        assert not re.search(padrao, texto), texto


def test_nenhum_ficheiro_de_testes_escreve_o_dominio_do_s3cp():
    for caminho in _ficheiros(RAIZ / "tests", excluir=("fixtures_reais", ".pytest_cache")):
        assert not re.search(rb"(?i)s3cp\.unileo\.gov\.pt", caminho.read_bytes()), caminho.relative_to(RAIZ)


# 22 ----------------------------------------------------------------------------------------------

so_windows = pytest.mark.skipif(sys.platform != "win32", reason="o Gestor de Credenciais só existe no Windows")


@so_windows
def test_credencial_inexistente():
    nome = f"SNCAP_TESTE_INEXISTENTE_{uuid.uuid4().hex}"
    with pytest.raises(CredencialEmFalta) as e:
        ler_credencial(nome)
    assert nome in str(e.value)


@so_windows
def test_leitura_da_credencial_com_advapi32_falso(monkeypatch):
    """O caminho de êxito sem tocar no Gestor: `CredReadW` e `CredFree` substituídos (nada se escreve)."""
    CREDENTIALW = credenciais._estruturas()
    guardados = []
    libertados = []

    def ler(nome, tipo, flags, referencia):
        assert tipo == credenciais.CRED_TYPE_GENERIC
        blob = SENHA_SENTINELA.encode("utf-16-le")
        memoria = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob)
        credencial = CREDENTIALW()
        credencial.UserName = UTILIZADOR_TESTE
        credencial.CredentialBlobSize = len(blob)
        credencial.CredentialBlob = ctypes.cast(memoria, ctypes.POINTER(ctypes.c_ubyte))
        guardados.extend([memoria, credencial])
        referencia._obj.contents = credencial
        return 1

    monkeypatch.setattr(credenciais, "_advapi32", lambda: (ler, libertados.append))
    assert ler_credencial("SNCAP_TESTE") == (UTILIZADOR_TESTE, SENHA_SENTINELA)
    assert len(libertados) == 1  # CredFree sempre

    def falha(codigo):
        def ler(*_):
            ctypes.set_last_error(codigo)
            return 0

        return ler

    for codigo, texto in ((credenciais.ERROR_NOT_FOUND, "não existe"), (5, "erro do Windows 5")):
        monkeypatch.setattr(credenciais, "_advapi32", lambda c=codigo: (falha(c), libertados.append))
        with pytest.raises(CredencialEmFalta, match=texto):
            ler_credencial("SNCAP_TESTE")
    assert len(libertados) == 1  # sem credencial lida, nada a libertar
