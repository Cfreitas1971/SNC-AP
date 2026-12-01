"""Configuração comum dos testes."""
import hashlib
from dataclasses import dataclass
from pathlib import Path

import pytest

from app.core.config import Config
from app.core.modelos import criar_motor, fabrica_sessoes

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
