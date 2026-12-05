"""Configuração comum dos testes."""
import hashlib
import ipaddress
import socket
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

# --- Salvaguarda de rede (DT-11; F5, lote 0; E-162) ----------------------------------------
# Nenhum teste abre rede: só 127.0.0.1, ::1 e localhost. Tudo o resto (ligação, envio UDP ou
# resolução de nome) levanta RuntimeError antes de sair do PC. Instala-se ao carregar este
# conftest.py, antes de qualquer import de `app` e da recolha dos testes, e fica até ao fim do
# processo (docs/planos/E-162_correcao.md, secção 3). Cobre:
# - o gancho de auditoria: toda a chamada ao módulo C `_socket` (connect, connect_ex, sendto,
#   getaddrinfo, gethostbyname[_ex], gethostbyaddr, getnameinfo), venha de onde vier;
# - os envolvimentos de socket.socket.connect, connect_ex e sendto: verificam o endereço antes
#   de o C o ler (um nome de anfitrião seria resolvido antes do evento de auditoria);
# - os envolvimentos de IocpProactor.connect e sendto (só Windows): o laço Proactor do asyncio
#   liga e envia pelo `_overlapped`, que não levanta eventos de auditoria.
# Limites declarados (código nativo com rede própria, processos filhos, `_socket.socket` com um
# nome no endereço, ...): secção 8 do mesmo plano.

_LOCAIS = {"127.0.0.1", "::1", "localhost"}


def _anfitriao_local(anfitriao) -> bool:
    if anfitriao is None:  # getaddrinfo(None, ...): endereço passivo local, não resolve nada
        return True
    if isinstance(anfitriao, bytes):
        anfitriao = anfitriao.decode("ascii", "replace")
    # Comparação exata, sem strip nem lower: o resolvedor trata "127.0.0.1 " como nome (E-166).
    texto = str(anfitriao)
    try:
        texto = str(ipaddress.ip_address(texto))
    except ValueError:
        pass
    return texto in _LOCAIS


def _recusar(alvo) -> None:
    raise RuntimeError(
        f"salvaguarda de rede: ligação ou resolução de {alvo!r} recusada nos testes "
        "(só 127.0.0.1, ::1 e localhost)"
    )


def _verificar_endereco(endereco) -> None:
    # Um endereço que não é tupla (caminho de socket local) não sai do PC.
    if isinstance(endereco, tuple) and not _anfitriao_local(endereco[0]):
        _recusar(endereco[:2])


def _gancho_de_rede(evento, args) -> None:
    if not evento.startswith("socket."):
        return
    if evento in ("socket.connect", "socket.sendto"):  # (socket, endereço)
        _verificar_endereco(args[1])
    elif evento in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"):
        if not _anfitriao_local(args[0]):  # (anfitrião, ...) ou (nome_ou_ip,)
            _recusar(args[0])
    elif evento == "socket.getnameinfo":  # (sockaddr,)
        _verificar_endereco(args[0])


def _instalar_salvaguarda_de_rede() -> None:
    if getattr(socket, "_salvaguarda_sncap", False):
        return
    sys.addaudithook(_gancho_de_rede)

    original_connect = socket.socket.connect
    original_connect_ex = socket.socket.connect_ex
    original_sendto = socket.socket.sendto

    def connect(self, endereco):
        _verificar_endereco(endereco)
        return original_connect(self, endereco)

    def connect_ex(self, endereco):
        _verificar_endereco(endereco)
        return original_connect_ex(self, endereco)

    def sendto(self, *args):
        _verificar_endereco(args[-1])  # o endereço é sempre o último argumento posicional
        return original_sendto(self, *args)

    socket.socket.connect = connect
    socket.socket.connect_ex = connect_ex
    socket.socket.sendto = sendto

    if sys.platform == "win32":
        from asyncio import windows_events

        original_proactor_connect = windows_events.IocpProactor.connect
        original_proactor_sendto = windows_events.IocpProactor.sendto

        def proactor_connect(self, conn, address):
            _verificar_endereco(address)
            return original_proactor_connect(self, conn, address)

        def proactor_sendto(self, conn, buf, flags=0, addr=None):
            _verificar_endereco(addr)
            return original_proactor_sendto(self, conn, buf, flags, addr)

        windows_events.IocpProactor.connect = proactor_connect
        windows_events.IocpProactor.sendto = proactor_sendto

    socket._salvaguarda_sncap = True


_instalar_salvaguarda_de_rede()

from app.core.config import Config  # noqa: E402 (depois da salvaguarda de rede)
from app.core.modelos import criar_motor, fabrica_sessoes  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def pasta_reais() -> Path:
    """Pasta dos ficheiros reais (fora do git); salta o teste se não existir."""
    pasta = RAIZ / "tests" / "fixtures_reais"
    if not pasta.is_dir():
        pytest.skip("sem tests/fixtures_reais: ficheiros reais fora do git")
    return pasta


@pytest.fixture(scope="session")
def pasta_plana() -> Path:
    """Cópia plana dos ficheiros reais de 2026; salta o teste se não existir."""
    pasta = RAIZ / "tests" / "fixtures_reais" / "2026_plana"
    if not pasta.is_dir():
        pytest.skip("sem tests/fixtures_reais/2026_plana: ficheiros reais fora do git")
    return pasta


# --- Apoio à receção e à validação (lote B) ------------------------------------------------

SINTETICOS = RAIZ / "tests" / "fixtures" / "sinteticos"


def config_temporaria(base: Path, entrada: Path | None = None) -> Config:
    """Configuração com pastas e base numa pasta temporária (nunca a do posto)."""
    return Config(
        raiz=base,
        pasta_entrada=entrada if entrada is not None else base / "entrada",
        pasta_validados=base / "validados",
        pasta_arquivo=base / "arquivo",
        base_dados=base / "bd" / "snc_ap.sqlite3",
        anfitriao="127.0.0.1",
        porta=8000,
        intervalo_leitura_s=0,
    )


URL_DE_TESTE = "http://127.0.0.1"


def cliente_web(app, **opcoes):
    """`TestClient` com `Host: 127.0.0.1`, um dos nomes que a aplicação aceita (lote 7 da Fase 5); o `testserver`
    de omissão do `TestClient` é recusado com 400."""
    from fastapi.testclient import TestClient

    return TestClient(app, base_url=URL_DE_TESTE, **opcoes)


def nova_base(config: Config):
    """Cria a base da configuração e devolve a fábrica de sessões."""
    return fabrica_sessoes(criar_motor(config.base_dados))


def copiar_sintetico(nome: str, destino: Path, novo_nome: str | None = None) -> Path:
    destino.mkdir(parents=True, exist_ok=True)
    alvo = destino / (novo_nome or nome)
    alvo.write_bytes((SINTETICOS / nome).read_bytes())
    return alvo


def impressoes(pasta: Path) -> dict[str, tuple[str, int]]:
    """SHA-256 e data de modificação (ns) de cada ficheiro de uma pasta."""
    return {
        p.name: (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
        for p in sorted(pasta.iterdir())
        if p.is_file()
    }


# --- Apoio ao envio (F5, lote 2) -------------------------------------------------------------

SENHA_SENTINELA = "SENHA-SENTINELA-F5"
UTILIZADOR_TESTE = "utilizador-teste"


class LeitorFalso:
    """Leitor de credenciais falso: devolve sempre a senha sentinela e regista os nomes pedidos."""

    def __init__(self, utilizador: str = UTILIZADOR_TESTE, senha: str = SENHA_SENTINELA):
        self.utilizador = utilizador
        self.senha = senha
        self.nomes: list[str] = []

    def __call__(self, nome: str) -> tuple[str, str]:
        self.nomes.append(nome)
        return self.utilizador, self.senha


def leitor_que_falha(nome: str):
    raise AssertionError(f"o leitor de credenciais não devia ser chamado ({nome})")


class RelogioFalso:
    """Relógio injetável (segundos desde a época)."""

    def __init__(self, inicio: float = 1_800_000_000.0):
        self.agora = inicio

    def __call__(self) -> float:
        return self.agora

    def avancar(self, segundos: float) -> None:
        self.agora += segundos


def cliente_simulado(simulador, leitor=None):
    """Cliente com o simulador por `httpx.MockTransport` (sem sockets) e um leitor de credenciais falso."""
    import httpx

    from app.envio.cliente import ENDERECO_SIMULADOR, Cliente

    leitor = leitor if leitor is not None else LeitorFalso()
    http = httpx.Client(transport=httpx.MockTransport(simulador.tratar))
    return Cliente(http, ENDERECO_SIMULADOR, lambda: leitor("SNCAP_TESTE"), "simulado")


@dataclass
class LeituraPlana:
    config: Config
    fabrica: object
    primeira: object
    segunda: object
    antes: dict
    depois: dict


@pytest.fixture(scope="session")
def leitura_plana(pasta_plana, tmp_path_factory) -> LeituraPlana:
    """Lê duas vezes a pasta plana para uma base e um arquivo temporários (com a validação ligada)."""
    from app.rececao.leitura import ler_entrada

    base = tmp_path_factory.mktemp("leitura_plana")
    config = config_temporaria(base, entrada=pasta_plana)
    fabrica = nova_base(config)
    antes = impressoes(pasta_plana)
    primeira = ler_entrada(config, fabrica, autor="teste")
    segunda = ler_entrada(config, fabrica, autor="teste")
    depois = impressoes(pasta_plana)
    return LeituraPlana(config, fabrica, primeira, segunda, antes, depois)
