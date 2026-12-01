"""As 7 regras gerais (VG) que os níveis 1 e 2 verificam: VG-000, 009, 018, 019, 020, 021 e 022 (PLANO 6.6).

Cada VG tem um caso "passa" (sintético válido) e um "falha" (as mutações da Fase 1, pelo `validar` completo).
"""
from __future__ import annotations

import pytest

import construtores as c
from casos import Caso, caso, correr, relatorio, resultado_de, verificar_caso


def _com(dados: bytes, antigo: bytes, novo: bytes) -> bytes:
    assert antigo in dados, antigo
    return dados.replace(antigo, novo, 1)


def _ba() -> bytes:
    return c.ba()


def _ai_013t() -> bytes:
    # Nível 1 pára antes do XSD: o corpo não interessa
    return c._documento("AI", "013", "T", 2026, "")


_VALIDO = "sintético válido"

CASOS: list[Caso] = []

for _codigo in ("VG-000", "VG-009", "VG-018", "VG-019", "VG-020", "VG-021", "VG-022"):
    CASOS.append(caso(_codigo, "passa", _ba, "BA", _VALIDO))

CASOS += [
    caso("VG-000", "falha", lambda: _com(_ba(), b"<Atividade>000</Atividade>", b"<Atividade>000</Atividade><Extra>1</Extra>"),
         "BA", "elemento a mais"),
    caso("VG-009", "falha", lambda: c.dtas("001", "T"), "DTAS", "DTAS com periodicidade T", periodo="001", periodicidade="T"),
    caso("VG-018", "falha", lambda: _com(c.dtas(), b"<Ano>2026</Ano>", b"<Ano>20X6</Ano>"), "DTAS", "Ano 20X6"),
    caso("VG-019", "falha", _ai_013t, "AI", "AI com período 013 e periodicidade T", periodo="013", periodicidade="T"),
    caso("VG-020", "falha", lambda: _com(_ba(), b"<Entidade>503450189</Entidade>", b"<Entidade>999999990</Entidade>"),
         "BA", "Entidade diferente"),
    # No NT2017, depois da P7, as letras maiúsculas são admitidas num StringAlfaNum3: não servem de caso
    caso("VG-021", "falha", lambda: _com(_ba(), b"<Medida>000</Medida>", b"<Medida>0000</Medida>"), "BA",
         "Medida do BA com 4 carateres (reportada como VG-000)"),
    caso("VG-022", "falha", lambda: _com(_ba(), b"<Debito>0.00</Debito>", b"<Debito>0.000</Debito>"), "BA",
         "três casas decimais (reportada como VG-000)"),
]


@pytest.mark.parametrize("c_", CASOS, ids=lambda x: f"{x.codigo}-{x.esperado}-{x.descricao}")
def test_casos(c_):
    verificar_caso(c_)


def test_vg_018_com_ano_ilegivel_nao_ha_perfil_nem_resultado():
    r = relatorio(_com(c.dtas(), b"<Ano>2026</Ano>", b"<Ano>20X6</Ano>"), "DTAS")
    assert r.perfil is None and r.resultados_regras is None
    assert [(o.codigo, o.tipo) for o in r.ocorrencias] == [("VG-018", "erro")]
    assert r.estado == "COM_ERROS"


def test_vg_021_e_vg_022_tem_o_resultado_da_vg_000():
    r = relatorio(_com(_ba(), b"<Debito>0.00</Debito>", b"<Debito>0.000</Debito>"), "BA")
    assert {resultado_de(r, x) for x in ("VG-000", "VG-021", "VG-022")} == {"erro"}
    assert r.nivel_parado == 2


def test_vg_estruturais_de_nivel_2_nao_passam_se_o_xsd_nao_correu():
    # Com um erro de nível 1 o XSD não chega a correr: VG-021 e VG-022 não podem dar "passou"
    r = relatorio(c.dtas("001", "T"), "DTAS", periodicidade="T")
    assert r.nivel_parado == 1
    assert resultado_de(r, "VG-009") == "erro"
    for codigo in ("VG-000", "VG-021", "VG-022"):
        assert resultado_de(r, codigo) == "nao_verificada", codigo
    motivos = {x.codigo: x.motivo for x in r.resultados_regras}
    assert "nível 1" in motivos["VG-021"]


# E-075, F2-T11: com a validação parada no nível 1, só "passou" o que o nível 1 chegou a verificar ----------------

_NV = "nao_verificada"
_PARADA_N1 = "parou no nível 1"

# (descrição, antigo, novo, {código: (resultado, palavra do motivo ou None)})
_PARADAS_NO_NIVEL_1 = [
    (
        "Periodo vazio", b"<Periodo>001</Periodo>", b"<Periodo></Periodo>",
        {"VG-000": ("erro", None), "VG-009": ("passou", None), "VG-018": ("passou", None),
         "VG-019": (_NV, "Periodo"), "VG-020": ("passou", None),
         "VG-021": (_NV, _PARADA_N1), "VG-022": (_NV, _PARADA_N1)},
    ),
    (
        "Periodicidade vazia", b"<Periodicidade>M</Periodicidade>", b"<Periodicidade></Periodicidade>",
        {"VG-000": ("erro", None), "VG-009": (_NV, "Periodicidade"), "VG-018": ("passou", None),
         "VG-019": (_NV, "Periodicidade"), "VG-020": ("passou", None),
         "VG-021": (_NV, _PARADA_N1), "VG-022": (_NV, _PARADA_N1)},
    ),
    (
        "Entidade vazia", b"<Entidade>503450189</Entidade>", b"<Entidade></Entidade>",
        {"VG-000": ("erro", None), "VG-009": ("passou", None), "VG-018": ("passou", None),
         "VG-019": ("passou", None), "VG-020": (_NV, "Entidade"),
         "VG-021": (_NV, _PARADA_N1), "VG-022": (_NV, _PARADA_N1)},
    ),
    (
        "Periodicidade S (nome com M)", b"<Periodicidade>M</Periodicidade>", b"<Periodicidade>S</Periodicidade>",
        {"VG-000": (_NV, _PARADA_N1), "VG-009": (_NV, "APP-NOM-02"), "VG-018": ("passou", None),
         "VG-019": (_NV, "APP-NOM-02"), "VG-020": ("passou", None),
         "VG-021": (_NV, _PARADA_N1), "VG-022": (_NV, _PARADA_N1)},
    ),
]


@pytest.mark.parametrize("descricao, antigo, novo, esperado", _PARADAS_NO_NIVEL_1, ids=[x[0] for x in _PARADAS_NO_NIVEL_1])
def test_vg_com_paragem_no_nivel_1_so_passam_se_o_nivel_1_as_verificou(descricao, antigo, novo, esperado):
    r = relatorio(_com(c.dtas(), antigo, novo), "DTAS")
    assert r.nivel_parado == 1
    por_codigo = {x.codigo: x for x in r.resultados_regras}
    for codigo, (resultado, palavra) in esperado.items():
        obtido = por_codigo[codigo]
        assert obtido.resultado == resultado, f"{codigo}: {obtido.resultado} ({obtido.motivo})"
        if palavra is not None:
            assert palavra in (obtido.motivo or ""), f"{codigo}: motivo {obtido.motivo!r}"
