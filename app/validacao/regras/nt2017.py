"""Verificadores das regras de conteúdo do NT2017: ligação código -> família + parâmetros (T2.6; F2-T2).

Os nomes de elementos e de tabelas conferem com os XSD de trabalho e com `PERFIS["NT2017"].tabelas`
(testes `test_regras_lote1.py` e `test_cobertura_regras.py`). Os pares do DOREC, do DODES e do DDORC escrevem-se
por extenso, e não se deduzem em tempo de execução.
"""
from __future__ import annotations

from app.validacao.regras.motor import Verificador
from app.validacao.regras.verificadores import (
    ParDeColunas,
    agregado_pela_formula,
    ba_campos_preenchidos_classe_0,
    ba_equilibrio_classe_0,
    ba_pelo_menos_um_registo,
    ba_saldo_final_coerente,
    ba_saldo_nulo,
    ba_tipo_economica,
    coluna_igual_coluna,
    comprimento_do_texto,
    converter_conta,
    cplc_conta_local_sob_a_central,
    igualdade_de_somas,
    menor_ou_igual_por_chave,
    pelo_menos_um_elemento,
    pertence_a_tabela,
    projeto_e_atividade_nao_ambos,
    projeto_ou_atividade_pelo_tipo_de_orcamento,
    resumo_igual_registos,
    soma_em_linha,
    todas_as_rubricas,
    todos,
    total_igual_total,
    valor_nulo,
    valores_unicos,
)
from app.validacao.tabelas_fonte import ids_unicos, rubricas_nas_tabelas

T_DTAS = "NT2017n1_RubricasDTAS.xml"
T_DDORC = "NT2017n1_RubricasDDORC_2019.xml"
T_BLC = "NT2017n1_RubricasBLC_2019.xml"
T_DR = "NT2017n1_RubricasDR_Desde2022.xml"
T_DAPL = "NT2017n1_RubricasDAPL_2019.xml"
T_DFC = "NT2017n1_RubricasDFC_2019.xml"
T_BA = "NT2017n1_RubricasBA.xml"
T_AI = "NT2017n1_RubricasAI.xml"
T_AFT = "NT2017n1_RubricasAFT.xml"
T_PI = "NT2017n1_RubricasPI.xml"
T_EC = "NT2017n1_RubricasEC_2019.xml"
T_DPPI = "NT2017n1_RubricasDPPI_2019.xml"
T_PLANOS_CONTAS = "NT2017n1_PlanosContas.xml"
T_PLANO_CONTAS_CENTRAL = "NT2017n1_PlanoContasCentral_Desde2022.xml"
T_TIPO_RECEITA_DESPESA = "NT2017n1_TipoReceitaDespesa.xml"
T_TIPOS_CONTAS_CPLC = "NT2017n1_TiposContasCPLC.xml"

_REGISTOS = "Registos/Registo"


def _inteiro(texto: str) -> int:
    return int(texto)


# --- DTAS-001 e DTAS-002 (F2-A2, F2-A3) ---------------------------------------------------------------------

_ANTIGUIDADE = (
    "IntervalosAntiguidadeDividaVencidaMenor90Dias",
    "IntervalosAntiguidadeDividaVencidaDe90a180Dias",
    "IntervalosAntiguidadeDividaVencidaDe180a365Dias",
    "IntervalosAntiguidadeDividaVencidaMaior365Dias",
)

LINHAS_DTAS_001 = (
    (
        "Registos/Registo",
        (("DividaVincendaCurtoPrazo", 1),) + tuple((campo, 1) for campo in _ANTIGUIDADE),
        "TotalDividaPorNaturezaDespesaCurtoPrazo",
        ("[A] + [C]", "[F]"),
    ),
    (
        "Resumo/ResumoRubricaAgregadora",
        (("TotalDividaVincendaCurtoPrazo", 1),) + tuple(("Total" + campo, 1) for campo in _ANTIGUIDADE),
        "TotalDividaPorNaturezaDespesaCurtoPrazo",
        ("[A] + [C]", "[F]"),
    ),
    (
        "Resumo/ResumoMacroRubrica",
        (("TotalDividaVincendaCurtoPrazo", 1),) + tuple(("Total" + campo, 1) for campo in _ANTIGUIDADE),
        "TotalDividaPorNaturezaDespesaCurtoPrazo",
        ("[A] + [C]", "[F]"),
    ),
)
DTAS_001 = soma_em_linha(LINHAS_DTAS_001)

LINHAS_DTAS_002 = (
    ("Registos/Registo", (("DividaVincendaMedioLongoPrazo", 1),), "TotalDividaPorNaturezaDespesaMedioLongoPrazo", ("[B]", "[G]")),
    (
        "Resumo/ResumoRubricaAgregadora",
        (("TotalDividaVincendaMedioLongoPrazo", 1),),
        "TotalDividaPorNaturezaDespesaMedioLongoPrazo",
        ("[B]", "[G]"),
    ),
    (
        "Resumo/ResumoMacroRubrica",
        (("TotalDividaVincendaMedioLongoPrazo", 1),),
        "TotalDividaPorNaturezaDespesaMedioLongoPrazo",
        ("[B]", "[G]"),
    ),
)
DTAS_002 = soma_em_linha(LINHAS_DTAS_002)

# --- DDORC-003 a 010 (F2-A6) -----------------------------------------------------------------------------

COLUNAS_DDORC = (
    ("TotalReceitasProprias", "ReceitasProprias"),
    ("TotalReceitasGerais", "ReceitasGerais"),
    ("TotalFinanciamentoUniaoEuropeia", "FinanciamentoUniaoEuropeia"),
    ("TotalEmprestimos", "Emprestimos"),
    ("TotalFundosAlheios", "FundosAlheios"),
    ("TotalGeral", "Total"),
    ("TotalGeralAnoAnterior", "TotalAnoAnterior"),
)


def _ddorc(codigo_agregadora: str) -> Verificador:
    return agregado_pela_formula(T_DDORC, (codigo_agregadora,), COLUNAS_DDORC, "Resumo/RubricasAgregadoras", None, _REGISTOS)


# --- DOREC-023 e DODES-036 ---------------------------------------------------------------------------------

PARES_DOREC = (
    ("TotalPrevisoesCorrigidas", "PrevisoesCorrigidas"),
    ("TotalPrevisoesPorLiquidar", "PrevisoesPorLiquidar"),
    ("TotalReceitasPorCobrarDePeriodosAnteriores", "ReceitasPorCobrarDePeriodosAnteriores"),
    ("TotalReceitasLiquidadas", "ReceitasLiquidadas"),
    ("TotalLiquidacoesAnuladas", "LiquidacoesAnuladas"),
    ("TotalReceitasCobradasBrutas", "ReceitasCobradasBrutas"),
    ("TotalReembolsosRestituicoesEmitidos", "ReembolsosRestituicoesEmitidos"),
    ("TotalReembolsosRestituicoesPagos", "ReembolsosRestituicoesPagos"),
    ("TotalReceitasCobradasLiquidasDePeriodosAnteriores", "ReceitasCobradasLiquidasDePeriodosAnteriores"),
    ("TotalReceitasCobradasLiquidasDoPeriodoCorrente", "ReceitasCobradasLiquidasDoPeriodoCorrente"),
    ("TotalGeralReceitasCobradasLiquidas", "ReceitasCobradasLiquidasTotal"),
    ("TotalRecebimentosDiferidos", "RecebimentosDiferidos"),
    ("TotalReceitasPorCobrarFinalDoPeriodo", "ReceitasPorCobrarFinalDoPeriodo"),
    ("TotalLiquidacoesDePeriodosFuturosAnoNmais1", "LiquidacoesDePeriodosFuturosAnoNmais1"),
    ("TotalLiquidacoesDePeriodosFuturosAnoNmais2", "LiquidacoesDePeriodosFuturosAnoNmais2"),
    ("TotalLiquidacoesDePeriodosFuturosAnoNmais3", "LiquidacoesDePeriodosFuturosAnoNmais3"),
    ("TotalLiquidacoesDePeriodosFuturosAnoNmais4", "LiquidacoesDePeriodosFuturosAnoNmais4"),
    ("TotalLiquidacoesDePeriodosFuturosAnosSeguintes", "LiquidacoesDePeriodosFuturosAnosSeguintes"),
)
OPCIONAIS_DOREC = frozenset({"TotalRecebimentosDiferidos", "RecebimentosDiferidos"})

PARES_DODES = (
    ("TotalDespesasPorPagarPeriodosAnteriores", "DespesasPorPagarPeriodosAnteriores"),
    ("TotalDotacoesCorrigidas", "DotacoesCorrigidas"),
    ("TotalCativos", "Cativos"),
    ("TotalDescativos", "Descativos"),
    ("TotalDotacoesDisponiveis", "DotacoesDisponiveis"),
    ("TotalCabimentos", "Cabimentos"),
    ("TotalCompromissos", "Compromissos"),
    ("TotalObrigacoes", "Obrigacoes"),
    ("TotalDespesasPagasBrutas", "DespesasPagasBrutas"),
    ("TotalReposicoesAbatidasAosPagamentosEmitidas", "ReposicoesAbatidasAosPagamentosEmitidas"),
    ("TotalReposicoesAbatidasAosPagamentosRecebidas", "ReposicoesAbatidasAosPagamentosRecebidas"),
    ("TotalDespesasPagasLiquidasDePeriodosAnteriores", "DespesasPagasLiquidasDePeriodosAnteriores"),
    ("TotalDespesasPagasLiquidasDoPeriodoCorrente", "DespesasPagasLiquidasDoPeriodoCorrente"),
    ("TotalGeralDespesasPagasLiquidas", "DespesasPagasLiquidasTotal"),
    ("TotalCompromissosATransitar", "CompromissosATransitar"),
    ("TotalObrigacoesPorPagar", "ObrigacoesPorPagar"),
    ("TotalCompromissosAssumidosParaPeriodosFuturosAnoNmais1", "CompromissosAssumidosParaPeriodosFuturosAnoNmais1"),
    ("TotalCompromissosAssumidosParaPeriodosFuturosAnoNmais2", "CompromissosAssumidosParaPeriodosFuturosAnoNmais2"),
    ("TotalCompromissosAssumidosParaPeriodosFuturosAnoNmais3", "CompromissosAssumidosParaPeriodosFuturosAnoNmais3"),
    ("TotalCompromissosAssumidosParaPeriodosFuturosAnoNmais4", "CompromissosAssumidosParaPeriodosFuturosAnoNmais4"),
    ("TotalCompromissosAssumidosParaPeriodosFuturosAnosSeguintes", "CompromissosAssumidosParaPeriodosFuturosAnosSeguintes"),
    ("TotalObrigacoesParaPeriodosFuturosAnoNmais1", "ObrigacoesParaPeriodosFuturosAnoNmais1"),
    ("TotalObrigacoesParaPeriodosFuturosAnoNmais2", "ObrigacoesParaPeriodosFuturosAnoNmais2"),
    ("TotalObrigacoesParaPeriodosFuturosAnoNmais3", "ObrigacoesParaPeriodosFuturosAnoNmais3"),
    ("TotalObrigacoesParaPeriodosFuturosAnoNmais4", "ObrigacoesParaPeriodosFuturosAnoNmais4"),
    ("TotalObrigacoesParaPeriodosFuturosAnosSeguintes", "ObrigacoesParaPeriodosFuturosAnosSeguintes"),
)

# --- BA-020 ------------------------------------------------------------------------------------------------

PARES_BA = (("Debito", "Debito"), ("Credito", "Credito"))

# --- lote 2a: prioridade 2 (PLANO 7.1) ----------------------------------------------------------------------------

# DOREC-001 a 004 e DODES-001 a 005: "ao nível do classificador" (A-34); DODES-006: a mesma chave (D-64)
CHAVE_DOREC = ("TipoOrcamento", "Programa", "Medida", "Economica")
CHAVE_DODES = ("TipoOrcamento", "Funcional", "Programa", "Medida", "Economica")

SUFIXOS_FUTUROS = ("AnoNmais1", "AnoNmais2", "AnoNmais3", "AnoNmais4", "AnosSeguintes")
# DODES-037: os 10 campos de períodos futuros, a que a parte E/I não se aplica (D-62)
FUTUROS_DODES = tuple(
    f"{nome}{sufixo}"
    for nome in ("CompromissosAssumidosParaPeriodosFuturos", "ObrigacoesParaPeriodosFuturos")
    for sufixo in SUFIXOS_FUTUROS
)
OUTROS_DODES = tuple(registo for _, registo in PARES_DODES if registo not in FUTUROS_DODES)

# BLC-044, DR-001 e DR-025: colunas (resumo, registo)
COLUNAS_ANO = (("TotalAnoCorrente", "ValorAnoCorrente"), ("TotalAnoAnterior", "ValorAnoAnterior"))
CODIGOS_BLC_044 = ("AT11", "AT12", "P11", "P12", "PL11", "AT1", "P1", "PL1", "PL1P1")  # 5 agregadoras e 4 macros
RESUMO_AGREGADORAS = "Resumo/ResumoRubricaAgregadora"
RESUMO_MACROS = "Resumo/ResumoMacroRubrica"

# BA: campos das classificações orçamentais (BA-010, A-31) e contas das regras (notação das regras; convertem-se
# para a notação do plano com `converter_conta`, A-29)
CAMPOS_BA_010 = ("Funcional", "Programa", "Medida", "FonteFinanciamento", "Economica", "Atividade", "Projeto")
CONTAS_BA_003 = ("31",)
CONTAS_BA_008 = ("818",)
CONTAS_BA_023 = ("2431",)
CONTAS_BA_011 = (("07.1", "R"), ("07.9.1", "R"), ("07.2", "D"), ("07.9.2", "D"))
CONTAS_BA_013 = ("021", "022", "023", "024", "025", "026", "027", "028", "029", "041", "042", "043", "044")
CONTAS_BA_014 = ("011", "012", "013", "014", "015", "016", "017", "018", "031", "032")
CONTAS_CITADAS = (
    tuple(converter_conta(c) for c in CONTAS_BA_003 + CONTAS_BA_008 + CONTAS_BA_023 + CONTAS_BA_013 + CONTAS_BA_014)
    + tuple(c for c, _ in CONTAS_BA_011)
    + ("02",)  # BA-022
)

# DPPI (D-53: colunas [20] e [21])
# DPPI-001 e DPPI-002: "por Projeto e, dentro deste, por rubrica orçamental" (A-36)
CHAVE_DPPI = ("NumeroDoProjeto", "RubricaOrcamental")
_PREVISTO = tuple(f"MontantePrevisto{sufixo}" for sufixo in ("AnoN", *SUFIXOS_FUTUROS))
PARES_DPPI = (
    ("TotalReceitasGerais", "ReceitasGerais"),
    ("TotalReceitasProprias", "ReceitasProprias"),
    ("TotalFinanciamentoUniaoEuropeia", "FinanciamentoUniaoEuropeia"),
    ("TotalEmprestimos", "Emprestimos"),
    ("TotalFonteDeFinanciamentoNaoDefinida", "FontedeFinanciamentoNaoDefinida"),
    *(("Total" + campo, campo) for campo in _PREVISTO),
    ("TotalMontantePrevistoTotal", "MontantePrevistoTotal"),
    ("TotalMontanteExecutadoAnosAnteriores", "MontanteExecutadoAnosAnteriores"),
    ("TotalMontanteExecutadoAnoN", "MontanteExecutadoAnoN"),
    ("TotalMontanteExecutadoTotal", "MontanteExecutadoTotal"),
)
FONTES_DPPI = (
    "ReceitasGerais", "ReceitasProprias", "FinanciamentoUniaoEuropeia", "Emprestimos", "FontedeFinanciamentoNaoDefinida",
)

# --- lote 2b: AI, AFT, PI e CPLC (F2_plano 7.2) --------------------------------------------------------------------


def _pares_adicoes_e_diminuicoes(
    quadro_principal: str, resumo_principal: str, quadro_adicoes: str, resumo_adicoes: str,
    quadro_diminuicoes: str, resumo_diminuicoes: str, resumos_por_chave: tuple[tuple[str, str], ...],
) -> tuple[tuple[ParDeColunas, ...], tuple[ParDeColunas, ...]]:
    """Os pares de colunas das regras 002 (adições) e 003 (diminuições) de um modelo: no registo, a chave é a `Rubrica`
    e a coluna do total é `Total`; em cada linha de resumo (`resumos_por_chave`: (elemento, chave)), `TotalGeral`
    contra `TotalAdicoes`/`TotalDiminuicoes`.

    As linhas de resumo (a linha "total" de cada quadro do layout) comparam-se pelo PRESSUPOSTO da P-48 (D-67; E-106).
    Se a resposta for (b), retira-se o ciclo dos resumos (é o único sítio)."""
    adicoes =[(f"registos de {quadro_adicoes}", f"{quadro_adicoes}/Registos/Registo",
                f"{quadro_principal}/Registos/Registo", "Rubrica", "Total", "Adicoes")]
    diminuicoes = [(f"registos de {quadro_diminuicoes}", f"{quadro_diminuicoes}/Registos/Registo",
                    f"{quadro_principal}/Registos/Registo", "Rubrica", "Total", "Diminuicoes")]
    # PRESSUPOSTO da P-48 (D-67; E-106): as linhas de resumo (a linha "total") também se comparam. Se a resposta for (b),
    # retira-se este ciclo (é o único sítio).
    for elemento, chave in resumos_por_chave:
        adicoes.append((f"resumo ({elemento}) de {quadro_adicoes}", f"{resumo_adicoes}/{elemento}",
                        f"{resumo_principal}/{elemento}", chave, "TotalGeral", "TotalAdicoes"))
        diminuicoes.append((f"resumo ({elemento}) de {quadro_diminuicoes}", f"{resumo_diminuicoes}/{elemento}",
                            f"{resumo_principal}/{elemento}", chave, "TotalGeral", "TotalDiminuicoes"))
    return tuple(adicoes), tuple(diminuicoes)


# AI: o resumo de cada quadro é um só elemento `Resumo`, com a chave `RubricaAgregadora`
_AI_ADICOES, _AI_DIMINUICOES = _pares_adicoes_e_diminuicoes(
    "AtivosIntangiveis", "AtivosIntangiveis", "AtivosIntangiveisDesagregacaoAdicoes",
    "AtivosIntangiveisDesagregacaoAdicoes", "AtivosIntangiveisDesagregacaoDiminuicoes",
    "AtivosIntangiveisDesagregacaoDiminuicoes", (("Resumo", "RubricaAgregadora"),),
)
# AFT: o resumo tem `MacroRubricas` (chave `MacroRubrica`) e `RubricasAgregadoras` (chave `RubricaAgregadora`)
_AFT_ADICOES, _AFT_DIMINUICOES = _pares_adicoes_e_diminuicoes(
    "AtivosFixosTangiveis", "AtivosFixosTangiveis/ResumoAFT", "AtivosFixosTangiveisDesagregacaoAdicoes",
    "AtivosFixosTangiveisDesagregacaoAdicoes/ResumoAFTDesagregacaoAdicoes", "AtivosFixosTangiveisDesagregacaoDiminuicoes",
    "AtivosFixosTangiveisDesagregacaoDiminuicoes/ResumoAFTDesagregacaoDiminuicoes",
    (("RubricasAgregadoras", "RubricaAgregadora"), ("MacroRubricas", "MacroRubrica")),
)
# PI: os dois modelos (D-23), cada um com os seus três quadros, e um só `Resumo` por quadro
_MODELOS_PI = ("ModeloJustoValor", "ModeloCusto")
_PI_PARES = [
    _pares_adicoes_e_diminuicoes(
        f"{m}/PropriedadesInvestimento", f"{m}/PropriedadesInvestimento",
        f"{m}/PropriedadesInvestimentoDesagregacaoAdicoes", f"{m}/PropriedadesInvestimentoDesagregacaoAdicoes",
        f"{m}/PropriedadesInvestimentoDesagregacaoDiminuicoes", f"{m}/PropriedadesInvestimentoDesagregacaoDiminuicoes",
        (("Resumo", "RubricaAgregadora"),),
    )
    for m in _MODELOS_PI
]
_PI_ADICOES = tuple(p for adicoes, _ in _PI_PARES for p in adicoes)
_PI_DIMINUICOES = tuple(p for _, diminuicoes in _PI_PARES for p in diminuicoes)

# AI/AFT/PI-005 "todas as rubricas" em cada quadro (F2-A4): o bloco de registos de cada quadro
_QUADROS_AI = (
    "AtivosIntangiveis", "AtivosIntangiveisDesagregacaoAdicoes", "AtivosIntangiveisDesagregacaoDiminuicoes",
)
_QUADROS_AFT = (
    "AtivosFixosTangiveis", "AtivosFixosTangiveisDesagregacaoAdicoes", "AtivosFixosTangiveisDesagregacaoDiminuicoes",
)
_QUADROS_PI = tuple(
    f"{m}/PropriedadesInvestimento{q}"
    for m in _MODELOS_PI
    for q in ("", "DesagregacaoAdicoes", "DesagregacaoDiminuicoes")
)


def _rubricas_em_cada_quadro(tabela: str, quadros: tuple[str, ...]) -> Verificador:
    return todos(*(todas_as_rubricas(tabela, (f"{q}/Registos/Registo",)) for q in quadros))


# CPLC: as contas locais estão em `ContasCentrais/ContaCentral/ContasLocais/ContaLocal`
_CONTAS_LOCAIS = "ContasCentrais/ContaCentral/ContasLocais/ContaLocal"

# APP-TAB-01 (A-09): tabela de rubricas de cada tipo de ficheiro e tabelas pequenas
TABELAS_POR_TIPO = {
    "DDORC": T_DDORC, "DTAS": T_DTAS, "BLC": T_BLC, "DR": T_DR, "DAPL": T_DAPL, "DFC": T_DFC,
    "AI": T_AI, "AFT": T_AFT, "PI": T_PI,
}
SALDOS_POR_TIPO = {"BA": T_BA}
# (tabela, elemento, conversão): conversão = o tipo do campo no XSD (F2-T12; E-097): `_inteiro` para `xs:integer`,
# `None` para texto
PEQUENAS_POR_TIPO = {
    "DOREC": ((T_TIPO_RECEITA_DESPESA, "TipoReceitaDespesa", _inteiro),),
    "DODES": ((T_TIPO_RECEITA_DESPESA, "TipoReceitaDespesa", _inteiro),),
    "CPLC": ((T_TIPOS_CONTAS_CPLC, "TipoConta", None),),
}

# --- o registo ---------------------------------------------------------------------------------------------

REGRAS: dict[str, Verificador] = {
    "DTAS-001": DTAS_001,
    "DTAS-002": DTAS_002,
    "DTAS-005": todas_as_rubricas(T_DTAS, (_REGISTOS,)),
    "DDORC-003": _ddorc("RA02"),
    "DDORC-004": _ddorc("RA03"),
    "DDORC-005": _ddorc("RA04"),
    "DDORC-006": _ddorc("RA05"),
    "DDORC-007": _ddorc("DA01"),
    "DDORC-008": _ddorc("DA02"),
    "DDORC-009": _ddorc("DA03"),
    "DDORC-010": _ddorc("DA04"),
    "DDORC-012": todas_as_rubricas(T_DDORC, (_REGISTOS,)),
    "BLC-060": todas_as_rubricas(T_BLC, (_REGISTOS,)),
    "DR-027": todas_as_rubricas(T_DR, (_REGISTOS,)),
    "DAPL-002": todas_as_rubricas(T_DAPL, (_REGISTOS,)),
    "DFC-004": todas_as_rubricas(T_DFC, (_REGISTOS, "RegistosConciliacao/Conciliacao")),
    "BA-020": resumo_igual_registos(
        "LstResumo/Resumo", "SaldosEMovimentos", "Registos/Registo/DetalheResumo", "SaldosEMovimentos", PARES_BA
    ),
    "DOREC-023": resumo_igual_registos(
        "Resumo/ResumoPorTipoDespesaReceita", "TipoReceitaDespesa", _REGISTOS, "TipoReceitaDespesa",
        PARES_DOREC, _inteiro, OPCIONAIS_DOREC,
    ),
    "DODES-036": resumo_igual_registos(
        "Resumo/ResumoPorTipoDespesaReceita", "TipoReceitaDespesa", _REGISTOS, "TipoReceitaDespesa",
        PARES_DODES, _inteiro,
    ),
    # --- lote 2a ---
    "VG-002": pertence_a_tabela(T_PLANOS_CONTAS, "Cabecalho", "PlanoContasLocal", "pequena"),
    "BA-001": ba_equilibrio_classe_0(),
    "BA-003": ba_saldo_nulo(tuple(converter_conta(c) for c in CONTAS_BA_003)),
    "BA-008": ba_saldo_nulo(tuple(converter_conta(c) for c in CONTAS_BA_008)),
    "BA-010": ba_campos_preenchidos_classe_0(CAMPOS_BA_010),
    "BA-011": ba_tipo_economica(CONTAS_BA_011),
    "BA-012": ba_pelo_menos_um_registo(),
    "BA-013": ba_tipo_economica(tuple((converter_conta(c), "D") for c in CONTAS_BA_013)),
    "BA-014": ba_tipo_economica(tuple((converter_conta(c), "R") for c in CONTAS_BA_014)),
    "BA-017": projeto_e_atividade_nao_ambos(_REGISTOS, so_classe_0=True),
    "BA-021": ba_saldo_final_coerente(),
    "BA-022": projeto_ou_atividade_pelo_tipo_de_orcamento(_REGISTOS, conta="02"),
    "BA-023": ba_saldo_nulo(tuple(converter_conta(c) for c in CONTAS_BA_023)),
    "DOREC-001": menor_ou_igual_por_chave(_REGISTOS, CHAVE_DOREC, "ReceitasLiquidadas", "PrevisoesCorrigidas"),
    "DOREC-002": menor_ou_igual_por_chave(
        _REGISTOS, CHAVE_DOREC, "ReceitasCobradasLiquidasDePeriodosAnteriores", "ReceitasPorCobrarDePeriodosAnteriores"
    ),
    "DOREC-003": menor_ou_igual_por_chave(
        _REGISTOS, CHAVE_DOREC, "ReceitasCobradasLiquidasDoPeriodoCorrente", "ReceitasLiquidadas"
    ),
    "DOREC-004": menor_ou_igual_por_chave(
        _REGISTOS, CHAVE_DOREC, "ReceitasCobradasLiquidasTotal", "ReceitasCobradasBrutas"
    ),
    "DOREC-005": valor_nulo(_REGISTOS, ("ReceitasPorCobrarFinalDoPeriodo",)),
    "DODES-001": menor_ou_igual_por_chave(_REGISTOS, CHAVE_DODES, "Compromissos", "Cabimentos"),
    "DODES-002": menor_ou_igual_por_chave(_REGISTOS, CHAVE_DODES, "Obrigacoes", "Compromissos"),
    "DODES-003": menor_ou_igual_por_chave(
        _REGISTOS, CHAVE_DODES, "DespesasPagasLiquidasDoPeriodoCorrente", "Obrigacoes"
    ),
    "DODES-004": menor_ou_igual_por_chave(
        _REGISTOS, CHAVE_DODES, "DespesasPagasLiquidasDePeriodosAnteriores", "DespesasPorPagarPeriodosAnteriores"
    ),
    "DODES-005": menor_ou_igual_por_chave(_REGISTOS, CHAVE_DODES, "DespesasPagasLiquidasTotal", "DespesasPagasBrutas"),
    "DODES-006": todos(
        *(
            menor_ou_igual_por_chave(
                _REGISTOS, CHAVE_DODES, f"ObrigacoesParaPeriodosFuturos{s}", f"CompromissosAssumidosParaPeriodosFuturos{s}"
            )
            for s in SUFIXOS_FUTUROS
        )
    ),
    "DODES-007": valor_nulo(_REGISTOS, ("CompromissosATransitar",)),
    "DODES-008": valor_nulo(_REGISTOS, ("ObrigacoesPorPagar",)),
    "DODES-037": todos(
        projeto_e_atividade_nao_ambos(_REGISTOS),
        projeto_ou_atividade_pelo_tipo_de_orcamento(_REGISTOS, futuros=FUTUROS_DODES, outros=OUTROS_DODES),
    ),
    "BLC-001": total_igual_total(
        (RESUMO_MACROS, "MacroRubrica", "AT1"), (RESUMO_MACROS, "MacroRubrica", "PL1P1"),
        ("TotalAnoCorrente", "TotalAnoAnterior"),
    ),
    "BLC-028": valor_nulo(_REGISTOS, ("ValorAnoCorrente", "ValorAnoAnterior"), ("Rubrica", "B35")),
    "BLC-044": agregado_pela_formula(T_BLC, CODIGOS_BLC_044, COLUNAS_ANO, RESUMO_AGREGADORAS, RESUMO_MACROS, _REGISTOS),
    "DR-001": agregado_pela_formula(T_DR, ("DRX04",), COLUNAS_ANO, RESUMO_AGREGADORAS, None, _REGISTOS),
    "DR-025": agregado_pela_formula(
        T_DR, ("DRX01", "DRX02", "DRX03", "DRX04"), COLUNAS_ANO, RESUMO_AGREGADORAS, None, _REGISTOS
    ),
    "EC-003": pertence_a_tabela(T_EC, "Registos/Contrato/LstPagamentos/RegistoPagamento", "Rubrica"),
    "DPPI-001": igualdade_de_somas(
        _REGISTOS,
        _PREVISTO,
        ("MontantePrevistoTotal",),
        ("MontantePrevistoAnoN + AnoNmais1 a AnoNmais4 + AnosSeguintes", "MontantePrevistoTotal"),
        chave=CHAVE_DPPI,
    ),
    "DPPI-002": igualdade_de_somas(
        _REGISTOS,
        ("MontanteExecutadoAnosAnteriores", "MontanteExecutadoAnoN"),
        ("MontanteExecutadoTotal",),
        ("MontanteExecutadoAnosAnteriores + MontanteExecutadoAnoN", "MontanteExecutadoTotal"),
        chave=CHAVE_DPPI,
    ),
    "DPPI-003": resumo_igual_registos("LstResumo/Resumo", "NumeroDoProjeto", _REGISTOS, "NumeroDoProjeto", PARES_DPPI),
    # --- lote 2b ---
    "AI-002": coluna_igual_coluna(_AI_ADICOES),
    "AI-003": coluna_igual_coluna(_AI_DIMINUICOES),
    "AI-005": _rubricas_em_cada_quadro(T_AI, _QUADROS_AI),
    "AFT-002": coluna_igual_coluna(_AFT_ADICOES),
    "AFT-003": coluna_igual_coluna(_AFT_DIMINUICOES),
    "AFT-005": _rubricas_em_cada_quadro(T_AFT, _QUADROS_AFT),
    "PI-002": coluna_igual_coluna(_PI_ADICOES),
    "PI-003": coluna_igual_coluna(_PI_DIMINUICOES),
    "PI-005": _rubricas_em_cada_quadro(T_PI, _QUADROS_PI),
    "CPLC-001": pelo_menos_um_elemento(_CONTAS_LOCAIS, "ContaLocal"),
    "CPLC-006": comprimento_do_texto(_CONTAS_LOCAIS, "Descricao", 150),  # só o máximo do texto da regra (A-37; E-105)
    "CPLC-008": cplc_conta_local_sob_a_central(T_TIPOS_CONTAS_CPLC, T_PLANO_CONTAS_CENTRAL),
    "CPLC-009": pertence_a_tabela(T_PLANO_CONTAS_CENTRAL, "ContasCentrais/ContaCentral", "ContaCentral", "plano"),
    "CPLC-011": valores_unicos(_CONTAS_LOCAIS, "ContaLocal"),
    "DPPI-006": pertence_a_tabela(T_DPPI, _REGISTOS, "RubricaOrcamental"),
    # DPPI-007 e DPPI-008: por registo, PRESSUPOSTO da P-47 (D-66; E-099)
    "DPPI-007": igualdade_de_somas(
        _REGISTOS,
        FONTES_DPPI,
        ("MontantePrevistoTotal", "MontanteExecutadoAnosAnteriores"),
        ("RG + RP + UE + EMPR + ND", "MontantePrevistoTotal + MontanteExecutadoAnosAnteriores"),
    ),
    # por registo: PRESSUPOSTO da P-47 (D-66; E-099)
    "DPPI-008": menor_ou_igual_por_chave(_REGISTOS, None, "MontanteExecutadoAnoN", "MontantePrevistoAnoN"),
}

# Verificações da aplicação, sem regra numerada (F2-T9; E-092): código -> (tipo da ocorrência, verificador, tipos de
# ficheiro a que se aplica; `None` = todos). Um tipo fora da lista não tem linha de resultado.
VERIFICACOES_APP: dict[str, tuple[str, Verificador, frozenset[str] | None]] = {
    # sem EC nem DPPI: têm a EC-003 e a DPPI-006 (I-42)
    "APP-TAB-01": (
        "erro",
        rubricas_nas_tabelas(TABELAS_POR_TIPO, PEQUENAS_POR_TIPO, SALDOS_POR_TIPO),
        frozenset(TABELAS_POR_TIPO) | frozenset(SALDOS_POR_TIPO) | frozenset(PEQUENAS_POR_TIPO),
    ),
    "APP-ID-01": ("aviso", ids_unicos(), None),
}
