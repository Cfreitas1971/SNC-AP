"""Identificação do nome oficial de um ficheiro de reporte (T1.6; D-03, A-02).

A identificação não abre o ficheiro. Um reporte é só o nome oficial com extensão `.xml` ou
`.XML`; tudo o resto é ignorado com motivo. A recusa de periodicidades `S` e `D` é do nível 1.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

PADRAO = re.compile(
    r"(?P<nif>[0-9]{9})(?P<ano>[0-9]{4})(?P<periodo>[0-9]{3})(?P<periodicidade>[A-Z])"
    r"(?P<tipo>CPLC|BA|DDORC|DOREC|DODES|DTAS|BLC|DR|DAPL|DFC|EC|AI|AFT|PI|DPPI)\.(?P<ext>xml|XML)"
)
PADRAO_CPLC_DATA = re.compile(
    r"(?P<nif>[0-9]{9})(?P<ano>[0-9]{4})(?P<mes>[0-9]{2})(?P<dia>[0-9]{2})CPLC\.(?P<ext>xml|XML)"
)

MOTIVO_PASTA = "Subpasta: a receção lê só o primeiro nível da pasta de entrada."
MOTIVO_EXTENSAO = "Extensão diferente de .xml ou .XML: não é um reporte."
MOTIVO_ANT = "Ficheiro com sufixo _ant: versão anterior, não é um reporte."
MOTIVO_RELATORIO = "Relatório do S3CP (_RELATORIO): não é um reporte."
MOTIVO_NOME = "O nome não cumpre o formato oficial (NIF, ano, período, periodicidade e tipo)."


@dataclass(frozen=True)
class IdentificacaoNome:
    nome: str
    nif: str
    ano: int
    periodo: str
    periodicidade: str
    tipo: str
    forma_cplc_data: bool  # NIF+AAAA+MM+DD+CPLC; então periodo="000" e periodicidade="A" (F1-D4)
    mes: str | None
    dia: str | None


@dataclass(frozen=True)
class Ignorado:
    nome: str
    motivo: str


def identificar(nome: str) -> IdentificacaoNome | Ignorado:
    """Devolve a identificação do reporte ou o motivo de o nome ser ignorado."""
    ponto = nome.rfind(".")
    extensao = nome[ponto + 1:] if ponto >= 0 else ""
    if extensao not in ("xml", "XML"):
        return Ignorado(nome, MOTIVO_EXTENSAO)
    base = nome[:ponto]
    if base.endswith("_ant"):
        return Ignorado(nome, MOTIVO_ANT)
    if "_RELATORIO" in nome:
        return Ignorado(nome, MOTIVO_RELATORIO)

    m = PADRAO.fullmatch(nome)
    if m:
        return IdentificacaoNome(
            nome=nome,
            nif=m["nif"],
            ano=int(m["ano"]),
            periodo=m["periodo"],
            periodicidade=m["periodicidade"],
            tipo=m["tipo"],
            forma_cplc_data=False,
            mes=None,
            dia=None,
        )
    m = PADRAO_CPLC_DATA.fullmatch(nome)
    if m:
        return IdentificacaoNome(
            nome=nome,
            nif=m["nif"],
            ano=int(m["ano"]),
            periodo="000",
            periodicidade="A",
            tipo="CPLC",
            forma_cplc_data=True,
            mes=m["mes"],
            dia=m["dia"],
        )
    return Ignorado(nome, MOTIVO_NOME)
