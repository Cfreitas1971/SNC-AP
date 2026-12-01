"""T2.4: modelo, motor e estados."""
from __future__ import annotations

import logging

import pytest
from lxml import etree
from sqlalchemy import Float, select

import construtores as c
from app.core.modelos import (
    COM_AVISOS,
    COM_ERROS,
    RECEBIDO,
    VALIDO,
    Base,
    Ficheiro,
    ResultadoRegra,
    ResultadoValidacao,
    Versao,
)
from app.normas.catalogo import carregar_catalogo, carregar_catalogo_de_bytes
from app.normas.perfis import PERFIS
from app.rececao.leitura import ler_entrada
from app.rececao.nomes import identificar
from app.validacao.niveis import validar
from app.validacao.regras.motor import Contexto, Falha, avaliar
from casos import correr, relatorio, resultado_de
from conftest import config_temporaria, nova_base

NT2017 = PERFIS["NT2017"]
NT2026 = PERFIS["NT2026"]

_REGISTO = (
    "- {{codigo: {codigo}, ficheiro: DTAS, pagina: 1, resumo: Regra sintética, estado: ativa, "
    "tipo_mensagem: {{esquema: fixo, valor: erro, origem: teste}}, nivel: {nivel}, implementacao: {impl}{extra}}}\n"
)


def _catalogo_de_teste(*regras: tuple[str, str, str, str]):
    corpo = "regras:\n" + "".join(
        _REGISTO.format(codigo=cod, nivel=nivel, impl=impl, extra=extra) for cod, nivel, impl, extra in regras
    )
    return carregar_catalogo_de_bytes(NT2017, corpo.encode("utf-8"))


def _ctx(periodo: str = "011", perfil=NT2017, ano: int = 2026) -> Contexto:
    arvore = etree.ElementTree(etree.fromstring("<DTAS/>"))
    return Contexto(arvore, perfil, ano, periodo, "DTAS")


def _resultados(nivel3):
    return {r.codigo: r for r in nivel3.resultados}


# 1, 2 ---------------------------------------------------------------------------------------------------------


def test_nao_de_nivel_d_com_lote_2_diz_que_vem_no_lote_2():
    catalogo = _catalogo_de_teste(("T-1", "D", "nao", ", lote: 2"))
    r = _resultados(avaliar(_ctx(), [], None, catalogo, {}))["T-1"]
    assert (r.resultado, r.motivo) == ("nao_verificada", "Ainda não implementada (prevista no lote 2)")


def test_regra_cruzada_diz_fase_7():
    catalogo = _catalogo_de_teste(("T-2", "X-BA", "nao", ""), ("T-3", "P", "nao", ""), ("T-4", "EXT", "nao", ""))
    resultados = _resultados(avaliar(_ctx(), [], None, catalogo, {}))
    assert resultados["T-2"].resultado == "nao_verificada" and "Fase 7" in resultados["T-2"].motivo
    assert "Fase 7" in resultados["T-3"].motivo
    assert "só o S3CP" in resultados["T-4"].motivo


# 3, 4 ---------------------------------------------------------------------------------------------------------


def test_regra_inativada_e_nao_aplicavel_num_dorec_com_o_catalogo_real():
    r = relatorio(c.dorec("011"), "DOREC", "011")
    assert resultado_de(r, "DOREC-017") == "nao_aplicavel"
    motivo = next(x.motivo for x in r.resultados_regras if x.codigo == "DOREC-017")
    assert motivo == "Regra inativada na norma"


def test_fora_de_periodos_e_fora_da_vigencia_sao_nao_aplicaveis():
    catalogo = _catalogo_de_teste(
        ("T-5", "D", "nao", ", lote: 2, periodos: ['002']"),
        ("T-6", "D", "nao", ", lote: 2, vigencia: {desde: {ano: 2026, periodo: '010'}, origem: teste}"),
    )
    resultados = _resultados(avaliar(_ctx("011"), [], None, catalogo, {}))
    assert (resultados["T-5"].resultado, resultados["T-5"].motivo) == ("nao_aplicavel", "Não se aplica ao período 011")
    assert resultados["T-6"].resultado == "nao_verificada"  # em vigor em 2026/011
    resultados = _resultados(avaliar(_ctx("009"), [], None, catalogo, {}))
    assert resultados["T-6"].resultado == "nao_aplicavel" and "2026/010" in resultados["T-6"].motivo


def test_vigencia_e_periodos_com_o_catalogo_real():
    r = relatorio(c.ba("009"), "BA", "009")
    assert resultado_de(r, "BA-009") == "nao_aplicavel"
    r = relatorio(c.ba("014"), "BA", "014")
    assert resultado_de(r, "BA-004") == "nao_aplicavel"  # só nos períodos 001 a 013


# 5 ------------------------------------------------------------------------------------------------------------


def test_verificador_que_levanta_excecao_nunca_passa(caplog):
    def explode(ctx):
        raise RuntimeError("falha simulada")

    catalogo = _catalogo_de_teste(("T-7", "D", "nivel_3", ""))
    with caplog.at_level(logging.ERROR):
        n3 = avaliar(_ctx(), [], None, catalogo, {"T-7": explode})
    r = _resultados(n3)["T-7"]
    assert r.resultado == "nao_verificada" and r.resultado != "passou"
    assert r.motivo == "erro interno ao verificar (ver o registo)"
    assert n3.ocorrencias == []
    assert "falha simulada" in caplog.text  # a exceção vai ao log


def test_nivel_3_sem_verificador_registado_nao_passa():
    catalogo = _catalogo_de_teste(("T-8", "D", "nivel_3", ""))
    r = _resultados(avaliar(_ctx(), [], None, catalogo, {}))["T-8"]
    assert r.resultado == "nao_verificada"


def test_passou_parcial_quando_ha_parte_nao_verificada():
    catalogo = _catalogo_de_teste(("T-9", "D", "nivel_3", ", parte_nao_verificada: 'a parte S3CP'"))
    r = _resultados(avaliar(_ctx(), [], None, catalogo, {"T-9": lambda ctx: []}))["T-9"]
    assert (r.resultado, r.motivo) == ("passou_parcial", "a parte S3CP")


# 6 ------------------------------------------------------------------------------------------------------------


def test_estados():
    # nada -> VALIDO
    assert relatorio(c.ba(), "BA").estado == VALIDO
    # só erros -> COM_ERROS
    erro = relatorio(
        c.dtas(registos={"DTAS111": {"TotalDividaPorNaturezaDespesaCurtoPrazo": "1.00"}}), "DTAS"
    )
    assert erro.estado == COM_ERROS
    # só avisos de nível 3 (DOREC-023 em novembro) -> COM_AVISOS
    aviso = relatorio(c.dorec("011", registos=[{"ReceitasLiquidadas": "1.00"}]), "DOREC", "011")
    assert {o.tipo for o in aviso.ocorrencias} == {"aviso"} and aviso.estado == COM_AVISOS
    # só um aviso do nível 1 (APP-NOM-03) -> COM_AVISOS
    nivel1 = relatorio(c.dtas("013"), "DTAS", "013")
    assert [o.codigo for o in nivel1.ocorrencias] == ["APP-NOM-03"] and nivel1.estado == COM_AVISOS


def test_erro_e_aviso_juntos_dao_com_erros():
    dados = c.dorec("012", registos=[{"ReceitasLiquidadas": "1.00"}])  # em dezembro, DOREC-023 é erro
    assert relatorio(dados, "DOREC", "012").estado == COM_ERROS


# 7 ------------------------------------------------------------------------------------------------------------


def test_erro_de_nivel_2_nao_corre_o_nivel_3():
    dados = c.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>", 1)
    r = relatorio(dados, "DTAS")
    assert r.nivel_parado == 2 and r.estado == COM_ERROS
    assert {o.nivel for o in r.ocorrencias} == {2}
    for codigo in ("DTAS-001", "DTAS-002", "DTAS-005"):
        x = next(x for x in r.resultados_regras if x.codigo == codigo)
        assert x.resultado == "nao_verificada" and "parou no nível 2" in x.motivo
    assert resultado_de(r, "VG-000") == "erro"


def test_erro_de_nivel_1_nao_corre_o_nivel_3():
    r = relatorio(c.dtas("001", "T"), "DTAS", periodicidade="T")
    assert r.nivel_parado == 1
    x = next(x for x in r.resultados_regras if x.codigo == "DTAS-001")
    assert x.resultado == "nao_verificada" and "parou no nível 1" in x.motivo


# 7b (E-075, F2-T11) ------------------------------------------------------------------------------------------


def _com(dados: bytes, antigo: bytes, novo: bytes) -> bytes:
    assert antigo in dados, antigo
    return dados.replace(antigo, novo, 1)


_SEIS_SINTETICOS = [
    ("Periodo vazio", lambda: _com(c.dtas(), b"<Periodo>001</Periodo>", b"<Periodo></Periodo>"), "DTAS", "M"),
    ("Periodicidade vazia",
     lambda: _com(c.dtas(), b"<Periodicidade>M</Periodicidade>", b"<Periodicidade></Periodicidade>"), "DTAS", "M"),
    ("Entidade vazia", lambda: _com(c.dtas(), b"<Entidade>503450189</Entidade>", b"<Entidade></Entidade>"), "DTAS", "M"),
    ("Periodicidade S (nome M)",
     lambda: _com(c.dtas(), b"<Periodicidade>M</Periodicidade>", b"<Periodicidade>S</Periodicidade>"), "DTAS", "M"),
    ("periodicidade T", lambda: c.dtas("001", "T"), "DTAS", "T"),
    ("BA com um elemento a mais",
     lambda: _com(c.ba(), b"<Atividade>000</Atividade>", b"<Atividade>000</Atividade><Extra>1</Extra>"), "BA", "M"),
]


@pytest.mark.parametrize("fazer, tipo, periodicidade", [x[1:] for x in _SEIS_SINTETICOS], ids=[x[0] for x in _SEIS_SINTETICOS])
def test_invariante_so_passa_o_que_foi_verificado(fazer, tipo, periodicidade):
    from app.validacao.nomenclatura import validar_nomenclatura

    dados = fazer()
    r = relatorio(dados, tipo, periodicidade=periodicidade)
    assert r.resultados_regras is not None
    # os motivos que o nível 1 dá: obtêm-se chamando o nível 1 com o dicionário
    nao_verificadas: dict[str, str] = {}
    ident = identificar(c.nome_do_ficheiro(tipo, "001", periodicidade))
    validar_nomenclatura(etree.fromstring(dados), None, ident, nao_verificadas=nao_verificadas)
    implementacao = {x.codigo: x.implementacao for x in carregar_catalogo(NT2017).regras}
    for x in r.resultados_regras:
        passou = x.resultado in ("passou", "passou_parcial")
        if x.codigo.startswith("APP-"):  # verificações da aplicação (E-092): parar a validação = não verificada
            if r.nivel_parado is not None:
                assert x.resultado == "nao_verificada", (x.codigo, x.resultado)
            continue
        if r.nivel_parado == 1 and implementacao[x.codigo] == "nivel_2":
            assert not passou, (x.codigo, x.resultado)
        if r.nivel_parado is not None and implementacao[x.codigo] == "nivel_3":
            assert not passou, (x.codigo, x.resultado)
        if x.codigo in nao_verificadas:
            assert x.resultado != "passou", (x.codigo, x.resultado)


# 8 ------------------------------------------------------------------------------------------------------------


def test_perfil_nt2026_nao_tem_catalogo_e_fica_recebido():
    assert avaliar(_ctx(perfil=NT2026, ano=2027), [], None) is None
    # o DTAS completo do NT2017 não valida no NT2026; o sintético da Fase 1, sim
    from conftest import SINTETICOS

    sintetico = (SINTETICOS / "5034501892026001MDTAS.xml").read_bytes().replace(b"<Ano>2026</Ano>", b"<Ano>2027</Ano>")
    r = validar(sintetico, identificar("5034501892027001MDTAS.xml"))
    assert r.perfil == "NT2026" and r.estado == RECEBIDO
    assert r.resultados_regras is None and r.catalogo_sha256 is None


# 9, 10 --------------------------------------------------------------------------------------------------------


def test_mesma_falha_e_aviso_em_novembro_e_erro_em_dezembro():
    registos = [{"ReceitasLiquidadas": "1.00"}]
    for periodo, tipo in (("011", "aviso"), ("012", "erro"), ("003", "erro"), ("004", "aviso")):
        resultado, ocorrencias = correr(c.dorec(periodo, registos=registos), "DOREC", "DOREC-023", periodo=periodo)
        assert resultado == tipo, periodo
        assert {o.tipo for o in ocorrencias if o.codigo == "DOREC-023"} == {tipo}, periodo


def test_ocorrencia_de_nivel_3_traz_tudo():
    dados = c.dorec("011", registos=[{"ReceitasLiquidadas": "9.00"}], resumo={1: {"TotalReceitasLiquidadas": "10.00"}})
    _, ocorrencias = correr(dados, "DOREC", "DOREC-023", periodo="011")
    o = next(o for o in ocorrencias if o.codigo == "DOREC-023")
    assert o.nivel == 3 and o.tipo == "aviso"
    assert "10.00" in o.mensagem and "9.00" in o.mensagem and "diferença 1.00" in o.mensagem
    assert o.caminho == "/DOREC/Resumo/ResumoPorTipoDespesaReceita"
    assert isinstance(o.linha, int) and o.linha > 0
    assert o.id_registo == "ID_ResumoPorTipoDespesaReceita=1"


# 11 -----------------------------------------------------------------------------------------------------------


def test_receber_grava_uma_linha_por_regra_aplicavel_ao_tipo(tmp_path):
    config = config_temporaria(tmp_path)
    fabrica = nova_base(config)
    config.pasta_entrada.mkdir(parents=True)
    (config.pasta_entrada / "5034501892026001MBA.xml").write_bytes(c.ba())
    ler_entrada(config, fabrica, autor="teste")
    catalogo = carregar_catalogo(NT2017)
    esperadas = [r.codigo for r in catalogo.do_ficheiro("BA")] + ["APP-TAB-01", "APP-ID-01"]  # E-092
    with fabrica() as sessao:
        ficheiro = sessao.scalars(select(Ficheiro)).one()
        versao = sessao.scalars(select(Versao)).one()
        linhas = sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == versao.id)).all()
        assert sorted(x.codigo for x in linhas) == sorted(esperadas)
        assert {x.catalogo for x in linhas} == {catalogo.sha256}
        assert {x.resultado for x in linhas} <= {"passou", "passou_parcial", "erro", "aviso", "nao_verificada", "nao_aplicavel"}
        por_codigo = {x.codigo: x for x in linhas}
        assert por_codigo["BA-020"].resultado == "passou"
        assert por_codigo["BA-019"].resultado == "nao_verificada" and "Fase 7" in por_codigo["BA-019"].motivo
        assert por_codigo["APP-TAB-01"].resultado == por_codigo["APP-ID-01"].resultado == "passou"
        assert ficheiro.estado == VALIDO and ficheiro.perfil == "NT2017"
        assert sessao.scalars(select(ResultadoValidacao)).all() == []


def test_receber_grava_as_ocorrencias_de_nivel_3(tmp_path):
    config = config_temporaria(tmp_path)
    fabrica = nova_base(config)
    config.pasta_entrada.mkdir(parents=True)
    (config.pasta_entrada / "5034501892026011MDOREC.xml").write_bytes(
        c.dorec("011", registos=[{"ReceitasLiquidadas": "1.00"}])
    )
    ler_entrada(config, fabrica, autor="teste")
    with fabrica() as sessao:
        assert sessao.scalars(select(Ficheiro)).one().estado == COM_AVISOS
        # ReceitasLiquidadas > PrevisoesCorrigidas (DOREC-001, lote 2a) e resumo sem os totais (DOREC-023)
        ocorrencias = sessao.scalars(select(ResultadoValidacao).order_by(ResultadoValidacao.id)).all()
        assert [(o.nivel, o.codigo, o.tipo) for o in ocorrencias] == [
            (3, "DOREC-001", "aviso"), (3, "DOREC-023", "aviso"),
        ]


def test_nenhuma_coluna_float_na_tabela_nova():
    tabela = Base.metadata.tables["resultado_regra"]
    assert not [col.name for col in tabela.columns if isinstance(col.type, Float)]
    unicas = [sorted(col.name for col in u.columns) for u in tabela.constraints if u.__class__.__name__ == "UniqueConstraint"]
    assert unicas == [["codigo", "versao_id"]]
    assert [col.name for col in tabela.columns] == ["id", "versao_id", "codigo", "resultado", "motivo", "catalogo"]


def test_falha_devolvida_pelo_verificador_vira_ocorrencia_com_o_tipo_do_catalogo():
    catalogo = _catalogo_de_teste(("T-10", "D", "nivel_3", ""))
    n3 = avaliar(
        _ctx(), [], None, catalogo,
        {"T-10": lambda ctx: [Falha("Valor 1.00 diferente de 2.00", "/DTAS", 3, "ID_Registo=1")]},
    )
    assert _resultados(n3)["T-10"].resultado == "erro"
    (o,) = n3.ocorrencias
    assert (o.nivel, o.codigo, o.tipo, o.caminho, o.linha, o.id_registo) == (3, "T-10", "erro", "/DTAS", 3, "ID_Registo=1")
