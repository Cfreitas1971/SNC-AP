"""Cobertura das regras implementadas: cada uma tem um caso que passa e um que falha (PLANO 6.6)."""
from __future__ import annotations

import importlib
from collections import defaultdict
from pathlib import Path

from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS
from app.validacao.regras import REGISTOS
from casos import LOTE_1, LOTE_2A, LOTE_2B

NT2017 = PERFIS["NT2017"]
CATALOGO = carregar_catalogo(NT2017)
PASTA = Path(__file__).resolve().parent



def _todos_os_casos() -> list:
    casos = []
    for ficheiro in sorted(PASTA.glob("test_regras_*.py")):
        modulo = importlib.import_module(ficheiro.stem)
        casos.extend(getattr(modulo, "CASOS", []))
    return casos


CASOS = _todos_os_casos()


def _implementadas() -> set[str]:
    return {r.codigo for r in CATALOGO.regras if r.implementacao in ("nivel_1", "nivel_2", "nivel_3")}


def test_ha_modulos_de_casos():
    assert [f.name for f in PASTA.glob("test_regras_*.py")]
    assert CASOS


def test_codigos_nivel_3_do_catalogo_sao_as_chaves_do_registo():
    nivel_3 = {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_3"}
    assert nivel_3 == set(REGISTOS["NT2017"])


def test_cada_regra_implementada_tem_um_caso_que_passa_e_um_que_falha():
    por_codigo = defaultdict(set)
    for c in CASOS:
        por_codigo[c.codigo].add(c.esperado)
    for codigo in sorted(_implementadas()):
        assert por_codigo[codigo] == {"passa", "falha"}, (codigo, por_codigo[codigo])


def test_nenhum_caso_refere_regra_nao_implementada():
    implementadas = _implementadas()
    for c in CASOS:
        assert c.codigo in implementadas, c.codigo
        assert c.esperado in ("passa", "falha"), c


def test_as_19_do_lote_1_estao_implementadas():
    assert set(LOTE_1) <= {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_3"}
    assert len(LOTE_1) == 19


def test_cada_regra_consulta_so_a_tabela_do_catalogo(monkeypatch):
    """E-096 e E-103: cada regra implementada consulta as tabelas fonte que o catálogo lhe indica, e só essas
    (nenhuma, se o catálogo não indica). Apanha, por exemplo, a EC-003 a consultar a tabela do DPPI, que tem os mesmos
    códigos. Os leitores de tabelas são três, escritos aqui; um leitor novo faz falhar o teste até ser espiado."""
    import inspect

    import construtores
    from app.validacao.regras import nt2017, verificadores
    from casos import direto

    LEITORES = {"tabela_rubricas", "valores_tabela_pequena", "plano_contas_central"}
    em_verificadores = {
        n for n, o in vars(verificadores).items() if inspect.isfunction(o) and o.__module__ == "app.normas.tabelas"
    }
    assert em_verificadores == LEITORES
    assert not [n for n, o in vars(nt2017).items() if inspect.isfunction(o) and o.__module__ == "app.normas.tabelas"]

    consultadas: set[str] = set()
    tabela_rubricas_original = verificadores.tabela_rubricas
    valores_pequena_original = verificadores.valores_tabela_pequena
    plano_original = verificadores.plano_contas_central

    def espiar_rubricas(perfil, nome, *args, **kwargs):
        consultadas.add(nome)
        return tabela_rubricas_original(perfil, nome, *args, **kwargs)

    def espiar_pequena(perfil, nome, *args, **kwargs):
        consultadas.add(nome)
        return valores_pequena_original(perfil, nome, *args, **kwargs)

    def espiar_plano(perfil, nome, *args, **kwargs):
        consultadas.add(nome)
        return plano_original(perfil, nome, *args, **kwargs)

    monkeypatch.setattr(verificadores, "tabela_rubricas", espiar_rubricas)
    monkeypatch.setattr(verificadores, "valores_tabela_pequena", espiar_pequena)
    monkeypatch.setattr(verificadores, "plano_contas_central", espiar_plano)

    for codigo in sorted(REGISTOS["NT2017"]):
        regra = CATALOGO.por_codigo[codigo]
        tipo = "DTAS" if regra.ficheiro == "todos" else regra.ficheiro  # as VG correm sobre o DTAS
        consultadas.clear()
        direto(codigo, getattr(construtores, tipo.lower())("011"), tipo)
        esperadas = set(regra.tabela_fonte)
        assert consultadas == esperadas, (codigo, sorted(consultadas), sorted(esperadas))


def test_as_39_do_lote_2a_estao_implementadas():
    assert set(LOTE_2A) <= {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_3"}
    assert len(LOTE_2A) == 39 and not set(LOTE_1) & set(LOTE_2A)


def test_as_14_do_lote_2b_estao_implementadas_e_com_o_lote_1_e_o_2a_sao_todas():
    assert set(LOTE_2B) <= {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_3"}
    assert len(LOTE_2B) == 14 and not set(LOTE_2B) & (set(LOTE_1) | set(LOTE_2A))
    assert set(REGISTOS["NT2017"]) == set(LOTE_1) | set(LOTE_2A) | set(LOTE_2B)
