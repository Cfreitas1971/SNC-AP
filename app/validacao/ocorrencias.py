"""Ocorrência de validação, comum a todos os níveis (T1.7)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ocorrencia:
    nivel: int
    codigo: str
    tipo: str  # "erro" | "aviso"
    mensagem: str  # em português, para a equipa
    caminho: str | None = None
    linha: int | None = None
    id_registo: str | None = None
    detalhe_tecnico: str | None = None


ERRO = "erro"
AVISO = "aviso"
