"""F5, lote 6a: o certificado final do servidor fixado em `SNCAP_S3CP_CA` (P-57; F5-T3 alterada, F5-T17).

Plano: `docs/planos/F5_certificado_servidor_plano.md`, secção 4. Sem rede: os certificados geram-se com o `openssl`
do sistema numa pasta temporária e o servidor TLS escuta só em 127.0.0.1. O certificado real nunca se lê aqui.
"""
from __future__ import annotations

import hashlib
import logging
import re
import shutil
import socket
import ssl
import subprocess
import threading
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from app.core.config import carregar_config
from app.core.modelos import FALHA_COMUNICACAO
from app.envio import ANFITRIAO_PRE_PRODUCAO
from app.envio.certificado import InfoCertificado, estado, ler_certificados, resumo
from app.envio.cliente import (
    MENSAGEM_CERTIFICADO,
    MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO,
    MENSAGEM_CERTIFICADO_EXPIRADO,
    MENSAGEM_CERTIFICADO_NAO_CONFERE,
    MENSAGEM_CERTIFICADO_NOME,
    Cliente,
    FalhaComunicacao,
    contexto_tls,
    mensagem_do_certificado,
)
from app.web.main import criar_app
from conftest import SENHA_SENTINELA, UTILIZADOR_TESTE, cliente_web, config_temporaria

RAIZ = Path(__file__).resolve().parents[1]
PARAMETROS = (2026, "DTAS", "011", "5034501892026011DTAS.xml", b"<DTAS/>")
ENDERECO_PPR = f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"
UTC = timezone.utc
INICIO = datetime(2020, 1, 1, tzinfo=UTC)
FIM = datetime(2120, 1, 1, tzinfo=UTC)

# 4.0 Certificados de teste ------------------------------------------------------------------------

# (nome, SAN, início, fim): datas fixas, nunca relativas ao relógio.
FOLHAS = [
    ("srv", "DNS:localhost", "20200101000000Z", "21200101000000Z"),
    ("outro", "DNS:localhost", "20200101000000Z", "21200101000000Z"),
    ("nome_errado", "DNS:outro.invalid", "20200101000000Z", "21200101000000Z"),
    ("expirado", "DNS:localhost", "20200101000000Z", "20200102000000Z"),
]

_REQ_CNF = b"[req]\ndistinguished_name = dn\n[dn]\n"
_CA_CNF = (
    b"[ca]\ndefault_ca = ca_teste\n"
    b"[ca_teste]\ndatabase = index.txt\nnew_certs_dir = novos\nserial = serial\ndefault_md = sha256\n"
    b"policy = politica\nunique_subject = no\ncertificate = ca.crt\nprivate_key = ca.key\n"
    b"[politica]\ncommonName = supplied\n"
)
_CURVA = ["-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes"]


def _openssl() -> str:
    """O `openssl` do `PATH` ou o do Git for Windows; se faltar, o teste falha (não se salta: F5-T17 (f))."""
    caminho = shutil.which("openssl")
    if caminho:
        return caminho
    git = shutil.which("git")
    if git:
        candidato = Path(git).resolve().parents[1] / "usr" / "bin" / "openssl.exe"
        if candidato.is_file():
            return str(candidato)
    pytest.fail(
        "falta o openssl para gerar os certificados de teste: instale o Git for Windows ou ponha o openssl no PATH"
    )


@pytest.fixture(scope="session")
def pki(tmp_path_factory):
    """Uma autoridade de teste e quatro folhas assinadas por ela (tabela da secção 4.0 do plano)."""
    openssl = _openssl()
    pasta = tmp_path_factory.mktemp("pki")

    def correr(*argumentos):
        subprocess.run([openssl, *argumentos], check=True, timeout=60, cwd=pasta, capture_output=True)

    (pasta / "req.cnf").write_bytes(_REQ_CNF)
    (pasta / "ca.cnf").write_bytes(_CA_CNF)
    (pasta / "index.txt").write_bytes(b"")
    (pasta / "serial").write_bytes(b"01\n")
    (pasta / "novos").mkdir()
    correr(
        "req", "-config", "req.cnf", "-x509", *_CURVA, "-keyout", "ca.key", "-out", "ca.crt",
        "-subj", "/CN=Autoridade de teste", "-days", "36500", "-addext", "basicConstraints=critical,CA:TRUE",
    )
    for nome, san, inicio, fim in FOLHAS:
        (pasta / f"{nome}.ext").write_bytes(f"[ext]\nsubjectAltName = {san}\nbasicConstraints = CA:FALSE\n".encode())
        correr("req", "-config", "req.cnf", "-new", *_CURVA, "-keyout", f"{nome}.key", "-out", f"{nome}.csr",
               "-subj", f"/CN={nome}")
        correr("ca", "-batch", "-config", "ca.cnf", "-in", f"{nome}.csr", "-out", f"{nome}.crt",
               "-startdate", inicio, "-enddate", fim, "-extfile", f"{nome}.ext", "-extensions", "ext", "-notext")
    srv = (pasta / "srv.crt").read_bytes()
    (pasta / "srv.der").write_bytes(ssl.PEM_cert_to_DER_cert(srv.decode("ascii")))
    (pasta / "dois.pem").write_bytes(srv + (pasta / "outro.crt").read_bytes())
    (pasta / "expirado_e_srv.pem").write_bytes((pasta / "expirado.crt").read_bytes() + srv)
    return SimpleNamespace(
        pasta=pasta,
        f=lambda nome: pasta / nome,
        par=lambda nome: (pasta / f"{nome}.crt", pasta / f"{nome}.key"),
    )


def _der(caminho: Path) -> bytes:
    return ssl.PEM_cert_to_DER_cert(caminho.read_text(encoding="ascii"))


def _responder(tls: ssl.SSLSocket) -> None:
    """Lê um pedido HTTP (cabeçalhos e corpo) e responde 200 com o corpo vazio."""
    dados = b""
    while b"\r\n\r\n" not in dados:
        bloco = tls.recv(65536)
        if not bloco:
            return
        dados += bloco
    cabecalho, _, corpo = dados.partition(b"\r\n\r\n")
    tamanho = re.search(rb"(?im)^content-length:\s*(\d+)", cabecalho)
    falta = int(tamanho.group(1)) - len(corpo) if tamanho else 0
    while falta > 0:
        bloco = tls.recv(65536)
        if not bloco:
            return
        falta -= len(bloco)
    tls.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")


@contextmanager
def servidor_tls(cert: Path, key: Path):
    """Servidor TLS em 127.0.0.1 que apresenta `cert`; devolve a porta. As falhas do servidor engolem-se."""
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.load_cert_chain(cert, key)
    escuta = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    escuta.bind(("127.0.0.1", 0))
    escuta.listen(5)
    escuta.settimeout(0.2)
    parar = threading.Event()

    def atender():
        while not parar.is_set():
            try:
                ligacao, _ = escuta.accept()
            except OSError:
                continue
            try:
                ligacao.settimeout(5)
                with contexto.wrap_socket(ligacao, server_side=True) as tls:
                    _responder(tls)
            except Exception:
                pass
            finally:
                ligacao.close()

    fio = threading.Thread(target=atender, daemon=True)
    fio.start()
    try:
        yield escuta.getsockname()[1]
    finally:
        parar.set()
        fio.join(5)
        escuta.close()


def tentar(pki, servidor: str, ficheiro: Path | None = None, contexto: ssl.SSLContext | None = None):
    """("aceite", None) ou ("recusado", verify_code) do aperto de mão com o servidor que apresenta `servidor`."""
    if contexto is None:
        contexto = contexto_tls(ficheiro)
    with servidor_tls(*pki.par(servidor)) as porta:
        with socket.create_connection(("127.0.0.1", porta), timeout=5) as s:
            try:
                with contexto.wrap_socket(s, server_hostname="localhost"):
                    return ("aceite", None)
            except ssl.SSLCertVerificationError as e:
                return ("recusado", e.verify_code)


# 4.A Contexto -------------------------------------------------------------------------------------


def test_certificado_final_fixado_e_aceite(pki):
    assert tentar(pki, "srv", pki.f("srv.crt")) == ("aceite", None)
    assert tentar(pki, "srv", pki.f("srv.der")) == ("aceite", None)


def test_outro_certificado_final_e_recusado(pki):
    """Também a renovação sem trocar o ficheiro: outra folha, da mesma autoridade e com o nome certo."""
    assert tentar(pki, "outro", pki.f("srv.crt")) == ("recusado", 20)


def test_autoridade_continua_aceite(pki):
    assert tentar(pki, "srv", pki.f("ca.crt")) == ("aceite", None)


def test_nome_errado_e_recusado(pki):
    assert tentar(pki, "nome_errado", pki.f("nome_errado.crt")) == ("recusado", 62)


def test_expirado_e_recusado(pki):
    assert tentar(pki, "expirado", pki.f("expirado.crt")) == ("recusado", 10)
    assert tentar(pki, "expirado", pki.f("ca.crt")) == ("recusado", 10)


def test_ficheiro_com_dois_certificados(pki):
    assert tentar(pki, "srv", pki.f("dois.pem")) == ("aceite", None)
    assert tentar(pki, "outro", pki.f("dois.pem")) == ("aceite", None)
    assert contexto_tls(pki.f("dois.pem")).cert_store_stats()["x509"] == 2


def test_expirado_no_ficheiro_nao_impede_o_valido(pki):
    assert tentar(pki, "srv", pki.f("expirado_e_srv.pem")) == ("aceite", None)
    assert tentar(pki, "expirado", pki.f("expirado_e_srv.pem")) == ("recusado", 10)


def test_sem_ca_o_contexto_nao_muda(pki):
    contexto = contexto_tls(None)
    assert contexto.verify_flags == ssl.create_default_context().verify_flags
    assert contexto.verify_mode == ssl.CERT_REQUIRED
    assert contexto.check_hostname is True
    # A autoridade de teste não está no armazém do Windows: a opção não alarga a confiança do sistema.
    assert tentar(pki, "srv", contexto=contexto)[0] == "recusado"


def test_com_ca_a_verificacao_continua_ligada(pki):
    for nome in ("srv.crt", "ca.crt"):
        contexto = contexto_tls(pki.f(nome))
        assert contexto.verify_mode == ssl.CERT_REQUIRED, nome
        assert contexto.check_hostname is True, nome
        assert contexto.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN, nome


# 4.B Mensagens ------------------------------------------------------------------------------------

_SEM_CODIGO = object()


@pytest.mark.parametrize(
    ("codigo", "esperada"),
    [
        (20, MENSAGEM_CERTIFICADO_NAO_CONFERE),
        (21, MENSAGEM_CERTIFICADO_NAO_CONFERE),
        (18, MENSAGEM_CERTIFICADO_NAO_CONFERE),
        (19, MENSAGEM_CERTIFICADO_NAO_CONFERE),
        (2, MENSAGEM_CERTIFICADO_NAO_CONFERE),
        (10, MENSAGEM_CERTIFICADO_EXPIRADO),
        (9, MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO),
        (62, MENSAGEM_CERTIFICADO_NOME),
        (64, MENSAGEM_CERTIFICADO_NOME),
        (99, MENSAGEM_CERTIFICADO),
        (_SEM_CODIGO, MENSAGEM_CERTIFICADO),
    ],
)
def test_mensagem_por_codigo(codigo, esperada):
    exc = ssl.SSLCertVerificationError(1, "x")
    if codigo is not _SEM_CODIGO:
        exc.verify_code = codigo
        exc.verify_message = "localhost: pormenor do OpenSSL C:\\caminho"
    assert mensagem_do_certificado(exc) == esperada
    mensagens = [
        MENSAGEM_CERTIFICADO, MENSAGEM_CERTIFICADO_NAO_CONFERE, MENSAGEM_CERTIFICADO_EXPIRADO,
        MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO, MENSAGEM_CERTIFICADO_NOME,
    ]
    assert len(set(mensagens)) == 5
    for m in mensagens:
        assert "localhost" not in m and "\\" not in m and "://" not in m
        assert not re.search(r"[0-9A-Fa-f]{64}", m)


@pytest.mark.parametrize(
    ("ficheiro", "servidor", "esperada"),
    [
        ("srv.crt", "srv", None),
        ("srv.crt", "outro", MENSAGEM_CERTIFICADO_NAO_CONFERE),
        ("expirado.crt", "expirado", MENSAGEM_CERTIFICADO_EXPIRADO),
        ("nome_errado.crt", "nome_errado", MENSAGEM_CERTIFICADO_NOME),
    ],
    ids=["fixado", "outro_final", "expirado", "nome_errado"],
)
def test_cliente_com_servidor_local_da_a_mensagem_certa(pki, ficheiro, servidor, esperada):
    with servidor_tls(*pki.par(servidor)) as porta:
        cliente = Cliente(
            httpx.Client(verify=contexto_tls(pki.f(ficheiro))), f"https://localhost:{porta}/x.asmx",
            lambda: (UTILIZADOR_TESTE, SENHA_SENTINELA), "pre_producao",
        )
        with cliente:
            resultado = cliente.submeter(*PARAMETROS)
            with pytest.raises(FalhaComunicacao) as falha:
                cliente.consultar("x")
    assert resultado.estado == FALHA_COMUNICACAO
    if esperada is None:  # o aperto de mão passou; o corpo vazio não é uma resposta SOAP
        assert resultado.mensagem.startswith("resposta ilegível")
        assert str(falha.value).startswith("resposta ilegível")
    else:
        assert resultado.mensagem == esperada
        assert str(falha.value) == esperada
    for texto in (repr(resultado), repr(falha.value), str(falha.value)):
        assert SENHA_SENTINELA not in texto and UTILIZADOR_TESTE not in texto


# 4.C Ler o certificado ----------------------------------------------------------------------------


def test_ler_certificados(pki, tmp_path):
    der = _der(pki.f("srv.crt"))
    impressao = hashlib.sha256(der).hexdigest().upper()
    for nome in ("srv.crt", "srv.der"):
        (info,) = ler_certificados(pki.f(nome))
        assert info == InfoCertificado(impressao, INICIO, FIM), nome  # GeneralizedTime (2120)
    (expirado,) = ler_certificados(pki.f("expirado.crt"))  # UTCTime
    assert (expirado.valido_de, expirado.valido_ate) == (INICIO, datetime(2020, 1, 2, tzinfo=UTC))
    assert expirado.sha256 == hashlib.sha256(_der(pki.f("expirado.crt"))).hexdigest().upper()
    dois = ler_certificados(pki.f("dois.pem"))
    assert [i.sha256 for i in dois] == [
        impressao, hashlib.sha256(_der(pki.f("outro.crt"))).hexdigest().upper()
    ]
    assert re.fullmatch(r"[0-9A-F]{64}", impressao)

    ilegiveis = (
        b"",
        b"isto nao e um certificado",
        b"-----BEGIN CERTIFICATE-----\n!!\n-----END CERTIFICATE-----\n",
        b"-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----\n",
        der[:-10],
    )
    for conteudo in ilegiveis:
        lixo = tmp_path / "lixo.crt"
        lixo.write_bytes(conteudo)
        with pytest.raises(ValueError):
            ler_certificados(lixo)
    with pytest.raises(OSError):
        ler_certificados(tmp_path / "nao_existe.crt")


def test_estado_e_resumo_no_limite_dos_30_dias():
    info = InfoCertificado("A" * 64, INICIO, FIM)
    trinta = timedelta(days=30)
    segundo = timedelta(seconds=1)
    assert estado(info, FIM - trinta) == "valido"
    assert estado(info, FIM - trinta + segundo) == "a_expirar"
    assert estado(info, FIM + segundo) == "expirado"
    assert estado(info, INICIO - segundo) == "ainda_nao_valido"

    agora = datetime(2050, 6, 1, tzinfo=UTC)
    longe = InfoCertificado("B" * 64, INICIO, FIM)
    a_expirar = InfoCertificado("C" * 64, INICIO, agora + timedelta(days=10))
    expirado = InfoCertificado("D" * 64, INICIO, agora - timedelta(days=1))
    futuro = InfoCertificado("E" * 64, agora + timedelta(days=1), FIM)
    assert resumo([longe, a_expirar], agora) == "ok"
    assert resumo([a_expirar, expirado], agora) == "a_expirar"
    assert resumo([a_expirar], agora) == "a_expirar"
    assert resumo([expirado], agora) == "sem_valido"
    assert resumo([expirado, futuro], agora) == "sem_valido"


def test_o_certificado_real_nunca_e_lido_pelos_testes():
    padrao = re.compile(rb"(?i)dados[\\/][^\r\n]*\.crt")
    for caminho in sorted((RAIZ / "tests").rglob("*")):
        if not caminho.is_file() or any(x in caminho.parts for x in ("fixtures_reais", ".pytest_cache", "__pycache__")):
            continue
        assert not padrao.search(caminho.read_bytes()), caminho.relative_to(RAIZ)


# 4.D Página, registo e substituição ---------------------------------------------------------------


def _config_ppr(tmp_path, ca: Path | None):
    return replace(config_temporaria(tmp_path), modo_envio="pre_producao", s3cp_endereco=ENDERECO_PPR, s3cp_ca=ca)


def _copia(pki, nome: str, destino: Path) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(pki.f(nome).read_bytes())
    return destino


def _local(momento: datetime) -> str:
    return momento.astimezone().strftime("%Y-%m-%d %H:%M")


def test_pagina_envio_mostra_a_impressao_e_a_validade(pki, tmp_path):
    ca = _copia(pki, "srv.crt", tmp_path / "pasta-ca-teste" / "fixado-servidor.crt")
    r = cliente_web(criar_app(_config_ppr(tmp_path, ca))).get("/envio")
    assert r.status_code == 200
    assert "Certificado do servidor (SNCAP_S3CP_CA)" in r.text
    assert hashlib.sha256(_der(ca)).hexdigest().upper() in r.text
    assert re.search(r"<td>\s*válido\s*</td>", r.text)
    assert _local(INICIO) in r.text and _local(FIM) in r.text
    assert "Confirme esta impressão SHA-256 com a eSPap" in r.text
    assert "o envio vai falhar" not in r.text
    assert SENHA_SENTINELA not in r.text
    assert "fixado-servidor" not in r.text and "pasta-ca-teste" not in r.text and str(tmp_path) not in r.text


def test_pagina_envio_com_certificado_expirado(pki, tmp_path):
    ca = _copia(pki, "expirado.crt", tmp_path / "expirado.crt")
    r = cliente_web(criar_app(_config_ppr(tmp_path, ca))).get("/envio")
    assert r.status_code == 200
    assert '<span class="erro">expirado</span>' in r.text
    assert "o envio vai falhar" in r.text

    projeto = tmp_path / "projeto"
    projeto.mkdir()
    config = carregar_config(
        {"LOCALAPPDATA": r"C:\Users\teste\AppData\Local", "SNCAP_MODO_ENVIO": "pre_producao",
         "SNCAP_S3CP_ENDERECO": ENDERECO_PPR, "SNCAP_S3CP_CA": str(ca)},
        raiz=projeto,
    )
    assert config.s3cp_ca == ca


def test_pagina_envio_sem_ca_e_no_simulado(pki, tmp_path):
    r = cliente_web(criar_app(_config_ppr(tmp_path / "a", None))).get("/envio")
    assert r.status_code == 200
    assert "SNCAP_S3CP_CA não está configurado: o cliente confia no armazém de certificados do Windows." in r.text

    r = cliente_web(criar_app(config_temporaria(tmp_path / "b"))).get("/envio")
    assert r.status_code == 200
    assert "Certificado do servidor" not in r.text

    ca = _copia(pki, "srv.crt", tmp_path / "c.crt")
    app = criar_app(_config_ppr(tmp_path / "c", ca))
    ca.unlink()
    r = cliente_web(app).get("/envio")
    assert r.status_code == 200
    assert "Não foi possível ler o ficheiro de SNCAP_S3CP_CA" in r.text


_CLIENTE_HTTPX = httpx.Client  # o construtor verdadeiro, antes de o espião o substituir


def test_substituir_o_ficheiro_vale_sem_reiniciar(pki, tmp_path, monkeypatch):
    contextos = []

    def espiao(*args, **kwargs):
        contextos.append(kwargs["verify"])
        return _CLIENTE_HTTPX(transport=httpx.MockTransport(lambda pedido: httpx.Response(500)))

    ca = _copia(pki, "srv.crt", tmp_path / "fixado.crt")
    app = criar_app(_config_ppr(tmp_path, ca))
    monkeypatch.setattr(httpx, "Client", espiao)
    app.state.criar_cliente_envio().fechar()
    ca.write_bytes(pki.f("outro.crt").read_bytes())  # o mesmo caminho, outro conteúdo
    app.state.criar_cliente_envio().fechar()
    assert len(contextos) == 2
    assert tentar(pki, "outro", contexto=contextos[0]) == ("recusado", 20)
    assert tentar(pki, "outro", contexto=contextos[1]) == ("aceite", None)


def _registos(caplog, nivel):
    return [r.getMessage() for r in caplog.records if r.name == "app.web.envio" and r.levelno == nivel]


def test_registo_ao_arrancar(pki, tmp_path, caplog):
    caplog.set_level(logging.INFO, logger="app.web.envio")
    ca = _copia(pki, "srv.crt", tmp_path / "srv.crt")
    criar_app(_config_ppr(tmp_path / "a", ca))
    impressao = hashlib.sha256(_der(ca)).hexdigest().upper()
    assert any(impressao in m for m in _registos(caplog, logging.INFO))
    assert _registos(caplog, logging.WARNING) == []
    assert all(str(tmp_path) not in r.getMessage() for r in caplog.records)

    caplog.clear()
    criar_app(_config_ppr(tmp_path / "b", _copia(pki, "expirado.crt", tmp_path / "expirado.crt")))
    assert "nenhum certificado de SNCAP_S3CP_CA está válido" in _registos(caplog, logging.WARNING)

    caplog.clear()
    ilegivel = tmp_path / "ilegivel.crt"
    ilegivel.write_bytes(b"isto nao e um certificado")
    app = criar_app(_config_ppr(tmp_path / "c", ilegivel))  # injetado depois da validação da configuração
    assert app is not None
    avisos = _registos(caplog, logging.WARNING)
    assert len(avisos) == 1 and "Não foi possível ler o ficheiro de SNCAP_S3CP_CA" in avisos[0]
    assert all(str(tmp_path) not in r.getMessage() for r in caplog.records)
