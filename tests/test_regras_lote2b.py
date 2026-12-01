"""T2.6, lote 2b: as regras do AI, do AFT, do PI e do CPLC, com um caso que passa e um que falha por regra
(PLANO 6.6; F2_plano 7.2).

Os valores escrevem-se à mão em cada caso (valores sintéticos, inventados para o efeito). Cada elemento de cada lista
de parâmetros tem um caso que só falha com ele (E-096): as listas escrevem-se aqui como literais.
"""
from __future__ import annotations

import pytest

import construtores as c
from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS
from app.validacao.regras import nt2017
from casos import (
    LOTE_2B,
    Caso,
    caso,
    caso_direto,
    correr,
    filhos_xsd_no_caminho,
    relatorio,
    resultado_de,
    verificar_caso,
)

NT2017 = PERFIS["NT2017"]
CATALOGO = carregar_catalogo(NT2017)

CASOS: list[Caso] = []

# --- AI-002, AI-003 e AI-005 -------------------------------------------------------------------------------------

# Adições: AI1 com 5.00 no quadro principal e na desagregação, e o resumo (agregadora AI) a 5.00 nos dois
_AI_ADICOES_OK = {
    "principal": {"registos": {"AI1": {"Adicoes": "5.00"}}, "resumo": {"AI": {"TotalAdicoes": "5.00"}}},
    "adicoes": {"registos": {"AI1": {"Total": "5.00"}}, "resumo": {"AI": {"TotalGeral": "5.00"}}},
}
_AI_DIMINUICOES_OK = {
    "principal": {"registos": {"AI1": {"Diminuicoes": "3.00"}}, "resumo": {"AI": {"TotalDiminuicoes": "3.00"}}},
    "diminuicoes": {"registos": {"AI1": {"Total": "3.00"}}, "resumo": {"AI": {"TotalGeral": "3.00"}}},
}


def _ai(quadros=None, omitir=None):
    return lambda: c.ai("001", "T", quadros=quadros, omitir=omitir)


def _com(base: dict, quadro: str, parte: str, codigo: str, campo: str, valor: str) -> dict:
    """`base` com o `campo` de `codigo` mudado para `valor`, só no quadro e na parte (registos/resumo/macros) dados."""
    novo = {q: {p: {k: dict(v) for k, v in d.items()} for p, d in dados.items()} for q, dados in base.items()}
    novo[quadro][parte][codigo][campo] = valor
    return novo


CASOS += [
    caso("AI-002", "passa", _ai(_AI_ADICOES_OK), "AI", "Total 5.00 = Adicoes 5.00, nos registos e no resumo",
         periodo="001", periodicidade="T"),
    caso("AI-002", "falha", _ai(_com(_AI_ADICOES_OK, "adicoes", "registos", "AI1", "Total", "4.00")), "AI",
         "Total do registo AI1 4.00 contra Adicoes 5.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AI-002", "falha", _ai(_com(_AI_ADICOES_OK, "adicoes", "resumo", "AI", "TotalGeral", "4.00")), "AI",
         "só o TotalGeral do resumo 4.00 contra TotalAdicoes 5.00", periodo="001", periodicidade="T"),
    caso("AI-003", "passa", _ai(_AI_DIMINUICOES_OK), "AI", "Total 3.00 = Diminuicoes 3.00, nos registos e no resumo",
         periodo="001", periodicidade="T"),
    caso("AI-003", "falha", _ai(_com(_AI_DIMINUICOES_OK, "diminuicoes", "registos", "AI1", "Total", "2.00")), "AI",
         "Total do registo AI1 2.00 contra Diminuicoes 3.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AI-003", "falha", _ai(_com(_AI_DIMINUICOES_OK, "diminuicoes", "resumo", "AI", "TotalGeral", "2.00")), "AI",
         "só o TotalGeral do resumo 2.00 contra TotalDiminuicoes 3.00", periodo="001", periodicidade="T"),
    caso("AI-005", "passa", c.ai, "AI", "todas as rubricas nos três quadros", periodo="001", periodicidade="T"),
    caso("AI-005", "falha", _ai(omitir={"adicoes": ("AI7",)}), "AI", "falta AI7 na desagregação das adições",
         periodo="001", periodicidade="T"),
]

# --- AFT-002, AFT-003 e AFT-005 ----------------------------------------------------------------------------------

# AFT11 (agregadora AFT1, macro AFT) com 5.00 de adições nos três níveis do principal e da desagregação
_AFT_ADICOES_OK = {
    "principal": {"registos": {"AFT11": {"Adicoes": "5.00"}}, "resumo": {"AFT1": {"TotalAdicoes": "5.00"}},
                  "macros": {"AFT": {"TotalAdicoes": "5.00"}}},
    "adicoes": {"registos": {"AFT11": {"Total": "5.00"}}, "resumo": {"AFT1": {"TotalGeral": "5.00"}},
                "macros": {"AFT": {"TotalGeral": "5.00"}}},
}
_AFT_DIMINUICOES_OK = {
    "principal": {"registos": {"AFT11": {"Diminuicoes": "3.00"}}, "resumo": {"AFT1": {"TotalDiminuicoes": "3.00"}},
                  "macros": {"AFT": {"TotalDiminuicoes": "3.00"}}},
    "diminuicoes": {"registos": {"AFT11": {"Total": "3.00"}}, "resumo": {"AFT1": {"TotalGeral": "3.00"}},
                    "macros": {"AFT": {"TotalGeral": "3.00"}}},
}


def _aft(quadros=None, omitir=None):
    return lambda: c.aft("001", "T", quadros=quadros, omitir=omitir)


CASOS += [
    caso("AFT-002", "passa", _aft(_AFT_ADICOES_OK), "AFT", "Total 5.00 = Adicoes 5.00 nos registos e nos resumos",
         periodo="001", periodicidade="T"),
    caso("AFT-002", "falha", _aft(_com(_AFT_ADICOES_OK, "adicoes", "registos", "AFT11", "Total", "4.00")), "AFT",
         "Total do registo AFT11 4.00 contra Adicoes 5.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AFT-002", "falha", _aft(_com(_AFT_ADICOES_OK, "adicoes", "resumo", "AFT1", "TotalGeral", "4.00")), "AFT",
         "só o TotalGeral da agregadora AFT1 4.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AFT-002", "falha", _aft(_com(_AFT_ADICOES_OK, "adicoes", "macros", "AFT", "TotalGeral", "4.00")), "AFT",
         "só o TotalGeral da macro AFT 4.00", periodo="001", periodicidade="T"),
    caso("AFT-003", "passa", _aft(_AFT_DIMINUICOES_OK), "AFT",
         "Total 3.00 = Diminuicoes 3.00 nos registos e nos resumos", periodo="001", periodicidade="T"),
    caso("AFT-003", "falha", _aft(_com(_AFT_DIMINUICOES_OK, "diminuicoes", "registos", "AFT11", "Total", "2.00")), "AFT",
         "Total do registo AFT11 2.00 contra Diminuicoes 3.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AFT-003", "falha", _aft(_com(_AFT_DIMINUICOES_OK, "diminuicoes", "resumo", "AFT1", "TotalGeral", "2.00")), "AFT",
         "só o TotalGeral da agregadora AFT1 2.00", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("AFT-003", "falha", _aft(_com(_AFT_DIMINUICOES_OK, "diminuicoes", "macros", "AFT", "TotalGeral", "2.00")), "AFT",
         "só o TotalGeral da macro AFT 2.00", periodo="001", periodicidade="T"),
    caso("AFT-005", "passa", c.aft, "AFT", "todas as rubricas nos três quadros", periodo="001", periodicidade="T"),
    caso("AFT-005", "falha", _aft(omitir={"diminuicoes": ("AFT38",)}), "AFT", "falta AFT38 na desagregação das diminuições",
         periodo="001", periodicidade="T"),
]

# --- PI-002, PI-003 e PI-005 -------------------------------------------------------------------------------------

_PI_ADICOES_OK = {
    "principal": {"registos": {"PI1": {"Adicoes": "5.00"}}, "resumo": {"PI": {"TotalAdicoes": "5.00"}}},
    "adicoes": {"registos": {"PI1": {"Total": "5.00"}}, "resumo": {"PI": {"TotalGeral": "5.00"}}},
}
_PI_DIMINUICOES_OK = {
    "principal": {"registos": {"PI1": {"Diminuicoes": "3.00"}}, "resumo": {"PI": {"TotalDiminuicoes": "3.00"}}},
    "diminuicoes": {"registos": {"PI1": {"Total": "3.00"}}, "resumo": {"PI": {"TotalGeral": "3.00"}}},
}


def _pi(justo_valor=None, custo=None, omitir_justo_valor=None, omitir_custo=None):
    return lambda: c.pi("001", "T", justo_valor=justo_valor, custo=custo, omitir_justo_valor=omitir_justo_valor,
                        omitir_custo=omitir_custo)


CASOS += [
    caso("PI-002", "passa", _pi(_PI_ADICOES_OK, _PI_ADICOES_OK), "PI", "os dois modelos coerentes",
         periodo="001", periodicidade="T"),
    caso("PI-002", "falha", _pi(_com(_PI_ADICOES_OK, "adicoes", "registos", "PI1", "Total", "4.00"), _PI_ADICOES_OK), "PI",
         "só o modelo do justo valor falha", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("PI-002", "falha", _pi(_PI_ADICOES_OK, _com(_PI_ADICOES_OK, "adicoes", "resumo", "PI", "TotalGeral", "4.00")), "PI",
         "só o resumo do modelo do custo falha", periodo="001", periodicidade="T"),
    caso("PI-003", "passa", _pi(_PI_DIMINUICOES_OK, _PI_DIMINUICOES_OK), "PI", "os dois modelos coerentes",
         periodo="001", periodicidade="T"),
    caso("PI-003", "falha",
         _pi(_com(_PI_DIMINUICOES_OK, "diminuicoes", "registos", "PI1", "Total", "2.00"), _PI_DIMINUICOES_OK), "PI",
         "só o modelo do justo valor falha", periodo="001", periodicidade="T"),
    # PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa".
    caso("PI-003", "falha",
         _pi(_PI_DIMINUICOES_OK, _com(_PI_DIMINUICOES_OK, "diminuicoes", "resumo", "PI", "TotalGeral", "2.00")), "PI",
         "só o resumo do modelo do custo falha", periodo="001", periodicidade="T"),
    caso("PI-005", "passa", c.pi, "PI", "todas as rubricas nos seis quadros", periodo="001", periodicidade="T"),
    caso("PI-005", "falha", _pi(omitir_custo={"principal": ("PI5",)}), "PI", "falta PI5 no quadro principal do custo",
         periodo="001", periodicidade="T"),
]

# --- CPLC-001, 006, 008, 009 e 011 ---------------------------------------------------------------------------------

_DESCRICAO = "Conta sintética"


def _cplc(contas=None):
    return lambda: c.cplc(contas=contas)


CASOS += [
    # CPLC-001: o XSD já exige uma conta local; o caso "falha" chama o verificador diretamente
    caso("CPLC-001", "passa", c.cplc, "CPLC", "duas contas locais", periodo="000", periodicidade="A"),
    caso_direto("CPLC-001", "falha", lambda: c.cplc(contas=[("01", [])]), "CPLC", "sem nenhuma conta local",
                periodo="000"),
    # CPLC-006: a descrição da conta local no máximo com 150 carateres (A-37)
    caso("CPLC-006", "passa", _cplc([("01", [("01", "x" * 150, "A")])]), "CPLC", "descrição com 150 carateres",
         periodo="000", periodicidade="A"),
    caso("CPLC-006", "falha", _cplc([("01", [("01", "x" * 151, "A")])]), "CPLC", "descrição com 151 carateres",
         periodo="000", periodicidade="A"),
    caso("CPLC-006", "passa", _cplc([("01", [("01", "", "A")])]), "CPLC",
         "descrição vazia: o texto não fixa mínimo (A-37)", periodo="000", periodicidade="A"),
    # CPLC-008: a conta local começa pela conta central do pai; movimento só debaixo de movimento
    caso("CPLC-008", "passa", _cplc([("01.1", [("01.1", _DESCRICAO, "M"), ("01.1.5", _DESCRICAO, "M")])]), "CPLC",
         "a própria conta central e um nível inferior", periodo="000", periodicidade="A"),
    caso("CPLC-008", "falha", _cplc([("01.1", [("01.2", _DESCRICAO, "M")])]), "CPLC",
         "01.2 debaixo de 01.1", periodo="000", periodicidade="A"),
    caso("CPLC-008", "falha", _cplc([("01.1", [("01.10", _DESCRICAO, "M")])]), "CPLC",
         "01.10 não começa por 01.1.", periodo="000", periodicidade="A"),
    caso("CPLC-008", "falha", _cplc([("01", [("01", _DESCRICAO, "M")])]), "CPLC",
         "conta local de movimento debaixo de uma central agregadora", periodo="000", periodicidade="A"),
    caso("CPLC-008", "falha", _cplc([("99.9", [("99.9", _DESCRICAO, "M")])]), "CPLC",
         "conta local de movimento debaixo de uma conta central fora do plano (A-38)",
         periodo="000", periodicidade="A"),
    caso("CPLC-008", "passa", _cplc([("99.9", [("99.9", _DESCRICAO, "A")])]), "CPLC",
         "conta local agregadora debaixo de uma conta central fora do plano: a parte 2 só restringe as de movimento",
         periodo="000", periodicidade="A"),
    # CPLC-009: a conta central consta do plano de contas central
    caso("CPLC-009", "passa", c.cplc, "CPLC", "01 e 01.1 constam do plano", periodo="000", periodicidade="A"),
    caso("CPLC-009", "falha", _cplc([("99.9", [("99.9", _DESCRICAO, "A")])]), "CPLC", "99.9 não consta do plano",
         periodo="000", periodicidade="A"),
    # CPLC-011: a conta local não se repete no ficheiro
    caso("CPLC-011", "passa", c.cplc, "CPLC", "contas locais distintas", periodo="000", periodicidade="A"),
    caso("CPLC-011", "falha", _cplc([("01.1", [("01.1", _DESCRICAO, "M"), ("01.1", _DESCRICAO, "M")])]), "CPLC",
         "01.1 definida duas vezes na mesma conta central", periodo="000", periodicidade="A"),
    caso("CPLC-011", "falha",
         _cplc([("01", [("01", _DESCRICAO, "A")]), ("01.1", [("01", _DESCRICAO, "A"), ("01.1", _DESCRICAO, "M")])]),
         "CPLC", "01 definida em duas contas centrais", periodo="000", periodicidade="A"),
]


@pytest.mark.parametrize("c_", CASOS, ids=lambda x: f"{x.codigo}-{x.esperado}-{x.descricao}")
def test_casos(c_):
    verificar_caso(c_)


# --- parâmetros explícitos (E-096) ----------------------------------------------------------------------------------

# Quadros de cada ficheiro (F2_plano 7.2, F2-A4): o AI e o AFT têm três; o PI, três em cada um dos dois modelos
_QUADROS_005 = {
    "AI": ("AtivosIntangiveis", "AtivosIntangiveisDesagregacaoAdicoes", "AtivosIntangiveisDesagregacaoDiminuicoes"),
    "AFT": ("AtivosFixosTangiveis", "AtivosFixosTangiveisDesagregacaoAdicoes",
            "AtivosFixosTangiveisDesagregacaoDiminuicoes"),
    "PI": tuple(
        f"{m}/PropriedadesInvestimento{q}"
        for m in ("ModeloJustoValor", "ModeloCusto")
        for q in ("", "DesagregacaoAdicoes", "DesagregacaoDiminuicoes")
    ),
}
_CASOS_005 = [(tipo, quadro) for tipo, quadros in _QUADROS_005.items() for quadro in quadros]


def _omitindo(tipo: str, quadro: str, rubrica: str) -> bytes:
    """O ficheiro do `tipo` sem a `rubrica` no `quadro` (nome completo, com o modelo no PI)."""
    chave = {"": "principal", "DesagregacaoAdicoes": "adicoes", "DesagregacaoDiminuicoes": "diminuicoes"}
    if tipo == "PI":
        modelo, resto = quadro.split("/")
        nome = chave[resto.removeprefix("PropriedadesInvestimento")]
        argumento = "omitir_justo_valor" if modelo == "ModeloJustoValor" else "omitir_custo"
        return c.pi("001", "T", **{argumento: {nome: (rubrica,)}})
    prefixo = _QUADROS_005[tipo][0]
    nome = chave[quadro.removeprefix(prefixo)]
    return getattr(c, tipo.lower())("001", "T", omitir={nome: (rubrica,)})


_ULTIMA_RUBRICA = {"AI": "AI7", "AFT": "AFT38", "PI": "PI5"}


@pytest.mark.parametrize("tipo, quadro", _CASOS_005, ids=lambda x: str(x))
def test_005_cada_quadro_exige_todas_as_rubricas(tipo, quadro):
    regra = f"{tipo}-005"
    resultado, ocorrencias = correr(_omitindo(tipo, quadro, _ULTIMA_RUBRICA[tipo]), tipo, regra, "001", "T")
    assert resultado == "erro"
    mensagens = [o for o in ocorrencias if o.codigo == regra]
    assert len(mensagens) == 1, mensagens  # só o quadro em causa
    assert f"Falta a rubrica {_ULTIMA_RUBRICA[tipo]}" in mensagens[0].mensagem
    assert mensagens[0].caminho.startswith(f"/{tipo}/{quadro}/Registos"), mensagens[0].caminho


# Colunas de cada regra 002/003 (F2_plano 7.2): coluna do total do quadro de origem e coluna do quadro principal,
# nos registos (chave `Rubrica`) e em cada resumo (chave da agregadora ou da macro)
_COLUNAS_002_003 = (
    ("AI-002", "AI", "adicoes", "AI1", "Adicoes"), ("AI-003", "AI", "diminuicoes", "AI1", "Diminuicoes"),
    ("AFT-002", "AFT", "adicoes", "AFT11", "Adicoes"), ("AFT-003", "AFT", "diminuicoes", "AFT11", "Diminuicoes"),
    ("PI-002", "PI", "adicoes", "PI1", "Adicoes"), ("PI-003", "PI", "diminuicoes", "PI1", "Diminuicoes"),
)


@pytest.mark.parametrize("regra, tipo, quadro, rubrica, coluna", _COLUNAS_002_003, ids=lambda x: str(x))
def test_002_e_003_so_o_total_do_quadro_de_origem_conta(regra, tipo, quadro, rubrica, coluna):
    """Só a coluna do total do quadro de origem e a `Adicoes`/`Diminuicoes` do principal entram: uma coluna do principal
    que não é `Adicoes`/`Diminuicoes` (`QuantiaEscrituradaInicial`) e uma coluna do quadro de origem
    que não é `Total` (`Outras`), as duas a 5.00, não mexem na comparação."""
    base = {"principal": {"registos": {rubrica: {"QuantiaEscrituradaInicial": "5.00"}}},
            quadro: {"registos": {rubrica: {"Outras": "5.00"}}}}
    dados = (
        c.pi("001", "T", justo_valor=base, custo=base) if tipo == "PI"
        else getattr(c, tipo.lower())("001", "T", quadros=base)
    )
    resultado, ocorrencias = correr(dados, tipo, regra, "001", "T")
    assert resultado == "passou" and not [o for o in ocorrencias if o.codigo == regra]


def test_002_a_mensagem_diz_o_quadro_a_chave_as_colunas_e_o_id():
    dados = c.ai("001", "T", quadros=_com(_AI_ADICOES_OK, "adicoes", "registos", "AI1", "Total", "4.00"))
    _, ocorrencias = correr(dados, "AI", "AI-002", "001", "T")
    (o,) = [o for o in ocorrencias if o.codigo == "AI-002"]
    assert "AtivosIntangiveisDesagregacaoAdicoes" in o.mensagem and "Rubrica = AI1" in o.mensagem
    assert "Total = 4.00" in o.mensagem and "Adicoes do quadro principal = 5.00" in o.mensagem
    assert "diferença 1.00" in o.mensagem
    assert o.tipo == "erro" and o.nivel == 3 and o.linha and o.id_registo == "ID_Registo=1, ID_Registo=1"
    assert o.caminho.startswith("/AI/AtivosIntangiveisDesagregacaoAdicoes/Registos/Registo")


def test_002_uma_linha_so_de_um_lado_conta_zero_e_a_mensagem_di_lo():
    # a rubrica AI7 falta na desagregação, mas o principal tem Adicoes 5.00 nela
    quadros = {"principal": {"registos": {"AI7": {"Adicoes": "5.00"}}, "resumo": {"AI": {"TotalAdicoes": "5.00"}}},
               "adicoes": {"resumo": {"AI": {"TotalGeral": "5.00"}}}}
    dados = c.ai("001", "T", quadros=quadros, omitir={"adicoes": ("AI7",)})
    _, ocorrencias = correr(dados, "AI", "AI-002", "001", "T")
    mensagens = [o.mensagem for o in ocorrencias if o.codigo == "AI-002"]
    assert len(mensagens) == 1 and "Rubrica = AI7" in mensagens[0]
    assert "Não há linha no quadro de origem (conta 0.00)" in mensagens[0]


def test_pi_002_diz_o_modelo_em_que_falha():
    dados = c.pi("001", "T", justo_valor=_PI_ADICOES_OK,
                 custo=_com(_PI_ADICOES_OK, "adicoes", "registos", "PI1", "Total", "4.00"))
    _, ocorrencias = correr(dados, "PI", "PI-002", "001", "T")
    (o,) = [o for o in ocorrencias if o.codigo == "PI-002"]
    assert "ModeloCusto/PropriedadesInvestimentoDesagregacaoAdicoes" in o.mensagem
    assert o.caminho.startswith("/PI/ModeloCusto/PropriedadesInvestimentoDesagregacaoAdicoes/Registos")


# CPLC-006: os limites, por literal (A-37: só o máximo)
@pytest.mark.parametrize("n, esperado", [(0, "passa"), (1, "passa"), (150, "passa"), (151, "falha")])
def test_cplc_006_os_limites(n, esperado):
    c_ = caso("CPLC-006", esperado, _cplc([("01", [("01", "x" * n, "A")])]), "CPLC", f"{n} carateres",
              periodo="000", periodicidade="A")
    verificar_caso(c_)


def test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho():
    # a descrição da conta central não conta; a da conta local sim
    dados = c.cplc(contas=[("01", [("01", "x" * 151, "A")])])
    _, ocorrencias = correr(dados, "CPLC", "CPLC-006", "000", "A")
    (o,) = [o for o in ocorrencias if o.codigo == "CPLC-006"]
    assert "Descricao com 151 carateres" in o.mensagem and "o máximo é 150" in o.mensagem
    assert o.id_registo == "ID_ContaLocal=1" and o.caminho.endswith("ContasLocais/ContaLocal")
    assert resultado_de(relatorio(c.cplc(), "CPLC", "000", "A"), "CPLC-006") == "passou"


def test_cplc_006_conta_os_espacos_como_estao_no_ficheiro():
    # xs:string conserva os espaços: contam-se sem `strip` (A-37; E-105)
    dados = c.cplc(contas=[("01", [("01", " " + "x" * 150, "A")])])
    _, ocorrencias = correr(dados, "CPLC", "CPLC-006", "000", "A")
    (o,) = [o for o in ocorrencias if o.codigo == "CPLC-006"]
    assert "151 carateres" in o.mensagem
    verificar_caso(caso("CPLC-006", "passa", _cplc([("01", [("01", "x" * 148 + "  ", "A")])]), "CPLC",
                        "150 carateres, dois deles espaços no fim", periodo="000", periodicidade="A"))


def test_cplc_008_as_duas_partes_dizem_o_que_falhou():
    dados = c.cplc(contas=[("01", [("01", _DESCRICAO, "M"), ("02", _DESCRICAO, "A")])])
    _, ocorrencias = correr(dados, "CPLC", "CPLC-008", "000", "A")
    mensagens = [o.mensagem for o in ocorrencias if o.codigo == "CPLC-008"]
    assert len(mensagens) == 2
    assert any("«01» é de movimento (M)" in m and "agregadora (A)" in m for m in mensagens)
    assert any("«02» não é a conta central «01»" in m for m in mensagens)


def test_cplc_008_local_agregadora_debaixo_de_movimento_nao_falha():
    # o texto só proíbe o inverso (movimento debaixo de agregadora)
    c_ = caso("CPLC-008", "passa", _cplc([("01.1", [("01.1", _DESCRICAO, "A")])]), "CPLC", "A debaixo de M",
              periodo="000", periodicidade="A")
    verificar_caso(c_)


def test_cplc_008_central_fora_do_plano_falha_e_a_mensagem_diz_porque():
    # PRESSUPOSTO A-38 (D-68; E-107): se for recusado, este teste e o caso "falha" mudam por plano de correção.
    resultado, ocorrencias = correr(c.cplc(contas=[("99.9", [("99.9", _DESCRICAO, "M")])]), "CPLC", "CPLC-008",
                                    "000", "A")
    assert resultado == "erro"
    (o,) = [o for o in ocorrencias if o.codigo == "CPLC-008"]
    assert "«99.9» não consta do plano de contas central" in o.mensagem
    assert "NT2017n1_PlanoContasCentral_Desde2022.xml" in o.mensagem
    assert o.id_registo == "ID_ContaLocal=1"
    assert len([o for o in ocorrencias if o.codigo == "CPLC-009"]) == 1  # as duas regras dizem coisas diferentes


def test_cplc_009_diz_o_valor_e_a_tabela():
    _, ocorrencias = correr(c.cplc(contas=[("99.9", [("99.9", _DESCRICAO, "A")])]), "CPLC", "CPLC-009", "000", "A")
    (o,) = [o for o in ocorrencias if o.codigo == "CPLC-009"]
    assert "ContaCentral «99.9» não consta da tabela NT2017n1_PlanoContasCentral_Desde2022.xml" in o.mensagem


def test_cplc_011_diz_o_valor_e_os_ids():
    dados = c.cplc(contas=[("01.1", [("01.1", _DESCRICAO, "M"), ("01.1", _DESCRICAO, "M")])])
    _, ocorrencias = correr(dados, "CPLC", "CPLC-011", "000", "A")
    (o,) = [o for o in ocorrencias if o.codigo == "CPLC-011"]
    assert "ContaLocal «01.1» definida 2 vezes" in o.mensagem and o.id_registo == "ID_ContaLocal=1, ID_ContaLocal=2"


def test_cplc_002_007_e_010_ficam_nao_verificadas_com_o_motivo():
    r = relatorio(c.cplc(), "CPLC", "000", "A")
    for regra in ("CPLC-002", "CPLC-007", "CPLC-010"):
        x = next(x for x in r.resultados_regras if x.codigo == regra)
        assert x.resultado == "nao_verificada" and "mais de uma leitura" in x.motivo, regra
        assert CATALOGO.por_codigo[regra].implementacao == "nao"


# --- os construtores e as regras do lote 2b com os valores por omissão ------------------------------------------------

REGRAS_POR_TIPO = {
    "AI": ["AI-002", "AI-003", "AI-005"],
    "AFT": ["AFT-002", "AFT-003", "AFT-005"],
    "PI": ["PI-002", "PI-003", "PI-005"],
    "CPLC": ["CPLC-001", "CPLC-006", "CPLC-008", "CPLC-009", "CPLC-011"],
}
_PERIODICIDADE = {"AI": ("001", "T"), "AFT": ("001", "T"), "PI": ("001", "T"), "CPLC": ("000", "A")}


@pytest.mark.parametrize("tipo", sorted(REGRAS_POR_TIPO))
def test_construtor_por_omissao_passa_nas_regras_do_lote_2b(tipo):
    periodo, periodicidade = _PERIODICIDADE[tipo]
    r = relatorio(getattr(c, tipo.lower())(periodo, periodicidade), tipo, periodo, periodicidade)
    assert [o for o in r.ocorrencias if o.nivel in (1, 2)] == [], tipo
    assert r.nivel_parado is None
    for regra in REGRAS_POR_TIPO[tipo]:
        assert resultado_de(r, regra) == "passou", (tipo, regra)
    assert [o for o in r.ocorrencias if o.nivel == 3] == [], tipo


def test_as_14_regras_do_lote_2b_tem_casos_nos_dois_sentidos():
    por_codigo: dict[str, set] = {}
    for x in CASOS:
        por_codigo.setdefault(x.codigo, set()).add(x.esperado)
    assert set(por_codigo) == set(LOTE_2B)
    assert all(v == {"passa", "falha"} for v in por_codigo.values())
    assert sorted(x for regras in REGRAS_POR_TIPO.values() for x in regras) == sorted(LOTE_2B)


# --- nomes conferidos com o XSD de trabalho (F2_plano 11, S5) ----------------------------------------------------------


@pytest.mark.parametrize(
    "tipo, pares",
    [("AI", nt2017._AI_ADICOES + nt2017._AI_DIMINUICOES), ("AFT", nt2017._AFT_ADICOES + nt2017._AFT_DIMINUICOES),
     ("PI", nt2017._PI_ADICOES + nt2017._PI_DIMINUICOES)],
)
def test_pares_de_colunas_do_ai_aft_e_pi_conferem_com_o_xsd(tipo, pares):
    assert pares
    for _, origem, principal, chave, col_origem, col_principal in pares:
        filhos_origem = filhos_xsd_no_caminho(tipo, origem)
        filhos_principal = filhos_xsd_no_caminho(tipo, principal)
        assert chave in filhos_origem and chave in filhos_principal, (origem, chave)
        assert col_origem in filhos_origem and col_principal in filhos_principal, (origem, col_origem, col_principal)


def test_quadros_de_registos_do_ai_aft_e_pi_conferem_com_o_xsd():
    for tipo, quadros in _QUADROS_005.items():
        for quadro in quadros:
            assert "Rubrica" in filhos_xsd_no_caminho(tipo, f"{quadro}/Registos/Registo"), (tipo, quadro)
    assert nt2017._QUADROS_AI == _QUADROS_005["AI"] and nt2017._QUADROS_AFT == _QUADROS_005["AFT"]
    assert nt2017._QUADROS_PI == _QUADROS_005["PI"]


def test_campos_do_cplc_conferem_com_o_xsd():
    assert "ContaCentral" in filhos_xsd_no_caminho("CPLC", "ContasCentrais/ContaCentral")
    assert "ContasLocais" in filhos_xsd_no_caminho("CPLC", "ContasCentrais/ContaCentral")
    assert nt2017._CONTAS_LOCAIS == "ContasCentrais/ContaCentral/ContasLocais/ContaLocal"
    locais = filhos_xsd_no_caminho("CPLC", nt2017._CONTAS_LOCAIS)
    for campo in ("ID_ContaLocal", "ContaLocal", "Descricao", "TipoConta"):
        assert campo in locais, campo


def test_as_tabelas_do_lote_2b_estao_em_perfil_tabelas():
    for nome in (nt2017.T_AI, nt2017.T_AFT, nt2017.T_PI, nt2017.T_PLANO_CONTAS_CENTRAL, nt2017.T_TIPOS_CONTAS_CPLC):
        assert nome in NT2017.tabelas, nome
    for codigo in ("AI-005", "AFT-005", "PI-005", "CPLC-008", "CPLC-009"):
        t = CATALOGO.por_codigo[codigo].tabela_fonte
        assert t and set(t) <= set(NT2017.tabelas)
