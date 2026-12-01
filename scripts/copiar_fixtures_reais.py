"""Copia os ficheiros reais para tests/fixtures_reais/2026_plana (fora do git).

Uso: python scripts\\copiar_fixtures_reais.py "<pasta de origem>"

A origem só é lida. O destino tem de estar ignorado pelo git, senão aborta.
Um nome repetido com o mesmo conteúdo conta como "repetido igual"; com conteúdo
diferente aborta sem sobrescrever.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "tests" / "fixtures_reais" / "2026_plana"
MANIFESTO = RAIZ / "tests" / "fixtures_reais" / "2026_plana_manifesto.tsv"


def _sha256(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _destino_ignorado() -> bool:
    sonda = "tests/fixtures_reais/2026_plana/x.xml"
    resultado = subprocess.run(
        ["git", "check-ignore", "-q", sonda], cwd=RAIZ, capture_output=True
    )
    return resultado.returncode == 0


def copiar(origem: Path) -> tuple[int, int, int]:
    """Devolve (lidos, copiados, repetidos iguais)."""
    if not _destino_ignorado():
        raise SystemExit(
            "Abortado: tests/fixtures_reais/2026_plana não está ignorado pelo git "
            "(confirmar o .gitignore e o git init antes de copiar)."
        )
    if not origem.is_dir():
        raise SystemExit(f"Abortado: a origem não existe: {origem}")

    DESTINO.mkdir(parents=True, exist_ok=True)
    vistos: dict[str, tuple[str, Path]] = {}  # nome -> (sha256, origem)
    linhas: list[str] = []
    lidos = copiados = repetidos = 0

    for pasta, subpastas, nomes in os.walk(origem):
        subpastas.sort()
        for nome in sorted(nomes):
            caminho = Path(pasta) / nome
            with open(caminho, "rb") as f:
                dados = f.read()
            lidos += 1
            sha = _sha256(dados)
            relativo = caminho.relative_to(origem)
            linhas.append(f"{nome}\t{sha}\t{len(dados)}\t{relativo}")

            if nome in vistos:
                sha_anterior, origem_anterior = vistos[nome]
                if sha_anterior != sha:
                    raise SystemExit(
                        "Abortado: o mesmo nome com conteúdo diferente, sem sobrescrever:\n"
                        f"  {origem_anterior}\n  {caminho}"
                    )
                repetidos += 1
                continue

            destino = DESTINO / nome
            if destino.exists():
                if _sha256(destino.read_bytes()) != sha:
                    raise SystemExit(
                        "Abortado: o destino já existe com conteúdo diferente, "
                        f"sem sobrescrever:\n  {destino}\n  {caminho}"
                    )
                repetidos += 1
                vistos[nome] = (sha, caminho)
                continue

            destino.write_bytes(dados)
            if _sha256(destino.read_bytes()) != sha:
                raise SystemExit(f"Abortado: a cópia não confere com o original: {destino}")
            vistos[nome] = (sha, caminho)
            copiados += 1

    MANIFESTO.write_text(
        "nome\tsha256\tbytes\torigem_relativa\n" + "\n".join(linhas) + "\n",
        encoding="utf-8",
    )
    return lidos, copiados, repetidos


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print('Uso: python scripts\\copiar_fixtures_reais.py "<pasta de origem>"')
        return 2
    lidos, copiados, repetidos = copiar(Path(argv[1]))
    print(f"{lidos} lidos, {copiados} copiados, {repetidos} repetidos iguais")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
