"""F5, lote 4 (T5.4; F5-T14), teste 28: o cálculo do prazo (`app/normas/prazos.py`).

As datas de "feriado" usadas aqui são valores de teste, não feriados reais: a aplicação não traz feriados (D-57, P-37).
"""
from __future__ import annotations

import ast
import re
from datetime import date

import pytest

from app.normas.perfis import PERFIS
from app.normas.prazos import AVISO_FORA_DE_PRAZO, SEM_PRAZO, calcular_prazo, texto_data
from conftest import RAIZ


def test_perfis_dizem_se_prorrogam_ao_fim_de_semana():
    assert PERFIS["NT2017"].prorroga_fim_de_semana is True
    assert PERFIS["NT2026"].prorroga_fim_de_semana is False


def test_011_de_2026_vence_a_21_12_2026_com_o_motivo():
    prazo = calcular_prazo(2026, "011", "M")
    assert prazo.data == date(2026, 12, 21) and prazo.data_original == date(2026, 12, 20)
    assert prazo.motivo == "o dia 20 é domingo: prorrogado para o dia útil seguinte"
    assert prazo.assinalado == ()
    assert texto_data(prazo.data) == "21/12/2026 (segunda-feira)"


@pytest.mark.parametrize("periodo, periodicidade", [("012", "M"), ("004", "T")])
def test_012_e_t004_de_2026_vencem_a_20_01_2027(periodo, periodicidade):
    prazo = calcular_prazo(2026, periodo, periodicidade)
    assert prazo.data == prazo.data_original == date(2027, 1, 20)
    assert prazo.motivo is None and prazo.assinalado == ()


def test_trimestral_vence_no_mes_seguinte_ao_fim_do_trimestre():
    assert calcular_prazo(2026, "001", "T").data == date(2026, 4, 20)


def test_004_de_2027_vence_a_15_05_2027_sabado_sem_prorrogacao():
    prazo = calcular_prazo(2027, "004", "M")
    assert prazo.data == prazo.data_original == date(2027, 5, 15)
    assert prazo.motivo is None
    assert prazo.assinalado == ("o dia 15 é sábado: sem prorrogação (pressuposto da P-36)",)


def test_sabado_com_a_segunda_seguinte_feriado_vence_na_terca():
    """Sintético: 005 de 2026 vence a 20/06/2026, sábado; com 22/06/2026 na lista de teste, passa a terça 23/06."""
    assert date(2026, 6, 20).weekday() == 5
    prazo = calcular_prazo(2026, "005", "M", feriados=(date(2026, 6, 22),))
    assert prazo.data == date(2026, 6, 23)
    assert prazo.motivo.startswith("o dia 20 é sábado: prorrogado para o dia útil seguinte")
    assert "22/06/2026 (segunda-feira) é feriado na configuração" in prazo.motivo
    assert prazo.marca_feriados is None


def test_feriado_num_dia_de_semana_assinala_se_sem_mudar_a_data():
    """Pressuposto da P-37 (interpretação (a)): só o fim de semana prorroga."""
    prazo = calcular_prazo(2026, "012", "M", feriados=(date(2027, 1, 20),))
    assert prazo.data == date(2027, 1, 20) and prazo.motivo is None
    assert len(prazo.assinalado) == 1 and "feriado na configuração" in prazo.assinalado[0]


def test_sem_lista_para_o_ano_leva_a_marca():
    assert calcular_prazo(2026, "011", "M").marca_feriados == "feriados de 2026 não configurados: confirmar"
    assert calcular_prazo(2026, "012", "M").marca_feriados == "feriados de 2027 não configurados: confirmar"
    # lista doutro ano não conta
    assert calcular_prazo(2026, "011", "M", feriados=(date(2027, 1, 1),)).anos_sem_feriados == (2026,)
    assert calcular_prazo(2026, "011", "M", feriados=(date(2026, 1, 1),)).marca_feriados is None


@pytest.mark.parametrize(
    "ano, periodo, periodicidade",
    [(2026, "014", "M"), (2026, "013", "M"), (2026, "014", "T"), (2026, "000", "A"), (2027, "000", "A")],
)
def test_014_013_e_cplc_sem_prazo(ano, periodo, periodicidade):
    prazo = calcular_prazo(ano, periodo, periodicidade)
    assert prazo.data is None and prazo.sem_prazo == SEM_PRAZO == "sem prazo nas fontes lidas"
    assert not prazo.fora_de_prazo(date(2099, 1, 1))


def test_fora_de_prazo_so_depois_do_dia_do_prazo():
    prazo = calcular_prazo(2026, "011", "M")
    assert not prazo.fora_de_prazo(date(2026, 12, 21))
    assert prazo.fora_de_prazo(date(2026, 12, 22))
    assert "o S3CP pode rejeitar" in AVISO_FORA_DE_PRAZO and "VG-012" in AVISO_FORA_DE_PRAZO


@pytest.mark.parametrize("periodo, periodicidade", [("005", "T"), ("000", "M"), ("004", "X")])
def test_periodo_ou_periodicidade_sem_prazo_conhecido_recusa(periodo, periodicidade):
    with pytest.raises(ValueError):
        calcular_prazo(2026, periodo, periodicidade)


_DATA_EM_TEXTO = re.compile(r"\b[0-9]{4}-[0-9]{2}-[0-9]{2}\b|\b[0-3]?[0-9]/[01]?[0-9]\b")
_NOMES_DE_DATA = {"date", "datetime"}


def _docstrings(arvore: ast.AST) -> set[int]:
    ids = set()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            primeiro = no.body[0]
            if isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Constant):
                ids.add(id(primeiro.value))
    return ids


def test_nenhum_literal_de_data_de_feriado_em_app():
    """Nenhuma data escrita no código de `app/`: nem `date(…)`/`datetime(…)` com números literais, nem texto com uma
    data (AAAA-MM-DD ou DD/MM) fora das docstrings. Os feriados só vêm da configuração."""
    achados = []
    for caminho in sorted((RAIZ / "app").rglob("*.py")):
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
        docstrings = _docstrings(arvore)
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call):
                nome = no.func.id if isinstance(no.func, ast.Name) else getattr(no.func, "attr", None)
                literais = [a for a in no.args if isinstance(a, ast.Constant) and isinstance(a.value, int)]
                if nome in _NOMES_DE_DATA and len(literais) >= 2:
                    achados.append(f"{caminho.relative_to(RAIZ)}:{no.lineno}: {nome}(…) com números literais")
            elif isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in docstrings:
                if _DATA_EM_TEXTO.search(no.value):
                    achados.append(f"{caminho.relative_to(RAIZ)}:{no.lineno}: {no.value[:60]!r}")
    assert not achados, "\n".join(achados)
