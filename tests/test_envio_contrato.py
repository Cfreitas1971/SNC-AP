"""F5, lote 1 (T5.1): contrato SOAP segundo o WSDL e leitura do relatório do S3CP (testes 6 a 13 do plano).

Sem rede: só se constroem e leem bytes. Os esquemas e o `soapAction` tiram-se do WSDL no próprio teste.
"""
import base64
import copy
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from lxml import etree

from app.core.modelos import ACEITE, ACEITE_COM_AVISOS, REJEITADO
from app.envio import ANFITRIAO_PRE_PRODUCAO
from app.envio.contrato import (
    NS_S3CP,
    NS_SOAP,
    OPERACAO_CONSULTAR,
    OPERACAO_SUBMETER,
    RELATORIO_POR_LER,
    ErroDoServico,
    RespostaIlegivel,
    cabecalhos,
    envelope_consultar,
    envelope_submeter,
    ler_consulta,
    ler_relatorio,
    ler_submissao,
)

RAIZ = Path(__file__).resolve().parents[1]
WSDL = RAIZ / "docs" / "webservice" / "catalogoEE3A77.wsdl"
WSDL_PPR = RAIZ / "docs" / "webservice" / "catalogoEE3A77_ppr.wsdl"

NS = {
    "wsdl": "http://schemas.xmlsoap.org/wsdl/",
    "s": "http://www.w3.org/2001/XMLSchema",
    "soap": "http://schemas.xmlsoap.org/wsdl/soap/",
    "soap12": "http://schemas.xmlsoap.org/wsdl/soap12/",
}
ELEMENTOS_DO_ESQUEMA = ("Submeter_Ficheiro", "Submeter_FicheiroResponse", "AuthUser", "Obter_RelatorioDoFicheiroSubmetido")


def _wsdl(caminho: Path) -> etree._Element:
    return etree.parse(str(caminho), etree.XMLParser(remove_blank_text=True, no_network=True)).getroot()


@pytest.fixture(scope="module")
def esquema() -> etree.XMLSchema:
    """O `s:schema` do WSDL só com os elementos que o `lxml` carrega (o `Obter_…Response` usa `ref="s:schema"`)."""
    original = _wsdl(WSDL).find("wsdl:types/s:schema", NS)
    # Raiz nova com os namespaces em vigor no WSDL (o `tns` só aparece em valores de atributos).
    schema = etree.Element(original.tag, attrib=dict(original.attrib), nsmap=original.nsmap)
    for el in original:
        if el.tag != f"{{{NS['s']}}}element" or el.get("name") in ELEMENTOS_DO_ESQUEMA:
            schema.append(copy.deepcopy(el))  # o tipo AuthUser (complexType de topo) fica
    assert {e.get("name") for e in schema.findall("s:element", NS)} == set(ELEMENTOS_DO_ESQUEMA)
    return etree.XMLSchema(schema)


def _sequencia(nome: str) -> list[str]:
    """Nomes dos filhos do elemento `nome` (ou do tipo `nome`) pela ordem do WSDL."""
    schema = _wsdl(WSDL).find("wsdl:types/s:schema", NS)
    for caminho in (f"s:element[@name='{nome}']/s:complexType/s:sequence", f"s:complexType[@name='{nome}']/s:sequence"):
        seq = schema.find(caminho, NS)
        if seq is not None:
            return [e.get("name") for e in seq.findall("s:element", NS)]
    raise AssertionError(nome)


def _validar(esquema: etree.XMLSchema, elemento: etree._Element) -> None:
    documento = etree.ElementTree(copy.deepcopy(elemento))
    assert esquema.validate(documento), esquema.error_log


def _partes(envelope: bytes):
    raiz = etree.fromstring(envelope)
    assert raiz.tag == f"{{{NS_SOAP}}}Envelope"
    assert [f.tag for f in raiz] == [f"{{{NS_SOAP}}}Header", f"{{{NS_SOAP}}}Body"]
    cabecalho, corpo = raiz
    assert [f.tag for f in cabecalho] == [f"{{{NS_S3CP}}}AuthUser"]
    assert len(corpo) == 1
    return cabecalho[0], corpo[0]


def _locais(elemento) -> list[str]:
    return [etree.QName(f).localname for f in elemento]


# 6 -----------------------------------------------------------------------------------------------


def test_envelopes_validam_contra_o_esquema_do_wsdl_com_os_nomes_e_a_ordem(esquema):
    auth, corpo = _partes(envelope_submeter("utilizador", "senha", 2026, "DTAS", "011", "x.xml", b"<x/>"))
    _validar(esquema, auth)
    _validar(esquema, corpo)
    assert corpo.tag == f"{{{NS_S3CP}}}{OPERACAO_SUBMETER}"
    assert _locais(corpo) == _sequencia(OPERACAO_SUBMETER)  # os cinco, pela ordem do WSDL
    assert all(f.tag.startswith(f"{{{NS_S3CP}}}") for f in corpo)
    assert _locais(auth) == _sequencia("AuthUser")
    assert [f.text for f in corpo][:4] == ["2026", "DTAS", "011", "x.xml"]

    auth, corpo = _partes(envelope_consultar("utilizador", "senha", "ID-1"))
    _validar(esquema, auth)
    _validar(esquema, corpo)
    assert corpo.tag == f"{{{NS_S3CP}}}{OPERACAO_CONSULTAR}"
    assert _locais(corpo) == _sequencia(OPERACAO_CONSULTAR)
    assert corpo[0].text == "ID-1"


def test_um_envelope_trocado_nao_valida(esquema):
    _, corpo = _partes(envelope_submeter("u", "s", 2026, "DTAS", "011", "x.xml", b"<x/>"))
    corpo.insert(0, corpo[1])  # TipoFicheiro antes de Ano
    assert not esquema.validate(etree.ElementTree(copy.deepcopy(corpo)))


# 7 -----------------------------------------------------------------------------------------------


def test_soapaction_igual_ao_do_binding_soap_1_1_do_wsdl():
    raiz = _wsdl(WSDL)
    binding = next(
        b for b in raiz.findall("wsdl:binding", NS) if b.find("soap:binding", NS) is not None
    )
    lidos = {
        op.get("name"): op.find("soap:operation", NS).get("soapAction") for op in binding.findall("wsdl:operation", NS)
    }
    assert set(lidos) == {OPERACAO_SUBMETER, OPERACAO_CONSULTAR}
    for operacao, acao in lidos.items():
        h = cabecalhos(operacao)
        assert h["SOAPAction"] == f'"{acao}"'
        assert h["Content-Type"] == "text/xml; charset=utf-8"


# 8 -----------------------------------------------------------------------------------------------


def _contrato(raiz: etree._Element) -> list[bytes]:
    partes = []
    for caminho in ("wsdl:types", "wsdl:message", "wsdl:portType", "wsdl:binding"):
        for el in raiz.findall(caminho, NS):
            el = copy.deepcopy(el)
            for doc in el.findall(".//wsdl:documentation", NS):
                doc.getparent().remove(doc)
            partes.append(etree.tostring(el, method="c14n"))
    return partes


def _enderecos(raiz: etree._Element) -> list[str]:
    return [
        a.get("location")
        for a in raiz.findall("wsdl:service/wsdl:port/soap:address", NS)
        + raiz.findall("wsdl:service/wsdl:port/soap12:address", NS)
    ]


def _netloc_sem_anfitriao(url) -> str:
    """O `netloc` com o anfitrião tirado: fica o utilizador (com `@`) e a porta (com `:`), se houver."""
    utilizador, arroba, resto = url.netloc.rpartition("@")
    assert resto[: len(url.hostname)].lower() == url.hostname
    return utilizador + arroba + resto[len(url.hostname) :]


def test_os_dois_wsdl_tem_o_mesmo_contrato_e_so_muda_o_anfitriao():
    producao, ppr = _wsdl(WSDL), _wsdl(WSDL_PPR)
    a, b = _contrato(producao), _contrato(ppr)
    assert len(a) == 10  # types, 6 mensagens, portType, 2 bindings
    assert a == b
    end_a, end_b = _enderecos(producao), _enderecos(ppr)
    assert len(end_a) == len(end_b) == 2
    for x, y in zip(end_a, end_b):
        ux, uy = urlsplit(x), urlsplit(y)
        assert uy.hostname == ANFITRIAO_PRE_PRODUCAO
        assert ux.hostname != uy.hostname
        assert ux._replace(netloc="") == uy._replace(netloc="")
        assert _netloc_sem_anfitriao(ux) == _netloc_sem_anfitriao(uy)  # E-168: porta e utilizador iguais


# 9 -----------------------------------------------------------------------------------------------


def test_documento_decodificado_da_os_bytes_de_entrada():
    documento = b"\xef\xbb\xbf<?xml version=\"1.0\" encoding=\"utf-8\"?>\r\n<X>\r\n  <Y>a\xc3\xa7</Y>\r\n</X>\r\n"
    _, corpo = _partes(envelope_submeter("u", "s", 2026, "DTAS", "011", "x.xml", documento))
    assert base64.b64decode(corpo.find(f"{{{NS_S3CP}}}Documento").text, validate=True) == documento


# 10 ----------------------------------------------------------------------------------------------


def _resposta(corpo: str) -> bytes:
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        f'<soap:Envelope xmlns:soap="{NS_SOAP}"><soap:Body>{corpo}</soap:Body></soap:Envelope>'
    ).encode("utf-8")


def _submissao(texto: str) -> bytes:
    return _resposta(
        f'<Submeter_FicheiroResponse xmlns="{NS_S3CP}"><Submeter_FicheiroResult>{texto}</Submeter_FicheiroResult>'
        "</Submeter_FicheiroResponse>"
    )


FAULT = (
    "<soap:Fault><faultcode>soap:Client</faultcode><faultstring>Utilizador sem permissão</faultstring>"
    "</soap:Fault>"
)


def test_ler_submissao():
    assert ler_submissao(_submissao("  ABC-123 \n")) == "ABC-123"
    for texto in ("Erro: x", "ERRO x", " erro: y"):
        with pytest.raises(ErroDoServico) as e:
            ler_submissao(_submissao(texto))
        assert e.value.mensagem == texto.strip()
    for dados in (
        _submissao(""),
        _submissao("   "),
        _resposta(f'<Submeter_FicheiroResponse xmlns="{NS_S3CP}"/>'),
        _resposta(""),
        b"",
        b"<html>Service Unavailable",
        b"<x/>",
    ):
        with pytest.raises(RespostaIlegivel):
            ler_submissao(dados)
    with pytest.raises(ErroDoServico) as e:
        ler_submissao(_resposta(FAULT))
    assert e.value.mensagem == "Utilizador sem permissão"
    assert e.value.codigo == "soap:Client"


# 11 ----------------------------------------------------------------------------------------------

RELATORIO_SINTETICO = (
    "<Relatorio><Processamento>p-1</Processamento><NomeDoFicheiro>sintetico.xml</NomeDoFicheiro>"
    "<Registos><Registo><Tipo>Aviso</Tipo><NumeroDaRegra>X-1</NumeroDaRegra><Mensagem>m</Mensagem>"
    "<ReferenteAosIDs /></Registo></Registos></Relatorio>"
)

ESQUEMA_DATASET = (
    '<xs:schema id="NewDataSet" xmlns="" xmlns:xs="http://www.w3.org/2001/XMLSchema" '
    'xmlns:msdata="urn:schemas-microsoft-com:xml-msdata">'
    '<xs:element name="NewDataSet" msdata:IsDataSet="true"><xs:complexType><xs:choice minOccurs="0" '
    'maxOccurs="unbounded"><xs:element name="Table"><xs:complexType><xs:sequence>'
    '<xs:element name="Resultado" type="xs:int" minOccurs="0"/>'
    '<xs:element name="EstadoDoFicheiro" type="xs:string" minOccurs="0"/>'
    '<xs:element name="NomeDoFicheiro" type="xs:string" minOccurs="0"/>'
    '<xs:element name="Relatorio" type="xs:string" minOccurs="0"/>'
    '<xs:element name="Mensagem" type="xs:string" minOccurs="0"/>'
    "</xs:sequence></xs:complexType></xs:element></xs:choice></xs:complexType></xs:element></xs:schema>"
)


def _consulta(linha: str, diffgram: bool) -> bytes:
    tabela = f'<NewDataSet xmlns=""><Table>{linha}</Table></NewDataSet>'
    if diffgram:
        tabela = (
            '<diffgr:diffgram xmlns:msdata="urn:schemas-microsoft-com:xml-msdata" '
            'xmlns:diffgr="urn:schemas-microsoft-com:xml-diffgram-v1">'
            + tabela.replace("<Table>", '<Table diffgr:id="Table1" msdata:rowOrder="0">')
            + "</diffgr:diffgram>"
        )
    return _resposta(
        f'<Obter_RelatorioDoFicheiroSubmetidoResponse xmlns="{NS_S3CP}"><Obter_RelatorioDoFicheiroSubmetidoResult>'
        f"{ESQUEMA_DATASET}{tabela}</Obter_RelatorioDoFicheiroSubmetidoResult>"
        "</Obter_RelatorioDoFicheiroSubmetidoResponse>"
    )


def _escapado(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@pytest.mark.parametrize("diffgram", [True, False])
@pytest.mark.parametrize("como_texto", [True, False])
def test_ler_consulta_com_as_cinco_colunas(diffgram, como_texto):
    relatorio = '<?xml version="1.0" encoding="utf-8"?>' + RELATORIO_SINTETICO
    coluna = _escapado(relatorio) if como_texto else RELATORIO_SINTETICO
    linha = ler_consulta(
        _consulta(
            "<Resultado>1</Resultado><EstadoDoFicheiro>Validado</EstadoDoFicheiro>"
            f"<NomeDoFicheiro>sintetico.xml</NomeDoFicheiro><Relatorio>{coluna}</Relatorio>"
            "<Mensagem>simulado</Mensagem>",
            diffgram,
        )
    )
    assert linha.resultado == "1"
    assert linha.estado_do_ficheiro == "Validado"
    assert linha.nome_do_ficheiro == "sintetico.xml"
    assert linha.mensagem == "simulado"
    lido = ler_relatorio(linha.relatorio)
    assert lido.estado == ACEITE_COM_AVISOS
    assert lido.processamento == "p-1"
    assert [r.numero_da_regra for r in lido.registos] == ["X-1"]


@pytest.mark.parametrize("diffgram", [True, False])
def test_ler_consulta_colunas_em_falta_dao_none(diffgram):
    linha = ler_consulta(_consulta("<Resultado>0</Resultado><Mensagem>Identificador desconhecido</Mensagem>", diffgram))
    assert linha.resultado == "0"
    assert linha.mensagem == "Identificador desconhecido"
    assert linha.estado_do_ficheiro is None
    assert linha.nome_do_ficheiro is None
    assert linha.relatorio is None
    vazio = ler_consulta(_consulta("<Resultado>1</Resultado><Relatorio />", diffgram))
    assert vazio.relatorio == b""


def test_ler_consulta_sem_linha_fault_ou_ilegivel():
    with pytest.raises(RespostaIlegivel):
        ler_consulta(_resposta(f'<Obter_RelatorioDoFicheiroSubmetidoResponse xmlns="{NS_S3CP}"/>'))
    with pytest.raises(RespostaIlegivel):
        ler_consulta(b"nada")
    with pytest.raises(ErroDoServico):
        ler_consulta(_resposta(FAULT))


# 12 ----------------------------------------------------------------------------------------------


def _relatorio(*tipos: str, referente: str = "<ReferenteAosIDs />") -> bytes:
    registos = "".join(
        f"<Registo><Tipo>{t}</Tipo><NumeroDaRegra>R-{i}</NumeroDaRegra><Mensagem>m{i}</Mensagem>{referente}</Registo>"
        for i, t in enumerate(tipos)
    )
    return (
        '<?xml version="1.0" encoding="utf-8"?><Relatorio><Processamento>p</Processamento>'
        f"<NomeDoFicheiro>sintetico.xml</NomeDoFicheiro><DataDeValidacao>d</DataDeValidacao>"
        f"<Registos>{registos}</Registos></Relatorio>"
    ).encode("utf-8")


@pytest.mark.parametrize(
    ("tipos", "estado"),
    [
        (("Informação", "Erro"), REJEITADO),
        (("Aviso", "Erro", "Aviso"), REJEITADO),
        (("Informação", "Aviso"), ACEITE_COM_AVISOS),
        (("Informação",), ACEITE),
        (("informação", "Informação"), ACEITE),
        ((" Aviso ", "informação"), ACEITE_COM_AVISOS),
        (("  Erro\n",), REJEITADO),
        ((" Informação ",), ACEITE),
        (("ERRO",), REJEITADO),
        ((), RELATORIO_POR_LER),
        (("Outro",), RELATORIO_POR_LER),
        (("Informação", "Outro"), RELATORIO_POR_LER),
        (("",), RELATORIO_POR_LER),
        # Alteração da F5-T7 de 2026-12-04: sem "Erro", um Tipo desconhecido prevalece sobre "Aviso".
        (("Outro", "Aviso"), RELATORIO_POR_LER),
        (("Aviso", "Outro"), RELATORIO_POR_LER),
        (("Outro", "Erro"), REJEITADO),
        (("Aviso", "Outro", "Erro"), REJEITADO),
        (("Outro", "Informação"), RELATORIO_POR_LER),
        (("Aviso", ""), RELATORIO_POR_LER),
        (("Aviso",), ACEITE_COM_AVISOS),
    ],
)
def test_classificacao_do_relatorio(tipos, estado):
    lido = ler_relatorio(_relatorio(*tipos))
    assert lido.estado == estado
    assert len(lido.registos) == len(tipos)
    assert (lido.motivo is not None) == (estado == RELATORIO_POR_LER)
    if estado == RELATORIO_POR_LER and tipos:
        assert lido.motivo == "Tipo de registo desconhecido"


def test_relatorio_ilegivel_ou_sem_raiz_relatorio_fica_por_ler():
    for dados in (
        b"",
        b"   ",
        b"<Relatorio>",
        b"\xff\xfe",
        b"<Outro><Registos/></Outro>",
        # E-169: com um Registo de Informação, só a verificação da raiz o deixa por ler.
        "<Outro><Registos><Registo><Tipo>Informação</Tipo></Registo></Registos></Outro>".encode("utf-8"),
    ):
        lido = ler_relatorio(dados)
        assert lido.estado == RELATORIO_POR_LER
        assert lido.registos == ()
        assert lido.motivo


def test_referente_aos_ids():
    lido = ler_relatorio(_relatorio("Aviso"))
    assert lido.registos[0].referente_aos_ids == ()
    assert lido.registos[0].tipo == "Aviso"
    assert lido.registos[0].numero_da_regra == "R-0"
    assert lido.registos[0].mensagem == "m0"
    assert lido.nome_do_ficheiro == "sintetico.xml"
    assert lido.data_de_validacao == "d"
    lido = ler_relatorio(_relatorio("Aviso", referente="<ReferenteAosIDs> 7 </ReferenteAosIDs>"))
    assert lido.registos[0].referente_aos_ids == ("7",)
    lido = ler_relatorio(_relatorio("Aviso", referente="<ReferenteAosIDs><ID>1</ID><ID> </ID><ID>2</ID></ReferenteAosIDs>"))
    assert lido.registos[0].referente_aos_ids == ("1", "2")


# 13 ----------------------------------------------------------------------------------------------


def test_relatorios_reais_leem_se_e_os_rejeitados_batem_com_a_contagem(pasta_plana):
    ficheiros = sorted(p for p in pasta_plana.iterdir() if re.search(r"_RELATORIO.*\.XML$", p.name, re.IGNORECASE))
    assert len(ficheiros) == 43
    rejeitados = com_erro = 0
    for caminho in ficheiros:
        dados = caminho.read_bytes()
        lido = ler_relatorio(dados)
        assert lido.estado != RELATORIO_POR_LER, caminho.name
        assert lido.registos
        rejeitados += lido.estado == REJEITADO
        com_erro += re.search(rb"<Tipo>Erro</Tipo>", dados) is not None
    assert rejeitados == com_erro
