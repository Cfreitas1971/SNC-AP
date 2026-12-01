"""T1.8: validação de nível 2 (XSD de trabalho) e ligação à receção."""
from __future__ import annotations

import copy
import re

import pytest
from lxml import etree
from sqlalchemy import select

from app.core.modelos import COM_AVISOS, COM_ERROS, RECEBIDO, VALIDO, Ficheiro, ResultadoValidacao
from app.normas.perfis import PERFIS
from app.rececao.nomes import identificar
from app.validacao.niveis import validar
from app.validacao.xsd import validar_xsd
from conftest import SINTETICOS

XS = "{http://www.w3.org/2001/XMLSchema}"
BA = "5034501892026001MBA.xml"
DTAS = "5034501892026001MDTAS.xml"
CPLC = "5034501892026000ACPLC.xml"


def _arvore(nome: str) -> etree._ElementTree:
    return etree.parse(str(SINTETICOS / nome))


def _bytes(arvore: etree._ElementTree) -> bytes:
    return etree.tostring(arvore, xml_declaration=True, encoding="utf-8")


def _mutado(nome: str, mutacao) -> bytes:
    arvore = _arvore(nome)
    mutacao(arvore.getroot())
    return _bytes(arvore)


def _validar_mutado(nome: str, mutacao):
    return validar(_mutado(nome, mutacao), identificar(nome))


# Base: os sintéticos validam nos dois perfis --------------------------------------------------

@pytest.mark.parametrize("nome", [BA, DTAS, CPLC])
@pytest.mark.parametrize("codigo", ["NT2017", "NT2026"])
def test_sinteticos_validam_sem_erros(nome, codigo):
    arvore = _arvore(nome)
    assert validar_xsd(arvore, PERFIS[codigo], arvore.getroot().tag) == []


@pytest.mark.parametrize("nome", [BA, DTAS, CPLC])
def test_sinteticos_pelo_validador_completo_sem_erros_de_estrutura(nome):
    # Fase 2: o estado vem também do nível 3; aqui só interessa que os níveis 1 e 2 não dão ocorrências.
    r = validar((SINTETICOS / nome).read_bytes(), identificar(nome))
    assert r.perfil == "NT2017" and r.nivel_parado is None
    assert [o for o in r.ocorrencias if o.nivel in (1, 2)] == []
    assert r.estado != RECEBIDO


# 1. Critério da fase ---------------------------------------------------------------------------

def test_criterio_99_reportes_sem_erros_de_estrutura(leitura_plana):
    # O critério da Fase 1 mantém-se: nenhuma ocorrência de nível 1 ou 2. O nível 3 vai ao test_reais_fase2.
    with leitura_plana.fabrica() as sessao:
        ficheiros = sessao.scalars(select(Ficheiro)).all()
        assert len(ficheiros) == 99
        assert {f.perfil for f in ficheiros} == {"NT2017"}
        assert {f.estado for f in ficheiros} <= {VALIDO, COM_AVISOS, COM_ERROS}
        de_estrutura = sessao.scalars(
            select(ResultadoValidacao).where(ResultadoValidacao.nivel.in_((1, 2)))
        ).all()
        assert de_estrutura == []


# 2. Negativos por tipo de erro estrutural -------------------------------------------------------

def _registo(raiz):
    return raiz.find("Registos/Registo")


def _trocar_ordem(raiz):
    reg = _registo(raiz)
    segundo = reg[2]
    reg.remove(segundo)
    reg.insert(1, segundo)  # TipoMovimento antes de ContaLocal


def _sem_conta_local(raiz):
    reg = _registo(raiz)
    reg.remove(reg.find("ContaLocal"))


def _extra(raiz):
    etree.SubElement(_registo(raiz), "Extra")


def _letra(raiz):
    _registo(raiz).find("DetalheResumo/Debito").text = "1.0A"


def _tres_casas(raiz):
    _registo(raiz).find("DetalheResumo/Debito").text = "1.000"


def _cinco_resumos(raiz):
    lst = raiz.find("LstResumo")
    lst.append(copy.deepcopy(lst.find("Resumo")))


def _tres_resumos(raiz):
    lst = raiz.find("LstResumo")
    lst.remove(lst.find("Resumo"))


def _sem_registo(raiz):
    registos = raiz.find("Registos")
    for r in list(registos):
        registos.remove(r)


def _conta_local_vazia(raiz):
    _registo(raiz).find("ContaLocal").text = ""


def _rubrica_fora_da_lista(raiz):
    _registo(raiz).find("Rubrica").text = "DTAS999"


def _sem_conta_local_cplc(raiz):
    contas = raiz.find("ContasCentrais/ContaCentral/ContasLocais")
    contas.remove(contas.find("ContaLocal"))


def _letra_no_2_registo(raiz):
    raiz.findall("Registos/Registo")[1].findall("DetalheResumo")[2].find("Debito").text = "1.0A"


def _negativo(raiz):
    _registo(raiz).find("DetalheResumo/Debito").text = "-1.00"


# (nome, mutação, elemento que a mensagem nomeia, esperado id_registo)
CASOS = {
    "ordem trocada": (BA, _trocar_ordem, "TipoMovimento", "ID_Registo=1"),
    "elemento em falta": (BA, _sem_conta_local, "ContaLocal", "ID_Registo=1"),
    "elemento em falta (lista)": (CPLC, _sem_conta_local_cplc, "ContaLocal", "ID_ContaCentral=1"),
    "elemento a mais": (BA, _extra, "Extra", "ID_Registo=1"),
    "letra num valor": (BA, _letra, "Debito", "ID_Registo=1"),
    "três casas decimais": (BA, _tres_casas, "Debito", "ID_Registo=1"),
    "valor negativo": (BA, _negativo, "Debito", "ID_Registo=1"),
    "valor no 2.º registo": (BA, _letra_no_2_registo, "Debito", "ID_Registo=2"),
    "LstResumo com 5": (BA, _cinco_resumos, "Resumo", "ID_Resumo=1"),
    "LstResumo com 3": (BA, _tres_resumos, "LstResumo", None),
    "Registos sem Registo": (BA, _sem_registo, "Registos", None),
    "rubrica fora da lista": (DTAS, _rubrica_fora_da_lista, "Rubrica", "ID_Registo=1"),
    "ContaLocal vazio": (BA, _conta_local_vazia, "ContaLocal", "ID_Registo=1"),
}


@pytest.mark.parametrize("caso", list(CASOS))
def test_negativos_por_tipo_de_erro(caso):
    nome, mutacao, elemento, id_esperado = CASOS[caso]
    relatorio = _validar_mutado(nome, mutacao)
    assert relatorio.estado == COM_ERROS and relatorio.nivel_parado == 2
    assert relatorio.ocorrencias, caso
    for o in relatorio.ocorrencias:
        assert (o.nivel, o.codigo, o.tipo) == (2, "VG-000", "erro")
        assert o.caminho
        assert o.linha
        assert o.detalhe_tecnico
    primeira = relatorio.ocorrencias[0]
    assert elemento in primeira.mensagem
    assert primeira.id_registo == id_esperado


def _ids_de_detalhe_por_registo(arvore: etree._ElementTree) -> list[list[str]]:
    """Por `Registo`, os `ID_DetalheResumo`; confirma que cada `DetalheResumo/ID_Registo` é o do seu `Registo`."""
    por_registo = []
    for registo in arvore.getroot().findall("Registos/Registo"):
        # os BA reais trazem espaços à esquerda nos valores, que o XSD aceita
        id_registo = registo.findtext("ID_Registo").strip()
        detalhes = registo.findall("DetalheResumo")
        assert [d.findtext("ID_Registo").strip() for d in detalhes] == [id_registo] * len(detalhes)
        por_registo.append([d.findtext("ID_DetalheResumo").strip() for d in detalhes])
    return por_registo


def test_sintetico_ba_numera_detalhe_por_registo():
    por_registo = _ids_de_detalhe_por_registo(_arvore(BA))
    assert len(por_registo) >= 2
    assert all(ids == por_registo[0] for ids in por_registo)


def test_ba_reais_numeram_detalhe_como_o_sintetico(pasta_plana):
    esperado = _ids_de_detalhe_por_registo(_arvore(BA))[0]
    ficheiros = sorted(pasta_plana.glob("*MBA.xml"))
    if not ficheiros:
        pytest.skip("sem BA mensais reais na pasta plana")
    for ficheiro in ficheiros:
        arvore = etree.parse(str(ficheiro), etree.XMLParser(resolve_entities=False, no_network=True))
        por_registo = _ids_de_detalhe_por_registo(arvore)
        assert por_registo, ficheiro.name
        assert all(ids == esperado for ids in por_registo), ficheiro.name


def _mensagem_do_ano(valor: str) -> str:
    arvore = _arvore(BA)
    arvore.find("Cabecalho/Ano").text = valor
    ocorrencias = validar_xsd(arvore, PERFIS["NT2017"], "BA")
    assert len(ocorrencias) == 1
    return ocorrencias[0].mensagem


def test_minimo_diferente_de_zero_diz_o_minimo():
    mensagem = _mensagem_do_ano("0000")
    assert "2015" in mensagem and "negativos" not in mensagem


def test_minimo_zero_diz_negativos():
    mensagem = _validar_mutado(BA, _negativo).ocorrencias[0].mensagem
    assert "negativos" in mensagem


def test_maximo_diz_o_maximo():
    assert "2050" in _mensagem_do_ano("2051")


def test_ano_nao_inteiro_pelo_validar_xsd_direto():
    arvore = _arvore(BA)
    arvore.find("Cabecalho/Ano").text = "20X6"
    ocorrencias = validar_xsd(arvore, PERFIS["NT2017"], "BA")
    assert len(ocorrencias) == 1 and ocorrencias[0].codigo == "VG-000"
    assert "Ano" in ocorrencias[0].mensagem and ocorrencias[0].caminho


def test_ano_nao_inteiro_pelo_validar_para_no_nivel_1():
    relatorio = _validar_mutado(BA, lambda r: setattr(r.find("Cabecalho/Ano"), "text", "20X6"))
    assert relatorio.nivel_parado == 1
    assert [(o.nivel, o.codigo) for o in relatorio.ocorrencias] == [(1, "VG-018")]


# 3. BA _ant real (previsão da Fase 0, confirmada na Fase 1; E-067) --------------------------------

def test_ba_ant_real_tem_erro_em_conta_local(pasta_plana):
    caminho = pasta_plana / "5034501892026010MBA_ant.xml"
    if not caminho.is_file():
        pytest.skip("sem o BA _ant real de 010 na pasta plana")
    arvore = etree.parse(str(caminho), etree.XMLParser(resolve_entities=False, no_network=True))
    ocorrencias = validar_xsd(arvore, PERFIS["NT2017"], "BA")
    assert ocorrencias, "esperava erros no BA _ant (ContaLocal vazio)"
    assert any("/ContaLocal" in (o.caminho or "") for o in ocorrencias), [
        (o.caminho, o.detalhe_tecnico[:120]) for o in ocorrencias[:3]
    ]


# 4. espaço à esquerda numa rubrica (previsão da Fase 0, confirmada na Fase 1; E-067) --------------

def test_espaco_a_esquerda_numa_rubrica_e_erro():
    arvore = _arvore(DTAS)
    arvore.find("Registos/Registo/Rubrica").text = " DTAS111"
    ocorrencias = validar_xsd(arvore, PERFIS["NT2017"], "DTAS")
    assert [o.codigo for o in ocorrencias] == ["VG-000"]
    assert "Rubrica" in ocorrencias[0].mensagem


# 5. Paragem no primeiro nível ---------------------------------------------------------------------

def test_para_no_primeiro_nivel_com_erros():
    def mutacao(raiz):
        raiz.find("Cabecalho/Entidade").text = "999999990"
        _extra(raiz)

    relatorio = _validar_mutado(BA, mutacao)
    assert relatorio.nivel_parado == 1 and relatorio.estado == COM_ERROS
    assert {o.nivel for o in relatorio.ocorrencias} == {1}


# 6. Teste do §4.2 pelo validador completo ----------------------------------------------------------

def _elementos_decimal_positivo(codigo: str, tipo: str) -> set[str]:
    perfil = PERFIS[codigo]
    arvore = etree.parse(str(perfil.pasta_xsd / perfil.xsd_por_tipo[tipo]))
    return {e.get("name") for e in arvore.getroot().iter(XS + "element") if e.get("type") == "DecimalS3CPPositivo"}


def test_teste_4_2_pelo_validador_completo(leitura_plana):
    config = leitura_plana.config
    positivos_ec = _elementos_decimal_positivo("NT2026", "EC")
    assert positivos_ec
    falharam: dict[str, list[str]] = {"DPPI": [], "EC": []}
    imprevistos = []
    total = 0
    for ficheiro in sorted(config.pasta_entrada.iterdir()):
        ident = identificar(ficheiro.name)
        if not hasattr(ident, "tipo"):
            continue
        total += 1
        arvore = etree.parse(str(ficheiro), etree.XMLParser(resolve_entities=False, no_network=True))
        arvore.find("Cabecalho/Ano").text = "2027"
        nome_2027 = ficheiro.name.replace(f"{ident.nif}{ident.ano}", f"{ident.nif}2027", 1)
        assert nome_2027 != ficheiro.name
        relatorio = validar(_bytes(arvore), identificar(nome_2027))
        if relatorio.perfil != "NT2026" or any(o.nivel == 1 for o in relatorio.ocorrencias):
            imprevistos.append((ficheiro.name, "nível 1", [o.mensagem for o in relatorio.ocorrencias[:2]]))
            continue
        if relatorio.estado == RECEBIDO:
            continue
        erros = [o.detalhe_tecnico for o in relatorio.ocorrencias]
        if ident.tipo == "DPPI" and all(e.startswith("Element 'Nivel") for e in erros):
            falharam["DPPI"].append(ficheiro.name)
        elif ident.tipo == "EC" and all(
            ("[facet 'minInclusive']" in e or "[facet 'pattern']" in e)
            and re.match(r"Element '([^']+)'", e).group(1) in positivos_ec
            for e in erros
        ):
            falharam["EC"].append(ficheiro.name)
        else:
            imprevistos.append((ficheiro.name, relatorio.estado, [e[:160] for e in erros[:3]]))
    assert total == 99
    assert not imprevistos, imprevistos
    assert len(falharam["DPPI"]) == 3 and len(falharam["EC"]) == 3, falharam


# 7. Tradução ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("caso", list(CASOS))
def test_mensagens_traduzidas(caso):
    nome, mutacao, _, _ = CASOS[caso]
    for o in _validar_mutado(nome, mutacao).ocorrencias:
        assert not o.mensagem.startswith("Element '")
        assert not o.mensagem.startswith("Erro de estrutura"), o.detalhe_tecnico
        assert o.detalhe_tecnico.startswith("Element '")
