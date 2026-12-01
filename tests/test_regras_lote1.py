"""T2.6-1: as 19 regras da prioridade 1, com um caso que passa e um que falha por regra (PLANO 6.5 e 6.6).

Os valores dos resumos escrevem-se à mão em cada caso (valores sintéticos, inventados para o efeito).
"""
from __future__ import annotations

import pytest
from lxml import etree

import construtores as c
from app.normas.perfis import PERFIS
from app.normas.tabelas import tabela_rubricas
from app.validacao.regras import nt2017
from casos import Caso, caso, correr, relatorio, resultado_de, verificar_caso

NT2017 = PERFIS["NT2017"]
XS = "{http://www.w3.org/2001/XMLSchema}"

# --- DTAS-001, 002, 005 ------------------------------------------------------------------------------------

_CURTO_OK = {
    "DividaVincendaCurtoPrazo": "10.00",
    "IntervalosAntiguidadeDividaVencidaMenor90Dias": "5.00",
    "TotalDividaPorNaturezaDespesaCurtoPrazo": "15.00",
}
_CURTO_RESUMO_OK = {
    "TotalDividaVincendaCurtoPrazo": "10.00",
    "TotalIntervalosAntiguidadeDividaVencidaMenor90Dias": "5.00",
    "TotalDividaPorNaturezaDespesaCurtoPrazo": "15.00",
}
_MEDIO_OK = {"DividaVincendaMedioLongoPrazo": "7.00", "TotalDividaPorNaturezaDespesaMedioLongoPrazo": "7.00"}
_MEDIO_RESUMO_OK = {"TotalDividaVincendaMedioLongoPrazo": "7.00", "TotalDividaPorNaturezaDespesaMedioLongoPrazo": "7.00"}


def _dtas_curto(registo=None, agregadora=None):
    return c.dtas(
        registos={"DTAS111": registo or _CURTO_OK},
        agregadoras={"DTAS11": agregadora or _CURTO_RESUMO_OK},
        macros={"DTAS1": _CURTO_RESUMO_OK},
    )


def _dtas_medio(registo=None):
    return c.dtas(
        registos={"DTAS111": registo or _MEDIO_OK},
        agregadoras={"DTAS11": _MEDIO_RESUMO_OK},
        macros={"DTAS1": _MEDIO_RESUMO_OK},
    )


CASOS: list[Caso] = [
    caso("DTAS-001", "passa", _dtas_curto, "DTAS", "[A] 10.00 + [1] 5.00 = [F] 15.00, com resumos coerentes"),
    caso("DTAS-001", "falha", lambda: _dtas_curto(registo={**_CURTO_OK, "TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"}),
         "DTAS", "[F] do registo 14.00"),
    caso("DTAS-001", "falha",
         lambda: _dtas_curto(agregadora={**_CURTO_RESUMO_OK, "TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"}),
         "DTAS", "erro só na linha ResumoRubricaAgregadora (F2-A3)"),
    caso("DTAS-002", "passa", _dtas_medio, "DTAS", "[B] 7.00 = [G] 7.00"),
    caso("DTAS-002", "falha", lambda: _dtas_medio({**_MEDIO_OK, "TotalDividaPorNaturezaDespesaMedioLongoPrazo": "6.00"}),
         "DTAS", "[G] 6.00"),
    caso("DTAS-005", "passa", c.dtas, "DTAS", "as 20 rubricas"),
    caso("DTAS-005", "falha", lambda: c.dtas(omitir=("DTAS251",)), "DTAS", "sem DTAS251"),
]

# --- DDORC-003 a 010 e 012 -------------------------------------------------------------------------------

_AGREGADORA_DA_REGRA = {
    "DDORC-003": "RA02", "DDORC-004": "RA03", "DDORC-005": "RA04", "DDORC-006": "RA05",
    "DDORC-007": "DA01", "DDORC-008": "DA02", "DDORC-009": "DA03", "DDORC-010": "DA04",
}
_DEZ = {"TotalReceitasProprias": "10.00", "TotalGeral": "10.00"}


def _ddorc(alteracoes: dict | None = None) -> bytes:
    """R1 com ReceitasProprias e Total a 10.00; à mão, as agregadoras que dependem de R1 a 10.00 nas colunas respetivas."""
    agregadoras = {
        codigo: dict(_DEZ) for codigo in ("RA02", "RA04", "RA06", "DA06", "DA07", "DA09", "DA11", "DA13", "DA14")
    }
    for codigo, campos in (alteracoes or {}).items():
        agregadoras.setdefault(codigo, {}).update(campos)
    return c.ddorc(registos={"R1": {"ReceitasProprias": "10.00", "Total": "10.00"}}, agregadoras=agregadoras)


for _regra, _agregadora in _AGREGADORA_DA_REGRA.items():
    CASOS.append(caso(_regra, "passa", _ddorc, "DDORC", "DDORC coerente"))
    CASOS.append(caso(_regra, "falha", lambda a=_agregadora: _ddorc({a: {"TotalGeral": "7.00"}}), "DDORC",
                      f"{_agregadora} com TotalGeral alterado"))
CASOS.append(caso("DDORC-003", "falha", lambda: _ddorc({"RA02": {"TotalFundosAlheios": "1.00"}}), "DDORC",
                  "RA02 com TotalFundosAlheios alterado (prova as 7 colunas)"))
CASOS.append(caso("DDORC-012", "passa", c.ddorc, "DDORC", "as 76 rubricas"))
CASOS.append(caso("DDORC-012", "falha", lambda: c.ddorc(omitir=("D7.2",)), "DDORC", "sem D7.2"))


# --- BLC-060, DR-027, DAPL-002, DFC-004 ------------------------------------------------------------------


def _ultima(tabela: str) -> str:
    return list(tabela_rubricas(NT2017, tabela).rubricas)[-1]


CASOS += [
    caso("BLC-060", "passa", c.blc, "BLC", "todas as rubricas"),
    caso("BLC-060", "falha", lambda: c.blc(omitir=(_ultima(c.T_BLC),)), "BLC", "sem a última da tabela"),
    caso("DR-027", "passa", c.dr, "DR", "todas as rubricas"),
    caso("DR-027", "falha", lambda: c.dr(omitir=(_ultima(c.T_DR),)), "DR", "sem a última da tabela"),
    caso("DAPL-002", "passa", c.dapl, "DAPL", "todas as rubricas"),
    caso("DAPL-002", "falha", lambda: c.dapl(omitir=(_ultima(c.T_DAPL),)), "DAPL", "sem a última da tabela"),
    caso("DFC-004", "passa", c.dfc, "DFC", "todas (DFC31 só em RegistosConciliacao, F2-A4)"),
    caso("DFC-004", "falha", lambda: c.dfc(omitir=("DFC41",)), "DFC", "sem DFC41"),
]

# --- BA-020 --------------------------------------------------------------------------------------------------

_BA_REGISTO = {
    "ContaLocal": "01",
    "BA01": ("10.00", "0.00"), "BA02": ("10.00", "0.00"), "BA03": ("10.00", "0.00"), "BA04": ("10.00", "0.00"),
}
_BA_RESUMO = {s: ("10.00", "0.00") for s in ("BA01", "BA02", "BA03", "BA04")}

CASOS += [
    caso("BA-020", "passa", lambda: c.ba(registos=[_BA_REGISTO], resumo=_BA_RESUMO), "BA", "resumo = soma"),
    caso("BA-020", "falha",
         lambda: c.ba(registos=[_BA_REGISTO], resumo={**_BA_RESUMO, "BA03": ("10.00", "1.00")}), "BA",
         "BA03 Credito do resumo +1.00"),
]

# --- DOREC-023 e DODES-036 -----------------------------------------------------------------------------------

_DOREC_REGISTOS = [
    {"TipoReceitaDespesa": 1, "ReceitasLiquidadas": "10.00", "PrevisoesCorrigidas": "10.00"},
    {"TipoReceitaDespesa": 1, "ReceitasLiquidadas": "5.00", "ReceitasCobradasLiquidasTotal": "3.00"},
    {"TipoReceitaDespesa": 2, "ReceitasLiquidadas": "4.00"},
]
_DOREC_RESUMO = {
    1: {"TotalReceitasLiquidadas": "15.00", "TotalPrevisoesCorrigidas": "10.00", "TotalGeralReceitasCobradasLiquidas": "3.00"},
    2: {"TotalReceitasLiquidadas": "4.00"},
}
_DODES_REGISTOS = [
    {"TipoReceitaDespesa": 1, "Compromissos": "10.00", "Cabimentos": "10.00"},
    {"TipoReceitaDespesa": 1, "Compromissos": "5.00", "DespesasPagasLiquidasTotal": "3.00"},
    {"TipoReceitaDespesa": 2, "Compromissos": "4.00"},
]
_DODES_RESUMO = {
    1: {"TotalCompromissos": "15.00", "TotalCabimentos": "10.00", "TotalGeralDespesasPagasLiquidas": "3.00"},
    2: {"TotalCompromissos": "4.00"},
}

for _regra, _tipo, _construtor, _registos, _resumo, _campo in (
    ("DOREC-023", "DOREC", c.dorec, _DOREC_REGISTOS, _DOREC_RESUMO, "TotalReceitasLiquidadas"),
    ("DODES-036", "DODES", c.dodes, _DODES_REGISTOS, _DODES_RESUMO, "TotalCompromissos"),
):
    CASOS.append(caso(_regra, "passa", lambda f=_construtor, r=_registos, s=_resumo: f("011", registos=r, resumo=s),
                      _tipo, "coerente, com registos dos dois TipoReceitaDespesa", periodo="011"))
    CASOS.append(caso(
        _regra, "falha",
        lambda f=_construtor, r=_registos, s=_resumo, k=_campo: f("011", registos=r, resumo={**s, 1: {**s[1], k: "14.00"}}),
        _tipo, "um Total alterado", periodo="011"))
    CASOS.append(caso(_regra, "falha", lambda f=_construtor, r=_registos, s=_resumo: f("011", registos=r, resumo={1: s[1]}),
                      _tipo, "registos de tipo 2 sem linha de resumo", periodo="011"))


@pytest.mark.parametrize("c_", CASOS, ids=lambda x: f"{x.codigo}-{x.esperado}-{x.descricao}")
def test_casos(c_):
    verificar_caso(c_)


# --- os construtores e as 19 regras com os valores por omissão ---------------------------------------------

REGRAS_POR_TIPO = {
    "BA": ["BA-020"],
    "DDORC": [f"DDORC-{n:03d}" for n in (3, 4, 5, 6, 7, 8, 9, 10, 12)],
    "DOREC": ["DOREC-023"],
    "DODES": ["DODES-036"],
    "DTAS": ["DTAS-001", "DTAS-002", "DTAS-005"],
    "BLC": ["BLC-060"],
    "DR": ["DR-027"],
    "DAPL": ["DAPL-002"],
    "DFC": ["DFC-004"],
}


@pytest.mark.parametrize("tipo", sorted(REGRAS_POR_TIPO))
def test_construtor_por_omissao_valida_e_passa_nas_regras(tipo):
    construtor = getattr(c, tipo.lower())
    r = relatorio(construtor(), tipo)
    assert [o for o in r.ocorrencias if o.nivel in (1, 2)] == [], tipo
    assert r.nivel_parado is None and r.estado == "VALIDO"
    for regra in REGRAS_POR_TIPO[tipo]:
        assert resultado_de(r, regra) == "passou", (tipo, regra)
    assert sum(len(v) for v in REGRAS_POR_TIPO.values()) == 19


# --- pormenores -----------------------------------------------------------------------------------------------


def test_dtas_001_so_na_linha_do_resumo_prova_f2_a3():
    dados = _dtas_curto(agregadora={**_CURTO_RESUMO_OK, "TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"})
    _, ocorrencias = correr(dados, "DTAS", "DTAS-001")
    do_codigo = [o for o in ocorrencias if o.codigo == "DTAS-001"]
    assert len(do_codigo) == 1
    assert "ResumoRubricaAgregadora" in do_codigo[0].caminho
    assert "[A] + [C] = 15.00" in do_codigo[0].mensagem and "[F] = 14.00" in do_codigo[0].mensagem
    assert "diferença 1.00" in do_codigo[0].mensagem


def test_dtas_001_registo_traz_id_e_valores():
    dados = _dtas_curto(registo={**_CURTO_OK, "TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"})
    _, ocorrencias = correr(dados, "DTAS", "DTAS-001")
    o = next(o for o in ocorrencias if o.codigo == "DTAS-001")
    assert o.nivel == 3 and o.tipo == "erro" and o.linha
    assert o.id_registo == "ID_Registo=1"
    assert "DTAS111" in o.mensagem and "15.00" in o.mensagem and "14.00" in o.mensagem
    assert o.caminho.startswith("/DTAS/Registos/Registo")


def test_ddorc_3_falha_nas_sete_colunas_e_diz_o_que_faltava():
    dados = c.ddorc(
        registos={"R1": {"ReceitasProprias": "10.00", "Total": "10.00"}},
        agregadoras={"RA02": {"TotalReceitasProprias": "10.00", "TotalGeral": "9.00"}},
        omitir=("R7",),
    )
    _, ocorrencias = correr(dados, "DDORC", "DDORC-003")
    msgs = [o.mensagem for o in ocorrencias if o.codigo == "DDORC-003"]
    assert any("coluna TotalGeral" in m and "no resumo 9.00" in m and "10.00" in m for m in msgs)
    assert all("R7" in m for m in msgs)  # a rubrica em falta é dita, contada como 0.00


def test_dfc_004_conta_a_presenca_em_registos_ou_em_conciliacao():
    # DFC31 só existe em RegistosConciliacao; sem ela, a regra falha
    _, ocorrencias = correr(c.dfc(omitir=("DFC31",)), "DFC", "DFC-004")
    assert [o.mensagem for o in ocorrencias if o.codigo == "DFC-004"][0].startswith("Falta a rubrica DFC31")


def test_dapl_002_falha_quando_faltam_as_duas_rubricas_de_2019():
    # F2-D2: a tabela do perfil tem 18 rubricas; um DAPL só com as 16 da versão base falha
    _, ocorrencias = correr(c.dapl(omitir=("DAPL17", "DAPL18")), "DAPL", "DAPL-002")
    msgs = [o.mensagem for o in ocorrencias if o.codigo == "DAPL-002"]
    assert len(msgs) == 2 and "DAPL17" in msgs[0] and "DAPL18" in msgs[1]


def test_dapl_sem_dapl17_e_dapl18_fica_com_avisos():
    # P-42 (2026-11-30): a DAPL-002 é aviso no perfil NT2017; um DAPL só com as 16 rubricas fica COM_AVISOS
    r = relatorio(c.dapl(omitir=("DAPL17", "DAPL18")), "DAPL")
    assert r.estado == "COM_AVISOS"
    das_regra = [o for o in r.ocorrencias if o.codigo == "DAPL-002"]
    assert len(das_regra) == 2 and all(o.tipo == "aviso" for o in das_regra)
    assert "DAPL17" in das_regra[0].mensagem and "DAPL18" in das_regra[1].mensagem
    assert [o for o in r.ocorrencias if o.tipo == "erro"] == []
    assert relatorio(c.dapl(), "DAPL").estado == "VALIDO"


def test_nomes_das_tabelas_estao_em_perfil_tabelas():
    for nome in (c.T_DTAS, c.T_DDORC, c.T_BLC, c.T_DR, c.T_DAPL, c.T_DFC):
        assert nome in NT2017.tabelas
    for nome in (nt2017.T_DTAS, nt2017.T_DDORC, nt2017.T_BLC, nt2017.T_DR, nt2017.T_DAPL, nt2017.T_DFC):
        assert nome in NT2017.tabelas


# --- nomes de campos conferidos contra o XSD de trabalho (S5) -------------------------------------------------


def _filhos(tipo: str, nome: str) -> list[str]:
    """Os nomes dos filhos diretos do elemento `nome` no XSD de trabalho do tipo."""
    arvore = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo[tipo]))
    elementos = [e for e in arvore.getroot().iter(XS + "element") if e.get("name") == nome]
    assert elementos, (tipo, nome)
    return [f.get("name") for f in elementos[0].findall(f"{XS}complexType/{XS}sequence/{XS}element")]


def test_pares_do_dorec_e_do_dodes_conferem_com_o_xsd():
    for tipo, pares, esperados in (("DOREC", nt2017.PARES_DOREC, 18), ("DODES", nt2017.PARES_DODES, 26)):
        resumo = [x for x in _filhos(tipo, "ResumoPorTipoDespesaReceita") if x not in ("ID_ResumoPorTipoDespesaReceita", "TipoReceitaDespesa")]
        registo = _filhos(tipo, "Registo")
        assert len(pares) == esperados
        assert sorted(resumo) == sorted(p[0] for p in pares), tipo
        assert all(p[1] in registo for p in pares), tipo


def test_colunas_do_ddorc_conferem_com_o_xsd():
    resumo = [x for x in _filhos("DDORC", "RubricasAgregadoras") if x not in ("ID_RubricasAgregadoras", "RubricaAgregadora", "MacroRubrica")]
    registo = _filhos("DDORC", "Registo")
    assert sorted(resumo) == sorted(p[0] for p in nt2017.COLUNAS_DDORC)
    assert all(p[1] in registo for p in nt2017.COLUNAS_DDORC)


def test_campos_do_dtas_conferem_com_o_xsd():
    for caminho, parcelas, total, _rotulos in nt2017.LINHAS_DTAS_001 + nt2017.LINHAS_DTAS_002:
        elemento = caminho.rsplit("/", 1)[1]
        campos = _filhos("DTAS", elemento)
        assert total in campos, caminho
        assert all(campo in campos for campo, _ in parcelas), caminho


def test_campos_do_ba_conferem_com_o_xsd():
    resumo = _filhos("BA", "Resumo")
    detalhe = _filhos("BA", "DetalheResumo")
    assert "SaldosEMovimentos" in resumo and "SaldosEMovimentos" in detalhe
    for debito_credito_resumo, debito_credito_registo in nt2017.PARES_BA:
        assert debito_credito_resumo in resumo and debito_credito_registo in detalhe


def test_construtores_usam_so_campos_do_xsd():
    # os construtores têm os nomes escritos por extenso: conferem-se contra o XSD (e valem como teste dos construtores)
    for tipo in REGRAS_POR_TIPO:
        r = relatorio(getattr(c, tipo.lower())(), tipo)
        assert not any(o.nivel == 2 for o in r.ocorrencias), tipo
