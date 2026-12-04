"""F5, lote 0, teste 1, e E-162: a salvaguarda de rede dos testes (DT-11; `tests/conftest.py`).

Regra de desenho (docs/planos/E-162_correcao.md, secção 5): nenhum teste toca num endereço que
não seja 127.0.0.1 ou 127.0.0.2, nem resolve um nome sem antes provar que o gancho o recusa.
Onde se espera recusa, há do outro lado um socket à escuta (ou um recetor UDP) em 127.0.0.2: se
a salvaguarda falhar, a ligação ou o datagrama ficam no PC e o teste falha por não ter havido
RuntimeError.
"""
import _socket
import asyncio
import socket
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

from app.web.main import criar_app
from conftest import _anfitriao_local, config_temporaria

MENSAGEM = "salvaguarda de rede"
FORA = "127.0.0.2"  # loopback, mas fora da lista da salvaguarda
NUMERICO = socket.NI_NUMERICHOST | socket.NI_NUMERICSERV

# T5: corre na recolha, antes de qualquer fixture.
try:
    socket.getaddrinfo(FORA, 80)
except RuntimeError as exc:
    _NA_RECOLHA = exc
else:  # pragma: no cover - só se a salvaguarda não estiver ativa na recolha
    _NA_RECOLHA = None

LACOS = [pytest.param(asyncio.SelectorEventLoop, id="selector")]
if sys.platform == "win32":
    LACOS.append(pytest.param(asyncio.ProactorEventLoop, id="proactor"))


def _tem_salvaguarda(exc) -> bool:
    vistos = set()
    pendentes = [exc]
    while pendentes:
        atual = pendentes.pop()
        if atual is None or id(atual) in vistos:
            continue
        vistos.add(id(atual))
        if MENSAGEM in str(atual):
            return True
        pendentes.extend([atual.__cause__, atual.__context__])
        pendentes.extend(getattr(atual, "exceptions", ()) or ())
    return False


def _nada_aceite(ouvinte) -> None:
    ouvinte.settimeout(0.2)
    with pytest.raises(TimeoutError):
        ligacao, _ = ouvinte.accept()
        ligacao.close()


def _nada_recebido(recetor) -> None:
    recetor.settimeout(0.2)
    with pytest.raises(TimeoutError):
        recetor.recvfrom(64)


@pytest.fixture
def ouvinte():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind((FORA, 0))
        s.listen(5)
        yield s
    finally:
        s.close()


@pytest.fixture
def recetor():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind((FORA, 0))
        yield s
    finally:
        s.close()


def test_ligar_fora_da_lista_falha_pela_salvaguarda(ouvinte):
    alvo = ouvinte.getsockname()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect(alvo)
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect_ex(alvo)
    finally:
        s.close()
    with pytest.raises(RuntimeError, match=MENSAGEM):
        socket.create_connection(alvo, timeout=1)
    _nada_aceite(ouvinte)


def test_resolver_um_nome_fora_da_lista_falha_pela_salvaguarda():
    with pytest.raises(RuntimeError, match=MENSAGEM):
        socket.getaddrinfo("exemplo.invalid", 443, flags=socket.AI_NUMERICHOST)


def test_um_pedido_httpx_a_um_nome_externo_falha_pela_salvaguarda():
    # Pré-condição (a do teste anterior): sem ela, o pedido abaixo faria uma consulta DNS.
    try:
        socket.getaddrinfo("exemplo.invalid", 443, flags=socket.AI_NUMERICHOST)
    except RuntimeError as exc:
        assert MENSAGEM in str(exc)
    except OSError:
        pytest.fail("a salvaguarda não recusou o nome: o pedido httpx não se faz")
    else:  # pragma: no cover
        pytest.fail("a salvaguarda não recusou o nome: o pedido httpx não se faz")
    with pytest.raises(RuntimeError, match=MENSAGEM):
        httpx.get("https://exemplo.invalid/", timeout=1)


def test_ligacao_a_127_0_0_1_passa():
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        servidor.bind(("127.0.0.1", 0))
        servidor.listen(5)
        porta = servidor.getsockname()[1]
        cliente = socket.create_connection(("127.0.0.1", porta), timeout=5)
        cliente.close()
        outro = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            outro.connect(("127.0.0.1", porta))
        finally:
            outro.close()
    finally:
        servidor.close()


def test_salvaguarda_ativa_na_recolha():
    assert isinstance(_NA_RECOLHA, RuntimeError)
    assert MENSAGEM in str(_NA_RECOLHA)


def test_socket_de_baixo_nivel_falha_pela_salvaguarda(ouvinte):
    alvo = ouvinte.getsockname()
    s = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
    try:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect(alvo)
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect_ex(alvo)
    finally:
        s.close()
    _nada_aceite(ouvinte)


def test_o_endereco_e_verificado_antes_de_o_python_o_ler():
    invalido = (FORA, 99999)  # porta inválida: a leitura do endereço no C daria OverflowError
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect(invalido)
        with pytest.raises(RuntimeError, match=MENSAGEM):
            s.connect_ex(invalido)
    finally:
        s.close()
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            u.sendto(b"x", invalido)
    finally:
        u.close()


def test_udp_fora_da_lista_falha_e_para_127_0_0_1_passa(recetor):
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    local = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            u.sendto(b"x", recetor.getsockname())
        _nada_recebido(recetor)
        local.bind(("127.0.0.1", 0))
        local.settimeout(5)
        u.sendto(b"ok", local.getsockname())
        dados, _ = local.recvfrom(64)
        assert dados == b"ok"
    finally:
        u.close()
        local.close()


RESOLUCOES = [
    pytest.param("socket.gethostbyname", (FORA,), socket.gethostbyname, (FORA,), id="gethostbyname"),
    pytest.param(
        "socket.gethostbyname", (FORA,), socket.gethostbyname_ex, (FORA,), id="gethostbyname_ex"
    ),
    pytest.param("socket.gethostbyaddr", (FORA,), socket.gethostbyaddr, (FORA,), id="gethostbyaddr"),
    pytest.param(
        "socket.getnameinfo", ((FORA, 80),), socket.getnameinfo, ((FORA, 80), NUMERICO),
        id="getnameinfo",
    ),
    pytest.param(
        "socket.getaddrinfo", (FORA, 80, 0, 0, 0), socket.getaddrinfo, (FORA, 80), id="getaddrinfo"
    ),
]


@pytest.mark.parametrize("evento, args_evento, funcao, args", RESOLUCOES)
def test_resolucoes_fora_da_lista_falham(evento, args_evento, funcao, args):
    # Pré-condição: o gancho recusa este evento; sem ela, a chamada real não se faz.
    with pytest.raises(RuntimeError, match=MENSAGEM):
        sys.audit(evento, *args_evento)
    with pytest.raises(RuntimeError, match=MENSAGEM):
        funcao(*args)


def test_resolucoes_de_127_0_0_1_passam():
    assert socket.gethostbyname("127.0.0.1") == "127.0.0.1"
    assert socket.getnameinfo(("127.0.0.1", 80), NUMERICO) == ("127.0.0.1", "80")
    assert socket.getaddrinfo("127.0.0.1", 80)


@pytest.mark.parametrize("fabrica_laco", LACOS)
def test_asyncio_tcp_fora_da_lista_falha(fabrica_laco, ouvinte):
    porta = ouvinte.getsockname()[1]

    async def ligar():
        await asyncio.open_connection(FORA, porta)

    with asyncio.Runner(loop_factory=fabrica_laco) as corredor:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            corredor.run(ligar())
    _nada_aceite(ouvinte)


@pytest.mark.parametrize("fabrica_laco", LACOS)
def test_asyncio_tcp_para_127_0_0_1_passa(fabrica_laco):
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        servidor.bind(("127.0.0.1", 0))
        servidor.listen(5)
        porta = servidor.getsockname()[1]

        async def ligar():
            _, escritor = await asyncio.open_connection("127.0.0.1", porta)
            escritor.close()
            await escritor.wait_closed()

        with asyncio.Runner(loop_factory=fabrica_laco) as corredor:
            corredor.run(ligar())
    finally:
        servidor.close()


@pytest.mark.parametrize("fabrica_laco", LACOS)
def test_asyncio_udp_fora_da_lista_falha(fabrica_laco, recetor):
    alvo = recetor.getsockname()

    async def ponto_remoto():
        laco = asyncio.get_running_loop()
        await laco.create_datagram_endpoint(asyncio.DatagramProtocol, remote_addr=alvo)

    async def enviar():
        laco = asyncio.get_running_loop()
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            u.setblocking(False)
            u.bind(("127.0.0.1", 0))
            await laco.sock_sendto(u, b"x", alvo)
        finally:
            u.close()

    with asyncio.Runner(loop_factory=fabrica_laco) as corredor:
        with pytest.raises(RuntimeError, match=MENSAGEM):
            corredor.run(ponto_remoto())
        with pytest.raises(RuntimeError, match=MENSAGEM):
            corredor.run(enviar())
    _nada_recebido(recetor)


def test_httpx_assincrono_com_ip_fora_da_lista_falha(ouvinte):
    porta = ouvinte.getsockname()[1]

    async def pedir():
        async with httpx.AsyncClient(timeout=2) as cliente:
            await cliente.get(f"http://{FORA}:{porta}/")

    with pytest.raises(Exception) as info:
        asyncio.run(pedir())
    assert _tem_salvaguarda(info.value), repr(info.value)


def test_simulador_por_mocktransport_nao_e_afetado():
    transporte = httpx.MockTransport(lambda pedido: httpx.Response(200, text="ok"))
    with httpx.Client(transport=transporte, base_url="https://simulador.invalid") as cliente:
        resposta = cliente.get("/")
    assert resposta.status_code == 200
    assert resposta.text == "ok"


def test_testclient_com_lifespan_nao_e_afetado(tmp_path):
    with TestClient(criar_app(config_temporaria(tmp_path))) as c:
        assert c.get("/").status_code == 200


# --- E-166: comparação exata do anfitrião (docs/planos/E-166_correcao.md, secção 5) -------------


@pytest.mark.parametrize(
    "anfitriao",
    [
        "127.0.0.1 ",
        "127.0.0.1\t",
        " localhost",
        "localhost\n",
        " ::1",
        " 127.0.0.1",
        b"127.0.0.1 ",
        "LOCALHOST",
        "Localhost",
    ],
)
def test_anfitriao_com_espacos_ou_outra_grafia_nao_e_local(anfitriao):
    # T17: só chama a função; nenhuma rede.
    assert _anfitriao_local(anfitriao) is False


@pytest.mark.parametrize(
    "anfitriao",
    ["127.0.0.1", "::1", "localhost", b"127.0.0.1", b"localhost", "0:0:0:0:0:0:0:1", None],
)
def test_anfitriao_local_escrito_exatamente_continua_local(anfitriao):
    # T18: protege contra apertar de mais (incluindo a normalização numérica da I-88).
    assert _anfitriao_local(anfitriao) is True


def test_resolucao_de_nome_com_espaco_falha_pela_salvaguarda():
    # T19: primeiro só eventos de auditoria; a chamada real só depois de o gancho recusar, e com
    # AI_NUMERICHOST (sem consulta ao DNS mesmo que a salvaguarda falhasse).
    with pytest.raises(RuntimeError, match=MENSAGEM):
        sys.audit("socket.getaddrinfo", "127.0.0.1 ", 80, 0, 0, 0)
    with pytest.raises(RuntimeError, match=MENSAGEM):
        sys.audit("socket.gethostbyname", " localhost")
    with pytest.raises(RuntimeError, match=MENSAGEM):
        sys.audit("socket.connect", None, ("127.0.0.1\t", 80))
    with pytest.raises(RuntimeError, match=MENSAGEM):
        socket.getaddrinfo("127.0.0.1 ", 80, flags=socket.AI_NUMERICHOST)
