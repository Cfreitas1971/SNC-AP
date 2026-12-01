"""T2.6, lote 2a: as regras da prioridade 2 e a VG-002, com um caso que passa e um que falha por regra (PLANO 6.6, 7.1).

Os valores escrevem-se à mão em cada caso (valores sintéticos, inventados para o efeito).
"""
from __future__ import annotations

import pytest

import construtores as c
from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS
from app.normas.tabelas import plano_contas_central
from app.validacao.regras import nt2017
from app.validacao.regras.verificadores import converter_conta
from casos import LOTE_2A, Caso, caso, caso_direto, correr, filhos_xsd, relatorio, resultado_de, verificar_caso

NT2017 = PERFIS["NT2017"]
CATALOGO = carregar_catalogo(NT2017)

CASOS: list[Caso] = []

# --- VG-002 --------------------------------------------------------------------------------------------------

CASOS += [
    caso("VG-002", "passa", c.blc, "BLC", "SNC-AP"),
    caso("VG-002", "passa", lambda: c.blc(plano="IAS/IFRS"), "BLC", "IAS/IFRS"),
    caso("VG-002", "falha", lambda: c.blc(plano="POC"), "BLC", "plano de contas local desconhecido (BLC: xs:string)"),
]

# --- BA (prioridade 2) ---------------------------------------------------------------------------------------


def _ba(*registos: dict, periodo: str = "011") -> bytes:
    return c.ba(periodo, registos=list(registos))


CASOS += [
    # BA-001: equilíbrio da classe 0, por saldo
    caso("BA-001", "passa", lambda: _ba({"ContaLocal": "01", "BA01": ("10.00", "0.00")},
                                        {"ContaLocal": "02", "BA01": ("0.00", "10.00")}), "BA",
         "BA01 equilibrado entre duas contas da classe 0", periodo="011"),
    caso("BA-001", "passa", lambda: _ba({"ContaLocal": "21", "BA01": ("10.00", "0.00")}), "BA",
         "a conta 21 não é da classe 0", periodo="011"),
    caso("BA-001", "falha", lambda: _ba({"ContaLocal": "01", "BA01": ("10.00", "0.00")}), "BA",
         "BA01 desequilibrado", periodo="011"),
    # BA-003: conta 31 saldada (a própria e as subcontas)
    caso("BA-003", "passa", lambda: _ba({"ContaLocal": "31", "BA04": ("5.00", "0.00")},
                                        {"ContaLocal": "31.1", "BA04": ("0.00", "5.00")}), "BA",
         "31 e 31.1 compensam-se", periodo="011"),
    caso("BA-003", "passa", lambda: _ba({"ContaLocal": "32", "BA04": ("5.00", "0.00")}), "BA",
         "a conta 32 não conta", periodo="011"),
    caso("BA-003", "falha", lambda: _ba({"ContaLocal": "31", "BA04": ("5.00", "0.00")}), "BA", "31 com saldo",
         periodo="011"),
    # BA-008: conta 818 (81.8) sem saldo final
    caso("BA-008", "passa", lambda: _ba({"ContaLocal": "81.8", "BA04": ("5.00", "5.00")}), "BA", "81.8 sem saldo",
         periodo="011"),
    caso("BA-008", "falha", lambda: _ba({"ContaLocal": "81.8", "BA04": ("5.00", "0.00")}), "BA", "81.8 com saldo",
         periodo="011"),
    # BA-010: parte local (campos das classificações preenchidos nas contas da classe 0)
    caso("BA-010", "passa", lambda: _ba({"ContaLocal": "01"}), "BA", "campos preenchidos (zeros)", periodo="011"),
    caso("BA-010", "falha", lambda: _ba({"ContaLocal": "01", "Economica": ""}), "BA", "Economica vazia",
         periodo="011"),
    # BA-011: classificações económicas das operações de tesouraria
    caso("BA-011", "passa", lambda: _ba({"ContaLocal": "07.1", "TipoEconomica": "R"},
                                        {"ContaLocal": "07.9.2", "TipoEconomica": "D"}), "BA", "R em 07.1, D em 07.9.2",
         periodo="011"),
    caso("BA-011", "falha", lambda: _ba({"ContaLocal": "07.1", "TipoEconomica": "D"}), "BA", "D em 07.1",
         periodo="011"),
    # BA-012: pelo menos um registo (o XSD já o exige: o caso "falha" chama o verificador)
    caso("BA-012", "passa", c.ba, "BA", "um registo"),
    caso_direto("BA-012", "falha", lambda: c.ba().replace(c.ba().split(b"<Registos>")[1].split(b"</Registos>")[0], b""),
                "BA", "sem registos (verificador chamado diretamente)"),
    # BA-013: contas de despesa só com TipoEconomica D
    caso("BA-013", "passa", lambda: _ba({"ContaLocal": "02.1", "TipoEconomica": "D"},
                                        {"ContaLocal": "04.4", "TipoEconomica": "D"}), "BA", "D em 02.1 e 04.4",
         periodo="011"),
    caso("BA-013", "falha", lambda: _ba({"ContaLocal": "02.1", "TipoEconomica": "R"}), "BA", "R em 02.1",
         periodo="011"),
    # BA-014: contas de receita só com TipoEconomica R
    caso("BA-014", "passa", lambda: _ba({"ContaLocal": "01.1", "TipoEconomica": "R"},
                                        {"ContaLocal": "03.2", "TipoEconomica": "R"}), "BA", "R em 01.1 e 03.2",
         periodo="011"),
    caso("BA-014", "falha", lambda: _ba({"ContaLocal": "03.1", "TipoEconomica": "D"}), "BA", "D em 03.1",
         periodo="011"),
    # BA-017: Projeto e Atividade não ambos preenchidos (classe 0)
    caso("BA-017", "passa", lambda: _ba({"ContaLocal": "01", "Atividade": "001", "Projeto": "00000"}), "BA",
         "só a atividade", periodo="011"),
    caso("BA-017", "passa", lambda: _ba({"ContaLocal": "21", "Atividade": "001", "Projeto": "00001"}), "BA",
         "a conta 21 não é da classe 0", periodo="011"),
    caso("BA-017", "falha", lambda: _ba({"ContaLocal": "01", "Atividade": "001", "Projeto": "00001"}), "BA",
         "os dois preenchidos", periodo="011"),
    # BA-021: saldo final = movimentos acumulados, por conta local (registos somados)
    caso("BA-021", "passa", lambda: _ba({"ContaLocal": "01", "BA03": ("6.00", "0.00"), "BA04": ("10.00", "0.00")},
                                        {"ContaLocal": "01", "BA03": ("4.00", "0.00")}), "BA",
         "dois registos da mesma conta, somados", periodo="011"),
    caso("BA-021", "falha", lambda: _ba({"ContaLocal": "01", "BA03": ("10.00", "0.00"), "BA04": ("9.00", "0.00")}), "BA",
         "saldo final 9.00 contra movimentos 10.00", periodo="011"),
    # BA-022: Projeto/Atividade pelo tipo de orçamento (conta 02), aviso
    caso("BA-022", "passa", lambda: _ba({"ContaLocal": "02", "TipoOrcamento": "E", "Atividade": "001"},
                                        {"ContaLocal": "02", "TipoOrcamento": "I", "Projeto": "00001"}), "BA",
         "E com atividade, I com projeto", periodo="011"),
    caso("BA-022", "passa", lambda: _ba({"ContaLocal": "02", "TipoOrcamento": "NA"},
                                        {"ContaLocal": "01", "TipoOrcamento": "E"}), "BA",
         "NA não se verifica; a conta 01 não conta", periodo="011"),
    caso("BA-022", "falha", lambda: _ba({"ContaLocal": "02", "TipoOrcamento": "E", "Atividade": "000"}), "BA",
         "E sem atividade", periodo="011"),
    # BA-023: conta 2431 (24.3.1) com saldo nulo
    caso("BA-023", "passa", lambda: _ba({"ContaLocal": "24.3.1", "BA04": ("3.00", "3.00")}), "BA", "24.3.1 sem saldo",
         periodo="011"),
    caso("BA-023", "falha", lambda: _ba({"ContaLocal": "24.3.1", "BA04": ("0.00", "3.00")}), "BA", "24.3.1 com saldo",
         periodo="011"),
]

# --- DOREC-001 a 005 -----------------------------------------------------------------------------------------


def _dorec(*registos: dict, periodo: str = "011") -> bytes:
    return c.dorec(periodo, registos=list(registos))


for _regra, _menor, _maior in (
    ("DOREC-001", "ReceitasLiquidadas", "PrevisoesCorrigidas"),
    ("DOREC-002", "ReceitasCobradasLiquidasDePeriodosAnteriores", "ReceitasPorCobrarDePeriodosAnteriores"),
    ("DOREC-003", "ReceitasCobradasLiquidasDoPeriodoCorrente", "ReceitasLiquidadas"),
    ("DOREC-004", "ReceitasCobradasLiquidasTotal", "ReceitasCobradasBrutas"),
):
    CASOS.append(caso(_regra, "passa", lambda m=_menor, M=_maior: _dorec({m: "5.00", M: "10.00"}), "DOREC",
                      f"{_menor} 5.00 <= {_maior} 10.00", periodo="011"))
    CASOS.append(caso(_regra, "falha", lambda m=_menor, M=_maior: _dorec({m: "10.00", M: "5.00"}), "DOREC",
                      f"{_menor} 10.00 > {_maior} 5.00", periodo="011"))
CASOS += [
    caso("DOREC-001", "passa",
         lambda: _dorec({"ReceitasLiquidadas": "10.00", "PrevisoesCorrigidas": "5.00", "Programa": "001"},
                        {"PrevisoesCorrigidas": "10.00", "Programa": "001"}), "DOREC",
         "dois registos da mesma chave: as somas é que se comparam", periodo="011"),
    caso("DOREC-001", "falha",
         lambda: _dorec({"ReceitasLiquidadas": "10.00", "Programa": "001"}, {"PrevisoesCorrigidas": "10.00", "Programa": "002"}),
         "DOREC", "chaves diferentes (Programa): as somas não se juntam", periodo="011"),
    caso("DOREC-005", "passa", lambda: c.dorec("011"), "DOREC", "ReceitasPorCobrarFinalDoPeriodo a 0.00", periodo="011"),
    caso("DOREC-005", "falha", lambda: _dorec({"ReceitasPorCobrarFinalDoPeriodo": "5.00"}), "DOREC",
         "ReceitasPorCobrarFinalDoPeriodo 5.00", periodo="011"),
]

# --- DODES-001 a 008 e 037 -----------------------------------------------------------------------------------


def _dodes(*registos: dict, periodo: str = "011") -> bytes:
    return c.dodes(periodo, registos=list(registos))


for _regra, _menor, _maior in (
    ("DODES-001", "Compromissos", "Cabimentos"),
    ("DODES-002", "Obrigacoes", "Compromissos"),
    ("DODES-003", "DespesasPagasLiquidasDoPeriodoCorrente", "Obrigacoes"),
    ("DODES-004", "DespesasPagasLiquidasDePeriodosAnteriores", "DespesasPorPagarPeriodosAnteriores"),
    ("DODES-005", "DespesasPagasLiquidasTotal", "DespesasPagasBrutas"),
    ("DODES-006", "ObrigacoesParaPeriodosFuturosAnoNmais1", "CompromissosAssumidosParaPeriodosFuturosAnoNmais1"),
    ("DODES-006", "ObrigacoesParaPeriodosFuturosAnosSeguintes", "CompromissosAssumidosParaPeriodosFuturosAnosSeguintes"),
):
    CASOS.append(caso(_regra, "passa", lambda m=_menor, M=_maior: _dodes({m: "5.00", M: "10.00"}), "DODES",
                      f"{_menor} 5.00 <= {_maior} 10.00", periodo="011"))
    CASOS.append(caso(_regra, "falha", lambda m=_menor, M=_maior: _dodes({m: "10.00", M: "5.00"}), "DODES",
                      f"{_menor} 10.00 > {_maior} 5.00", periodo="011"))
CASOS += [
    caso("DODES-001", "falha",
         lambda: _dodes({"Compromissos": "10.00", "Funcional": "001"}, {"Cabimentos": "10.00", "Funcional": "002"}),
         "DODES", "chaves diferentes (Funcional)", periodo="011"),
    caso("DODES-007", "passa", lambda: c.dodes("011"), "DODES", "CompromissosATransitar a 0.00", periodo="011"),
    caso("DODES-007", "falha", lambda: _dodes({"CompromissosATransitar": "1.00"}), "DODES",
         "CompromissosATransitar 1.00", periodo="011"),
    caso("DODES-008", "passa", lambda: c.dodes("011"), "DODES", "ObrigacoesPorPagar a 0.00", periodo="011"),
    caso("DODES-008", "falha", lambda: _dodes({"ObrigacoesPorPagar": "1.00"}), "DODES", "ObrigacoesPorPagar 1.00",
         periodo="011"),
    # DODES-037 (aviso): D-62
    caso("DODES-037", "passa",
         lambda: _dodes({"TipoOrcamento": "E", "Atividade": "001"}, {"TipoOrcamento": "I", "Projeto": "00001"}), "DODES",
         "E com atividade, I com projeto", periodo="011"),
    caso("DODES-037", "passa", lambda: c.dodes("011"), "DODES", "tudo a zeros e NA", periodo="011"),
    caso("DODES-037", "passa",
         lambda: _dodes({"TipoOrcamento": "I", "ObrigacoesParaPeriodosFuturosAnoNmais1": "5.00"}), "DODES",
         "I sem projeto mas só com valores de períodos futuros (D-62)", periodo="011"),
    caso("DODES-037", "falha", lambda: _dodes({"Atividade": "001", "Projeto": "00001"}), "DODES",
         "Projeto e Atividade em simultâneo", periodo="011"),
    caso("DODES-037", "falha", lambda: _dodes({"TipoOrcamento": "I", "Compromissos": "1.00"}), "DODES",
         "I sem projeto", periodo="011"),
    caso("DODES-037", "falha", lambda: _dodes({"TipoOrcamento": "E", "Compromissos": "1.00"}), "DODES",
         "E sem atividade", periodo="011"),
    caso("DODES-037", "falha",
         lambda: _dodes({"TipoOrcamento": "I", "Compromissos": "1.00", "ObrigacoesParaPeriodosFuturosAnoNmais1": "5.00"}),
         "DODES", "I sem projeto, com valores fora dos períodos futuros", periodo="011"),
]

# --- BLC-001, 028 e 044 ----------------------------------------------------------------------------------------

_AT1_PL1P1 = {"TotalAnoCorrente": "10.00"}
# BLC-044, à mão: a rubrica B01 (10.00) soma em AT11 e em AT1; o resto a 0.00
_BLC_COERENTE = dict(
    registos={"B01": {"ValorAnoCorrente": "10.00"}},
    agregadoras={"AT11": {"TotalAnoCorrente": "10.00"}},
    macros={"AT1": {"TotalAnoCorrente": "10.00"}},
)

CASOS += [
    caso("BLC-001", "passa", lambda: c.blc(macros={"AT1": _AT1_PL1P1, "PL1P1": _AT1_PL1P1}), "BLC",
         "AT1 = PL1P1 = 10.00"),
    caso("BLC-001", "falha", lambda: c.blc(macros={"AT1": _AT1_PL1P1, "PL1P1": {"TotalAnoCorrente": "9.00"}}), "BLC",
         "PL1P1 9.00"),
    caso_direto("BLC-001", "falha", lambda: c.blc().replace(b"<MacroRubrica>AT1</MacroRubrica>", b"<MacroRubrica>XX</MacroRubrica>"),
                "BLC", "falta a linha de AT1 (verificador chamado diretamente)"),
    caso("BLC-028", "passa", c.blc, "BLC", "B35 a 0.00"),
    caso("BLC-028", "falha", lambda: c.blc(registos={"B35": {"ValorAnoAnterior": "1.00"}}), "BLC", "B35 com 1.00"),
    caso("BLC-044", "passa", lambda: c.blc(**_BLC_COERENTE), "BLC", "totais e subtotais coerentes"),
    caso("BLC-044", "falha", lambda: c.blc(**{**_BLC_COERENTE, "agregadoras": {"AT11": {"TotalAnoCorrente": "9.00"}}}),
         "BLC", "AT11 9.00 contra B01 10.00"),
    caso("BLC-044", "falha", lambda: c.blc(**{**_BLC_COERENTE, "macros": {"AT1": {"TotalAnoCorrente": "9.00"}}}), "BLC",
         "macro AT1 9.00 contra AT11 10.00"),
]

# --- DR-001 e DR-025 ---------------------------------------------------------------------------------------------

# DR01 (10.00) soma em DRX01 e, em cadeia, em DRX02, DRX03 e DRX04
_DR_COERENTE = dict(
    registos={"DR01": {"ValorAnoCorrente": "10.00"}},
    agregadoras={f"DRX0{n}": {"TotalAnoCorrente": "10.00"} for n in (1, 2, 3, 4)},
)

CASOS += [
    caso("DR-001", "passa", lambda: c.dr(**_DR_COERENTE), "DR", "resultado líquido coerente"),
    caso("DR-001", "falha",
         lambda: c.dr(**{**_DR_COERENTE, "agregadoras": {**_DR_COERENTE["agregadoras"], "DRX04": {"TotalAnoCorrente": "9.00"}}}),
         "DR", "DRX04 9.00"),
    caso("DR-025", "passa", lambda: c.dr(**_DR_COERENTE), "DR", "totais e subtotais coerentes"),
    caso("DR-025", "falha",
         lambda: c.dr(**{**_DR_COERENTE, "agregadoras": {**_DR_COERENTE["agregadoras"], "DRX01": {"TotalAnoCorrente": "9.00"}}}),
         "DR", "DRX01 9.00 contra DR01 10.00"),
]

# --- EC-003 e DPPI ------------------------------------------------------------------------------------------------
# O XSD do EC e do DPPI admite 13 rubricas que a tabela fonte do perfil não tem (D11, por exemplo): chegam ao nível 3.

_DPPI_1 = {"MontantePrevistoAnoN": "4.00", "MontantePrevistoAnoNmais1": "3.00", "MontantePrevistoTotal": "7.00"}
_DPPI_2 = {"MontanteExecutadoAnosAnteriores": "2.00", "MontanteExecutadoAnoN": "3.00", "MontanteExecutadoTotal": "5.00"}
# DPPI-003: dois registos do projeto P1 e um do P2, com os totais à mão
_DPPI_REGISTOS = [
    {"NumeroDoProjeto": "P1", "ReceitasGerais": "3.00", "MontantePrevistoAnoN": "5.00"},
    {"NumeroDoProjeto": "P1", "ReceitasGerais": "1.00", "MontantePrevistoAnoN": "2.00", "RubricaOrcamental": "D2"},
    {"NumeroDoProjeto": "P2", "Emprestimos": "6.00"},
]
_DPPI_RESUMO = {
    "P1": {"TotalReceitasGerais": "4.00", "TotalMontantePrevistoAnoN": "7.00"},
    "P2": {"TotalEmprestimos": "6.00"},
}

CASOS += [
    caso("EC-003", "passa", c.ec, "EC", "rubrica D1 da tabela"),
    caso("EC-003", "falha", lambda: c.ec(rubricas=("D1", "D11")), "EC", "D11 está no XSD mas não na tabela de 2019"),
    caso("DPPI-001", "passa", lambda: c.dppi(registos=[_DPPI_1]), "DPPI", "4.00 + 3.00 = 7.00"),
    caso("DPPI-001", "falha", lambda: c.dppi(registos=[{**_DPPI_1, "MontantePrevistoTotal": "6.00"}]), "DPPI",
         "total 6.00"),
    caso("DPPI-002", "passa", lambda: c.dppi(registos=[_DPPI_2]), "DPPI", "2.00 + 3.00 = 5.00"),
    caso("DPPI-002", "falha", lambda: c.dppi(registos=[{**_DPPI_2, "MontanteExecutadoTotal": "4.00"}]), "DPPI",
         "total 4.00"),
    caso("DPPI-003", "passa", lambda: c.dppi(registos=_DPPI_REGISTOS, resumo=_DPPI_RESUMO), "DPPI",
         "resumo = soma dos registos por projeto"),
    caso("DPPI-003", "falha",
         lambda: c.dppi(registos=_DPPI_REGISTOS, resumo={**_DPPI_RESUMO, "P1": {**_DPPI_RESUMO["P1"], "TotalReceitasGerais": "5.00"}}),
         "DPPI", "TotalReceitasGerais 5.00 contra 4.00"),
    caso("DPPI-003", "falha", lambda: c.dppi(registos=_DPPI_REGISTOS, resumo={"P1": _DPPI_RESUMO["P1"]}), "DPPI",
         "o projeto P2 não tem linha de resumo"),
    caso("DPPI-006", "passa", c.dppi, "DPPI", "rubrica D1 da tabela"),
    caso("DPPI-006", "falha", lambda: c.dppi(registos=[{"RubricaOrcamental": "D11"}]), "DPPI",
         "D11 está no XSD mas não na tabela de 2019"),
    caso("DPPI-007", "passa",
         lambda: c.dppi(registos=[{"ReceitasGerais": "3.00", "ReceitasProprias": "4.00", "MontantePrevistoTotal": "5.00",
                                   "MontanteExecutadoAnosAnteriores": "2.00"}]), "DPPI", "3.00 + 4.00 = 5.00 + 2.00"),
    caso("DPPI-007", "falha",
         lambda: c.dppi(registos=[{"ReceitasGerais": "3.00", "MontantePrevistoTotal": "5.00",
                                   "MontanteExecutadoAnosAnteriores": "2.00"}]), "DPPI", "3.00 contra 7.00"),
    caso("DPPI-008", "passa", lambda: c.dppi(registos=[{"MontanteExecutadoAnoN": "3.00", "MontantePrevistoAnoN": "4.00"}]),
         "DPPI", "executado 3.00 <= previsto 4.00"),
    caso("DPPI-008", "falha", lambda: c.dppi(registos=[{"MontanteExecutadoAnoN": "5.00", "MontantePrevistoAnoN": "4.00"}]),
         "DPPI", "executado 5.00 > previsto 4.00"),
]


@pytest.mark.parametrize("c_", CASOS, ids=lambda x: f"{x.codigo}-{x.esperado}-{x.descricao}")
def test_casos(c_):
    verificar_caso(c_)


# --- os construtores e as regras do lote 2a com os valores por omissão ------------------------------------------

REGRAS_POR_TIPO = {
    "BA": ["BA-001", "BA-003", "BA-008", "BA-011", "BA-012", "BA-017", "BA-021", "BA-022", "BA-023"],
    "DOREC": ["DOREC-001", "DOREC-002", "DOREC-003", "DOREC-004", "DOREC-005"],
    "DODES": [f"DODES-00{n}" for n in range(1, 9)] + ["DODES-037"],
    "BLC": ["BLC-001", "BLC-028", "BLC-044"],
    "DR": ["DR-001", "DR-025"],
    "EC": ["EC-003"],
    "DPPI": ["DPPI-001", "DPPI-002", "DPPI-003", "DPPI-006", "DPPI-007", "DPPI-008"],
}


@pytest.mark.parametrize("tipo", sorted(REGRAS_POR_TIPO))
def test_construtor_por_omissao_passa_nas_regras_do_lote_2a(tipo):
    r = relatorio(getattr(c, tipo.lower())("011"), tipo, "011")
    assert [o for o in r.ocorrencias if o.nivel in (1, 2)] == [], tipo
    assert r.nivel_parado is None
    for regra in REGRAS_POR_TIPO[tipo]:
        assert resultado_de(r, regra) == "passou", (tipo, regra)
    assert [o for o in r.ocorrencias if o.nivel == 3] == [], tipo


def test_o_ba_por_omissao_passa_tambem_a_parte_local_de_ba_010_013_014():
    r = relatorio(c.ba("011"), "BA", "011")
    for regra in ("BA-010", "BA-013", "BA-014"):
        assert resultado_de(r, regra) == "passou_parcial", regra  # a parte restante diz-se no relatório
        motivo = next(x.motivo for x in r.resultados_regras if x.codigo == regra)
        assert motivo == CATALOGO.por_codigo[regra].parte_nao_verificada


def test_as_39_regras_do_lote_2a_tem_casos_nos_dois_sentidos():
    por_codigo: dict[str, set] = {}
    for x in CASOS:
        por_codigo.setdefault(x.codigo, set()).add(x.esperado)
    assert set(por_codigo) == set(LOTE_2A)
    assert all(v == {"passa", "falha"} for v in por_codigo.values())


# --- pormenores -----------------------------------------------------------------------------------------------------


def test_dorec_001_e_aviso_em_qualquer_periodo_e_a_mensagem_traz_a_chave_e_as_somas():
    dados = _dorec({"ReceitasLiquidadas": "10.00", "PrevisoesCorrigidas": "5.00", "Programa": "001"}, periodo="012")
    resultado, ocorrencias = correr(dados, "DOREC", "DOREC-001", "012")
    assert resultado == "aviso"
    o = next(o for o in ocorrencias if o.codigo == "DOREC-001")
    assert o.tipo == "aviso" and o.nivel == 3 and o.id_registo == "ID_Registo=1" and o.linha
    assert "ReceitasLiquidadas = 10.00" in o.mensagem and "PrevisoesCorrigidas = 10.00".replace("10", "5") in o.mensagem
    assert "TipoOrcamento=NA, Programa=001, Medida=000, Economica=0000000000" in o.mensagem
    assert "diferença 5.00" in o.mensagem


def test_dorec_004_e_aviso_em_novembro_e_erro_em_dezembro():
    dados = lambda p: _dorec({"ReceitasCobradasLiquidasTotal": "10.00", "ReceitasCobradasBrutas": "5.00"}, periodo=p)
    assert correr(dados("011"), "DOREC", "DOREC-004", "011")[0] == "aviso"
    assert correr(dados("012"), "DOREC", "DOREC-004", "012")[0] == "erro"


def test_dorec_005_e_dodes_007_nao_se_aplicam_ao_periodo_13():
    assert correr(c.dorec("013"), "DOREC", "DOREC-005", "013")[0] == "nao_aplicavel"
    assert correr(c.dodes("013"), "DODES", "DODES-007", "013")[0] == "nao_aplicavel"


def test_ba_008_e_aviso_nos_dois_primeiros_meses_e_erro_depois():
    dados = lambda p: _ba({"ContaLocal": "81.8", "BA04": ("5.00", "0.00")}, periodo=p)
    assert correr(dados("001"), "BA", "BA-008", "001")[0] == "aviso"
    assert correr(dados("011"), "BA", "BA-008", "011")[0] == "erro"
    assert correr(c.ba("014"), "BA", "BA-008", "014")[0] == "nao_aplicavel"  # só nos períodos 001 a 013


def test_ba_010_so_se_aplica_a_partir_de_2026_010_e_e_aviso():
    dados = lambda p: _ba({"ContaLocal": "01", "Economica": ""}, periodo=p)
    assert correr(dados("009"), "BA", "BA-010", "009")[0] == "nao_aplicavel"
    resultado, ocorrencias = correr(dados("010"), "BA", "BA-010", "010")
    assert resultado == "aviso"
    assert "Economica" in next(o for o in ocorrencias if o.codigo == "BA-010").mensagem


def test_ba_003_a_mensagem_traz_a_conta_o_saldo_e_os_ids():
    dados = _ba({"ContaLocal": "31", "BA04": ("5.00", "0.00")}, {"ContaLocal": "31.1", "BA04": ("1.00", "0.00")})
    _, ocorrencias = correr(dados, "BA", "BA-003", "011")
    o = next(o for o in ocorrencias if o.codigo == "BA-003")
    assert "soma (débito − crédito) = 6.00" in o.mensagem and "BA04" in o.mensagem
    assert o.id_registo == "ID_Registo=1, ID_Registo=2" and o.linha


def test_ba_011_a_mensagem_traz_o_registo_a_conta_e_o_valor():
    _, ocorrencias = correr(_ba({"ContaLocal": "07.2", "TipoEconomica": "R"}), "BA", "BA-011", "011")
    o = next(o for o in ocorrencias if o.codigo == "BA-011")
    assert o.id_registo == "ID_Registo=1" and "07.2" in o.mensagem and "«R»" in o.mensagem and "«D»" in o.mensagem


def test_dodes_037_a_exclusao_dos_periodos_futuros_depende_de_haver_valores_so_neles():
    # tudo a zeros: nada a excluir, mas também nada a exigir (TipoOrcamento NA); com E e zeros, verifica-se.
    # Esta primeira afirmação é o PRESSUPOSTO da P-45, ponto 1b (E-093, I-41): se a resposta for que um registo
    # todo a zeros fica excluído, inverte-se aqui (e no verificador).
    assert correr(_dodes({"TipoOrcamento": "E"}), "DODES", "DODES-037", "011")[0] == "aviso"
    assert correr(
        _dodes({"TipoOrcamento": "E", "CompromissosAssumidosParaPeriodosFuturosAnosSeguintes": "2.00"}),
        "DODES", "DODES-037", "011",
    )[0] == "passou"


def test_dodes_006_so_compara_o_mesmo_periodo_futuro():
    dados = _dodes({"ObrigacoesParaPeriodosFuturosAnoNmais1": "5.00", "CompromissosAssumidosParaPeriodosFuturosAnoNmais2": "9.00"})
    resultado, ocorrencias = correr(dados, "DODES", "DODES-006", "011")
    assert resultado == "aviso"
    assert "ObrigacoesParaPeriodosFuturosAnoNmais1 = 5.00" in next(o for o in ocorrencias if o.codigo == "DODES-006").mensagem


def test_blc_044_diz_a_coluna_e_o_que_falta():
    dados = c.blc(registos={"B01": {"ValorAnoCorrente": "10.00"}}, agregadoras={"AT11": {"TotalAnoCorrente": "9.00"}},
                  macros={"AT1": {"TotalAnoCorrente": "9.00"}}, omitir=("B54",))
    _, ocorrencias = correr(dados, "BLC", "BLC-044")
    msgs = [o.mensagem for o in ocorrencias if o.codigo == "BLC-044"]
    assert any("AT11" in m and "coluna TotalAnoCorrente" in m and "no resumo 9.00" in m and "10.00" in m for m in msgs)
    assert any("B54" in m and "Em falta no ficheiro" in m for m in msgs)


def test_dppi_003_diz_a_chave_e_o_resumo():
    dados = c.dppi(registos=_DPPI_REGISTOS, resumo={**_DPPI_RESUMO, "P1": {**_DPPI_RESUMO["P1"], "TotalReceitasGerais": "5.00"}})
    _, ocorrencias = correr(dados, "DPPI", "DPPI-003")
    o = next(o for o in ocorrencias if o.codigo == "DPPI-003")
    assert "NumeroDoProjeto = P1" in o.mensagem and "TotalReceitasGerais = 5.00" in o.mensagem and "4.00" in o.mensagem


def test_vg_002_e_erro_e_diz_o_valor():
    _, ocorrencias = correr(c.blc(plano="POC"), "BLC", "VG-002")
    o = next(o for o in ocorrencias if o.codigo == "VG-002")
    assert o.tipo == "erro" and "PlanoContasLocal «POC»" in o.mensagem and o.caminho == "/BLC/Cabecalho"


# --- conversão das contas e nomes conferidos com o XSD (S5) -----------------------------------------------------


def test_converter_conta_notacao_das_regras_para_a_notacao_do_plano():
    assert [converter_conta(x) for x in ("31", "021", "818", "2431", "0154", "07.1", "07.9.2")] == [
        "31", "02.1", "81.8", "24.3.1", "01.5.4", "07.1", "07.9.2",
    ]


def test_cada_conta_citada_nas_regras_do_ba_existe_no_plano_de_contas_central():
    plano = plano_contas_central(NT2017, nt2017.T_PLANO_CONTAS_CENTRAL)
    inexistentes = [x for x in nt2017.CONTAS_CITADAS if x not in plano]
    assert inexistentes == []
    # e a conta 0154, citada na BA-024 (E7), também
    assert converter_conta("0154") in plano


def test_campos_do_ba_do_lote_2a_conferem_com_o_xsd():
    registo = filhos_xsd("BA", "Registo")
    for campo in nt2017.CAMPOS_BA_010 + ("ContaLocal", "TipoEconomica", "TipoOrcamento", "Projeto", "Atividade"):
        assert campo in registo, campo
    detalhe = filhos_xsd("BA", "DetalheResumo")
    assert {"SaldosEMovimentos", "Debito", "Credito"} <= set(detalhe)
    assert "DetalheResumo" in registo


def test_campos_do_dorec_e_do_dodes_conferem_com_o_xsd():
    for tipo, chave in (("DOREC", nt2017.CHAVE_DOREC), ("DODES", nt2017.CHAVE_DODES)):
        registo = filhos_xsd(tipo, "Registo")
        assert all(k in registo for k in chave), tipo
    registo = filhos_xsd("DODES", "Registo")
    assert len(nt2017.FUTUROS_DODES) == 10 and len(nt2017.OUTROS_DODES) == 16
    assert all(x in registo for x in nt2017.FUTUROS_DODES + nt2017.OUTROS_DODES)
    assert set(nt2017.FUTUROS_DODES) | set(nt2017.OUTROS_DODES) == {p[1] for p in nt2017.PARES_DODES}
    assert {"Projeto", "Atividade", "TipoOrcamento", "Compromissos", "Cabimentos", "Obrigacoes"} <= set(registo)
    dorec = filhos_xsd("DOREC", "Registo")
    for campo in ("ReceitasLiquidadas", "PrevisoesCorrigidas", "ReceitasCobradasLiquidasDePeriodosAnteriores",
                  "ReceitasPorCobrarDePeriodosAnteriores", "ReceitasCobradasLiquidasDoPeriodoCorrente",
                  "ReceitasCobradasLiquidasTotal", "ReceitasCobradasBrutas", "ReceitasPorCobrarFinalDoPeriodo"):
        assert campo in dorec, campo


def test_colunas_do_blc_e_do_dr_conferem_com_o_xsd():
    for tipo in ("BLC", "DR"):
        resumo = filhos_xsd(tipo, "ResumoRubricaAgregadora")
        registo = filhos_xsd(tipo, "Registo")
        for r, g in nt2017.COLUNAS_ANO:
            assert r in resumo and g in registo, (tipo, r, g)
    assert {"TotalAnoCorrente", "TotalAnoAnterior"} <= set(filhos_xsd("BLC", "ResumoMacroRubrica"))
    assert "B35" in __import__("app.normas.tabelas", fromlist=["x"]).tabela_rubricas(NT2017, nt2017.T_BLC).rubricas


def test_campos_do_dppi_conferem_com_o_xsd():
    resumo = [x for x in filhos_xsd("DPPI", "Resumo")
              if x not in ("ID_Resumo", "NumeroDoProjeto", "NivelExecucaoFinanceiraAnual", "NivelExecucaoFinanceiraGlobal")]
    registo = filhos_xsd("DPPI", "Registo")
    assert len(nt2017.PARES_DPPI) == 15
    assert sorted(resumo) == sorted(p[0] for p in nt2017.PARES_DPPI)
    assert all(p[1] in registo for p in nt2017.PARES_DPPI)
    assert all(f in registo for f in nt2017.FONTES_DPPI)
    assert {"NumeroDoProjeto", "RubricaOrcamental", "MontantePrevistoTotal", "MontanteExecutadoAnoN",
            "MontantePrevistoAnoN", "MontanteExecutadoAnosAnteriores", "MontanteExecutadoTotal"} <= set(registo)


def test_campos_do_ec_conferem_com_o_xsd():
    assert "Rubrica" in filhos_xsd("EC", "RegistoPagamento")
    assert "LstPagamentos" in filhos_xsd("EC", "Contrato")


def test_nomes_das_tabelas_do_lote_2a_estao_em_perfil_tabelas():
    for nome in (nt2017.T_BA, nt2017.T_AI, nt2017.T_AFT, nt2017.T_PI, nt2017.T_EC, nt2017.T_DPPI, nt2017.T_PLANOS_CONTAS,
                 nt2017.T_TIPO_RECEITA_DESPESA, nt2017.T_TIPOS_CONTAS_CPLC):
        assert nome in NT2017.tabelas, nome
    for codigo in ("VG-002", "EC-003", "DPPI-006"):
        t = CATALOGO.por_codigo[codigo].tabela_fonte
        assert t and set(t) <= set(NT2017.tabelas)


# =====================================================================================================================
# Parâmetros explícitos (E-096): cada elemento de cada lista de parâmetros tem um caso que só falha com ele.
# As listas escrevem-se aqui como literais, com a fonte em comentário, e nunca se leem de `nt2017.py`: uma mutação da
# constante encolheria também a parametrização e o teste passaria. Todos os casos passam pelo `validar` completo.
# =====================================================================================================================


def _dppi(**kw) -> bytes:
    return c.dppi("011", **kw)


def _falha_de(dados: bytes, tipo: str, regra: str, periodo: str = "011") -> None:
    resultado, ocorrencias = correr(dados, tipo, regra, periodo)
    assert resultado in ("erro", "aviso"), (regra, resultado)
    assert [o for o in ocorrencias if o.codigo == regra], regra


def _passa_de(dados: bytes, tipo: str, regra: str, periodo: str = "011") -> None:
    resultado, ocorrencias = correr(dados, tipo, regra, periodo)
    assert resultado in ("passou", "passou_parcial"), (regra, resultado)
    assert not [o for o in ocorrencias if o.codigo == regra], regra


# Pares (regra, menor, maior) das regras "por chave" (A-34; D-64 para a DODES-006), copiados das listas acima
_REGRAS_DOREC = (
    ("DOREC-001", "ReceitasLiquidadas", "PrevisoesCorrigidas"),
    ("DOREC-002", "ReceitasCobradasLiquidasDePeriodosAnteriores", "ReceitasPorCobrarDePeriodosAnteriores"),
    ("DOREC-003", "ReceitasCobradasLiquidasDoPeriodoCorrente", "ReceitasLiquidadas"),
    ("DOREC-004", "ReceitasCobradasLiquidasTotal", "ReceitasCobradasBrutas"),
)
_REGRAS_DODES = (
    ("DODES-001", "Compromissos", "Cabimentos"),
    ("DODES-002", "Obrigacoes", "Compromissos"),
    ("DODES-003", "DespesasPagasLiquidasDoPeriodoCorrente", "Obrigacoes"),
    ("DODES-004", "DespesasPagasLiquidasDePeriodosAnteriores", "DespesasPorPagarPeriodosAnteriores"),
    ("DODES-005", "DespesasPagasLiquidasTotal", "DespesasPagasBrutas"),
    ("DODES-006", "ObrigacoesParaPeriodosFuturosAnoNmais1", "CompromissosAssumidosParaPeriodosFuturosAnoNmais1"),
    ("DODES-006", "ObrigacoesParaPeriodosFuturosAnosSeguintes", "CompromissosAssumidosParaPeriodosFuturosAnosSeguintes"),
)
# Campos da chave "ao nível do classificador" (A-34) e dois valores distintos válidos no XSD de cada um
_VALORES_CHAVE = {
    "TipoOrcamento": ("E", "I"),
    "Funcional": ("001", "002"),
    "Programa": ("001", "002"),
    "Medida": ("001", "002"),
    "Economica": ("0000000001", "0000000002"),
}
_CHAVE_DOREC_ESCRITA = ("TipoOrcamento", "Programa", "Medida", "Economica")
_CHAVE_DODES_ESCRITA = ("TipoOrcamento", "Funcional", "Programa", "Medida", "Economica")

_CASOS_CHAVE = [
    ("DOREC", regra, menor, maior, campo)
    for regra, menor, maior in _REGRAS_DOREC
    for campo in _CHAVE_DOREC_ESCRITA
] + [
    ("DODES", regra, menor, maior, campo)
    for regra, menor, maior in _REGRAS_DODES
    for campo in _CHAVE_DODES_ESCRITA
]


@pytest.mark.parametrize("tipo, regra, menor, maior, campo", _CASOS_CHAVE, ids=lambda x: str(x))
def test_chave_do_dorec_e_do_dodes_tem_cada_campo(tipo, regra, menor, maior, campo):
    """Dois registos que só diferem num campo da chave não se juntam: o 1.º tem o valor no `menor`, o 2.º no
    `maior`, e a regra falha."""
    um, outro = _VALORES_CHAVE[campo]
    construtor = _dorec if tipo == "DOREC" else _dodes
    dados = construtor({menor: "10.00", campo: um}, {maior: "10.00", campo: outro})
    _falha_de(dados, tipo, regra)


def test_campos_fora_da_chave_somam_no_mesmo_grupo():
    """A-34: `FonteFinanciamento` (e na DODES `Atividade` e `Projeto`) não fazem parte da chave: os dois registos
    somam-se e a regra passa."""
    dados = _dorec({"ReceitasLiquidadas": "10.00", "FonteFinanciamento": "001"},
                   {"PrevisoesCorrigidas": "10.00", "FonteFinanciamento": "002"})
    _passa_de(dados, "DOREC", "DOREC-001")
    for campo, um, outro in (
        ("FonteFinanciamento", "001", "002"), ("Atividade", "001", "002"), ("Projeto", "00001", "00002"),
    ):
        dados = _dodes({"Compromissos": "10.00", campo: um}, {"Cabimentos": "10.00", campo: outro})
        _passa_de(dados, "DODES", "DODES-001")


# BA-013 (contas de despesa, RV p. 8; F2_plano 7.1): notação do plano (`02.1` é a conta `021` das regras)
_CONTAS_BA_013 = ("02.1", "02.2", "02.3", "02.4", "02.5", "02.6", "02.7", "02.8", "02.9",
                  "04.1", "04.2", "04.3", "04.4")
# BA-014 (contas de receita)
_CONTAS_BA_014 = ("01.1", "01.2", "01.3", "01.4", "01.5", "01.6", "01.7", "01.8", "03.1", "03.2")


@pytest.mark.parametrize("conta", _CONTAS_BA_013)
def test_ba_013_cada_conta_citada(conta):
    _falha_de(_ba({"ContaLocal": conta, "TipoEconomica": "R"}), "BA", "BA-013")


@pytest.mark.parametrize("conta", _CONTAS_BA_014)
def test_ba_014_cada_conta_citada(conta):
    _falha_de(_ba({"ContaLocal": conta, "TipoEconomica": "D"}), "BA", "BA-014")


def test_ba_013_e_014_nao_apanham_a_conta_vizinha_nao_citada():
    _passa_de(_ba({"ContaLocal": "04.5", "TipoEconomica": "R"}), "BA", "BA-013")
    _passa_de(_ba({"ContaLocal": "03.3", "TipoEconomica": "D"}), "BA", "BA-014")


# BA-010: os 7 campos das classificações orçamentais (A-31); o XSD do BA admite-os vazios
_CAMPOS_BA_010 = ("Funcional", "Programa", "Medida", "FonteFinanciamento", "Economica", "Atividade", "Projeto")


@pytest.mark.parametrize("campo", _CAMPOS_BA_010)
def test_ba_010_cada_campo_das_classificacoes(campo):
    _falha_de(_ba({"ContaLocal": "01", campo: ""}), "BA", "BA-010")


def test_ba_008_e_023_so_a_conta_citada_e_as_subcontas():
    # BA-008: a conta 818 = 81.8; 81.1 não é dela, 81.8.1 é uma subconta
    _passa_de(_ba({"ContaLocal": "81.1", "BA04": ("5.00", "0.00")}), "BA", "BA-008")
    _falha_de(_ba({"ContaLocal": "81.8.1", "BA04": ("5.00", "0.00")}), "BA", "BA-008")
    # BA-023: a conta 2431 = 24.3.1; 24.3.2 não é dela, 24.3.1.1 é uma subconta
    _passa_de(_ba({"ContaLocal": "24.3.2", "BA04": ("0.00", "3.00")}), "BA", "BA-023")
    _falha_de(_ba({"ContaLocal": "24.3.1.1", "BA04": ("0.00", "3.00")}), "BA", "BA-023")


# BA-011: pares (conta, TipoEconomica) das operações de tesouraria (A-32) e o tipo oposto
_PARES_BA_011 = (("07.1", "R", "D"), ("07.9.1", "R", "D"), ("07.2", "D", "R"), ("07.9.2", "D", "R"))


@pytest.mark.parametrize("conta, tipo, oposto", _PARES_BA_011)
def test_ba_011_cada_par_conta_tipo(conta, tipo, oposto):
    _falha_de(_ba({"ContaLocal": conta, "TipoEconomica": oposto}), "BA", "BA-011")
    _passa_de(_ba({"ContaLocal": conta, "TipoEconomica": tipo}), "BA", "BA-011")


# DPPI-001: as parcelas do Montante Previsto Total (F2_plano 7.1)
_PARCELAS_DPPI_001 = ("MontantePrevistoAnoN", "MontantePrevistoAnoNmais1", "MontantePrevistoAnoNmais2",
                      "MontantePrevistoAnoNmais3", "MontantePrevistoAnoNmais4", "MontantePrevistoAnosSeguintes")


@pytest.mark.parametrize("campo", _PARCELAS_DPPI_001)
def test_dppi_001_cada_parcela_do_previsto(campo):
    _passa_de(_dppi(registos=[{campo: "2.00", "MontantePrevistoTotal": "2.00"}]), "DPPI", "DPPI-001")
    _falha_de(_dppi(registos=[{campo: "2.00"}]), "DPPI", "DPPI-001")


def test_dppi_001_nada_de_fora_entra_nas_parcelas():
    _passa_de(_dppi(registos=[{"MontanteExecutadoAnoN": "5.00"}]), "DPPI", "DPPI-001")


# DPPI-003: os 15 pares (campo do resumo, campo do registo) (F2_plano 7.1)
_PARES_DPPI_003 = (
    ("TotalReceitasGerais", "ReceitasGerais"),
    ("TotalReceitasProprias", "ReceitasProprias"),
    ("TotalFinanciamentoUniaoEuropeia", "FinanciamentoUniaoEuropeia"),
    ("TotalEmprestimos", "Emprestimos"),
    ("TotalFonteDeFinanciamentoNaoDefinida", "FontedeFinanciamentoNaoDefinida"),
    ("TotalMontantePrevistoAnoN", "MontantePrevistoAnoN"),
    ("TotalMontantePrevistoAnoNmais1", "MontantePrevistoAnoNmais1"),
    ("TotalMontantePrevistoAnoNmais2", "MontantePrevistoAnoNmais2"),
    ("TotalMontantePrevistoAnoNmais3", "MontantePrevistoAnoNmais3"),
    ("TotalMontantePrevistoAnoNmais4", "MontantePrevistoAnoNmais4"),
    ("TotalMontantePrevistoAnosSeguintes", "MontantePrevistoAnosSeguintes"),
    ("TotalMontantePrevistoTotal", "MontantePrevistoTotal"),
    ("TotalMontanteExecutadoAnosAnteriores", "MontanteExecutadoAnosAnteriores"),
    ("TotalMontanteExecutadoAnoN", "MontanteExecutadoAnoN"),
    ("TotalMontanteExecutadoTotal", "MontanteExecutadoTotal"),
)


@pytest.mark.parametrize("campo_resumo, campo_registo", _PARES_DPPI_003, ids=lambda x: str(x))
def test_dppi_003_cada_par_do_resumo(campo_resumo, campo_registo):
    registos = [{"NumeroDoProjeto": "P1", campo_registo: "1.00"}]
    _passa_de(_dppi(registos=registos, resumo={"P1": {campo_resumo: "1.00"}}), "DPPI", "DPPI-003")
    _falha_de(_dppi(registos=registos, resumo={"P1": {}}), "DPPI", "DPPI-003")


# --- DPPI por projeto e rubrica (E-099) --------------------------------------------------------------------------------


@pytest.mark.parametrize("regra, parcela, total_campo", [
    ("DPPI-001", "MontantePrevistoAnoN", "MontantePrevistoTotal"),
    ("DPPI-002", "MontanteExecutadoAnoN", "MontanteExecutadoTotal"),
])
def test_dppi_001_e_002_somam_por_projeto_e_rubrica(regra, parcela, total_campo):
    """A-36: "por Projeto e, dentro deste, por rubrica orçamental": as somas do par (projeto, rubrica) é que se
    comparam, não cada registo."""
    primeiro = {"NumeroDoProjeto": "P1", "RubricaOrcamental": "D1", parcela: "4.00", total_campo: "3.00"}
    # mesmo par: 4.00 contra 3.00 + 1.00 fecha (por registo falharia nos dois)
    _passa_de(_dppi(registos=[primeiro, {"NumeroDoProjeto": "P1", "RubricaOrcamental": "D1", total_campo: "1.00"}]),
              "DPPI", regra)
    # rubrica diferente ou projeto diferente: já não se juntam (a chave tem os dois campos)
    for outro in ({"NumeroDoProjeto": "P1", "RubricaOrcamental": "D2"}, {"NumeroDoProjeto": "P2", "RubricaOrcamental": "D1"}):
        _falha_de(_dppi(registos=[primeiro, {**outro, total_campo: "1.00"}]), "DPPI", regra)
    dados = _dppi(registos=[primeiro, {"NumeroDoProjeto": "P1", "RubricaOrcamental": "D2", total_campo: "1.00"}])
    _, ocorrencias = correr(dados, "DPPI", regra, "011")
    mensagens = [o.mensagem for o in ocorrencias if o.codigo == regra]
    assert any("NumeroDoProjeto=P1, RubricaOrcamental=D1" in m and "ID_Registo=1" in m for m in mensagens)


def test_dppi_007_e_008_comparam_por_registo_pressuposto_p_47():
    """PRESSUPOSTO da P-47 (D-66): se a resposta for outra, estas afirmações invertem-se."""
    _falha_de(_dppi(registos=[
        {"MontanteExecutadoAnoN": "5.00", "MontantePrevistoAnoN": "4.00"},
        {"MontanteExecutadoAnoN": "0.00", "MontantePrevistoAnoN": "1.00"},
    ]), "DPPI", "DPPI-008")
    _falha_de(_dppi(registos=[
        {"ReceitasGerais": "3.00", "MontantePrevistoTotal": "2.00"},
        {"MontantePrevistoTotal": "1.00"},
    ]), "DPPI", "DPPI-007")
