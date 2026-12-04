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
import uuid
from pathlib import Path

import certifi
import httpx
import pytest

from app.core.modelos import ENVIADO
from app.envio import ANFITRIAO_PRE_PRODUCAO, credenciais
from app.envio.cliente import (
    ERRO_SUBMISSAO,
    FALHA_COMUNICACAO,
    MENSAGEM_CERTIFICADO,
    Cliente,
    EnvioProibido,
    FalhaComunicacao,
    contexto_tls,
    criar_cliente,
    periodo_proibido,
)
from app.envio.contrato import ErroDoServico, ler_relatorio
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
        textos.append(repr(falhado.submeter(*PARAMETROS)))
    with pytest.raises(FalhaComunicacao) as e:
        cliente_simulado(Simulador("falha_rede"), leitor).consultar("SIMULADO-aceite-1-0123abcd")
    textos.append(_textos_da_excecao(e.value))
    with pytest.raises(ErroDoServico) as e:
        cliente_simulado(Simulador("aceite", senha_esperada="outra"), leitor).consultar("x")
    textos.append(_textos_da_excecao(e.value))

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
