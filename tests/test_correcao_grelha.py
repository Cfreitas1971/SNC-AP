"""F4a, lote 1a (7.3): ler, recalcular, diferenças e entrada de valores. Os valores esperados escrevem-se à mão."""
import copy
from decimal import Decimal

import pytest
import yaml
from lxml import etree

import construtores as construtor
from app.correcao.definicao import carregar_formularios, carregar_formularios_de_bytes
from app.correcao.grelha import (
    EstruturaIncompativel,
    ErroEntrada,
    acrescentar_soma,
    aplicar_entradas,
    campo_xml,
    diferencas,
    editaveis,
    ler,
    ler_entrada,
    recalcular,
    valores_editaveis,
)
from app.normas.perfis import PERFIS

PERFIL = PERFIS["NT2017"]
FORM = carregar_formularios(PERFIL)["DTAS"]
D = Decimal


def _arvore(dados: bytes) -> etree._ElementTree:
    return etree.ElementTree(etree.fromstring(dados))


def _R(rubrica, coluna):
    return ("registos", rubrica, coluna)


def _A(agregadora, coluna):
    return ("agregadoras", agregadora, coluna)


def _M(macro, coluna):
    return ("macros", macro, coluna)


def _S(coluna):
    return ("soma", "SOMA", coluna)


def _partir(dados: bytes):
    valores = ler(FORM, PERFIL, _arvore(dados))
    return valores, valores_editaveis(FORM, valores)


# 7 ----------------------------------------------------------------------------------------------------------


def test_ficheiro_coerente_nao_tem_diferencas_ao_recalcular():
    dados = construtor.dtas(
        registos={"DTAS111": {
            "DividaVincendaCurtoPrazo": "10.00", "TotalDividaPorNaturezaDespesaCurtoPrazo": "10.00",
            "TotalDividaPorNaturezaDespesa": "10.00",
        }},
        agregadoras={"DTAS11": {
            "TotalDividaVincendaCurtoPrazo": "10.00", "TotalDividaPorNaturezaDespesaCurtoPrazo": "10.00",
            "TotalGeralDividaPorNaturezaDespesa": "10.00",
        }},
        macros={"DTAS1": {
            "TotalDividaVincendaCurtoPrazo": "10.00", "TotalDividaPorNaturezaDespesaCurtoPrazo": "10.00",
            "TotalGeralDividaPorNaturezaDespesa": "10.00",
        }},
    )
    valores, edit = _partir(dados)
    assert valores[_R("DTAS111", "A")] == D("10.00")
    assert len(valores) == (20 + 14 + 2) * 11
    assert diferencas(valores, recalcular(FORM, PERFIL, edit)) == []


def test_ler_devolve_as_celulas_pela_ordem_do_layout():
    valores, _ = _partir(construtor.dtas())
    primeiras = [c for c in valores][:3]
    assert [c[:2] for c in valores if c[2] == "A"][:6] == [
        ("macros", "DTAS1"), ("agregadoras", "DTAS11"), ("registos", "DTAS111"), ("registos", "DTAS112"),
        ("agregadoras", "DTAS12"), ("registos", "DTAS121"),
    ]
    assert primeiras == [("macros", "DTAS1", "A"), ("macros", "DTAS1", "B"), ("macros", "DTAS1", "1")]


# 8 ----------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_a_de_dtas111_propaga_se_a_f_e_h_e_aos_agregados_e_a_soma():
    valores, edit = _partir(construtor.dtas())
    edit[_R("DTAS111", "A")] = D("10.00")
    novos = recalcular(FORM, PERFIL, edit)
    esperado = {
        _R("DTAS111", "A"): (D("0.00"), D("10.00")),
        _R("DTAS111", "F"): (D("0.00"), D("10.00")),
        _R("DTAS111", "H"): (D("0.00"), D("10.00")),
        _A("DTAS11", "A"): (D("0.00"), D("10.00")),
        _A("DTAS11", "F"): (D("0.00"), D("10.00")),
        _A("DTAS11", "H"): (D("0.00"), D("10.00")),
        _M("DTAS1", "A"): (D("0.00"), D("10.00")),
        _M("DTAS1", "F"): (D("0.00"), D("10.00")),
        _M("DTAS1", "H"): (D("0.00"), D("10.00")),
    }
    assert {c: (a, d) for c, a, d in diferencas(valores, novos)} == esperado
    # a Soma (só de apresentação): [A], [F] e [H] a 10.00; as outras colunas a zero
    assert novos[_S("A")] == novos[_S("F")] == novos[_S("H")] == D("10.00")
    assert all(novos[_S(c)] == D("0.00") for c in ("B", "1", "2", "3", "4", "D", "E", "G"))
    # [B], [E], [G] e o resto não mudam
    assert novos[_R("DTAS111", "B")] == novos[_R("DTAS111", "E")] == novos[_R("DTAS111", "G")] == D("0.00")
    assert novos[_A("DTAS12", "A")] == D("0.00") and novos[_M("DTAS2", "H")] == D("0.00")


# 8a (E-125) --------------------------------------------------------------------------------------------------


def test_cada_elemento_das_formulas_da_tabela_entra_com_o_seu_sinal():
    """O [A] das 20 rubricas em potências de 2 distintas: um sinal trocado em qualquer elemento de qualquer fórmula
    muda a soma. Valores escritos à mão (docs/planos/E-124_correcao.md 3.2). Só a coluna [A]: não depende da P-40."""
    potencias = {
        "DTAS111": 1, "DTAS112": 2, "DTAS121": 4, "DTAS122": 8, "DTAS131": 16, "DTAS132": 32, "DTAS133": 64,
        "DTAS141": 128, "DTAS151": 256, "DTAS161": 512, "DTAS171": 1024, "DTAS172": 2048, "DTAS181": 4096,
        "DTAS191": 8192, "DTAS211": 16384, "DTAS221": 32768, "DTAS222": 65536, "DTAS231": 131072,
        "DTAS241": 262144, "DTAS251": 524288,
    }
    agregadas = {
        "DTAS11": 3, "DTAS12": 12, "DTAS13": 112, "DTAS14": 128, "DTAS15": 256, "DTAS16": 512, "DTAS17": 3072,
        "DTAS18": 4096, "DTAS19": 8192, "DTAS21": 16384, "DTAS22": 98304, "DTAS23": 131072, "DTAS24": 262144,
        "DTAS25": 524288,
    }
    macros = {"DTAS1": 16383, "DTAS2": 1032192}
    _, edit = _partir(construtor.dtas())
    for rubrica, valor in potencias.items():
        edit[_R(rubrica, "A")] = D(valor)
    novos = recalcular(FORM, PERFIL, edit)
    assert {r: novos[_R(r, "A")] for r in potencias} == {r: D(v) for r, v in potencias.items()}
    assert {a: novos[_A(a, "A")] for a in agregadas} == {a: D(v) for a, v in agregadas.items()}
    assert {m: novos[_M(m, "A")] for m in macros} == {m: D(v) for m, v in macros.items()}
    assert novos[_S("A")] == D(1048575)


# 9 ----------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_e_calcula_se_na_linha_partilhada_da_agregadora_igual_a_rubrica():
    valores, edit = _partir(construtor.dtas())
    edit[_R("DTAS151", "2")] = D("5.00")
    edit[_R("DTAS151", "D")] = D("2.00")
    novos = recalcular(FORM, PERFIL, edit)
    esperado = {}
    for bloco, codigo in (("registos", "DTAS151"), ("agregadoras", "DTAS15"), ("macros", "DTAS1")):
        esperado[(bloco, codigo, "2")] = (D("0.00"), D("5.00"))
        esperado[(bloco, codigo, "D")] = (D("0.00"), D("2.00"))
        esperado[(bloco, codigo, "E")] = (D("0.00"), D("3.00"))
        esperado[(bloco, codigo, "F")] = (D("0.00"), D("5.00"))
        esperado[(bloco, codigo, "H")] = (D("0.00"), D("5.00"))
    assert {c: (a, d) for c, a, d in diferencas(valores, novos)} == esperado
    assert novos[_S("E")] == D("3.00") and novos[_S("F")] == novos[_S("H")] == D("5.00")


# 10 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_valor_negativo_que_o_xsd_aceita_propaga_se_sem_trocar_sinais():
    from app.validacao.xsd import validar_xsd

    dados = construtor.dtas(registos={"DTAS111": {"IntervalosAntiguidadeDividaVencidaMenor90Dias": "-1.00"}})
    assert validar_xsd(_arvore(dados), PERFIL, "DTAS") == []  # o XSD aceita o negativo
    valores, edit = _partir(construtor.dtas())
    edit[_R("DTAS111", "1")] = D("-1.00")
    novos = recalcular(FORM, PERFIL, edit)
    for celula in (_R("DTAS111", "1"), _R("DTAS111", "F"), _R("DTAS111", "H"), _A("DTAS11", "1"),
                   _A("DTAS11", "F"), _A("DTAS11", "H"), _M("DTAS1", "1"), _M("DTAS1", "F"), _M("DTAS1", "H"),
                   _S("1"), _S("F"), _S("H")):
        assert novos[celula] == D("-1.00"), celula
    assert novos[_R("DTAS111", "E")] == D("0.00")  # [E] = [2] + [3] + [4] - [D]: o [1] não entra


# 11 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "texto, esperado",
    [("1234,56", "1234.56"), (" 1234.56 ", "1234.56"), ("-3.5", "-3.50"), ("+7", "7.00"), ("0", "0.00"),
     ("-0,00", "0.00"), ("12", "12.00"), ("0,5", "0.50")],
)
def test_entrada_valida(texto, esperado):
    valor = ler_entrada(texto)
    assert valor == D(esperado) and f"{valor:.2f}" == esperado


@pytest.mark.parametrize(
    "texto", ["1.234", "1,234", "1e3", "abc", "", "   ", "1 000", "1.2.3", "1,2,3", "5.", ".5", "--1", "NaN", "1" * 50],
)
def test_entrada_invalida(texto):
    with pytest.raises(ErroEntrada):
        ler_entrada(texto)


def test_entrada_com_digitos_nao_ascii_e_recusada():
    """E-144: `\\d` e o `Decimal` aceitam dígitos Unicode; o formulário só aceita 0-9."""
    for texto in ("\u0661\u0662\u0663", "\uff11\uff12,\uff15\uff10", "1\u0662", "1,\u0665"):
        with pytest.raises(ErroEntrada):
            ler_entrada(texto)
    assert ler_entrada("123,45") == D("123.45")


def test_entrada_invalida_da_um_erro_por_celula_e_deixa_o_valor_atual():
    valores, edit = _partir(construtor.dtas())
    entradas = {_R("DTAS111", "A"): "1.234", _R("DTAS112", "A"): "2,50", _R("DTAS121", "B"): ""}
    novos, erros = aplicar_entradas(FORM, edit, entradas)
    assert set(erros) == {_R("DTAS111", "A"), _R("DTAS121", "B")}
    assert novos[_R("DTAS111", "A")] == D("0.00") and novos[_R("DTAS112", "A")] == D("2.50")


# 12 ---------------------------------------------------------------------------------------------------------


FORMULA_E = "[2] + [3] + [4] - [D]"
FORMULA_H = "[F] + [G]"


def _form_com(e_editavel: bool, h_editavel: bool):
    """O DTAS do perfil com [E] e [H] fixadas pelo teste (sem `formula` = editável), seja qual for o estado do YAML."""
    bruto = yaml.safe_load((PERFIL.pasta / PERFIL.formularios).read_bytes())
    for coluna in bruto["formularios"]["DTAS"]["colunas"]:
        for id_, formula, editavel in (("E", FORMULA_E, e_editavel), ("H", FORMULA_H, h_editavel)):
            if coluna["id"] == id_:
                if editavel:
                    coluna.pop("formula", None)
                else:
                    coluna["formula"] = formula
    return carregar_formularios_de_bytes(PERFIL, yaml.safe_dump(bruto, allow_unicode=True).encode("utf-8"))["DTAS"]


@pytest.mark.parametrize(
    "e_editavel, h_editavel, editaveis_ids, calculadas_ids, edicoes, esperado_e, esperado_h",
    [
        (True, False, ["A", "B", "1", "2", "3", "4", "D", "E"], ["F", "G", "H"], {"E": "7.00"}, "7.00", "0.00"),
        (False, True, ["A", "B", "1", "2", "3", "4", "D", "H"], ["E", "F", "G"], {"H": "99.00"}, "0.00", "99.00"),
        (True, True, ["A", "B", "1", "2", "3", "4", "D", "E", "H"], ["F", "G"], {"E": "7.00", "H": "99.00"},
         "7.00", "99.00"),
    ],
    ids=["E editavel", "H editavel", "E e H editaveis"],
)
def test_p40_por_dados_e_e_h_editaveis_sem_mudar_o_codigo(
    e_editavel, h_editavel, editaveis_ids, calculadas_ids, edicoes, esperado_e, esperado_h
):
    from app.correcao.xml import gerar
    from app.rececao.nomes import identificar
    from app.validacao.niveis import validar

    form = _form_com(e_editavel, h_editavel)
    assert [c.id for c in form.colunas if c.editavel] == editaveis_ids
    assert [c.id for c in form.colunas if not c.editavel] == calculadas_ids
    dados = construtor.dtas()
    valores = ler(form, PERFIL, _arvore(dados))
    edit = valores_editaveis(form, valores)
    for coluna, texto in edicoes.items():
        edit[_R("DTAS111", coluna)] = D(texto)
    novos = recalcular(form, PERFIL, edit)
    # a coluna editável fica como foi introduzida (não se recalcula) e propaga-se às agregadoras, à macro e à "Soma";
    # a que fica calculada dá 0.00
    for celula in (_R("DTAS111", "E"), _A("DTAS11", "E"), _M("DTAS1", "E"), _S("E")):
        assert novos[celula] == D(esperado_e), celula
    for celula in (_R("DTAS111", "H"), _A("DTAS11", "H"), _M("DTAS1", "H"), _S("H")):
        assert novos[celula] == D(esperado_h), celula
    # [F] e [G] continuam calculadas
    assert novos[_R("DTAS111", "F")] == D("0.00") and novos[_R("DTAS111", "G")] == D("0.00")
    # o XML gerado passa as DTAS-001 e DTAS-002 e não tem ocorrências de nível 1 ou 2
    xml = gerar(dados, form, valores, novos)
    relatorio = validar(xml, identificar(construtor.nome_do_ficheiro("DTAS")))
    resultado = {r.codigo: r.resultado for r in relatorio.resultados_regras}
    assert resultado["DTAS-001"] == "passou" and resultado["DTAS-002"] == "passou"
    assert not [o for o in relatorio.ocorrencias if o.nivel in (1, 2)]
    # com a definição do pressuposto (as duas fórmulas), um valor enviado para [E] é recusado (F4a-T2)
    pressuposto = _form_com(False, False)
    edit_pressuposto = valores_editaveis(pressuposto, ler(pressuposto, PERFIL, _arvore(dados)))
    _, erros = aplicar_entradas(pressuposto, edit_pressuposto, {_R("DTAS111", "E"): "7.00"})
    assert set(erros) == {_R("DTAS111", "E")} and "calculada" in erros[_R("DTAS111", "E")]


@pytest.mark.p40
def test_celulas_calculadas_e_agregadoras_nao_aceitam_valores():
    _, edit = _partir(construtor.dtas())
    entradas = {_R("DTAS111", c): "1.00" for c in ("E", "F", "G", "H")}
    entradas[_A("DTAS11", "A")] = "1.00"
    entradas[_M("DTAS1", "A")] = "1.00"
    entradas[_S("A")] = "1.00"
    entradas[_R("DTAS999", "A")] = "1.00"
    novos, erros = aplicar_entradas(FORM, edit, entradas)
    assert set(erros) == set(entradas)
    assert novos == edit
    assert editaveis(FORM) == frozenset(edit)


def test_recalcular_exige_exatamente_as_celulas_editaveis():
    _, edit = _partir(construtor.dtas())
    incompleto = dict(edit)
    incompleto.pop(_R("DTAS111", "A"))
    with pytest.raises(ValueError):
        recalcular(FORM, PERFIL, incompleto)
    a_mais = dict(edit)
    a_mais[_R("DTAS111", "F")] = D("1.00")
    with pytest.raises(ValueError):
        recalcular(FORM, PERFIL, a_mais)


def test_a_soma_so_se_acrescenta_se_ha_macros_e_linha_de_soma():
    valores, _ = _partir(construtor.dtas(macros={"DTAS1": {"TotalDividaVincendaCurtoPrazo": "3.00"},
                                                 "DTAS2": {"TotalDividaVincendaCurtoPrazo": "4.00"}}))
    assert acrescentar_soma(FORM, valores)[_S("A")] == D("7.00")
    assert not any(c[0] == "soma" for c in valores)  # `ler` não inventa a soma


# 13 ---------------------------------------------------------------------------------------------------------


def _modificar(dados: bytes, funcao) -> etree._ElementTree:
    arvore = _arvore(dados)
    funcao(arvore.getroot())
    return arvore


def _sem_registo(raiz):
    registo = next(r for r in raiz.findall("Registos/Registo") if r.findtext("Rubrica") == "DTAS251")
    registo.getparent().remove(registo)


def _sem_resumo(raiz):
    resumo = next(r for r in raiz.findall("Resumo/ResumoRubricaAgregadora") if r.findtext("RubricaAgregadora") == "DTAS25")
    resumo.getparent().remove(resumo)


def _repetido(raiz):
    registo = next(r for r in raiz.findall("Registos/Registo") if r.findtext("Rubrica") == "DTAS111")
    registo.addnext(copy.deepcopy(registo))


def _a_mais(raiz):
    registo = next(r for r in raiz.findall("Registos/Registo") if r.findtext("Rubrica") == "DTAS111")
    novo = copy.deepcopy(registo)
    novo.find("Rubrica").text = "DTAS999"
    registo.addnext(novo)


@pytest.mark.parametrize(
    "funcao, texto",
    [
        (_sem_registo, "DTAS251 está em falta"),
        (_sem_resumo, "DTAS25 está em falta"),
        (_repetido, "DTAS111 repete-se"),
        (_a_mais, "DTAS999 não existe na tabela"),
    ],
)
def test_estrutura_incompativel_nomeia_cada_caso(funcao, texto):
    arvore = _modificar(construtor.dtas(), funcao)
    with pytest.raises(EstruturaIncompativel) as erro:
        ler(FORM, PERFIL, arvore)
    assert any(texto in p for p in erro.value.problemas), erro.value.problemas


def test_valor_que_nao_e_numero_e_estrutura_incompativel():
    def estragar(raiz):
        raiz.find("Registos/Registo/DividaVincendaCurtoPrazo").text = "abc"

    with pytest.raises(EstruturaIncompativel, match="não é um número"):
        ler(FORM, PERFIL, _modificar(construtor.dtas(), estragar))


def test_ler_tira_espacos_das_pontas():
    def espacos(raiz):
        raiz.find("Registos/Registo/DividaVincendaCurtoPrazo").text = "   12.50 "

    valores = ler(FORM, PERFIL, _modificar(construtor.dtas(), espacos))
    assert valores[_R("DTAS111", "A")] == D("12.50")


def test_campo_xml_para_a_auditoria():
    assert campo_xml(FORM, _R("DTAS111", "A")) == "Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo"
    assert campo_xml(FORM, _A("DTAS11", "H")) == (
        "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DTAS11]/TotalGeralDividaPorNaturezaDespesa"
    )
    assert campo_xml(FORM, _M("DTAS1", "F")) == (
        "Resumo/ResumoMacroRubrica[MacroRubrica=DTAS1]/TotalDividaPorNaturezaDespesaCurtoPrazo"
    )


# --- DDORC (lote 2): células só de leitura e coluna n-1 editável ------------------------------------------------

DDORC = carregar_formularios(PERFIL)["DDORC"]
N1 = "N1"


def _ddorc_com(editaveis_bruto=None, formula_total=None):
    """O DDORC do perfil com outras `editaveis` e/ou a fórmula do TOTAL, só por dados (D-71, P-40 ponto 1)."""
    bruto = yaml.safe_load((PERFIL.pasta / PERFIL.formularios).read_bytes())
    ddorc = bruto["formularios"]["DDORC"]
    if editaveis_bruto is not None:
        ddorc["editaveis"] = editaveis_bruto
    if formula_total is not None:
        for coluna in ddorc["colunas"]:
            if coluna["id"] == "TOTAL":
                coluna["formula"] = formula_total
    dados = yaml.safe_dump(bruto, allow_unicode=True, sort_keys=False).encode("utf-8")
    return carregar_formularios_de_bytes(PERFIL, dados)["DDORC"]


def _base_ddorc():
    """Os valores do teste 46: n-1 em RI04, DOT1 e D1; ano n (RG) em RI01, RA01 e DA07 (o ficheiro não fecha no ano n)."""
    return construtor.ddorc(
        registos={
            "RI04": {"TotalAnoAnterior": "3.00"}, "DOT1": {"TotalAnoAnterior": "2.00"},
            "D1": {"TotalAnoAnterior": "4.00"}, "RI01": {"ReceitasGerais": "7.00"},
        },
        agregadoras={"RA01": {"TotalReceitasGerais": "1.00"}, "DA07": {"TotalReceitasGerais": "5.00"}},
    )


def _partir_ddorc(form, dados):
    valores = ler(form, PERFIL, _arvore(dados))
    return valores, valores_editaveis(form, valores)


# 45 ---------------------------------------------------------------------------------------------------------


def test_ddorc_a_zeros_sem_edicoes_nao_tem_diferencas():
    valores, edit = _partir_ddorc(DDORC, construtor.ddorc())
    assert len(valores) == 97 * 7 and len(edit) == 76
    assert diferencas(valores, recalcular(DDORC, PERFIL, edit, valores)) == []
    assert list(valores)[:2] == [("agregadoras", "RA01", "RP"), ("agregadoras", "RA01", "RG")]  # pela ordem do layout


# 46 ---------------------------------------------------------------------------------------------------------


def _editar_46(base):
    valores, edit = _partir_ddorc(DDORC, base)
    edit[_R("R6", N1)] = D("10.00")
    edit[_R("RI03", N1)] = D("5.00")
    return valores, recalcular(DDORC, PERFIL, edit, valores)


def test_propagacao_e_sinais_na_coluna_n1_e_o_ano_n_nao_se_acerta():
    valores, novos = _editar_46(_base_ddorc())
    # as rubricas editáveis partem da base
    assert novos[_R("RI04", N1)] == D("3.00") and novos[_R("DOT1", N1)] == D("2.00") and novos[_R("D1", N1)] == D("4.00")
    esperado = {
        "RA01": "2.00", "RA02": "10.00", "RA03": "0.00", "RA04": "10.00", "RA05": "0.00", "RA06": "10.00",
        "DA01": "4.00", "DA02": "0.00", "DA03": "4.00", "DA04": "0.00", "DA05": "4.00", "DA07": "6.00",
        "DA08": "3.00", "DA06": "9.00", "DA09": "6.00", "DA10": "4.00", "DA11": "6.00", "DA12": "0.00",
        "DA13": "6.00", "DA14": "10.00", "DA15": "4.00",
    }
    assert {a: novos[_A(a, N1)] for a in esperado} == {a: D(v) for a, v in esperado.items()}
    # o ficheiro não fecha no ano n, de propósito: as células só de leitura não se acertam
    assert novos[_R("RI01", "RG")] == D("7.00")
    assert novos[_A("RA01", "RG")] == D("1.00")
    assert novos[_A("DA07", "RG")] == D("5.00")
    # R6 e RI03 só mudam na coluna n-1
    assert all(novos[_R("R6", c)] == valores[_R("R6", c)] for c in ("RP", "RG", "UE", "EMPR", "FA", "TOTAL"))
    assert all(novos[_R("RI03", c)] == valores[_R("RI03", c)] for c in ("RP", "RG", "UE", "EMPR", "FA", "TOTAL"))


# 47 ---------------------------------------------------------------------------------------------------------


def test_so_de_leitura_nunca_muda():
    valores, novos = _editar_46(_base_ddorc())
    fora = set(valores) - set(DDORC.editaveis) - set(DDORC.calculadas)
    assert len(fora) == 582 and all(c[2] != N1 for c in fora)
    assert all(novos[c] == valores[c] for c in fora)
    assert {c for c, a, d in diferencas(valores, novos)} <= set(DDORC.editaveis) | set(DDORC.calculadas)


# 48 ---------------------------------------------------------------------------------------------------------

FORMULA_TOTAL = "[RP] + [RG] + [UE] + [EMPR] + [FA]"


def test_p40_ponto_1_por_dados_o_total_so_se_calcula_se_alguma_fonte_for_editavel():
    # (i) com a leitura (c) e a fórmula injetada: nenhum termo é editável, o conjunto é o mesmo e o TOTAL fica o da base
    com_formula = _ddorc_com(formula_total=FORMULA_TOTAL)
    assert set(com_formula.calculadas) == set(DDORC.calculadas) and set(com_formula.editaveis) == set(DDORC.editaveis)
    base = construtor.ddorc(registos={"R6": {"Total": "9.00", "ReceitasProprias": "1.00"}})
    valores, edit = _partir_ddorc(com_formula, base)
    novos = recalcular(com_formula, PERFIL, edit, valores)
    assert novos[_R("R6", "TOTAL")] == D("9.00") and novos[_R("R6", "RP")] == D("1.00")  # o do ficheiro, não a soma
    # (ii) com a leitura (a) injetada (RI01 e RI03 nas cinco fontes) e a mesma fórmula
    leitura_a = [{"bloco": "registos", "linhas": ["RI01", "RI03"], "colunas": ["RP", "RG", "UE", "EMPR", "FA"]}]
    a = _ddorc_com(editaveis_bruto=leitura_a, formula_total=FORMULA_TOTAL)
    assert {_R("RI01", "TOTAL"), _R("RI03", "TOTAL")} <= set(a.calculadas)
    assert _A("RA01", "TOTAL") in a.calculadas and _A("RA06", "TOTAL") in a.calculadas
    assert _R("R6", "TOTAL") in a.so_leitura and _A("RA02", "TOTAL") in a.so_leitura  # sem editáveis: só de leitura
    valores, edit = _partir_ddorc(a, construtor.ddorc())
    edit[_R("RI01", "RG")] = D("10.00")
    edit[_R("RI03", "RP")] = D("4.00")
    novos = recalcular(a, PERFIL, edit, valores)
    assert novos[_R("RI01", "TOTAL")] == D("10.00") and novos[_R("RI03", "TOTAL")] == D("4.00")
    assert novos[_A("RA01", "TOTAL")] == D("14.00")  # RI01 + RI02 + RI03 - RI04, com RI02 e RI04 da base (0.00)
    assert novos[_A("RA06", "TOTAL")] == D("10.00")  # RA04 e RA05 da base (0.00) + RI01
    assert novos[_R("R6", "TOTAL")] == D("0.00")


# 49 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "editaveis_bruto, n_editaveis, n_calculadas",
    [
        ([{"bloco": "registos", "linhas": ["RI01", "RI03"], "colunas": ["RP", "RG", "UE", "EMPR", "FA"]}], 10, 30),
        ([{"bloco": "registos", "linhas": ["RI01", "RI02", "RI04", "RI03"], "colunas": ["RP", "RG", "UE", "EMPR", "FA"]}],
         20, 30),
    ],
    ids=["(a) RI01 e RI03", "(b) RI01 a RI04"],
)
def test_d71_por_dados_outras_leituras_do_ano_anterior_sem_mudar_o_codigo(editaveis_bruto, n_editaveis, n_calculadas):
    form = _ddorc_com(editaveis_bruto=editaveis_bruto)
    assert (len(form.editaveis), len(form.calculadas)) == (n_editaveis, n_calculadas)
    assert {c[1] for c in form.calculadas} == {"RA01", "RA06", "DA06", "DA07", "DA08", "DA14"}
    assert {c[2] for c in form.calculadas} == {"RP", "RG", "UE", "EMPR", "FA"}


def test_d71_por_dados_leitura_d_junta_a_b_e_a_c_e_a_a_propaga_pela_tabela():
    d = _ddorc_com(editaveis_bruto=[
        {"bloco": "registos", "linhas": ["RI01", "RI02", "RI04", "RI03"], "colunas": ["RP", "RG", "UE", "EMPR", "FA"]},
        {"bloco": "registos", "linhas": [l.rubrica for l in DDORC.linhas if l.tipo == "rubrica"], "colunas": [N1]},
    ])
    assert (len(d.editaveis), len(d.calculadas)) == (96, 51)
    # (a): com a base do teste 46 nas colunas do ano n e DA05/RG = 4.00 (agregadora só de leitura nessa leitura)
    a = _ddorc_com(editaveis_bruto=[
        {"bloco": "registos", "linhas": ["RI01", "RI03"], "colunas": ["RP", "RG", "UE", "EMPR", "FA"]}
    ])
    dados = construtor.ddorc(
        registos={"RI01": {"ReceitasGerais": "7.00"}},
        agregadoras={"RA01": {"TotalReceitasGerais": "1.00"}, "DA07": {"TotalReceitasGerais": "5.00"},
                     "DA05": {"TotalReceitasGerais": "4.00"}},
    )
    valores, edit = _partir_ddorc(a, dados)
    edit[_R("RI01", "RG")] = D("10.00")
    novos = recalcular(a, PERFIL, edit, valores)
    assert novos[_A("RA01", "RG")] == D("10.00")  # RI01 - RI04, com RI04/RG = 0.00
    assert novos[_A("RA06", "RG")] == D("10.00")
    assert novos[_A("DA07", "RG")] == D("6.00")  # RA06 - DA05, com o DA05 da base
    assert novos[_A("DA14", "RG")] == D("10.00")
    assert novos[_A("DA05", "RG")] == D("4.00")  # só de leitura nesta leitura


# 50 ---------------------------------------------------------------------------------------------------------


def test_entradas_em_celulas_so_de_leitura_ou_calculadas_sao_recusadas():
    from app.correcao.grelha import MENSAGEM_CALCULADA, MENSAGEM_SO_LEITURA

    valores, edit = _partir_ddorc(DDORC, construtor.ddorc())
    entradas = {
        _R("RI01", "RG"): "1.00", _R("R6", "TOTAL"): "1.00", _A("RA01", N1): "1.00", _A("RA01", "RG"): "1.00",
    }
    novos, erros = aplicar_entradas(DDORC, edit, entradas)
    assert set(erros) == set(entradas) and novos == edit
    assert "não é editável" in erros[_R("RI01", "RG")] and "vem do ficheiro do SAP" in erros[_R("RI01", "RG")]
    assert erros[_R("RI01", "RG")] == erros[_R("R6", "TOTAL")] == erros[_A("RA01", "RG")] == MENSAGEM_SO_LEITURA
    assert erros[_A("RA01", N1)] == MENSAGEM_CALCULADA and "calculada e não aceita valores" in MENSAGEM_CALCULADA


def test_recalcular_sem_base_num_formulario_com_celulas_so_de_leitura_levanta():
    _, edit = _partir_ddorc(DDORC, construtor.ddorc())
    with pytest.raises(ValueError, match="base"):
        recalcular(DDORC, PERFIL, edit)


def test_resolver_entradas_leva_a_chave_do_pedido_a_celula_editavel_ou_a_conhecida():
    from app.correcao.grelha import resolver_entradas

    pedido = {_R("R6", N1): "1", _R("RA01", N1): "2", _R("RI01", "RG"): "3", _R("XPTO", N1): "4"}
    assert resolver_entradas(DDORC, pedido) == {
        _R("R6", N1): "1", _A("RA01", N1): "2", _R("RI01", "RG"): "3", _R("XPTO", N1): "4",
    }


# --- DFC (lote 3): agregadoras editáveis sem fórmula e o bloco espelho ---------------------------------------------

DFC = carregar_formularios(PERFIL)["DFC"]


def _dfc_dados(**kwargs) -> bytes:
    return construtor.dfc(conciliacao_em_registos=True, **kwargs)


# 60 ---------------------------------------------------------------------------------------------------------


def test_dfc_editar_dfcx08_so_muda_essa_celula():
    base = _dfc_dados(
        registos={"DFC31": {"ValorAnoCorrente": "3.00"}, "DFC32": {"ValorAnoCorrente": "4.00"}},
        agregadoras={
            "DFCX07": {"TotalAnoCorrente": "7.00"},
            # agregadoras sem fórmula e só de leitura, com valores diferentes de zero (E-151)
            "DFCX06": {"TotalAnoCorrente": "6.00", "TotalAnoAnterior": "16.00"},
            "DFCX08": {"TotalAnoCorrente": "18.00"},
            "DFCX09": {"TotalAnoCorrente": "19.00"},
            "DFCX11": {"TotalAnoCorrente": "11.00", "TotalAnoAnterior": "21.00"},
            "DFCX12": {"TotalAnoCorrente": "12.00", "TotalAnoAnterior": "22.00"},
        },
    )
    valores = ler(DFC, PERFIL, _arvore(base))
    assert len(valores) == 110
    edit = valores_editaveis(DFC, valores)
    assert set(edit) == {_A("DFCX08", "N1"), _A("DFCX09", "N1")}
    edit[_A("DFCX08", "N1")] = D("10.00")
    novos = recalcular(DFC, PERFIL, edit, valores)
    assert [(c, a, d) for c, a, d in diferencas(valores, novos)] == [(_A("DFCX08", "N1"), D("0.00"), D("10.00"))]
    assert novos[_A("DFCX07", "N")] == D("7.00") and novos[_A("DFCX10", "N")] == D("0.00")  # a tabela não liga as partes
    # as agregadoras sem fórmula que não são editáveis ficam com o valor da base (E-151), escrito à mão
    assert {c: novos[c] for c in (
        _A("DFCX06", "N"), _A("DFCX06", "N1"), _A("DFCX08", "N"), _A("DFCX09", "N"),
        _A("DFCX11", "N"), _A("DFCX11", "N1"), _A("DFCX12", "N"), _A("DFCX12", "N1"),
    )} == {
        _A("DFCX06", "N"): D("6.00"), _A("DFCX06", "N1"): D("16.00"), _A("DFCX08", "N"): D("18.00"),
        _A("DFCX09", "N"): D("19.00"), _A("DFCX11", "N"): D("11.00"), _A("DFCX11", "N1"): D("21.00"),
        _A("DFCX12", "N"): D("12.00"), _A("DFCX12", "N1"): D("22.00"),
    }


# 61 ---------------------------------------------------------------------------------------------------------


def test_dfc_com_a_conciliacao_so_no_espelho_nomeia_as_oito_em_falta_nos_registos():
    with pytest.raises(EstruturaIncompativel) as erro:
        ler(DFC, PERFIL, _arvore(construtor.dfc()))
    for codigo in ("DFC31", "DFC32", "DFC33", "DFC34", "DFC35", "DFC36", "DFC42", "DFC43"):
        assert f"a rubrica {codigo} está em falta (Registos/Registo)" in erro.value.problemas


def test_dfc_com_valores_diferentes_nos_dois_blocos_ou_sem_uma_rubrica_do_espelho():
    def diferente(raiz):
        item = next(c for c in raiz.findall("RegistosConciliacao/Conciliacao") if c.findtext("Rubrica") == "DFC32")
        item.find("ValorAnoAnterior").text = "1.00"

    with pytest.raises(EstruturaIncompativel) as erro:
        ler(DFC, PERFIL, _modificar(_dfc_dados(), diferente))
    assert any("DFC32" in p and "N1" in p and "não coincide" in p for p in erro.value.problemas), erro.value.problemas

    def sem_dfc43(raiz):
        item = next(c for c in raiz.findall("RegistosConciliacao/Conciliacao") if c.findtext("Rubrica") == "DFC43")
        item.getparent().remove(item)

    with pytest.raises(EstruturaIncompativel) as erro:
        ler(DFC, PERFIL, _modificar(_dfc_dados(), sem_dfc43))
    assert any("DFC43" in p and "em falta no espelho" in p for p in erro.value.problemas), erro.value.problemas

    def repetida(raiz):
        item = next(c for c in raiz.findall("RegistosConciliacao/Conciliacao") if c.findtext("Rubrica") == "DFC31")
        item.addnext(copy.deepcopy(item))

    with pytest.raises(EstruturaIncompativel) as erro:
        ler(DFC, PERFIL, _modificar(_dfc_dados(), repetida))
    assert any("DFC31" in p and "repete-se no espelho" in p for p in erro.value.problemas), erro.value.problemas


def test_dfc_com_uma_rubrica_a_mais_no_espelho_nomeia_a():
    """F4a-T17: «e nenhuma outra» (E-150). DFC01 é uma rubrica da tabela que não é do espelho."""

    def a_mais(raiz):
        item = next(c for c in raiz.findall("RegistosConciliacao/Conciliacao") if c.findtext("Rubrica") == "DFC31")
        novo = copy.deepcopy(item)
        novo.find("Rubrica").text = "DFC01"
        item.getparent().append(novo)

    with pytest.raises(EstruturaIncompativel) as erro:
        ler(DFC, PERFIL, _modificar(_dfc_dados(), a_mais))
    assert any("DFC01" in p and "não devia estar no espelho" in p for p in erro.value.problemas), erro.value.problemas


# 67 ---------------------------------------------------------------------------------------------------------


def _dfc_com(editaveis_bruto):
    bruto = yaml.safe_load((PERFIL.pasta / PERFIL.formularios).read_bytes())
    bruto["formularios"]["DFC"]["editaveis"] = editaveis_bruto
    dados = yaml.safe_dump(bruto, allow_unicode=True, sort_keys=False).encode("utf-8")
    return carregar_formularios_de_bytes(PERFIL, dados)["DFC"]


def test_d71_por_dados_dfc_leitura_c_sgs_na_coluna_n_e_a_g_e_recusada():
    c = _dfc_com([{"bloco": "agregadoras", "linhas": ["DFCX08", "DFCX09", "DFCX11", "DFCX12"], "colunas": ["N"]}])
    assert len(c.editaveis) == 4 and c.calculadas == ()
    valores = ler(c, PERFIL, _arvore(_dfc_dados()))
    edit = valores_editaveis(c, valores)
    edit[_A("DFCX11", "N")] = D("5.00")
    novos = recalcular(c, PERFIL, edit, valores)
    assert [(x, a, d) for x, a, d in diferencas(valores, novos)] == [(_A("DFCX11", "N"), D("0.00"), D("5.00"))]
    # (g): a coluna n-1 inteira inclui rubricas do espelho (a escrita nos dois blocos não está implementada)
    todas = [l.rubrica for l in DFC.linhas if l.tipo == "rubrica"]
    with pytest.raises(ValueError, match="escrita nos dois blocos"):
        _dfc_com([{"bloco": "registos", "linhas": todas, "colunas": ["N1"]}])
