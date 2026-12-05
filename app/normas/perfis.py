"""Perfis de norma (T1.5; DT-12).

Cada perfil junta os XSD de trabalho, as tabelas fonte, as periodicidades e os períodos
de uma norma. A norma aplicável decide-se pelo `Ano` do cabeçalho; nenhum outro módulo
da aplicação compara anos com o início da NT 2026.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

PASTA_NORMAS = Path(__file__).resolve().parent

TIPOS: tuple[str, ...] = (
    "CPLC", "BA", "DDORC", "DOREC", "DODES", "DTAS", "BLC", "DR", "DAPL", "DFC",
    "EC", "AI", "AFT", "PI", "DPPI",
)
ANO_INICIO_NT2026 = 2027


def _periodos(*intervalos: tuple[int, int] | int) -> frozenset[str]:
    saida: set[str] = set()
    for item in intervalos:
        if isinstance(item, int):
            saida.add(f"{item:03d}")
        else:
            saida.update(f"{n:03d}" for n in range(item[0], item[1] + 1))
    return frozenset(saida)


def _periodicidades() -> dict[str, str]:
    saida = {tipo: "M" for tipo in TIPOS}
    for tipo in ("AI", "AFT", "PI"):
        saida[tipo] = "T"
    saida["CPLC"] = "A"
    return saida


@dataclass(frozen=True)
class Perfil:
    codigo: str
    pasta_origem: str
    pasta: Path
    xsd_por_tipo: Mapping[str, str]
    xsd_tipos_dados: tuple[str, str]
    tabelas: tuple[str, ...]
    tabela_periodo: str
    periodicidade_por_tipo: Mapping[str, str]
    periodos_obrigatorios: Mapping[str, frozenset[str]]
    periodos_facultativos: Mapping[str, frozenset[str]]
    dia_prazo: int
    # Prazo ao fim de semana: prorroga-se para o dia útil seguinte (NT2017, resposta à P-35) ou só se assinala
    # (NT2026, MEGA_PROMPT §8.7, P-36). Cálculo em `app/normas/prazos.py` (F5-T14).
    prorroga_fim_de_semana: bool
    catalogo: str | None = None  # nome do catálogo de regras em `pasta`; None enquanto não existe (NT2026 até E4)
    formularios: str | None = None  # nome do ficheiro dos formulários de correção em `pasta`; None enquanto não existe

    @property
    def pasta_xsd(self) -> Path:
        return self.pasta / "xsd_trabalho"

    @property
    def pasta_tabelas(self) -> Path:
        return self.pasta / "tabelas"


# --- NT2017 -----------------------------------------------------------------------------

_XSD_2017_MINUSCULAS = {"BA", "CPLC", "DTAS"}  # as extensões não são uniformes em 2017

_XSD_NT2017 = {
    tipo: f"NT2017n1_01_{tipo}.{'xsd' if tipo in _XSD_2017_MINUSCULAS else 'XSD'}"
    for tipo in TIPOS
}

_TABELAS_NT2017 = (
    "NT2017n1_RubricasAFT.xml",
    "NT2017n1_RubricasAI.xml",
    "NT2017n1_RubricasBA.xml",
    "NT2017n1_RubricasDTAS.xml",
    "NT2017n1_RubricasPI.xml",
    "NT2017n1_RubricasBLC_2019.xml",
    "NT2017n1_RubricasDAPL_2019.xml",
    "NT2017n1_RubricasDDORC_2019.xml",
    "NT2017n1_RubricasDFC_2019.xml",
    "NT2017n1_RubricasDPPI_2019.xml",
    "NT2017n1_RubricasEC_2019.xml",
    "NT2017n1_RubricasDR_Desde2022.xml",
    "NT2017n1_RubricasContasBLC_Desde2022.xml",
    "NT2017n1_RubricasContasDR_2019.xml",
    "NT2017n1_PlanoContasCentral_Desde2022.xml",
    "NT2017n1_Periodo.xml",
    "NT2017n1_Periodicidade.xml",
    "NT2017n1_TiposFicheiros.xml",
    "NT2017n1_PlanosContas.xml",
    "NT2017n1_TipoReceitaDespesa.xml",
    "NT2017n1_TiposContasCPLC.xml",
    "NT2017n1_GruposFontesFinanciamento.xml",
)


def _periodos_nt2017() -> tuple[dict[str, frozenset[str]], dict[str, frozenset[str]]]:
    obrigatorios: dict[str, frozenset[str]] = {}
    for tipo in TIPOS:
        if tipo == "CPLC":
            obrigatorios[tipo] = _periodos(0)
        elif tipo == "BA":
            obrigatorios[tipo] = _periodos((1, 14))
        elif tipo in ("AI", "AFT", "PI"):
            obrigatorios[tipo] = _periodos((1, 4), 14)
        else:
            obrigatorios[tipo] = _periodos((1, 12), 14)
    facultativos = {tipo: frozenset() for tipo in TIPOS}
    return obrigatorios, facultativos


# --- NT2026 -----------------------------------------------------------------------------

_XSD_NT2026 = {tipo: f"NT2026n1_01_{tipo}.XSD" for tipo in TIPOS}

_TABELAS_NT2026 = (
    "NT2026n1_GruposFontesFinanciamento_Desde2018.xml",
    "NT2026n1_Periodicidade_Desde2018.xml",
    "NT2026n1_Periodo_Desde2018.xml",
    "NT2026n1_PlanoContasCentral_Desde2022.xml",
    "NT2026n1_PlanosContas_Desde2018.xml",
    "NT2026n1_RubricasAFT_Desde2018.xml",
    "NT2026n1_RubricasAI_Desde2018.xml",
    "NT2026n1_RubricasBA_Desde2018.xml",
    "NT2026n1_RubricasBLC_Desde2019.xml",
    "NT2026n1_RubricasContasBLC_Desde2022.xml",
    "NT2026n1_RubricasContasDR_Desde2019.xml",
    "NT2026n1_RubricasDAPL_Desde2019.xml",
    "NT2026n1_RubricasDDORC_Desde 2019.xml",
    "NT2026n1_RubricasDFC_aPartirDe2027.xml",
    "NT2026n1_RubricasDPPI_Desde2019.xml",
    "NT2026n1_RubricasDR_Desde2022.xml",
    "NT2026n1_RubricasDTAS_Desde2018.xml",
    "NT2026n1_RubricasEC_Desde2019.xml",
    "NT2026n1_RubricasPI_Desde2018.xml",
    "NT2026n1_TipoReceitaDespesa_Desde2018.xml",
    "NT2026n1_TiposContasCPLC_Desde2018.xml",
    "NT2026n1_TiposFicheiros_Desde2018.xml",
)

_TRIMESTRAIS_2026 = ("BLC", "DR", "DAPL", "DFC")  # trimestrais mas mantêm o `M` no nome


def _periodos_nt2026() -> tuple[dict[str, frozenset[str]], dict[str, frozenset[str]]]:
    obrigatorios, _ = _periodos_nt2017()
    facultativos = {tipo: frozenset() for tipo in TIPOS}
    for tipo in _TRIMESTRAIS_2026:
        obrigatorios[tipo] = _periodos(3, 6, 9, 12, 14)
        facultativos[tipo] = _periodos(1, 2, 4, 5, 7, 8, 10, 11)
    return obrigatorios, facultativos


def _criar_perfis() -> dict[str, Perfil]:
    obrig17, facul17 = _periodos_nt2017()
    obrig26, facul26 = _periodos_nt2026()
    return {
        "NT2017": Perfil(
            codigo="NT2017",
            pasta_origem="dados/NT2017",
            pasta=PASTA_NORMAS / "nt2017",
            xsd_por_tipo=_XSD_NT2017,
            xsd_tipos_dados=("NT2017n1_01_TiposDadosS3CP.xsd", "NT2017n1_01_TiposDadosRubricas.xsd"),
            tabelas=_TABELAS_NT2017,
            tabela_periodo="NT2017n1_Periodo.xml",
            periodicidade_por_tipo=_periodicidades(),
            periodos_obrigatorios=obrig17,
            periodos_facultativos=facul17,
            dia_prazo=20,
            prorroga_fim_de_semana=True,
            catalogo="regras.yaml",
            formularios="formularios.yaml",
        ),
        "NT2026": Perfil(
            codigo="NT2026",
            pasta_origem="dados/NT2026",
            pasta=PASTA_NORMAS / "nt2026",
            xsd_por_tipo=_XSD_NT2026,
            xsd_tipos_dados=("NT2026n1_01_TiposDadosS3CP.XSD", "NT2026n1_01_TiposDadosRubricas.XSD"),
            tabelas=_TABELAS_NT2026,
            tabela_periodo="NT2026n1_Periodo_Desde2018.xml",
            periodicidade_por_tipo=_periodicidades(),
            periodos_obrigatorios=obrig26,
            periodos_facultativos=facul26,
            dia_prazo=15,
            prorroga_fim_de_semana=False,
        ),
    }


PERFIS: Mapping[str, Perfil] = _criar_perfis()


def perfil_para_ano(ano: int) -> Perfil:
    """Até 2026 aplica-se a NT2017; a partir de 2027, a NT2026."""
    return PERFIS["NT2017"] if ano < ANO_INICIO_NT2026 else PERFIS["NT2026"]
