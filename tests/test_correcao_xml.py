"""F4a, lote 1a (7.4): o XML gerado para uma versão de correção (a partir dos bytes da versão de partida; E-129)."""
from decimal import Decimal

import pytest
from lxml import etree

import construtores as construtor
from app.correcao.definicao import carregar_formularios
from app.correcao.grelha import ler, recalcular, valores_editaveis
from app.correcao.xml import FormaNaoReproduzivel, gerar
from app.normas.perfis import PERFIS
from app.rececao.nomes import identificar
from app.validacao.niveis import validar
from app.validacao.xsd import validar_xsd

PERFIL = PERFIS["NT2017"]
FORM = carregar_formularios(PERFIL)["DTAS"]
D = Decimal
IDENT = identificar(construtor.nome_do_ficheiro("DTAS"))

FORMAS = {"A1": lambda d: d, "A2": construtor.forma_a2, "B": construtor.forma_b}
PREFIXO_B = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    b'<DTAS xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
)


def _com_a_de_dtas111(dados: bytes) -> tuple[dict, dict]:
    """Os valores de partida e os valores com a edição do teste 8 ([A] de DTAS111 = 10.00)."""
    partida = ler(FORM, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    edit = valores_editaveis(FORM, partida)
    edit[("registos", "DTAS111", "A")] = D("10.00")
    return partida, recalcular(FORM, PERFIL, edit)


def _gerar_com_a_de_dtas111(dados: bytes) -> tuple[etree._ElementTree, bytes]:
    partida, novos = _com_a_de_dtas111(dados)
    return etree.ElementTree(etree.fromstring(dados)), gerar(dados, FORM, partida, novos)


def _textos(raiz: etree._Element) -> dict[str, tuple[str | None, str | None]]:
    return {raiz.getroottree().getpath(e): (e.tag, (e.text, e.tail)) for e in raiz.iter()}


# 14 ---------------------------------------------------------------------------------------------------------


def _partida_com_textos_nao_canonicos() -> bytes:
    """Valores de zero escritos numa forma que o XSD aceita mas que não é a canónica (E-126)."""
    return construtor.dtas(
        registos={
            "DTAS111": {"DividaVincendaCurtoPrazo": " 0.00"},
            "DTAS112": {"DividaVincendaCurtoPrazo": "  0.00", "TotalDividaPorNaturezaDespesa": "00.00"},
        },
        agregadoras={"DTAS11": {"TotalDividaVincendaCurtoPrazo": "000.00"},
                     "DTAS12": {"TotalDividaVincendaCurtoPrazo": "-0.00"}},
        macros={"DTAS2": {"TotalGeralDividaPorNaturezaDespesa": "0.00 "}},
    )


@pytest.mark.p40
def test_so_mudam_os_elementos_das_celulas_que_mudaram():
    dados = _partida_com_textos_nao_canonicos()
    assert validar_xsd(etree.ElementTree(etree.fromstring(dados)), PERFIL, "DTAS") == []  # o XSD aceita a partida
    arvore, saida = _gerar_com_a_de_dtas111(dados)
    nova = etree.ElementTree(etree.fromstring(saida))
    antes, depois = _textos(arvore.getroot()), _textos(nova.getroot())
    assert antes.keys() == depois.keys()
    assert all(antes[c][0] == depois[c][0] for c in antes)  # as mesmas etiquetas
    diferem = {c for c in antes if antes[c][1] != depois[c][1]}
    assert diferem == {
        "/DTAS/Registos/Registo[1]/DividaVincendaCurtoPrazo",
        "/DTAS/Registos/Registo[1]/TotalDividaPorNaturezaDespesaCurtoPrazo",
        "/DTAS/Registos/Registo[1]/TotalDividaPorNaturezaDespesa",
        "/DTAS/Resumo/ResumoRubricaAgregadora[1]/TotalDividaVincendaCurtoPrazo",
        "/DTAS/Resumo/ResumoRubricaAgregadora[1]/TotalDividaPorNaturezaDespesaCurtoPrazo",
        "/DTAS/Resumo/ResumoRubricaAgregadora[1]/TotalGeralDividaPorNaturezaDespesa",
        "/DTAS/Resumo/ResumoMacroRubrica[1]/TotalDividaVincendaCurtoPrazo",
        "/DTAS/Resumo/ResumoMacroRubrica[1]/TotalDividaPorNaturezaDespesaCurtoPrazo",
        "/DTAS/Resumo/ResumoMacroRubrica[1]/TotalGeralDividaPorNaturezaDespesa",
    }
    assert all(depois[c][1][0] == "10.00" for c in diferem)
    # os textos não canónicos das células que não mudam ficam como estavam (uma reescrita mudá-los-ia)
    assert [antes[c][1] for c in (
        "/DTAS/Registos/Registo[2]/DividaVincendaCurtoPrazo",
        "/DTAS/Registos/Registo[2]/TotalDividaPorNaturezaDespesa",
        "/DTAS/Resumo/ResumoRubricaAgregadora[2]/TotalDividaVincendaCurtoPrazo",
        "/DTAS/Resumo/ResumoMacroRubrica[2]/TotalGeralDividaPorNaturezaDespesa",
    )] == [("  0.00", None), ("00.00", None), ("-0.00", None), ("0.00 ", None)]
    assert all(depois[c] == antes[c] for c in (
        "/DTAS/Registos/Registo[2]/DividaVincendaCurtoPrazo",
        "/DTAS/Registos/Registo[2]/TotalDividaPorNaturezaDespesa",
        "/DTAS/Resumo/ResumoRubricaAgregadora[2]/TotalDividaVincendaCurtoPrazo",
        "/DTAS/Resumo/ResumoMacroRubrica[2]/TotalGeralDividaPorNaturezaDespesa",
    ))
    # o cabeçalho é igual, incluindo a Data
    assert nova.getroot().findtext("Cabecalho/Data") == "2026-02-10T10:00:00"
    assert [(e.tag, e.text) for e in nova.getroot().find("Cabecalho")] == [
        (e.tag, e.text) for e in arvore.getroot().find("Cabecalho")
    ]
    # o prefixo do construtor, escrito à mão, e sem BOM
    assert saida.startswith(b'<?xml version="1.0" encoding="utf-8"?><DTAS>') and not saida.startswith(b"\xef\xbb\xbf")
    # o XML gerado passa na validação completa
    assert validar_xsd(nova, PERFIL, "DTAS") == []
    assert validar(saida, IDENT).estado == "VALIDO"


@pytest.mark.parametrize("forma", list(FORMAS))
def test_sem_mudancas_a_arvore_fica_igual(forma):
    dados = FORMAS[forma](construtor.dtas())
    partida = ler(FORM, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    saida = gerar(dados, FORM, partida, recalcular(FORM, PERFIL, valores_editaveis(FORM, partida)))
    assert saida == dados


@pytest.mark.p40
def test_valores_com_duas_casas_e_ponto():
    dados = construtor.dtas()
    partida = ler(FORM, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    edit = valores_editaveis(FORM, partida)
    edit[("registos", "DTAS111", "A")] = D("1234.5")
    edit[("registos", "DTAS111", "B")] = D("-0.07")
    saida = etree.fromstring(gerar(dados, FORM, partida, recalcular(FORM, PERFIL, edit)))
    assert saida.findtext("Registos/Registo/DividaVincendaCurtoPrazo") == "1234.50"
    assert saida.findtext("Registos/Registo/DividaVincendaMedioLongoPrazo") == "-0.07"
    assert saida.findtext("Registos/Registo/TotalDividaPorNaturezaDespesa") == "1234.43"


# 15 ---------------------------------------------------------------------------------------------------------


def _nomes_de_elementos(perfil) -> set[str]:
    xsd = etree.parse(str(perfil.pasta_xsd / perfil.xsd_por_tipo["DTAS"])).getroot()
    return {e.get("name") for e in xsd.iter("{http://www.w3.org/2001/XMLSchema}element")}


def test_passa_no_xsd_e_na_validacao_completa_e_so_tem_elementos_de_2017():
    _, saida = _gerar_com_a_de_dtas111(construtor.dtas())
    arvore = etree.ElementTree(etree.fromstring(saida))
    assert validar_xsd(arvore, PERFIL, "DTAS") == []
    relatorio = validar(saida, IDENT)
    assert [o for o in relatorio.ocorrencias if o.tipo == "erro"] == []
    assert relatorio.estado == "VALIDO"
    raiz = arvore.getroot()
    intervalos_registo = [
        "IntervalosAntiguidadeDividaVencidaMenor90Dias", "IntervalosAntiguidadeDividaVencidaDe90a180Dias",
        "IntervalosAntiguidadeDividaVencidaDe180a365Dias", "IntervalosAntiguidadeDividaVencidaMaior365Dias",
    ]
    for nome in intervalos_registo:
        assert len(raiz.findall(f"Registos/Registo/{nome}")) == 20
        assert len(raiz.findall(f"Resumo/ResumoRubricaAgregadora/Total{nome}")) == 14
        assert len(raiz.findall(f"Resumo/ResumoMacroRubrica/Total{nome}")) == 2
    do_perfil = _nomes_de_elementos(PERFIL)
    so_do_outro = _nomes_de_elementos(PERFIS["NT2026"]) - do_perfil
    assert so_do_outro  # há elementos que só existem na outra norma
    usados = {e.tag for e in raiz.iter()}
    assert usados <= do_perfil
    assert not usados & so_do_outro
    assert not any("Passivo" in nome for nome in usados)


# 16 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_partida_indentada_com_tabulacoes_e_crlf_e_partida_numa_linha():
    partida_b = construtor.forma_b(construtor.dtas())
    for dados in (partida_b, construtor.dtas()):
        arvore, saida = _gerar_com_a_de_dtas111(dados)
        nova = etree.ElementTree(etree.fromstring(saida))
        assert validar_xsd(nova, PERFIL, "DTAS") == []
        assert validar(saida, IDENT).estado == "VALIDO"
        # os espaços entre elementos mantêm-se (o texto dos elementos que contêm outros e o que vem a seguir)
        antes, depois = _textos(arvore.getroot()), _textos(nova.getroot())
        folhas_que_mudam = {c for c in antes if antes[c][1][0] != depois[c][1][0]}
        assert len(folhas_que_mudam) == 9
        for caminho in antes:
            assert antes[caminho][1][1] == depois[caminho][1][1], caminho  # `tail` igual em todos
            if caminho not in folhas_que_mudam:
                assert antes[caminho] == depois[caminho], caminho
    # na forma B, a declaração, a raiz e os fins de linha são os da partida (E-129)
    _, saida = _gerar_com_a_de_dtas111(partida_b)
    assert saida.startswith(PREFIXO_B)
    assert saida.count(b"\r\n") == partida_b.count(b"\r\n")
    assert saida.count(b"\n") == saida.count(b"\r\n")  # nenhum LF sozinho
    assert b"\r\n\t<Cabecalho>\r\n\t\t<Entidade>" in saida


# 16a e 16b (E-129) ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("forma", list(FORMAS))
def test_ida_e_volta_da_os_bytes_de_partida(forma):
    partida_bytes = FORMAS[forma](construtor.dtas())
    partida, novos = _com_a_de_dtas111(partida_bytes)
    v2 = gerar(partida_bytes, FORM, partida, novos)
    assert v2 != partida_bytes
    assert gerar(v2, FORM, novos, partida) == partida_bytes


def test_partida_que_nao_se_reproduz_levanta_erro():
    dados = construtor.forma_b(construtor.dtas())
    misto = dados.replace(b"<Cabecalho>\r\n", b"<Cabecalho>\n", 1)  # um só LF sozinho dentro da raiz
    assert misto != dados and dados.count(b"\r\n") == misto.count(b"\r\n") + 1
    partida = ler(FORM, PERFIL, etree.ElementTree(etree.fromstring(misto)))
    sem_mudancas = recalcular(FORM, PERFIL, valores_editaveis(FORM, partida))
    edit = valores_editaveis(FORM, partida)
    edit[("registos", "DTAS111", "A")] = D("10.00")
    for novos in (sem_mudancas, recalcular(FORM, PERFIL, edit)):
        with pytest.raises(FormaNaoReproduzivel) as erro:
            gerar(misto, FORM, partida, novos)
        assert erro.value.motivo


# 50a (lote 2): o XML do DDORC ----------------------------------------------------------------------------------

DDORC = carregar_formularios(PERFIL)["DDORC"]
PREFIXO_B_DDORC = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    b'<DDORC xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
)
AGREGADORAS_QUE_MUDAM = ("RA02", "RA04", "RA06", "DA06", "DA07", "DA09", "DA11", "DA13", "DA14")


def _ddorc_partida() -> bytes:
    return construtor.ddorc(registos={"RI01": {"ReceitasGerais": "7.00"}})  # só de leitura: não pode mudar


def _gerar_ddorc_com_r6(dados: bytes):
    partida = ler(DDORC, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    edit = valores_editaveis(DDORC, partida)
    edit[("registos", "R6", "N1")] = D("10.00")
    return partida, gerar(dados, DDORC, partida, recalcular(DDORC, PERFIL, edit, partida))


@pytest.mark.parametrize("forma", list(FORMAS))
def test_ddorc_so_mudam_os_elementos_das_celulas_editadas_e_calculadas(forma):
    dados = FORMAS[forma](_ddorc_partida())
    partida = ler(DDORC, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    sem_mudancas = recalcular(DDORC, PERFIL, valores_editaveis(DDORC, partida), partida)
    assert gerar(dados, DDORC, partida, sem_mudancas) == dados  # sem mudanças, os bytes de partida
    _, saida = _gerar_ddorc_com_r6(dados)
    antes = _textos(etree.fromstring(dados))
    depois = _textos(etree.fromstring(saida))
    assert antes.keys() == depois.keys()
    diferem = {c for c in antes if antes[c] != depois[c]}
    esperados = {"/DDORC/Registos/Registo[%d]/TotalAnoAnterior" % (
        [r.findtext("Rubrica") for r in etree.fromstring(dados).findall("Registos/Registo")].index("R6") + 1
    )} | {
        "/DDORC/Resumo/RubricasAgregadoras[%d]/TotalGeralAnoAnterior" % (
            [r.findtext("RubricaAgregadora") for r in etree.fromstring(dados).findall("Resumo/RubricasAgregadoras")].index(a) + 1
        )
        for a in AGREGADORAS_QUE_MUDAM
    }
    assert diferem == esperados and len(diferem) == 10
    assert all(depois[c][1][0] == "10.00" for c in diferem)
    nova = etree.ElementTree(etree.fromstring(saida))
    assert validar_xsd(nova, PERFIL, "DDORC") == []
    if forma == "B":
        assert saida.startswith(PREFIXO_B_DDORC)
        assert saida.count(b"\n") == saida.count(b"\r\n") == dados.count(b"\r\n")


# 62 (lote 3): o XML do DFC ------------------------------------------------------------------------------------

DFC = carregar_formularios(PERFIL)["DFC"]


@pytest.mark.parametrize("forma", list(FORMAS))
def test_dfc_so_muda_o_total_ano_anterior_de_dfcx08_e_a_conciliacao_fica_igual(forma):
    dados = FORMAS[forma](construtor.dfc(conciliacao_em_registos=True))
    partida = ler(DFC, PERFIL, etree.ElementTree(etree.fromstring(dados)))
    edit = valores_editaveis(DFC, partida)
    assert gerar(dados, DFC, partida, recalcular(DFC, PERFIL, edit, partida)) == dados  # sem mudanças, a partida
    edit[("agregadoras", "DFCX08", "N1")] = D("10.00")
    saida = gerar(dados, DFC, partida, recalcular(DFC, PERFIL, edit, partida))
    antes, depois = _textos(etree.fromstring(dados)), _textos(etree.fromstring(saida))
    assert antes.keys() == depois.keys()
    diferem = {c for c in antes if antes[c] != depois[c]}
    agregadoras = [r.findtext("RubricaAgregadora") for r in etree.fromstring(dados).findall("Resumo/ResumoRubricaAgregadora")]
    assert diferem == {
        "/DFC/Resumo/ResumoRubricaAgregadora[%d]/TotalAnoAnterior" % (agregadoras.index("DFCX08") + 1)
    }
    assert depois[next(iter(diferem))][1][0] == "10.00"
    # o bloco da conciliação, byte a byte igual
    assert etree.tostring(etree.fromstring(saida).find("RegistosConciliacao")) == etree.tostring(
        etree.fromstring(dados).find("RegistosConciliacao")
    )
    assert validar_xsd(etree.ElementTree(etree.fromstring(saida)), PERFIL, "DFC") == []
