"""T2.2, parte A: catálogo NT2026 (298 registos), ainda em rascunho (E4; plano docs/planos/E4_catalogo_nt2026_plano.md).

O catálogo está em `app/normas/rascunho_nt2026/regras.yaml` e ainda não está ligado ao perfil NT2026 (a parte B
move-o para `app/normas/nt2026/` e liga-o). O carregador existente valida o ficheiro contra as tabelas do perfil NT2026.
Os valores esperados escrevem-se à letra, a partir do documento de regras de 2026 (leituras L1 e L2), e não se
calculam a partir do catálogo NT2017.
"""
import re
from collections import Counter

import yaml

from app.normas import catalogo as cat
from app.normas.perfis import PASTA_NORMAS, PERFIS

CAMINHO = PASTA_NORMAS / "rascunho_nt2026" / "regras.yaml"  # parte B: NT2026.pasta / NT2026.catalogo
NT2026 = PERFIS["NT2026"]
DADOS = CAMINHO.read_bytes()
CATALOGO = cat.carregar_catalogo_de_bytes(NT2026, DADOS)
# `asterisco`, `nova_ou_alterada` e `fonte_alteracao` ainda não ficam no `Regra` (E4-T2): lêem-se do YAML.
BRUTO = {r["codigo"]: r for r in yaml.safe_load(DADOS)["regras"]}
REGRAS = CATALOGO.por_codigo

ELIMINADOS = ["DOREC-017", "DPPI-004", "DPPI-005"]


def _cods(prefixo, inicio, fim):
    return [f"{prefixo}-{n:03d}" for n in range(inicio, fim + 1)]


def _da_tabela():
    """As 272 linhas das tabelas dos 15 ficheiros (sem as VG nem os códigos eliminados)."""
    return [r for r in CATALOGO.regras if r.ficheiro != "todos" and r.estado != "eliminada"]


# --- 1 a 4: contagem, eliminados, códigos --------------------------------------------------------


def test_total_e_por_ficheiro():
    assert len(CATALOGO.regras) == 298
    assert dict(Counter(r.ficheiro for r in CATALOGO.regras)) == {
        "todos": 23, "CPLC": 11, "BA": 28, "DDORC": 14, "DOREC": 26, "DODES": 40, "DTAS": 7, "BLC": 60,
        "DR": 27, "DAPL": 2, "DFC": 5, "EC": 8, "AI": 11, "AFT": 11, "PI": 17, "DPPI": 8,
    }


def test_linhas_da_tabela_por_ficheiro():
    linhas = _da_tabela()
    assert len(linhas) == 272
    assert dict(Counter(r.ficheiro for r in linhas)) == {
        "CPLC": 11, "BA": 28, "DDORC": 14, "DOREC": 25, "DODES": 40, "DTAS": 7, "BLC": 60, "DR": 27,
        "DAPL": 2, "DFC": 5, "EC": 8, "AI": 11, "AFT": 11, "PI": 17, "DPPI": 6,
    }


def test_eliminados_sao_exatamente_tres():
    assert sorted(r.codigo for r in CATALOGO.regras if r.estado == "eliminada") == ELIMINADOS
    assert [REGRAS[c].pagina for c in ELIMINADOS] == [13, 27, 27]
    for codigo in ELIMINADOS:
        r = REGRAS[codigo]
        assert cat.aplica(r, 2027, "001") == (False, "Regra eliminada")
        assert cat.aplica(r, 2027, "014") == (False, "Regra eliminada")
        assert r.estado_literal == ""
        assert r.tipo_mensagem.esquema == "NA"
        assert r.implementacao == "nao"
        assert r.motivo == "Regra eliminada no documento de 2026"
        assert r.descricao_transcrita
    assert REGRAS["DOREC-017"].descricao == (
        "A regra de validação DOREC-017 encontra-se desativada desde 2019, pelo que foi eliminada desta tabela."
    )
    frase = (
        "As regras de validação DPPI-004 e DPPI-005 encontram-se desativadas desde 2019, "
        "pelo que foram eliminadas desta tabela."
    )
    assert REGRAS["DPPI-004"].descricao == frase
    assert REGRAS["DPPI-005"].descricao == frase


def test_estados():
    assert dict(Counter(r.estado for r in CATALOGO.regras)) == {
        "ativa": 287, "NA": 3, "eliminada": 3, "inativada": 2, "desativada": 2, "em_branco": 1,
    }


def test_codigos_unicos_sem_saltos_e_pela_ordem_do_documento():
    codigos = [r.codigo for r in CATALOGO.regras]
    assert len(set(codigos)) == len(codigos)
    por_prefixo: dict[str, list[int]] = {}
    for c in codigos:
        prefixo, numero = c.rsplit("-", 1)
        por_prefixo.setdefault(prefixo, []).append(int(numero))
    assert list(por_prefixo) == [
        "VG", "CPLC", "BA", "DDORC", "DOREC", "DODES", "DTAS", "BLC", "DR", "DAPL", "DFC", "EC", "AI", "AFT", "PI", "DPPI",
    ]
    for prefixo, numeros in por_prefixo.items():
        inicio = 0 if prefixo == "VG" else 1
        assert numeros == list(range(inicio, inicio + len(numeros))), prefixo
    # os eliminados ficam no seu lugar numérico
    ordem = [r.codigo for r in CATALOGO.regras]
    assert ordem.index("DOREC-017") == ordem.index("DOREC-016") + 1 == ordem.index("DOREC-018") - 1
    assert ordem.index("DPPI-004") == ordem.index("DPPI-003") + 1
    assert ordem.index("DPPI-006") == ordem.index("DPPI-005") + 1


# --- 5: páginas ------------------------------------------------------------------------------------


def test_codigos_por_pagina():
    esperado = {
        5: _cods("VG", 0, 14),
        6: _cods("VG", 15, 22) + _cods("CPLC", 1, 11),
        7: _cods("BA", 1, 7),
        8: _cods("BA", 8, 15),
        9: _cods("BA", 16, 25),
        10: _cods("BA", 26, 28) + _cods("DDORC", 1, 11),
        11: _cods("DDORC", 12, 14) + _cods("DOREC", 1, 5),
        12: [c for c in _cods("DOREC", 6, 21) if c != "DOREC-017"],
        13: ["DOREC-017"] + _cods("DOREC", 22, 26) + _cods("DODES", 1, 3),
        14: _cods("DODES", 4, 14),
        15: _cods("DODES", 15, 29),
        16: _cods("DODES", 30, 40),
        17: _cods("DTAS", 1, 7) + _cods("BLC", 1, 4),
        18: _cods("BLC", 5, 26),
        19: _cods("BLC", 27, 47),
        20: _cods("BLC", 48, 60) + _cods("DR", 1, 4),
        21: _cods("DR", 5, 18),
        22: _cods("DR", 19, 27) + _cods("DAPL", 1, 2) + _cods("DFC", 1, 2),
        23: _cods("DFC", 3, 5) + _cods("EC", 1, 8),
        24: _cods("AI", 1, 11),
        25: _cods("AFT", 1, 11) + ["PI-001"],
        26: _cods("PI", 2, 13),
        27: _cods("PI", 14, 17) + _cods("DPPI", 1, 8),
    }
    obtido: dict[int, list[str]] = {}
    for r in CATALOGO.regras:
        obtido.setdefault(r.pagina, []).append(r.codigo)
    assert {p: sorted(c) for p, c in obtido.items()} == {p: sorted(c) for p, c in esperado.items()}
    # a linha que continua na página seguinte conta na página onde começa
    assert REGRAS["BA-007"].pagina == 7
    assert REGRAS["DODES-003"].pagina == 13


# --- 6: marca *, nova e alterada ----------------------------------------------------------------


ASTERISCO = set(
    _cods("BA", 24, 24) + _cods("BA", 26, 28) + _cods("DDORC", 13, 14) + _cods("DOREC", 1, 4) + _cods("DOREC", 25, 26)
    + _cods("DODES", 1, 5) + _cods("DODES", 7, 8) + _cods("DODES", 38, 40) + _cods("DTAS", 6, 7) + ["DFC-005"]
    + _cods("AI", 6, 11) + _cods("AFT", 6, 11) + _cods("PI", 6, 17)
)
NOVA = set(
    _cods("BA", 26, 28) + _cods("DDORC", 13, 14) + _cods("DOREC", 25, 26) + _cods("DODES", 38, 40)
    + _cods("DTAS", 6, 7) + ["DFC-005"] + _cods("AI", 6, 11) + _cods("AFT", 6, 11) + _cods("PI", 6, 17)
)
ALTERADA = set(
    ["BA-008", "BA-009", "BA-010", "BA-015", "BA-022", "BA-024", "BA-025"]
    + ["DODES-007", "DODES-008", "DODES-009", "DODES-037", "DOREC-024"]
    + _cods("DOREC", 1, 4) + _cods("DODES", 1, 5) + _cods("EC", 4, 8) + _cods("DTAS", 1, 4) + ["BLC-002"]
)


def test_asterisco_nova_e_alterada():
    assert len(ASTERISCO) == 49 and len(NOVA) == 37 and len(ALTERADA) == 31
    assert {c for c, r in BRUTO.items() if r.get("asterisco")} == ASTERISCO
    assert all(r["asterisco"] is True for r in BRUTO.values() if "asterisco" in r)
    assert {c for c, r in BRUTO.items() if r.get("nova_ou_alterada") == "nova"} == NOVA
    assert {c for c, r in BRUTO.items() if r.get("nova_ou_alterada") == "alterada"} == ALTERADA
    assert {r.get("nova_ou_alterada") for r in BRUTO.values()} == {None, "nova", "alterada"}
    com_fonte = {c for c, r in BRUTO.items() if r.get("fonte_alteracao")}
    assert com_fonte == NOVA | ALTERADA and len(com_fonte) == 68
    assert {c for c, r in BRUTO.items() if r.get("nova_ou_alterada")} == com_fonte
    assert NOVA <= ASTERISCO


def test_fonte_da_alteracao_diz_onde_se_le():
    assert BRUTO["DFC-005"]["fonte_alteracao"].startswith("documento de regras 2026, marca *")
    assert BRUTO["BLC-002"]["fonte_alteracao"].startswith("documento de regras 2026, nota 9")
    assert BRUTO["BA-009"]["fonte_alteracao"] == "requisitos 2026, Tabela 7 (7.3): ativada, estava inativa"
    for codigo in (NOVA | ALTERADA) - {"DFC-005", "BLC-002"}:
        assert BRUTO[codigo]["fonte_alteracao"].startswith("requisitos 2026, Tabela 7 ("), codigo


# --- 7 e 8: estado, vigência e tipo de mensagem ----------------------------------------------------


def test_distribuicao_estado_vigencia_e_tipo_das_272():
    obtido = Counter(
        (r.estado, r.vigencia_desde, r.tipo_mensagem.esquema, r.tipo_mensagem.valor) for r in _da_tabela()
    )
    assert obtido == {
        ("ativa", None, "fixo", "erro"): 153,
        ("ativa", (2027, "001"), "fixo", "erro"): 36,
        ("ativa", None, "trimestral", None): 54,
        ("ativa", (2027, "001"), "trimestral", None): 3,
        ("ativa", None, "fixo", "aviso"): 9,
        ("ativa", None, "dois_primeiros_meses", None): 2,
        ("ativa", (2026, "010"), "datado", None): 6,
        ("ativa", (2026, "014"), "datado", None): 1,
        ("desativada", None, "fixo", "aviso"): 2,
        ("inativada", None, "em_branco", None): 2,
        ("NA", None, "NA", None): 3,
        ("em_branco", None, "em_branco", None): 1,
    }


def test_literais_de_estado():
    assert dict(Counter(r.estado_literal for r in _da_tabela())) == {
        "Ativa": 218,
        "Ativa (a partir do relato de 2027)": 38,
        "Ativa (a partir do relato de 2027": 1,
        "Ativa (a partir do relato de outubro de 2026)": 6,
        "Ativa (a partir da prestação anual de contas de 2026)": 1,
        "Desativada a partir do relato de 2027": 2,
        "Inativa": 2,
        "NA": 3,
        "": 1,
    }
    assert [r.codigo for r in _da_tabela() if r.estado_literal == "Ativa (a partir do relato de 2027"] == ["DTAS-007"]
    assert [r.codigo for r in _da_tabela() if r.estado_literal == ""] == ["DTAS-004"]
    assert all(r.estado_literal == "" for r in CATALOGO.regras if r.ficheiro == "todos" or r.estado == "eliminada")
    # nenhum número de nota de rodapé fica colado a um literal
    assert not [r.codigo for r in CATALOGO.regras if re.search(r"\d", r.estado_literal.replace("2026", "").replace("2027", ""))]


def test_notas_de_rodape_nas_origens_do_tipo_de_mensagem():
    por_nota: dict[str, set[str]] = {}
    for r in _da_tabela():
        m = re.search(r"nota (\d+)$", r.tipo_mensagem.origem)
        if m:
            por_nota.setdefault(m.group(1), set()).add(r.codigo)
    assert por_nota == {
        "1": {"BA-008"}, "2": {"BA-009", "BA-010", "BA-015"}, "3": {"BA-024"}, "4": {"BA-025"},
        "5": {c for c in _cods("DOREC", 4, 23) if c not in ("DOREC-006", "DOREC-017", "DOREC-024")},
        "6": {"DOREC-024"}, "7": {c for c in _cods("DODES", 1, 36) + ["DODES-040"] if c not in ("DODES-009", "DODES-011", "DODES-012")},
        "8": {"DODES-009"}, "9": {"BLC-002"}, "10": set(_cods("EC", 4, 8)),
    }


def test_tipos_de_mensagem_pedidos_pelo_plano():
    t = cat.tipo_mensagem
    r = REGRAS["DOREC-004"]
    assert [t(r, 2027, p) for p in ("001", "003", "014")] == ["aviso", "erro", "erro"]
    assert [t(REGRAS["DOREC-006"], 2027, p) for p in ("001", "003", "014")] == ["erro"] * 3
    assert [t(REGRAS["DOREC-001"], 2027, p) for p in ("001", "003", "014")] == ["aviso"] * 3
    r = REGRAS["BA-008"]
    assert [t(r, 2027, p) for p in ("001", "002", "003")] == ["aviso", "aviso", "erro"]
    assert cat.aplica(r, 2027, "014")[0] is False
    r = REGRAS["BLC-002"]
    assert [t(r, 2027, p) for p in ("001", "003")] == ["aviso", "erro"]
    assert cat.aplica(REGRAS["DODES-037"], 2027, "001") == (False, "Desativada a partir de 2027/001")
    r = REGRAS["BA-009"]
    assert t(r, 2027, "001") == "erro" and cat.aplica(r, 2027, "001") == (True, None)
    r = REGRAS["BA-024"]
    assert cat.aplica(r, 2027, "014") == (True, None) and t(r, 2027, "014") == "erro"
    assert cat.aplica(r, 2027, "001")[0] is False
    r = REGRAS["DTAS-007"]
    assert cat.aplica(r, 2027, "001") == (True, None) and t(r, 2027, "001") == "erro"


def test_regras_datadas_guardam_o_que_o_documento_diz():
    for codigo, nota in (("BA-009", 2), ("BA-010", 2), ("BA-015", 2), ("BA-025", 4), ("DOREC-024", 6), ("DODES-009", 8)):
        r = REGRAS[codigo]
        assert r.vigencia_desde == (2026, "010")
        assert r.vigencia_origem == f"documento 2026, nota {nota}"
        assert r.tipo_mensagem.datas == (((2026, "010"), "aviso"), ((2027, "001"), "erro"))
        assert r.tipo_mensagem.origem == f"documento 2026, nota {nota}"
        assert cat.tipo_mensagem(r, 2026, "010") == "aviso"
        assert cat.tipo_mensagem(r, 2026, "012") == "aviso"
        assert cat.tipo_mensagem(r, 2027, "001") == "erro"
        assert cat.aplica(r, 2026, "009")[0] is False
    r = REGRAS["BA-024"]
    assert r.vigencia_desde == (2026, "014")
    assert r.tipo_mensagem.datas == (((2026, "014"), "aviso"), ((2027, "014"), "erro"))
    assert cat.tipo_mensagem(r, 2026, "014") == "aviso"
    # as 39 regras «a partir do relato de 2027» só se aplicam desde 2027/001
    desde_2027 = [r for r in _da_tabela() if r.vigencia_desde == (2027, "001")]
    assert len(desde_2027) == 39
    assert all(cat.aplica(r, 2026, "012")[0] is False for r in desde_2027)
    assert all(cat.aplica(r, 2027, "001")[0] is True for r in desde_2027 if r.periodos is None)


def test_desativadas_inativas_e_em_branco():
    for codigo in ("BA-022", "DODES-037"):
        r = REGRAS[codigo]
        assert r.estado == "desativada" and r.desativada_desde == (2027, "001")
        assert cat.aplica(r, 2026, "012") == (True, None)
        assert cat.tipo_mensagem(r, 2026, "012") == "aviso"
    for codigo in ("BA-006", "BA-007"):
        r = REGRAS[codigo]
        assert (r.estado, r.estado_literal, r.tipo_mensagem.esquema) == ("inativada", "Inativa", "em_branco")
        assert cat.tipo_mensagem(r, 2027, "002") is None
        assert cat.aplica(r, 2027, "002") == (False, "Regra inativada na norma")
    r = REGRAS["DTAS-004"]
    assert (r.estado, r.estado_literal, r.tipo_mensagem.esquema) == ("em_branco", "", "em_branco")
    assert cat.tipo_mensagem(r, 2027, "003") is None
    for codigo in ("CPLC-003", "CPLC-004", "CPLC-005"):
        r = REGRAS[codigo]
        assert (r.estado, r.estado_literal, r.tipo_mensagem.esquema) == ("NA", "NA", "NA")


# --- 9: níveis ---------------------------------------------------------------------------------------


def test_niveis():
    assert dict(Counter(r.nivel for r in CATALOGO.regras)) == {
        "D": 125, "X-BA": 130, "X-ficheiro": 9, "P": 8, "EXT": 7, "INF": 3, "PROC": 12, "XSD": 4,
    }
    assert {r.codigo for r in CATALOGO.regras if r.nivel == "EXT"} == {
        "VG-001", "VG-003", "VG-005", "DOREC-024", "DODES-009", "EC-001", "EC-002",
    }
    assert {r.codigo for r in CATALOGO.regras if r.nivel == "INF"} == {"CPLC-003", "CPLC-004", "CPLC-005"}
    assert {r.codigo for r in CATALOGO.regras if r.nivel == "P"} == {
        "BA-006", "BA-007", "BA-025", "DDORC-001", "DDORC-002", "AI-001", "AFT-001", "PI-001",
    }
    vg = {r.codigo: r.nivel for r in CATALOGO.regras if r.ficheiro == "todos"}
    assert {c for c, n in vg.items() if n == "D"} == {"VG-002", "VG-009", "VG-015", "VG-019"}
    assert {c for c, n in vg.items() if n == "XSD"} == {"VG-000", "VG-018", "VG-021", "VG-022"}
    assert {c for c, n in vg.items() if n == "EXT"} == {"VG-001", "VG-003", "VG-005"}
    assert sum(1 for n in vg.values() if n == "PROC") == 12


def test_nivel_secundario_e_cruza_com():
    assert {r.codigo: r.nivel_secundario for r in CATALOGO.regras if r.nivel_secundario} == {
        "BA-009": "EXT", "BA-010": "EXT", "BA-015": "EXT", "DODES-011": "P",
    }
    assert all(REGRAS[c].nivel == "D" for c in ("BA-009", "BA-010", "BA-015"))
    assert REGRAS["DODES-011"].nivel == "X-BA"
    assert {r.codigo: r.cruza_com for r in CATALOGO.regras if r.nivel == "X-ficheiro"} == {
        "BA-019": "CPLC", "DODES-010": "DOREC", "BLC-002": "DR", "DAPL-001": "BLC", "AI-004": "BLC", "AFT-004": "BLC",
        "PI-004": "BLC", "DFC-001": "DDORC", "DFC-002": "DDORC",
    }
    assert all(r.cruza_com is None for r in CATALOGO.regras if r.nivel != "X-ficheiro")


def test_lote_das_regras_cruzadas_e_entre_periodos():
    fase7 = {r.codigo for r in CATALOGO.regras if r.lote == "fase7"}
    assert len(fase7) == 146
    assert fase7 == {r.codigo for r in CATALOGO.regras if r.nivel in ("X-BA", "X-ficheiro", "P")} - {"DOREC-017"}
    assert all(r.lote is None for r in CATALOGO.regras if r.codigo not in fase7)


# --- 10 e 11: aplicabilidade e períodos ------------------------------------------------------------------


def test_aplicabilidade():
    assert {r.codigo: r.aplicabilidade for r in CATALOGO.regras if r.aplicabilidade != "todas"} == {
        **{c: "AC" for c in ("BA-022", "BA-026", "BA-028", "DOREC-024", "DOREC-025", "DODES-009", "DODES-038", "DODES-040")},
        **{c: "AC (2.ª parte)" for c in ("BA-010", "DODES-037")},
        **{c: "AP" for c in ("BA-027", "DOREC-026", "DODES-039", "DTAS-007")},
    }


def _p(a, b):
    return frozenset(f"{n:03d}" for n in range(a, b + 1))


def test_periodos():
    esperado = {
        "BA-004": _p(1, 13), "BA-005": _p(14, 14), "BA-024": _p(14, 14), "BA-006": _p(1, 4), "BA-007": _p(5, 14),
        "BA-008": _p(1, 13), "DOREC-005": _p(1, 12), "DOREC-016": _p(14, 14), "DODES-024": _p(14, 14),
        "DODES-025": _p(14, 14), "BLC-027": _p(14, 14), "DODES-007": _p(1, 12), "DODES-008": _p(1, 12),
    }
    assert {r.codigo: r.periodos for r in CATALOGO.regras if r.periodos is not None} == esperado
    assert cat.aplica(REGRAS["DOREC-005"], 2027, "013") == (False, "Não se aplica ao período 013")
    assert cat.aplica(REGRAS["BA-007"], 2027, "004")[0] is False


# --- 12: implementação e motivo --------------------------------------------------------------------------


def test_implementacao():
    assert {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_1"} == {"VG-009", "VG-018", "VG-019", "VG-020"}
    assert {r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_2"} == {"VG-000", "VG-021", "VG-022"}
    assert not [r.codigo for r in CATALOGO.regras if r.implementacao == "nivel_3"]
    assert sum(1 for r in CATALOGO.regras if r.implementacao == "nao") == 291
    for r in CATALOGO.regras:
        if r.implementacao == "nao":
            assert cat.motivo_nao_verificada(r), r.codigo


def test_motivos():
    e4 = "Ainda não implementada no perfil NT2026 (etapa E4)"
    p06 = "Redação com mais de uma leitura: a ler com a pessoa na revisão do catálogo (P-06)"
    f2d3 = "Redação com mais de uma leitura: a ler com a pessoa (F2-D3)"
    copiados = {
        **{c: p06 for c in ("BA-002", "BA-004", "BA-015", "BA-016", "BA-018")},
        **{c: f2d3 for c in ("CPLC-002", "CPLC-007", "CPLC-010")},
        "VG-015": "Não se verifica no conteúdo além do cabeçalho (que o nível 1 verifica)",
        "VG-016": "Processual: o NIF é verificado como VG-020 no nível 1",
        "EC-002": "Depende de dados que só o S3CP tem (D-21, D-25)",
    }
    for codigo, motivo in copiados.items():
        assert REGRAS[codigo].motivo == motivo, codigo
    for codigo in ("VG-002", "BA-009", "BA-010", "BA-028", "DODES-040", "DTAS-007", "DDORC-003"):
        assert REGRAS[codigo].motivo == e4, codigo
    # com o motivo E4-T6: todas as de nível D não implementadas, menos as dos motivos copiados e as eliminadas
    d_nao = {r.codigo for r in CATALOGO.regras if r.nivel == "D" and r.implementacao == "nao" and r.estado != "eliminada"}
    assert {r.codigo for r in CATALOGO.regras if r.motivo == e4} == d_nao - set(copiados)
    assert len(d_nao - set(copiados)) == 112
    assert {r.codigo for r in CATALOGO.regras if r.motivo} == {
        r.codigo for r in CATALOGO.regras if r.motivo == e4
    } | set(copiados) | set(ELIMINADOS)
    # as outras ficam com o motivo por omissão do nível
    assert cat.motivo_nao_verificada(REGRAS["BA-019"]) == "Regra cruzada com outro ficheiro: Fase 7"
    assert cat.motivo_nao_verificada(REGRAS["BA-025"]) == "Regra entre períodos: Fase 7"
    assert cat.motivo_nao_verificada(REGRAS["DOREC-024"]) == "Depende de dados que só o S3CP tem"
    assert cat.motivo_nao_verificada(REGRAS["VG-004"]) == "Regra processual ou informativa: não se verifica no conteúdo do ficheiro"


# --- 13: tabelas fonte -------------------------------------------------------------------------------------


def test_tabela_fonte():
    rubricas_ddorc = "NT2026n1_RubricasDDORC_Desde 2019.xml"
    esperado = {
        "VG-002": ("NT2026n1_PlanosContas_Desde2018.xml",),
        "VG-009": ("NT2026n1_Periodicidade_Desde2018.xml", "NT2026n1_TiposFicheiros_Desde2018.xml"),
        "VG-019": ("NT2026n1_Periodo_Desde2018.xml",),
        "CPLC-008": ("NT2026n1_TiposContasCPLC_Desde2018.xml", "NT2026n1_PlanoContasCentral_Desde2022.xml"),
        "CPLC-009": ("NT2026n1_PlanoContasCentral_Desde2022.xml",),
        "BA-016": ("NT2026n1_TipoReceitaDespesa_Desde2018.xml",),
        **{c: (rubricas_ddorc,) for c in _cods("DDORC", 3, 10) + ["DDORC-012"]},
        "DTAS-005": ("NT2026n1_RubricasDTAS_Desde2018.xml",),
        "BLC-044": ("NT2026n1_RubricasBLC_Desde2019.xml",),
        "BLC-060": ("NT2026n1_RubricasBLC_Desde2019.xml",),
        "DR-001": ("NT2026n1_RubricasDR_Desde2022.xml",),
        "DR-025": ("NT2026n1_RubricasDR_Desde2022.xml",),
        "DR-027": ("NT2026n1_RubricasDR_Desde2022.xml",),
        "DAPL-002": ("NT2026n1_RubricasDAPL_Desde2019.xml",),
        "DFC-004": ("NT2026n1_RubricasDFC_aPartirDe2027.xml",),
        "EC-003": ("NT2026n1_RubricasEC_Desde2019.xml",),
        "AI-005": ("NT2026n1_RubricasAI_Desde2018.xml",),
        "AFT-005": ("NT2026n1_RubricasAFT_Desde2018.xml",),
        "PI-005": ("NT2026n1_RubricasPI_Desde2018.xml",),
        "DPPI-006": ("NT2026n1_RubricasDPPI_Desde2019.xml",),
    }
    assert len(esperado) == 28
    assert {r.codigo: r.tabela_fonte for r in CATALOGO.regras if r.tabela_fonte} == esperado
    # todas existem nas tabelas do perfil e na pasta (o carregador só confere a lista do perfil)
    for tabelas in esperado.values():
        for nome in tabelas:
            assert nome in NT2026.tabelas
            assert (NT2026.pasta_tabelas / nome).is_file(), nome


# --- 14: descrições ----------------------------------------------------------------------------------------


def test_descricoes_transcritas_e_limpas():
    for r in CATALOGO.regras:
        assert r.descricao_transcrita and r.descricao, r.codigo
        assert r.descricao == r.descricao.strip() and "  " not in r.descricao, r.codigo
        assert "\n" not in r.descricao and "\t" not in r.descricao, r.codigo
        for ch in r.descricao:
            assert not (0xE000 <= ord(ch) <= 0xF8FF), (r.codigo, hex(ord(ch)))  # inclui o marcador de lista U+F0B7
            assert not (0x1D400 <= ord(ch) <= 0x1D7FF), (r.codigo, hex(ord(ch)))  # letras matemáticas
        assert not re.search(r"[A-Za-zçãéíóú\.\)\]”]\d{1,2}$", r.descricao) or r.ficheiro == "todos" or r.estado == "eliminada", r.codigo
    for r in CATALOGO.regras:
        assert r.resumo and r.resumo == r.resumo.strip() and "  " not in r.resumo, r.codigo


def test_textos_literais_do_documento():
    assert REGRAS["DTAS-005"].descricao == (
        "Todas as rubricas previstas para as DTAS devem constar obrigatoriamente neste ficheiro, "
        "mesmo que apresentem valor igual a zero."
    )
    assert REGRAS["DFC-005"].descricao == (
        "O valor apresentado em cada rubrica agregadora deve ser coerente com os valores apresentados nas correspondentes rubricas."
    )
    assert REGRAS["DDORC-014"].descricao == "O “Saldo global” deve corresponder à diferença entre a receita efetiva e a despesa efetiva."
    assert REGRAS["DPPI-006"].descricao == (
        "As rubricas orçamentais constantes no DPPI têm de estar em conformidade com a tabela fonte de rubricas orçamentais para o DPPI."
    )
    assert REGRAS["VG-018"].descricao.startswith('"O “Ano”')  # a aspa solta do documento
    assert "Norma Técnica 1/2026" in REGRAS["VG-008"].descricao
    assert "MAm = MAm−1 − Sim−1 + Mm + Sim" in REGRAS["BA-006"].descricao
    assert REGRAS["BA-006"].descricao.endswith("Exemplo:")  # o exemplo em imagem não se transcreve
    assert REGRAS["BA-007"].descricao.endswith("e não a partir do mês de maio.")  # continuação na página seguinte
    assert REGRAS["DODES-003"].descricao.endswith(
        "(classificação orgânica, classificação funcional, programa, medida, classificação económica). "
        "Aplicável à periodicidade mensal."
    )
    assert "• 0153 (Liquidações recebidas)" in REGRAS["BA-024"].descricao
    assert REGRAS["DPPI-007"].descricao.endswith("[coluna 21]")  # sem ponto final, como no documento
    assert REGRAS["DTAS-007"].descricao.endswith("ainda que apresente valor 0,00.")
    assert "indicadas TRCBLC" in REGRAS["BLC-010"].descricao  # gralha do documento mantida
    assert REGRAS["BA-001"].descricao.startswith("Deve ser assegurado o equilíbrio dos saldos iniciais")


# --- 15: o ficheiro ------------------------------------------------------------------------------------------


def test_ficheiro_em_utf8_sem_bom_e_sem_crlf():
    assert not DADOS.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in DADOS
    DADOS.decode("utf-8")
    assert CATALOGO.sha256 and CATALOGO.perfil == "NT2026"
