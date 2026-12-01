"""T1.1: esqueleto do projeto."""
import re
import subprocess
import sys
import warnings

import pytest

from conftest import RAIZ

LINHAS_GITIGNORE = [
    ".venv/", "__pycache__/", "*.pyc", ".pytest_cache/", ".env", "*.db", "*.sqlite",
    "*.sqlite3", "tests/fixtures_reais/", "docs/leituras/", "/entrada/", "/validados/",
    "/arquivo/",
    ".env.*", "*.db-*", "*.sqlite-*", "*.sqlite3-*",
]
LINHAS_GITATTRIBUTES = ["dados/** -text", "app/normas/** -text", "tests/fixtures/** -text"]
PACOTES = ["fastapi", "uvicorn", "jinja2", "lxml", "sqlalchemy", "httpx", "pytest"]
PACOTES_APP = ["app", "app/core", "app/normas", "app/rececao", "app/validacao", "app/web"]


def _linhas(nome: str) -> list[str]:
    texto = (RAIZ / nome).read_text(encoding="utf-8")
    return [linha.strip() for linha in texto.splitlines() if linha.strip()]


@pytest.mark.parametrize("linha", LINHAS_GITIGNORE)
def test_gitignore_tem_linha(linha):
    assert linha in _linhas(".gitignore")


@pytest.mark.parametrize("linha", LINHAS_GITATTRIBUTES)
def test_gitattributes_tem_linha(linha):
    assert linha in _linhas(".gitattributes")


def test_requirements_fixados():
    linhas = _linhas("requirements.txt")
    assert linhas
    for linha in linhas:
        assert re.fullmatch(r"[A-Za-z0-9_.\-]+==[^\s=]+", linha), linha
    nomes = {linha.split("==")[0].lower().replace("_", "-") for linha in linhas}
    for pacote in PACOTES:
        assert pacote in nomes, pacote


@pytest.mark.parametrize("pasta", PACOTES_APP)
def test_pacote_tem_init(pasta):
    assert (RAIZ / pasta / "__init__.py").is_file()


def test_pytest_corre_fora_da_raiz(tmp_path):
    """E-035: o pytest encontra o pacote app com qualquer diretório corrente."""
    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         str(RAIZ / "tests" / "test_config.py") + "::test_raiz_do_modulo_contem_app"],
        cwd=tmp_path, capture_output=True, text=True, timeout=120,
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_codigo_compila_sem_avisos():
    """E-064: nenhum .py do projeto dá avisos ao compilar (por exemplo, sequências de escape inválidas).

    Compila a partir dos bytes, por isso não depende do `__pycache__`."""
    ficheiros = [RAIZ / "arrancar.py"]
    for pasta in ("app", "tests", "scripts"):
        for caminho in sorted((RAIZ / pasta).rglob("*.py")):
            if "fixtures_reais" in caminho.relative_to(RAIZ).parts:
                continue
            ficheiros.append(caminho)
    falhas = []
    for caminho in ficheiros:
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            try:
                compile(caminho.read_bytes(), str(caminho), "exec")
            except SyntaxError as erro:
                falhas.append(f"{caminho.relative_to(RAIZ)}, linha {erro.lineno}: {erro.msg}")
    assert falhas == []
