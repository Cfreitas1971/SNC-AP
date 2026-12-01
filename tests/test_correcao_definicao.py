"""F4a, lote 1a (7.2): a definição dos formulários de correção e o carregador."""
import copy
import re

import pytest
import yaml
from lxml import etree

from conftest import RAIZ
from app.correcao.definicao import carregar_formularios, carregar_formularios_de_bytes
from app.normas.perfis import PERFIS

NT2017 = PERFIS["NT2017"]
NT2026 = PERFIS["NT2026"]
XS = "{http://www.w3.org/2001/XMLSchema}"


def _bruto() -> dict:
    return yaml.safe_load((NT2017.pasta / NT2017.formularios).read_bytes())


def _dtas():
    return carregar_formularios(NT2017)["DTAS"]


# 1 ----------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_o_ficheiro_do_perfil_carrega_com_o_dtas_do_layout():
    formularios = carregar_formularios(NT2017)
    assert list(formularios) == ["DTAS", "DDORC", "DFC"]
    f = formularios["DTAS"]
    assert f.tabela == "NT2017n1_RubricasDTAS.xml"
    assert [c.id for c in f.colunas] == ["A", "B", "1", "2", "3", "4", "D", "E", "F", "G", "H"]
    assert [c.id for c in f.colunas if c.editavel] == ["A", "B", "1", "2", "3", "4", "D"]
    assert [c.id for c in f.colunas if not c.editavel] == ["E", "F", "G", "H"]
    # fórmulas do layout, escritas à mão
    assert f.coluna("E").formula == ((1, "2"), (1, "3"), (1, "4"), (-1, "D"))
    assert f.coluna("F").formula == ((1, "A"), (1, "1"), (1, "2"), (1, "3"), (1, "4"))
    assert f.coluna("G").formula == ((1, "B"),)
    assert f.coluna("H").formula == ((1, "F"), (1, "G"))
    # a ordem do layout
    codigos = [l.macro or l.agregadora or l.rubrica or l.texto or "SOMA" for l in f.linhas]
    assert codigos == [
        "DTAS1", "DTAS11", "DTAS111", "DTAS112", "Segurança Social das quais:", "DTAS12", "DTAS121", "DTAS122",
        "DTAS13", "DTAS131", "DTAS132", "DTAS133", "DTAS14", "DTAS15", "DTAS16", "DTAS17", "DTAS171", "DTAS172",
        "DTAS18", "DTAS19", "DTAS2", "DTAS21", "DTAS22", "DTAS221", "DTAS222", "DTAS23", "DTAS24", "DTAS25", "SOMA",
    ]
    assert len(f.linhas) == 29
    por_tipo = {t: sum(1 for l in f.linhas if l.tipo == t) for t in {l.tipo for l in f.linhas}}
    assert por_tipo == {"macro": 2, "agregadora": 5, "rubrica": 11, "agregadora_rubrica": 9, "titulo": 1, "soma": 1}
    assert sum(1 for l in f.linhas if l.rubrica) == 20
    assert f.regras_tempo_real == ("DTAS-001", "DTAS-002", "DTAS-005")
    assert f.regras_cruzadas == ("DTAS-003", "DTAS-004")


# 2 ----------------------------------------------------------------------------------------------------------


def _filhos(elemento: etree._Element) -> list[etree._Element]:
    return elemento.findall(f"{XS}complexType/{XS}sequence/{XS}element")


def _no_xsd(raiz: etree._Element, caminho: str) -> etree._Element:
    atual = raiz.find(f"{XS}element")
    for nome in caminho.split("/"):
        atual = next(e for e in _filhos(atual) if e.get("name") == nome)
    return atual


def test_nomes_dos_blocos_e_das_colunas_existem_no_xsd_de_trabalho():
    f = _dtas()
    xsd = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo["DTAS"])).getroot()
    por_bloco = {}
    for bloco, definicao in f.blocos():
        item = _no_xsd(xsd, definicao.caminho)  # o caminho existe, pelos nomes certos
        nomes = {e.get("name"): e.get("type") for e in _filhos(item)}
        assert definicao.chave in nomes, (bloco, definicao.chave)
        por_bloco[bloco] = nomes
        usados = {c.registo if bloco == "registos" else c.resumo for c in f.colunas}
        assert usados <= set(nomes), (bloco, usados - set(nomes))
        # nenhum campo de valor fica fora do formulário
        decimais = {n for n, t in nomes.items() if t == "DecimalS3CP"}
        assert decimais == usados, (bloco, decimais ^ usados)
    assert set(por_bloco) == {"registos", "agregadoras", "macros"}


# 3 ----------------------------------------------------------------------------------------------------------


def test_regras_em_tempo_real_e_cruzadas_cumprem_o_catalogo():
    from app.normas.catalogo import carregar_catalogo

    catalogo = carregar_catalogo(NT2017)
    f = _dtas()
    for codigo in f.regras_tempo_real:
        r = catalogo.por_codigo[codigo]
        assert r.ficheiro == "DTAS" and r.implementacao == "nivel_3", codigo
    for codigo in f.regras_cruzadas:
        r = catalogo.por_codigo[codigo]
        assert r.ficheiro == "DTAS" and r.implementacao == "nao", codigo


# 4 ----------------------------------------------------------------------------------------------------------


def _mut_chave_desconhecida(b):
    b["formularios"]["DTAS"]["extra"] = 1


def _mut_coluna_repetida(b):
    cs = b["formularios"]["DTAS"]["colunas"]
    cs.append(copy.deepcopy(cs[0]))


def _mut_formula_mal_escrita(b):
    b["formularios"]["DTAS"]["colunas"][-1]["formula"] = "[F] +"


def _mut_formula_id_inexistente(b):
    b["formularios"]["DTAS"]["colunas"][-1]["formula"] = "[F] + [Z]"


def _mut_formula_com_calculada_posterior(b):
    # [E] passa a usar [F], que só vem depois na lista
    b["formularios"]["DTAS"]["colunas"][7]["formula"] = "[F]"


def _mut_linha_com_duas_formas(b):
    b["formularios"]["DTAS"]["linhas"][2]["titulo"] = "x"


def _mut_rubrica_em_falta(b):
    linha = next(l for l in b["formularios"]["DTAS"]["linhas"] if l.get("rubrica") == "DTAS251")
    del linha["rubrica"]  # fica só a agregadora: a rubrica da tabela não está em nenhuma linha


def _mut_rubrica_repetida(b):
    b["formularios"]["DTAS"]["linhas"].append({"rubrica": "DTAS111"})


def _mut_agregadora_com_varios_elementos(b):
    linhas = b["formularios"]["DTAS"]["linhas"]
    linhas.remove(next(l for l in linhas if l == {"agregadora": "DTAS11"}))
    linha = next(l for l in linhas if l.get("rubrica") == "DTAS111")
    linha["agregadora"] = "DTAS11"


def _mut_tabela_fora_do_perfil(b):
    b["formularios"]["DTAS"]["tabela"] = "NT2017n1_RubricasXPTO.xml"


def _mut_regra_inexistente(b):
    b["formularios"]["DTAS"]["regras_tempo_real"].append("DTAS-999")


def _mut_regra_de_outro_tipo(b):
    b["formularios"]["DTAS"]["regras_tempo_real"].append("DAPL-001")


def _mut_regra_tempo_real_nao_implementada(b):
    b["formularios"]["DTAS"]["regras_tempo_real"].append("DTAS-003")


def _mut_regra_cruzada_implementada(b):
    b["formularios"]["DTAS"]["regras_cruzadas"].append("DTAS-001")


def _mut_tipo_desconhecido(b):
    b["formularios"]["XPTO"] = b["formularios"].pop("DTAS")


def _mut_falta_chave_obrigatoria(b):
    del b["formularios"]["DTAS"]["layout"]


def _mut_macros_em_falta_no_bloco(b):
    b["formularios"]["DTAS"]["blocos"]["macros"] = None


def _mut_aprovacao_vazia(b):
    b["formularios"]["DTAS"]["aprovacao"] = "   "


def _ddorc(b) -> dict:
    return b["formularios"]["DDORC"]


def _mut_editaveis_bloco_desconhecido(b):
    _ddorc(b)["editaveis"][0]["bloco"] = "macros"


def _mut_editaveis_codigo_inexistente(b):
    _ddorc(b)["editaveis"][0]["linhas"].append("R99")


def _mut_editaveis_coluna_inexistente(b):
    _ddorc(b)["editaveis"][0]["colunas"] = ["N2"]


def _mut_editaveis_coluna_com_formula(b):
    for coluna in _ddorc(b)["colunas"]:
        if coluna["id"] == "TOTAL":
            coluna["formula"] = "[RP] + [RG] + [UE] + [EMPR] + [FA]"
    _ddorc(b)["editaveis"][0]["colunas"] = ["N1", "TOTAL"]


def _mut_editaveis_agregadora_com_formula(b):
    _ddorc(b)["editaveis"].append({"bloco": "agregadoras", "linhas": ["RA01"], "colunas": ["N1"]})


def _mut_editaveis_celula_repetida(b):
    _ddorc(b)["editaveis"][0]["linhas"].append("R6")


def _mut_editaveis_vazio(b):
    _ddorc(b)["editaveis"] = []


def _mut_linha_de_macro_sem_bloco_macros(b):
    _ddorc(b)["linhas"].append({"macro": "R"})


def _mut_regra_cruzada_de_outro_ficheiro_sem_cruza_com(b):
    _ddorc(b)["regras_cruzadas"].append("DFC-003")


def _dfc(b) -> dict:
    return b["formularios"]["DFC"]


def _mut_espelho_com_rubrica_fora_da_tabela(b):
    _dfc(b)["blocos"]["espelho"]["rubricas"].append("DFC99")


def _mut_espelho_com_rubrica_repetida(b):
    _dfc(b)["blocos"]["espelho"]["rubricas"].append("DFC31")


def _mut_repete_sem_a_linha_da_rubrica(b):
    _dfc(b)["linhas"].append({"rubrica": "DFC99", "repete": True})


def _mut_repete_numa_linha_que_nao_e_de_rubrica(b):
    _dfc(b)["linhas"].append({"agregadora": "DFCX01", "repete": True})


def _mut_repete_duas_vezes(b):
    _dfc(b)["linhas"].append({"rubrica": "DFC31", "repete": True})


def _mut_editaveis_com_rubrica_do_espelho(b):
    _dfc(b)["editaveis"].append({"bloco": "registos", "linhas": ["DFC31"], "colunas": ["N"]})


def _mut_editaveis_com_agregadora_com_formula_no_dfc(b):
    _dfc(b)["editaveis"][0]["linhas"].append("DFCX07")


def _mut_macros_numa_tabela_sem_macros(b):
    _dfc(b)["blocos"]["macros"] = {"caminho": "Resumo/ResumoMacroRubrica", "chave": "MacroRubrica"}


@pytest.mark.parametrize(
    "mutacao, texto",
    [
        (_mut_aprovacao_vazia, "aprovacao"),
        (_mut_editaveis_bloco_desconhecido, "desconhecido"),
        (_mut_editaveis_codigo_inexistente, "R99"),
        (_mut_editaveis_coluna_inexistente, "N2"),
        (_mut_editaveis_coluna_com_formula, "tem fórmula"),
        (_mut_editaveis_agregadora_com_formula, "RA01"),
        (_mut_editaveis_celula_repetida, "repetida"),
        (_mut_editaveis_vazio, "editaveis"),
        (_mut_linha_de_macro_sem_bloco_macros, "macros"),
        (_mut_regra_cruzada_de_outro_ficheiro_sem_cruza_com, "DFC-003"),
        (_mut_espelho_com_rubrica_fora_da_tabela, "DFC99"),
        (_mut_espelho_com_rubrica_repetida, "mais de uma vez"),
        (_mut_repete_sem_a_linha_da_rubrica, "sem `repete`"),
        (_mut_repete_numa_linha_que_nao_e_de_rubrica, "não tem uma das formas"),
        (_mut_repete_duas_vezes, "duas vezes"),
        (_mut_editaveis_com_rubrica_do_espelho, "escrita nos dois blocos"),
        (_mut_editaveis_com_agregadora_com_formula_no_dfc, "DFCX07"),
        (_mut_macros_numa_tabela_sem_macros, "macros"),
        (_mut_chave_desconhecida, "chaves desconhecidas"),
        (_mut_falta_chave_obrigatoria, "faltam as chaves"),
        (_mut_coluna_repetida, "repetida"),
        (_mut_formula_mal_escrita, "mal escrita"),
        (_mut_formula_id_inexistente, "não existe"),
        (_mut_formula_com_calculada_posterior, "não vem antes"),
        (_mut_linha_com_duas_formas, "não tem uma das formas"),
        (_mut_rubrica_em_falta, "DTAS251"),
        (_mut_rubrica_repetida, "mais de uma vez"),
        (_mut_agregadora_com_varios_elementos, "só se admite"),
        (_mut_tabela_fora_do_perfil, "não está na lista de tabelas"),
        (_mut_regra_inexistente, "DTAS-999"),
        (_mut_regra_de_outro_tipo, "DAPL-001"),
        (_mut_regra_tempo_real_nao_implementada, "DTAS-003"),
        (_mut_regra_cruzada_implementada, "DTAS-001"),
        (_mut_tipo_desconhecido, "não é um tipo"),
        (_mut_macros_em_falta_no_bloco, "macros"),
    ],
)
def test_o_carregador_recusa(mutacao, texto):
    bruto = _bruto()
    mutacao(bruto)
    dados = yaml.safe_dump(bruto, allow_unicode=True).encode("utf-8")
    with pytest.raises(ValueError, match=re.escape(texto)):
        carregar_formularios_de_bytes(NT2017, dados)


def test_o_carregador_recusa_um_ficheiro_sem_a_chave_formularios():
    with pytest.raises(ValueError, match="formularios"):
        carregar_formularios_de_bytes(NT2017, b"outra: 1\n")


def test_o_ficheiro_do_perfil_recarregado_dos_bytes_e_igual():
    dados = (NT2017.pasta / NT2017.formularios).read_bytes()
    assert carregar_formularios_de_bytes(NT2017, dados) == carregar_formularios(NT2017)


# 5 ----------------------------------------------------------------------------------------------------------


def test_perfil_sem_formularios_devolve_none():
    assert NT2026.formularios is None
    assert carregar_formularios(NT2026) is None


# 6 ----------------------------------------------------------------------------------------------------------


# 39 ---------------------------------------------------------------------------------------------------------


def test_so_o_dtas_aprovado_tem_a_chave_aprovacao():
    formularios = carregar_formularios(NT2017)
    assert "2026-11-30" in formularios["DTAS"].aprovacao and "(011)" in formularios["DTAS"].aprovacao
    assert all(f.aprovacao is None for t, f in formularios.items() if t != "DTAS")


# 40 ---------------------------------------------------------------------------------------------------------

DDORC_RECEBIMENTOS = (
    "RA01 RI01 RI02 RI04 RI03 RA02 R1 R1.1 R1.2 R2 R3 R4 R5 R5.1 R5.1.1 R5.1.1.1 R5.1.1.2 R5.1.1.3 R5.1.1.4 "
    "R5.1.1.5 R5.1.2 R5.1.3 R5.2 R6 R7 RA03 R8 R9 R9.1 R9.1.1 R9.1.1.1 R9.1.1.2 R9.1.1.3 R9.1.1.4 R9.1.1.5 R9.1.2 "
    "R9.1.3 R9.2 R10 R11 RA04 RA05 R12 R13 RA06 ROT1"
).split()
DDORC_PAGAMENTOS = (
    "DA01 D1 D1.1 D1.2 D1.3 D2 D3 D4 D4.1 D4.1.1 D4.1.1.1 D4.1.1.2 D4.1.1.3 D4.1.1.4 D4.1.1.5 D4.1.2 D4.1.3 D4.1.4 "
    "D4.2 D5 DA02 D6 D7 D7.1 D7.1.1 D7.1.1.1 D7.1.1.2 D7.1.1.3 D7.1.1.4 D7.1.1.5 D7.1.2 D7.1.3 D7.1.4 D7.2 D8 DA03 "
    "DA04 D9 D10 DA05 DOT1 DA06 DA07 DA08 DA09 DA10 DA11 DA12 DA13 DA14 DA15"
).split()


def _ddorc_form():
    return carregar_formularios(NT2017)["DDORC"]


def test_o_ddorc_do_layout_2_com_a_coluna_n1_editavel():
    from app.normas.tabelas import tabela_rubricas

    f = _ddorc_form()
    assert f.tabela == "NT2017n1_RubricasDDORC_2019.xml" and f.macros is None and f.espelho is None
    assert [c.id for c in f.colunas] == ["RP", "RG", "UE", "EMPR", "FA", "TOTAL", "N1"]
    assert all(c.formula is None for c in f.colunas)
    codigos = [l.texto or l.agregadora or l.rubrica for l in f.linhas]
    assert codigos == ["Recebimentos", *DDORC_RECEBIMENTOS, "Pagamentos", *DDORC_PAGAMENTOS]
    assert len(f.linhas) == 99
    por_tipo = {t: sum(1 for l in f.linhas if l.tipo == t) for t in {l.tipo for l in f.linhas}}
    assert por_tipo == {"titulo": 2, "agregadora": 21, "rubrica": 76}  # nenhuma macro (F4a-T16)
    rubricas = [c for c in DDORC_RECEBIMENTOS + DDORC_PAGAMENTOS if c[:2] not in ("RA", "DA")]
    agregadoras = [c for c in DDORC_RECEBIMENTOS + DDORC_PAGAMENTOS if c[:2] in ("RA", "DA")]
    assert len(rubricas) == 76 and len(agregadoras) == 21
    assert set(rubricas) == set(tabela_rubricas(NT2017, f.tabela).rubricas)  # são exatamente as 76 da tabela
    # editáveis: as 76 rubricas na coluna n-1; calculadas: as 21 agregadoras na coluna n-1; o resto, só de leitura
    assert set(f.editaveis) == {("registos", r, "N1") for r in rubricas} and len(f.editaveis) == 76
    assert set(f.calculadas) == {("agregadoras", a, "N1") for a in agregadoras} and len(f.calculadas) == 21
    assert len(f.so_leitura) == 582
    assert not any(c[2] == "N1" for c in f.so_leitura)
    assert {c[2] for c in f.so_leitura} == {"RP", "RG", "UE", "EMPR", "FA", "TOTAL"}
    assert {("registos", r, "RG") for r in ("RI01", "RI02", "RI03", "RI04")} <= set(f.so_leitura)
    assert f.regras_tempo_real == tuple(f"DDORC-0{n:02d}" for n in (3, 4, 5, 6, 7, 8, 9, 10, 12))
    assert f.regras_cruzadas == ("DDORC-001", "DDORC-002", "DDORC-011", "DFC-001", "DFC-002")


# 41 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_o_dtas_nao_mudou_140_editaveis_e_nenhuma_so_de_leitura():
    f = _dtas()
    assert len(f.editaveis) == 140 and len(f.calculadas) == 256 and f.so_leitura == ()
    assert set(f.editaveis) == {
        ("registos", l.rubrica, c) for l in f.linhas if l.rubrica for c in ("A", "B", "1", "2", "3", "4", "D")
    }


# 42 ---------------------------------------------------------------------------------------------------------


def test_nomes_dos_blocos_e_das_colunas_do_ddorc_existem_no_xsd_de_trabalho():
    f = _ddorc_form()
    xsd = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo["DDORC"])).getroot()
    for bloco, definicao in f.blocos():
        item = _no_xsd(xsd, definicao.caminho)
        nomes = {e.get("name"): e.get("type") for e in _filhos(item)}
        assert definicao.chave in nomes, (bloco, definicao.chave)
        usados = {c.registo if bloco == "registos" else c.resumo for c in f.colunas}
        assert usados <= set(nomes), (bloco, usados - set(nomes))
        decimais = {n for n, t in nomes.items() if t == "DecimalS3CP"}
        assert decimais == usados, (bloco, decimais ^ usados)
    assert [b for b, _ in f.blocos()] == ["registos", "agregadoras"]


# 43 ---------------------------------------------------------------------------------------------------------


def test_regras_do_ddorc_cumprem_o_catalogo_com_as_cruzadas_de_outro_ficheiro():
    from app.normas.catalogo import carregar_catalogo

    catalogo = carregar_catalogo(NT2017)
    f = _ddorc_form()
    for codigo in f.regras_tempo_real:
        r = catalogo.por_codigo[codigo]
        assert r.ficheiro == "DDORC" and r.implementacao == "nivel_3", codigo
    for codigo in f.regras_cruzadas:
        r = catalogo.por_codigo[codigo]
        assert r.implementacao == "nao" and (r.ficheiro == "DDORC" or r.cruza_com == "DDORC"), codigo
    assert {catalogo.por_codigo[c].ficheiro for c in f.regras_cruzadas} == {"DDORC", "DFC"}


# 58 ---------------------------------------------------------------------------------------------------------

DFC_LINHAS = [
    "T:Fluxos de caixa das atividades operacionais",
    "DFC01", "DFC02", "DFC37", "DFC03", "DFC04", "DFC05", "DFC38", "DFC39", "DFC40", "DFCX01", "DFC41", "DFC06", "DFCX02",
    "T:Fluxos de caixa das atividades de investimento",
    *[f"DFC{n:02d}" for n in range(7, 21)], "DFCX03",
    "T:Fluxos de caixa das atividades de financiamento",
    *[f"DFC{n:02d}" for n in range(21, 31)], "DFCX04", "DFCX05", "DFCX06", "R:DFC31", "R:DFC34",
    "T:Conciliação entre caixa e seus equivalentes e saldo de gerência",
    "DFC31", "DFC32", "DFC42", "DFC33", "DFCX07", "DFCX08", "DFCX09",
    "DFC34", "DFC35", "DFC43", "DFC36", "DFCX10", "DFCX11", "DFCX12",
]


def _dfc_form():
    return carregar_formularios(NT2017)["DFC"]


def test_o_dfc_do_layout_9_com_so_dfcx08_e_dfcx09_na_coluna_n1_editaveis():
    from app.normas.tabelas import tabela_rubricas

    f = _dfc_form()
    assert f.tabela == "NT2017n1_RubricasDFC_2019.xml" and f.macros is None
    assert [c.id for c in f.colunas] == ["N", "N1"] and all(c.formula is None for c in f.colunas)
    codigos = [
        f"T:{l.texto}" if l.tipo == "titulo" else f"R:{l.rubrica}" if l.tipo == "rubrica_repetida"
        else l.agregadora or l.rubrica
        for l in f.linhas
    ]
    assert codigos == DFC_LINHAS and len(f.linhas) == 61
    por_tipo = {t: sum(1 for l in f.linhas if l.tipo == t) for t in {l.tipo for l in f.linhas}}
    assert por_tipo == {"titulo": 4, "agregadora": 12, "rubrica": 43, "rubrica_repetida": 2}
    tabela = tabela_rubricas(NT2017, f.tabela)
    assert sum(1 for l in f.linhas if l.tipo == "rubrica") == len(tabela.rubricas) == 43
    assert f.editaveis == (("agregadoras", "DFCX08", "N1"), ("agregadoras", "DFCX09", "N1")) and f.calculadas == ()
    assert len(f.so_leitura) == (43 + 12) * 2 - 2
    assert f.espelho is not None and f.espelho.rubricas == (
        "DFC31", "DFC32", "DFC42", "DFC33", "DFC34", "DFC35", "DFC43", "DFC36"
    )
    assert f.espelho.caminho == "RegistosConciliacao/Conciliacao" and f.espelho.chave == "Rubrica"
    assert f.regras_tempo_real == ("DFC-004",) and f.regras_cruzadas == ("DFC-001", "DFC-002", "DFC-003")
    # a escrita nos dois blocos não se faz: nenhuma rubrica do espelho é editável
    assert not any(c[1] in f.espelho.rubricas for c in f.editaveis)


def test_nomes_dos_blocos_das_colunas_e_do_espelho_do_dfc_existem_no_xsd_de_trabalho():
    f = _dfc_form()
    xsd = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo["DFC"])).getroot()
    usados = {"registos": {c.registo for c in f.colunas}, "agregadoras": {c.resumo for c in f.colunas}}
    usados["espelho"] = usados["registos"]
    blocos = [*f.blocos(), ("espelho", f.espelho)]
    for bloco, definicao in blocos:
        item = _no_xsd(xsd, definicao.caminho)
        nomes = {e.get("name"): e.get("type") for e in _filhos(item)}
        assert definicao.chave in nomes, (bloco, definicao.chave)
        assert usados[bloco] <= set(nomes), (bloco, usados[bloco] - set(nomes))
        assert {n for n, t in nomes.items() if t == "DecimalS3CP"} == usados[bloco], bloco


def test_o_pacote_nao_conhece_perfis_nem_anos():
    pasta = RAIZ / "app" / "correcao"
    ficheiros = sorted(pasta.glob("*.py"))
    assert {p.name for p in ficheiros} >= {"definicao.py", "grelha.py", "xml.py", "gravacao.py"}
    for caminho in ficheiros:
        texto = caminho.read_text(encoding="utf-8")
        for proibido in ("NT2017", "NT2026", "2026", "2027"):
            assert proibido not in texto, (caminho.name, proibido)
        assert not re.search(r"\bfloat\b", texto), caminho.name
