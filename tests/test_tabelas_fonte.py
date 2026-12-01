"""T2.5: validações pelas tabelas fonte e pelos IDs: `APP-TAB-01` e `APP-ID-01` (F2-T9; PLANO 7.1)."""
from __future__ import annotations

import logging

import pytest

import construtores as c
from app.core.modelos import COM_AVISOS, COM_ERROS, VALIDO
from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS
from app.validacao.regras import VERIFICACOES_APP
from casos import direto, relatorio

NT2017 = PERFIS["NT2017"]


def _ocorrencias(r, codigo):
    return [o for o in r.ocorrencias if o.codigo == codigo]


def _com(dados: bytes, antigo: bytes, novo: bytes, vezes: int = 1) -> bytes:
    assert antigo in dados, antigo
    return dados.replace(antigo, novo, vezes)


def _cplc(tipo_conta: str = "M", plano: str = "SNC-AP") -> bytes:
    return (
        '<?xml version="1.0" encoding="utf-8"?><CPLC>'
        f"<Cabecalho><Entidade>503450189</Entidade><Data>2026-02-10T10:00:00</Data><Ano>2026</Ano>"
        f"<Periodicidade>A</Periodicidade><Periodo>000</Periodo><PlanoContasLocal>{plano}</PlanoContasLocal></Cabecalho>"
        "<ContasCentrais><ContaCentral><ID_ContaCentral>1</ID_ContaCentral><ContaCentral>01</ContaCentral>"
        "<Descricao>Conta sintética</Descricao><ContasLocais><ContaLocal><ID_ContaLocal>1</ID_ContaLocal>"
        f"<ID_ContaCentral>1</ID_ContaCentral><ContaLocal>01</ContaLocal><Descricao>Conta sintética</Descricao>"
        f"<TipoConta>{tipo_conta}</TipoConta></ContaLocal></ContasLocais></ContaCentral></ContasCentrais></CPLC>"
    ).encode("utf-8")


# --- APP-TAB-01 ---------------------------------------------------------------------------------------------------


def test_app_tab_01_passa_nos_construtores_por_omissao():
    for tipo in ("dtas", "ddorc", "blc", "dr", "dapl", "dfc", "ba", "dorec", "dodes"):
        dados = getattr(c, tipo)()
        resultado, ocorrencias = direto("APP-TAB-01", dados, tipo.upper(), "001")
        assert (resultado, ocorrencias) == ("passou", []), tipo


def test_app_tab_01_rubrica_fora_da_tabela_e_erro_e_diz_o_valor_e_a_tabela():
    dados = _com(c.dtas(), b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    resultado, ocorrencias = direto("APP-TAB-01", dados, "DTAS", "001")
    assert resultado == "erro"
    (o,) = ocorrencias
    assert o.codigo == "APP-TAB-01" and o.tipo == "erro" and o.nivel == 3
    assert "Rubrica «DTAS999»" in o.mensagem and "NT2017n1_RubricasDTAS.xml" in o.mensagem
    assert o.id_registo == "ID_Registo=1" and o.linha and o.caminho.startswith("/DTAS/Registos/Registo")


def test_app_tab_01_agregadora_e_macro_fora_do_nivel_respetivo():
    dados = _com(c.dtas(), b"<RubricaAgregadora>DTAS11</RubricaAgregadora>", b"<RubricaAgregadora>DTAS1</RubricaAgregadora>")
    _, ocorrencias = direto("APP-TAB-01", dados, "DTAS", "001")
    # DTAS1 é uma macro, não uma agregadora; aparece em todos os sítios onde se escreveu DTAS11
    assert ocorrencias and all("RubricaAgregadora «DTAS1»" in o.mensagem for o in ocorrencias)
    dados = _com(c.dtas(), b"<MacroRubrica>DTAS1</MacroRubrica>", b"<MacroRubrica>XX</MacroRubrica>")
    _, ocorrencias = direto("APP-TAB-01", dados, "DTAS", "001")
    assert any("MacroRubrica «XX»" in o.mensagem for o in ocorrencias)


def test_app_tab_01_agrupa_por_valor_e_conta_as_ocorrencias():
    dados = _com(c.dtas(), b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>", 1)
    dados = _com(dados, b"<Rubrica>DTAS112</Rubrica>", b"<Rubrica>DTAS999</Rubrica>", 1)
    _, ocorrencias = direto("APP-TAB-01", dados, "DTAS", "001")
    (o,) = ocorrencias
    assert "(2 ocorrências)" in o.mensagem and o.id_registo == "ID_Registo=1, ID_Registo=2"


def test_app_tab_01_saldos_do_ba_tipo_receita_despesa_e_tipo_conta_do_cplc():
    dados = _com(c.ba(), b"<SaldosEMovimentos>BA01</SaldosEMovimentos>", b"<SaldosEMovimentos>BA05</SaldosEMovimentos>")
    _, ocorrencias = direto("APP-TAB-01", dados, "BA", "001")
    assert any("SaldosEMovimentos «BA05»" in o.mensagem and "NT2017n1_RubricasBA.xml" in o.mensagem for o in ocorrencias)
    dados = _com(c.dorec(), b"<TipoReceitaDespesa>1</TipoReceitaDespesa>", b"<TipoReceitaDespesa>3</TipoReceitaDespesa>", 99)
    _, ocorrencias = direto("APP-TAB-01", dados, "DOREC", "001")
    assert ocorrencias and "TipoReceitaDespesa «3»" in ocorrencias[0].mensagem
    assert direto("APP-TAB-01", _cplc("M"), "CPLC", "000")[0] == "passou"
    _, ocorrencias = direto("APP-TAB-01", _cplc("X"), "CPLC", "000")
    assert "TipoConta «X»" in ocorrencias[0].mensagem and "TiposContasCPLC" in ocorrencias[0].mensagem


@pytest.mark.parametrize("valor", ["01", "+2"])
def test_app_tab_01_compara_o_tipo_receita_despesa_como_inteiro(valor):
    """F2-T12 (E-097): `TipoReceitaDespesa` é `xs:integer`: `01` e `+2` são os valores 1 e 2 da tabela."""
    for tipo, regra_resumo in (("DOREC", "DOREC-023"), ("DODES", "DODES-036")):
        construtor = getattr(c, tipo.lower())
        dados = construtor(registos=[{"TipoReceitaDespesa": valor}], resumo={valor: {}})
        r = relatorio(dados, tipo)
        assert r.nivel_parado is None and not [o for o in r.ocorrencias if o.nivel in (1, 2)], (tipo, valor)
        resultados = {x.codigo: x.resultado for x in r.resultados_regras}
        assert resultados["APP-TAB-01"] == "passou" and resultados[regra_resumo] == "passou", (tipo, valor)
        assert not _ocorrencias(r, "APP-TAB-01") and not _ocorrencias(r, regra_resumo), (tipo, valor)


def test_app_tab_01_um_inteiro_fora_da_tabela_ou_que_nao_converte_e_achado_com_o_valor_do_ficheiro():
    dados = _com(c.dorec(), b"<TipoReceitaDespesa>1</TipoReceitaDespesa>", b"<TipoReceitaDespesa>03</TipoReceitaDespesa>", 99)
    _, ocorrencias = direto("APP-TAB-01", dados, "DOREC", "001")
    assert ocorrencias and "TipoReceitaDespesa «03»" in ocorrencias[0].mensagem  # o valor como está no ficheiro
    # um valor que não converte (o XSD já o recusa; o verificador chamado diretamente não rebenta)
    dados = _com(c.dorec(), b"<TipoReceitaDespesa>1</TipoReceitaDespesa>", b"<TipoReceitaDespesa>A</TipoReceitaDespesa>", 99)
    _, ocorrencias = direto("APP-TAB-01", dados, "DOREC", "001")
    assert ocorrencias and "TipoReceitaDespesa «A»" in ocorrencias[0].mensagem


def test_a_conversao_de_cada_tabela_pequena_segue_o_tipo_do_xsd():
    """E-097: a conversão de cada entrada é a do tipo do campo no XSD de trabalho: inteiro com `xs:integer`, nenhuma
    com texto; e os campos comparados como texto são mesmo de texto (enumerações de `xs:normalizedString`)."""
    from lxml import etree

    from app.validacao.regras import nt2017

    xs = "{http://www.w3.org/2001/XMLSchema}"

    def tipos_do_elemento(tipo: str, elemento: str) -> set[str]:
        arvore = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo[tipo]))
        tipos = {e.get("type") for e in arvore.getroot().iter(xs + "element") if e.get("name") == elemento}
        assert tipos, (tipo, elemento)
        return tipos

    for tipo, entradas in nt2017.PEQUENAS_POR_TIPO.items():
        for _, elemento, conversao in entradas:
            tipos = tipos_do_elemento(tipo, elemento)
            if conversao is not None:
                assert tipos == {"xs:integer"}, (tipo, elemento, tipos)
            else:
                assert "xs:integer" not in tipos, (tipo, elemento, tipos)

    enumeracoes = {}
    for simples in etree.parse(str(NT2017.pasta_xsd / "NT2017n1_01_TiposDadosRubricas.xsd")).getroot().iter(xs + "simpleType"):
        base = simples.find(xs + "restriction").get("base")
        enumeracoes[simples.get("name")] = base
    for tipo in sorted(set(nt2017.TABELAS_POR_TIPO) | set(nt2017.SALDOS_POR_TIPO)):
        for elemento in ("Rubrica", "RubricaAgregadora", "MacroRubrica", "SaldosEMovimentos"):
            try:
                tipos = tipos_do_elemento(tipo, elemento)
            except AssertionError:
                continue  # o tipo de ficheiro não tem este elemento
            for t in tipos:
                assert enumeracoes.get(t) == "xs:normalizedString", (tipo, elemento, t)


def test_app_tab_01_so_olha_para_os_tipos_que_tem_tabela():
    # EC e DPPI têm as suas regras (EC-003, DPPI-006): o APP-TAB-01 não lhes mexe
    assert direto("APP-TAB-01", c.ec(rubricas=("D11",)), "EC", "001") == ("passou", [])
    # e, pelo validar completo, não diz que os verificou: não tem linha para o EC, tem a APP-ID-01 (E-092)
    r = relatorio(c.ec(), "EC")
    codigos = {x.codigo for x in r.resultados_regras}
    assert "APP-TAB-01" not in codigos and "APP-ID-01" in codigos


def test_app_tab_01_pelo_validar_completo_do_cplc_da_erro_e_estado_com_erros():
    r = relatorio(_cplc("X"), "CPLC", "000", "A")
    assert r.nivel_parado is None
    (o,) = _ocorrencias(r, "APP-TAB-01")
    assert (o.nivel, o.tipo) == (3, "erro") and r.estado == COM_ERROS


# --- APP-ID-01 ----------------------------------------------------------------------------------------------------


def test_app_id_01_ids_unicos_passam_e_ids_repetidos_dao_aviso():
    assert direto("APP-ID-01", c.dtas(), "DTAS", "001") == ("passou", [])
    dados = _com(c.dtas(), b"<ID_Registo>2</ID_Registo>", b"<ID_Registo>1</ID_Registo>")
    resultado, ocorrencias = direto("APP-ID-01", dados, "DTAS", "001")
    assert resultado == "aviso"
    (o,) = ocorrencias
    assert o.codigo == "APP-ID-01" and o.tipo == "aviso" and o.id_registo == "ID_Registo=1"
    assert "ID_Registo = 1 repetido em Registos/Registo" in o.mensagem and "já usado na linha" in o.mensagem
    assert o.caminho == "/DTAS/Registos/Registo[2]"


def test_app_id_01_compara_como_inteiro_e_so_entre_irmaos_do_mesmo_nome():
    dados = _com(c.dtas(), b"<ID_Registo>2</ID_Registo>", b"<ID_Registo> 01 </ID_Registo>")
    assert direto("APP-ID-01", dados, "DTAS", "001")[0] == "aviso"  # 01 == 1
    # o mesmo número em elementos com nomes diferentes (resumos e registos) não é repetição
    assert direto("APP-ID-01", c.ddorc(), "DDORC", "001") == ("passou", [])


def test_app_id_01_so_verifica_o_primeiro_id_de_cada_elemento():
    # nos EC, o ID_Contrato repete-se dentro dos filhos do contrato (referência ao pai): não é repetição (D-04)
    assert direto("APP-ID-01", c.ec(rubricas=("D1", "D1.1", "D1.2")), "EC", "001")[0] == "passou"


def test_app_id_01_ids_repetidos_dos_contratos_do_ec_dao_aviso():
    um = c.ec().decode("utf-8")
    contrato = um[um.index("<Contrato>"): um.index("</Contrato>") + len("</Contrato>")]
    dois = um.replace(contrato, contrato + contrato).encode("utf-8")
    resultado, ocorrencias = direto("APP-ID-01", dois, "EC", "001")
    assert resultado == "aviso" and "ID_Contrato = 1 repetido em Registos/Contrato" in ocorrencias[0].mensagem


def test_app_id_01_so_avisa_estado_com_avisos_e_nao_e_regra_do_catalogo():
    dados = _com(c.dtas(), b"<ID_Registo>2</ID_Registo>", b"<ID_Registo>1</ID_Registo>")
    r = relatorio(dados, "DTAS")
    assert r.estado == COM_AVISOS and [o.tipo for o in _ocorrencias(r, "APP-ID-01")] == ["aviso"]
    # E-092: as APP- têm linha de resultado, mas nunca são regras do catálogo
    resultados = {x.codigo: x.resultado for x in r.resultados_regras}
    assert resultados["APP-ID-01"] == "aviso" and resultados["APP-TAB-01"] == "passou"
    catalogo = {x.codigo for x in carregar_catalogo(NT2017).regras}
    assert {k for k in resultados if not k.startswith("APP-")} <= catalogo
    assert not any(k.startswith("APP-") for k in catalogo)


# --- integração com o motor ---------------------------------------------------------------------------------------


def test_as_verificacoes_da_aplicacao_nao_correm_com_a_estrutura_com_erros():
    dados = _com(c.dtas(), b"<ID_Registo>2</ID_Registo>", b"<ID_Registo>1</ID_Registo>")
    dados = _com(dados, b"<Rubrica>DTAS112</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")  # erro de XSD
    r = relatorio(dados, "DTAS")
    assert r.nivel_parado == 2
    assert not [o for o in r.ocorrencias if o.codigo.startswith("APP-ID") or o.codigo == "APP-TAB-01"]
    # E-092: com a estrutura com erros as APP- não ficam em silêncio
    linhas = {x.codigo: x for x in r.resultados_regras if x.codigo.startswith("APP-")}
    assert set(linhas) == {"APP-TAB-01", "APP-ID-01"}
    assert all(x.resultado == "nao_verificada" and "parou no nível 2" in x.motivo for x in linhas.values())


def test_verificacao_da_aplicacao_que_levanta_excecao_fica_nao_verificada_e_vai_ao_log(caplog):
    from lxml import etree

    from app.validacao.regras.motor import Contexto, avaliar

    def explode(ctx):
        raise RuntimeError("falha simulada")

    arvore = etree.ElementTree(etree.fromstring(c.dtas()))
    ctx = Contexto(arvore, NT2017, 2026, "001", "DTAS")
    with caplog.at_level(logging.ERROR):
        n3 = avaliar(ctx, [], None, verificacoes_app={"APP-TESTE": ("erro", explode, None)})
    assert not [o for o in n3.ocorrencias if o.codigo == "APP-TESTE"]  # um erro interno não é uma ocorrência
    (linha,) = [x for x in n3.resultados if x.codigo == "APP-TESTE"]
    assert linha.resultado == "nao_verificada" and linha.motivo == "erro interno ao verificar (ver o registo)"
    assert "falha simulada" in caplog.text


def test_verificacao_da_aplicacao_nao_aplicavel_ao_tipo_nao_tem_linha():
    from lxml import etree

    from app.validacao.regras.motor import Contexto, avaliar

    registo = {"APP-TESTE": ("erro", lambda ctx: [], frozenset({"BA"}))}
    dtas = Contexto(etree.ElementTree(etree.fromstring(c.dtas())), NT2017, 2026, "001", "DTAS")
    assert not [x for x in avaliar(dtas, [], None, verificacoes_app=registo).resultados if x.codigo == "APP-TESTE"]
    ba = Contexto(etree.ElementTree(etree.fromstring(c.ba())), NT2017, 2026, "001", "BA")
    (linha,) = [x for x in avaliar(ba, [], None, verificacoes_app=registo).resultados if x.codigo == "APP-TESTE"]
    assert linha.resultado == "passou" and linha.motivo is None


def test_excecao_numa_verificacao_da_aplicacao_nao_muda_o_estado(monkeypatch):
    from app.validacao.regras import nt2017

    sem_excecao = relatorio(c.dtas(), "DTAS")
    assert sem_excecao.estado == VALIDO

    def explode(ctx):
        raise RuntimeError("falha simulada")

    tipo, _, tipos = nt2017.VERIFICACOES_APP["APP-TAB-01"]
    monkeypatch.setitem(nt2017.VERIFICACOES_APP, "APP-TAB-01", (tipo, explode, tipos))
    r = relatorio(c.dtas(), "DTAS")
    assert r.estado == sem_excecao.estado == VALIDO
    assert not _ocorrencias(r, "APP-TAB-01")
    (linha,) = [x for x in r.resultados_regras if x.codigo == "APP-TAB-01"]
    assert linha.resultado == "nao_verificada" and "erro interno" in linha.motivo


def test_os_codigos_da_aplicacao_nao_entram_no_catalogo():
    assert set(VERIFICACOES_APP["NT2017"]) == {"APP-TAB-01", "APP-ID-01"}
    assert not any(r.codigo.startswith("APP-") for r in carregar_catalogo(NT2017).regras)
