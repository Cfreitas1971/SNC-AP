"""T2.1-a: tabelas de rubricas (`TabelaRubricas`)."""
import dataclasses

import pytest

from app.normas.perfis import PERFIS
from app.normas.tabelas import tabela_rubricas

NT2017 = PERFIS["NT2017"]

CONTAGENS = {
    "NT2017n1_RubricasDDORC_2019.xml": (2, 21, 76),
    "NT2017n1_RubricasDFC_2019.xml": (0, 12, 43),
    "NT2017n1_RubricasDTAS.xml": (2, 14, 20),
    "NT2017n1_RubricasBLC_2019.xml": (4, 5, 56),
    "NT2017n1_RubricasDR_Desde2022.xml": (0, 4, 24),
    "NT2017n1_RubricasDAPL_2019.xml": (0, 0, 18),
}


@pytest.mark.parametrize("nome, esperado", sorted(CONTAGENS.items()))
def test_contagens_macros_agregadoras_rubricas(nome, esperado):
    t = tabela_rubricas(NT2017, nome)
    assert (len(t.macros), len(t.agregadoras), len(t.rubricas)) == esperado


def test_dfcx07_tem_dfc42():
    t = tabela_rubricas(NT2017, "NT2017n1_RubricasDFC_2019.xml")
    assert "DFC42" in [e.codigo for e in t.agregadoras["DFCX07"].elementos]


def test_ra01_tem_ri04_com_sinal_menos():
    t = tabela_rubricas(NT2017, "NT2017n1_RubricasDDORC_2019.xml")
    sinais = {e.codigo: e.sinal for e in t.agregadoras["RA01"].elementos}
    assert sinais["RI04"] == -1
    assert sinais["RI01"] == 1


def test_pl1p1_do_blc_tem_duas_macros():
    t = tabela_rubricas(NT2017, "NT2017n1_RubricasBLC_2019.xml")
    elementos = t.macros["PL1P1"].elementos
    assert [(e.tipo, e.codigo) for e in elementos] == [("MacroRubrica", "P1"), ("MacroRubrica", "PL1")]


def test_rubricas_pela_ordem_do_ficheiro_com_designacao_e_obrigatorio():
    t = tabela_rubricas(NT2017, "NT2017n1_RubricasDTAS.xml")
    codigos = list(t.rubricas)
    assert codigos[0] == "DTAS111"
    designacao, obrigatorio = t.rubricas["DTAS111"]
    assert designacao and isinstance(obrigatorio, bool)


def _perfil_de_teste(pasta, xml: str):
    tabelas = pasta / "tabelas"
    tabelas.mkdir()
    (tabelas / "T.xml").write_bytes(xml.encode("utf-8"))
    return dataclasses.replace(NT2017, codigo="TESTE", pasta=pasta, tabelas=("T.xml",))


_MODELO = (
    '<?xml version="1.0" encoding="UTF-8"?><TabelaRubricas><RubricasAgregadoras><RubricaAgregadora>'
    "<Codigo>A1</Codigo><Designacao>Agregadora sintética</Designacao><Obrigatorio>true</Obrigatorio>"
    "<ResumoDaFuncao>=R1</ResumoDaFuncao><Funcao><Elemento><Tipo>Rubrica</Tipo><Sinal>{sinal}</Sinal>"
    "<Codigo>R1</Codigo><Obrigatorio>true</Obrigatorio></Elemento></Funcao></RubricaAgregadora>"
    "</RubricasAgregadoras><Rubricas><Rubrica><Rubrica>R1</Rubrica><Designacao>Rubrica sintética</Designacao>"
    "<Obrigatorio>true</Obrigatorio></Rubrica></Rubricas></TabelaRubricas>"
)


def test_sinal_com_espacos_da_mais_um(tmp_path):
    perfil = _perfil_de_teste(tmp_path, _MODELO.format(sinal=" + "))
    t = tabela_rubricas(perfil, "T.xml")
    assert t.agregadoras["A1"].elementos[0].sinal == 1


def test_sinal_invalido_levanta_value_error(tmp_path):
    perfil = dataclasses.replace(
        _perfil_de_teste(tmp_path, _MODELO.format(sinal="x")), codigo="TESTE_SINAL"
    )
    with pytest.raises(ValueError, match="Sinal"):
        tabela_rubricas(perfil, "T.xml")


def test_nome_fora_da_lista_do_perfil_levanta_value_error():
    with pytest.raises(ValueError):
        tabela_rubricas(NT2017, "NT2017n1_NaoExiste.xml")


# --- lote 2a: plano de contas central, períodos e tabelas pequenas ------------------------------------------------

from collections import Counter  # noqa: E402

from app.normas.tabelas import plano_contas_central, tabela_periodos, valores_tabela_pequena  # noqa: E402


def test_plano_de_contas_central_1702_contas_425_agregadoras_1277_movimento():
    plano = plano_contas_central(NT2017, "NT2017n1_PlanoContasCentral_Desde2022.xml")
    assert len(plano) == 1702
    assert Counter(plano.values()) == {"A": 425, "M": 1277}
    assert plano["01"] == "A" and plano["01.1"] == "M" and plano["07.9.1"] == "M"
    assert list(plano)[:2] == ["01", "01.1"]  # pela ordem do ficheiro


def test_tabela_de_periodos_439():
    periodos = tabela_periodos(NT2017)
    assert len(periodos) == 439
    assert Counter(p for _, p in periodos) == {"A": 1, "M": 14, "T": 5, "S": 53, "D": 366}
    assert ("000", "A") in periodos and ("014", "M") in periodos and ("014", "T") in periodos


def test_tabela_de_periodos_recusa_digitos_nao_ascii(tmp_path, monkeypatch):
    """E-144: um período com dígitos árabe-índicos não entra na tabela de períodos (nem na cache)."""
    from app.normas import tabelas

    pasta = tmp_path / "tabelas"
    pasta.mkdir()
    (pasta / NT2017.tabela_periodo).write_bytes(
        "<Periodicidades><Periodos><Periodo>\u0660\u0661\u0661</Periodo><Periodicidade>M</Periodicidade></Periodos>"
        "</Periodicidades>".encode("utf-8")
    )
    falso = dataclasses.replace(NT2017, codigo="TESTE-PERIODOS", pasta=tmp_path)
    monkeypatch.setattr(tabelas, "_CACHE_PERIODOS", {})
    with pytest.raises(ValueError, match="Período inválido"):
        tabela_periodos(falso)
    assert tabelas._CACHE_PERIODOS == {}
    monkeypatch.undo()
    assert len(tabela_periodos(NT2017)) == 439  # a cache real não guardou nada do falso


def test_tabelas_pequenas():
    assert valores_tabela_pequena(NT2017, "NT2017n1_PlanosContas.xml") == {"SNC-AP", "IAS/IFRS"}
    assert valores_tabela_pequena(NT2017, "NT2017n1_TipoReceitaDespesa.xml") == {"1", "2"}
    # o ficheiro tem texto solto ("- ") entre os elementos e continua a ler-se (L5 2.6)
    assert valores_tabela_pequena(NT2017, "NT2017n1_TiposContasCPLC.xml") == {"A", "M"}


def test_tabela_pequena_desconhecida_ou_fora_do_perfil_levanta_valueerror():
    with pytest.raises(ValueError, match="não é uma das tabelas pequenas"):
        valores_tabela_pequena(NT2017, "NT2017n1_Periodicidade.xml")
    with pytest.raises(ValueError, match="não está na lista"):
        valores_tabela_pequena(NT2017, "NT2017n1_PlanosContas_Inexistente.xml")
    # o plano de contas central lê-se só por `plano_contas_central` (E-103)
    with pytest.raises(ValueError, match="não é uma das tabelas pequenas"):
        valores_tabela_pequena(NT2017, "NT2017n1_PlanoContasCentral_Desde2022.xml")
    with pytest.raises(ValueError, match="não está na lista"):
        plano_contas_central(NT2017, "NT2017n1_PlanoContasCentral_Inexistente.xml")


def test_o_plano_de_contas_nao_aceita_contas_repetidas(tmp_path):
    pasta = tmp_path / "tabelas"
    pasta.mkdir()
    nome = "NT2017n1_PlanoContasCentral_Desde2022.xml"
    (pasta / nome).write_bytes(
        b"<PlanoContasCentral><Registo><CodConta>01</CodConta><Descricao>x</Descricao><Tipo>A</Tipo></Registo>"
        b"<Registo><CodConta>01</CodConta><Descricao>x</Descricao><Tipo>M</Tipo></Registo></PlanoContasCentral>"
    )
    perfil = dataclasses.replace(NT2017, codigo="TESTE-PLANO", pasta=tmp_path)
    with pytest.raises(ValueError, match="repetida"):
        plano_contas_central(perfil, nome)
