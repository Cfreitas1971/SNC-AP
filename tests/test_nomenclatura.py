"""T1.7: validação de nível 1 (nomenclatura e cabeçalho)."""
from __future__ import annotations

import pytest
from lxml import etree

from app.rececao.nomes import IdentificacaoNome, identificar
from app.validacao.nomenclatura import validar_nomenclatura
from conftest import SINTETICOS

NIF = "503450189"


def _raiz(tipo, entidade=NIF, ano="2026", periodicidade="M", periodo="001", sem=None):
    campos = {"Entidade": entidade, "Ano": ano, "Periodicidade": periodicidade, "Periodo": periodo}
    cab = "".join(f"<{c}>{v}</{c}>" for c, v in campos.items() if c != sem)
    return etree.fromstring(f"<{tipo}><Cabecalho>{cab}</Cabecalho></{tipo}>")


def _nivel1(nome, tipo_raiz=None, **cabecalho):
    ident = identificar(nome)
    assert isinstance(ident, IdentificacaoNome), nome
    raiz = _raiz(tipo_raiz or ident.tipo, **cabecalho)
    return validar_nomenclatura(raiz, None, ident)


def _codigos(ocorrencias):
    return [(o.codigo, o.tipo) for o in ocorrencias]


def test_pasta_plana_sem_ocorrencias_de_nivel_1(pasta_plana):
    total = 0
    for ficheiro in sorted(pasta_plana.iterdir()):
        ident = identificar(ficheiro.name)
        if not isinstance(ident, IdentificacaoNome):
            continue
        raiz = etree.fromstring(ficheiro.read_bytes(), etree.XMLParser(resolve_entities=False, no_network=True))
        ocorrencias, perfil = validar_nomenclatura(raiz, None, ident)
        assert ocorrencias == [], (ficheiro.name, ocorrencias)
        assert perfil is not None and perfil.codigo == "NT2017"
        total += 1
    assert total == 99


def test_entidade_do_cabecalho_diferente():
    oc, _ = _nivel1(f"{NIF}2026001MBA.xml", entidade="999999990")
    assert _codigos(oc) == [("VG-020", "erro")]
    assert "999999990" in oc[0].mensagem


def test_nif_do_nome_diferente():
    oc, _ = _nivel1("9999999902026001MBA.xml")
    assert _codigos(oc) == [("VG-020", "erro")]


def test_ano_do_nome_diferente():
    oc, _ = _nivel1(f"{NIF}2026001MBA.xml", ano="2025")
    assert _codigos(oc) == [("APP-NOM-01", "erro")]
    assert "2026" in oc[0].mensagem and "2025" in oc[0].mensagem


def test_periodo_do_nome_diferente():
    oc, _ = _nivel1(f"{NIF}2026001MBA.xml", periodo="002")
    assert _codigos(oc) == [("APP-NOM-01", "erro")]
    assert "001" in oc[0].mensagem and "002" in oc[0].mensagem


def test_periodicidade_do_nome_diferente():
    oc, _ = _nivel1(f"{NIF}2026001MAI.xml", periodicidade="T")
    assert _codigos(oc) == [("APP-NOM-01", "erro")]


def test_raiz_diferente_do_tipo_do_nome():
    oc, _ = _nivel1(f"{NIF}2026001MBA.xml", tipo_raiz="DTAS")
    assert _codigos(oc) == [("APP-NOM-01", "erro")]
    assert "DTAS" in oc[0].mensagem and "BA" in oc[0].mensagem


def test_ano_nao_inteiro():
    oc, perfil = _nivel1(f"{NIF}2026001MBA.xml", ano="20X6")
    assert _codigos(oc) == [("VG-018", "erro")]
    assert perfil is None


def test_xml_truncado():
    ident = identificar(f"{NIF}2026001MBA.xml")
    with pytest.raises(etree.XMLSyntaxError) as exc:
        etree.fromstring(b"<BA><Cabecalho><Entidade>")
    oc, perfil = validar_nomenclatura(None, str(exc.value), ident)
    assert _codigos(oc) == [("VG-000", "erro")] and perfil is None
    # E-048: a mensagem para a equipa é em português; o texto do libxml2 fica só no detalhe técnico
    mensagem = oc[0].mensagem
    assert oc[0].detalhe_tecnico
    assert oc[0].detalhe_tecnico not in mensagem
    for palavra in ("tag", "mismatch", "line", "column", "premature", "expected"):
        assert palavra not in mensagem.lower(), palavra
    assert "linha" in mensagem and "coluna" in mensagem and oc[0].linha == 1


def test_xml_mal_formado_sem_posicao_no_erro():
    ident = identificar(f"{NIF}2026001MBA.xml")
    oc, _ = validar_nomenclatura(None, None, ident)
    assert oc[0].mensagem == "O ficheiro não é um XML bem formado."


def test_cabecalho_sem_periodo():
    oc, _ = _nivel1(f"{NIF}2026001MBA.xml", sem="Periodo")
    assert _codigos(oc) == [("VG-000", "erro")]
    assert "Periodo" in oc[0].mensagem


def test_sem_cabecalho():
    ident = identificar(f"{NIF}2026001MBA.xml")
    oc, perfil = validar_nomenclatura(etree.fromstring("<BA/>"), None, ident)
    assert ("VG-000", "erro") in _codigos(oc) and perfil is None


def test_periodo_que_nao_existe_na_tabela():
    oc, _ = _nivel1(f"{NIF}2026013TAI.xml", periodicidade="T", periodo="013")
    assert _codigos(oc) == [("VG-019", "erro")]
    oc, _ = _nivel1(f"{NIF}2026015MBA.xml", periodo="015")
    assert _codigos(oc) == [("VG-019", "erro")]


def test_periodicidade_semanal_recusada():
    oc, _ = _nivel1(f"{NIF}2026001SBA.xml", periodicidade="S")
    assert _codigos(oc) == [("APP-NOM-02", "erro")]


def test_periodicidade_nao_admitida_para_o_tipo():
    oc, _ = _nivel1(f"{NIF}2026001TDTAS.xml", periodicidade="T")
    assert _codigos(oc) == [("VG-009", "erro")]


def test_periodo_fora_dos_admitidos_e_aviso():
    oc, _ = _nivel1(f"{NIF}2026013MDDORC.xml", periodo="013")
    assert _codigos(oc) == [("APP-NOM-03", "aviso")]


def test_periodos_facultativos_e_obrigatorios_sem_ocorrencia():
    assert _nivel1(f"{NIF}2027001MBLC.xml", ano="2027")[0] == []  # facultativo em 2027
    assert _nivel1(f"{NIF}2026001MBLC.xml")[0] == []  # mensal em 2026
    assert _nivel1(f"{NIF}2026014TAI.xml", periodicidade="T", periodo="014")[0] == []


def test_cplc_com_mes_e_dia_so_da_aviso():
    oc, _ = _nivel1(f"{NIF}20270115CPLC.xml", ano="2027", periodicidade="A", periodo="000")
    assert _codigos(oc) == [("APP-NOM-04", "aviso")]
    assert "000A" in oc[0].mensagem


def test_cplc_com_mes_invalido_e_erro():
    oc, _ = _nivel1(f"{NIF}20271315CPLC.xml", ano="2027", periodicidade="A", periodo="000")
    assert _codigos(oc) == [("APP-NOM-04", "erro")]


def test_perfil_pelo_ano_do_cabecalho():
    assert _nivel1(f"{NIF}2026001MBA.xml", ano="2026")[1].codigo == "NT2017"
    assert _nivel1(f"{NIF}2027001MBA.xml", ano="2027")[1].codigo == "NT2026"


def test_sinteticos_sem_ocorrencias():
    for ficheiro in sorted(SINTETICOS.glob("*.xml")):
        ident = identificar(ficheiro.name)
        oc, _ = validar_nomenclatura(etree.fromstring(ficheiro.read_bytes()), None, ident)
        assert oc == [], ficheiro.name

