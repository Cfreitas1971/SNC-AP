"""Contrato SOAP do webservice do S3CP e leitura do relatório (Fase 5, lote 1; T5.1).

Funções puras, sem rede. O contrato é o do WSDL `docs/webservice/catalogoEE3A77.wsdl` (igual ao da pré-produção,
`catalogoEE3A77_ppr.wsdl`): SOAP 1.1, binding `Catalogo_S3CP_EE3A77Soap` (l. 108–130), elementos no namespace
`http://unileotempuri.org/` com `elementFormDefault="qualified"` (l. 4), autenticação pelo cabeçalho SOAP
`AuthUser` (l. 23–30, 114, 124). O `soap:address` do WSDL nunca se lê: o endereço vem da configuração (D-44).

O envelope leva a senha: nunca se regista nem se guarda (F5-T2; restrição 8).
"""
from __future__ import annotations

import base64
import unicodedata
from dataclasses import dataclass

from lxml import etree

from app.core.modelos import ACEITE, ACEITE_COM_AVISOS, REJEITADO

NS_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
NS_S3CP = "http://unileotempuri.org/"

OPERACAO_SUBMETER = "Submeter_Ficheiro"
OPERACAO_CONSULTAR = "Obter_RelatorioDoFicheiroSubmetido"

# WSDL l. 111 e 121 (`soapAction` do binding SOAP 1.1); no cabeçalho HTTP vai entre aspas.
SOAPACTION = {
    OPERACAO_SUBMETER: f"{NS_S3CP}{OPERACAO_SUBMETER}",
    OPERACAO_CONSULTAR: f"{NS_S3CP}{OPERACAO_CONSULTAR}",
}

# Estado final que pede à pessoa que leia o relatório guardado (F5-T7). Os outros três são os do ficheiro
# (`app/core/modelos.py`); este passa para lá com as constantes do envio (lote 3).
RELATORIO_POR_LER = "RELATORIO_POR_LER"

# Colunas do DataSet de `Obter_RelatorioDoFicheiroSubmetido` (WSDL l. 93–102).
COLUNAS_DATASET = ("Resultado", "EstadoDoFicheiro", "NomeDoFicheiro", "Relatorio", "Mensagem")


class ErroDoServico(Exception):
    """O serviço respondeu e recusou: texto começado por "Erro" ou SOAP Fault (F5-T8, `ERRO_SUBMISSAO`)."""

    def __init__(self, mensagem: str, codigo: str | None = None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo = codigo


class RespostaIlegivel(Exception):
    """A resposta não se lê: resultado desconhecido (F5-T8, `FALHA_COMUNICACAO`)."""


@dataclass(frozen=True)
class LinhaDataSet:
    """Uma linha do DataSet devolvido pela consulta. Coluna em falta → `None` (D-46: forma por confirmar)."""

    resultado: str | None
    estado_do_ficheiro: str | None
    nome_do_ficheiro: str | None
    relatorio: bytes | None  # o `<Relatorio>` em bytes UTF-8; `b""` se a coluna vier vazia
    mensagem: str | None


@dataclass(frozen=True)
class RegistoRelatorio:
    tipo: str
    numero_da_regra: str
    mensagem: str
    referente_aos_ids: tuple[str, ...]


@dataclass(frozen=True)
class Relatorio:
    """Relatório do S3CP lido e classificado (F5-T7). `motivo` explica um `RELATORIO_POR_LER`."""

    estado: str
    registos: tuple[RegistoRelatorio, ...]
    processamento: str | None = None
    nome_do_ficheiro: str | None = None
    data_de_validacao: str | None = None
    motivo: str | None = None


def cabecalhos(operacao: str) -> dict[str, str]:
    """Cabeçalhos HTTP do pedido SOAP 1.1 da operação."""
    return {"Content-Type": "text/xml; charset=utf-8", "SOAPAction": f'"{SOAPACTION[operacao]}"'}


def _parser() -> etree.XMLParser:
    return etree.XMLParser(resolve_entities=False, no_network=True)


def _envelope(utilizador: str, senha: str, corpo: etree._Element) -> bytes:
    envelope = etree.Element(etree.QName(NS_SOAP, "Envelope"), nsmap={"soap": NS_SOAP})
    cabecalho = etree.SubElement(envelope, etree.QName(NS_SOAP, "Header"))
    auth = etree.SubElement(cabecalho, etree.QName(NS_S3CP, "AuthUser"), nsmap={None: NS_S3CP})
    etree.SubElement(auth, etree.QName(NS_S3CP, "UserName")).text = utilizador
    etree.SubElement(auth, etree.QName(NS_S3CP, "Password")).text = senha
    etree.SubElement(envelope, etree.QName(NS_SOAP, "Body")).append(corpo)
    return etree.tostring(envelope, xml_declaration=True, encoding="utf-8")


def envelope_submeter(
    utilizador: str, senha: str, ano: int, tipo: str, periodo: str, designacao: str, documento: bytes
) -> bytes:
    """Envelope de `Submeter_Ficheiro` (WSDL l. 5–15): os cinco parâmetros, por esta ordem; `Documento` em base64."""
    corpo = etree.Element(etree.QName(NS_S3CP, OPERACAO_SUBMETER), nsmap={None: NS_S3CP})
    for nome, valor in (
        ("Ano", str(int(ano))),
        ("TipoFicheiro", tipo),
        ("Periodo", periodo),
        ("DesignacaoFicheiro", designacao),
        ("Documento", base64.b64encode(documento).decode("ascii")),
    ):
        etree.SubElement(corpo, etree.QName(NS_S3CP, nome)).text = valor
    return _envelope(utilizador, senha, corpo)


def envelope_consultar(utilizador: str, senha: str, identificador: str) -> bytes:
    """Envelope de `Obter_RelatorioDoFicheiroSubmetido` (WSDL l. 31–37)."""
    corpo = etree.Element(etree.QName(NS_S3CP, OPERACAO_CONSULTAR), nsmap={None: NS_S3CP})
    etree.SubElement(corpo, etree.QName(NS_S3CP, "IdentificadorDoFicheiro")).text = identificador
    return _envelope(utilizador, senha, corpo)


def _local(elemento) -> str | None:
    if not isinstance(elemento.tag, str):
        return None  # comentários e instruções de processamento
    return etree.QName(elemento).localname


def _corpo(dados: bytes) -> etree._Element:
    """O `soap:Body` da resposta; um SOAP Fault levanta `ErroDoServico`."""
    if not dados or not dados.strip():
        raise RespostaIlegivel("resposta vazia")
    try:
        raiz = etree.fromstring(dados, _parser())
    except etree.XMLSyntaxError as e:
        raise RespostaIlegivel("resposta que não é XML legível") from e
    corpo = raiz.find(f"{{{NS_SOAP}}}Body") if raiz.tag == f"{{{NS_SOAP}}}Envelope" else None
    if corpo is None:
        raise RespostaIlegivel("resposta sem envelope SOAP")
    falha = corpo.find(f"{{{NS_SOAP}}}Fault")
    if falha is not None:
        codigo = (falha.findtext("faultcode") or "").strip() or None
        texto = (falha.findtext("faultstring") or "").strip()
        raise ErroDoServico(texto or "SOAP Fault sem faultstring", codigo)
    return corpo


def ler_submissao(dados: bytes) -> str:
    """Identificador devolvido por `Submeter_Ficheiro` (WSDL l. 16–22, 76–81), sem os espaços das pontas.

    "Erro…" (sem distinguir maiúsculas) ou SOAP Fault → `ErroDoServico`; vazio, sem `Submeter_FicheiroResult`
    ou ilegível → `RespostaIlegivel` (F5-T8).
    """
    corpo = _corpo(dados)
    resultado = corpo.find(f"{{{NS_S3CP}}}Submeter_FicheiroResponse/{{{NS_S3CP}}}Submeter_FicheiroResult")
    if resultado is None:
        raise RespostaIlegivel("resposta sem Submeter_FicheiroResult")
    texto = (resultado.text or "").strip()
    if not texto:
        raise RespostaIlegivel("Submeter_FicheiroResult vazio")
    if texto.casefold().startswith("erro"):
        raise ErroDoServico(texto)
    return texto


def _coluna_relatorio(elemento) -> bytes:
    filhos = [f for f in elemento if isinstance(f.tag, str)]
    if filhos:
        return etree.tostring(filhos[0], encoding="utf-8")
    # Texto: em bytes UTF-8, porque o lxml recusa uma `str` com declaração de codificação.
    return (elemento.text or "").strip().encode("utf-8")


def ler_consulta(dados: bytes) -> LinhaDataSet:
    """Linha do DataSet de `Obter_RelatorioDoFicheiroSubmetido` (WSDL l. 38–51, 93–102).

    A linha é o primeiro elemento com um filho de nome local `Resultado`, sem depender de `NewDataSet`/`Table`
    (D-46). Sem essa linha → `RespostaIlegivel`; SOAP Fault → `ErroDoServico`.
    """
    corpo = _corpo(dados)
    linha = next(
        (e for e in corpo.iter() if isinstance(e.tag, str) and any(_local(f) == "Resultado" for f in e)), None
    )
    if linha is None:
        raise RespostaIlegivel("resposta sem a linha do DataSet (coluna Resultado)")
    colunas = {}
    for filho in linha:
        nome = _local(filho)
        if nome in COLUNAS_DATASET and nome not in colunas:
            colunas[nome] = filho

    def texto(nome: str) -> str | None:
        e = colunas.get(nome)
        return None if e is None else (e.text or "").strip()

    relatorio = colunas.get("Relatorio")
    return LinhaDataSet(
        resultado=texto("Resultado"),
        estado_do_ficheiro=texto("EstadoDoFicheiro"),
        nome_do_ficheiro=texto("NomeDoFicheiro"),
        relatorio=None if relatorio is None else _coluna_relatorio(relatorio),
        mensagem=texto("Mensagem"),
    )


def _filhos(elemento, nome: str) -> list:
    return [f for f in elemento if _local(f) == nome]


def _texto_filho(elemento, nome: str) -> str | None:
    filhos = _filhos(elemento, nome)
    return None if not filhos else (filhos[0].text or "").strip()


def _referentes(registo) -> tuple[str, ...]:
    """`ReferenteAosIDs` só quando preenchido (A-13): texto dos filhos, ou o próprio texto."""
    for elemento in _filhos(registo, "ReferenteAosIDs")[:1]:
        filhos = [f for f in elemento if isinstance(f.tag, str)]
        if filhos:
            return tuple(t for t in ((f.text or "").strip() for f in filhos) if t)
        texto = (elemento.text or "").strip()
        return (texto,) if texto else ()
    return ()


def _tipo_normalizado(tipo: str) -> str:
    return unicodedata.normalize("NFC", tipo.strip()).casefold()


def ler_relatorio(dados: bytes) -> Relatorio:
    """Lê o `<Relatorio>` do S3CP e classifica-o (F5-T7; D-47, A-13).

    `Tipo` comparado sem espaços nas pontas e sem distinguir maiúsculas. Por esta ordem (alteração da F5-T7 de
    2026-12-04): algum "erro" → `REJEITADO`; sem `Registo` → `RELATORIO_POR_LER`; algum `Tipo` fora de "erro",
    "aviso" e "informação" → `RELATORIO_POR_LER`, mesmo com "aviso"; algum "aviso" → `ACEITE_COM_AVISOS`; senão
    `ACEITE`. Um `RELATORIO_POR_LER` leva o motivo.
    """
    try:
        raiz = etree.fromstring(dados, _parser()) if dados and dados.strip() else None
    except etree.XMLSyntaxError:
        raiz = None
    if raiz is None:
        return Relatorio(RELATORIO_POR_LER, (), motivo="relatório vazio ou que não é XML legível")
    if _local(raiz) != "Relatorio":
        return Relatorio(RELATORIO_POR_LER, (), motivo="o elemento raiz não é Relatorio")
    registos = tuple(
        RegistoRelatorio(
            tipo=_texto_filho(r, "Tipo") or "",
            numero_da_regra=_texto_filho(r, "NumeroDaRegra") or "",
            mensagem=_texto_filho(r, "Mensagem") or "",
            referente_aos_ids=_referentes(r),
        )
        for bloco in _filhos(raiz, "Registos")
        for r in _filhos(bloco, "Registo")
    )
    tipos = [_tipo_normalizado(r.tipo) for r in registos]
    motivo = None
    if "erro" in tipos:
        estado = REJEITADO
    elif not tipos:
        estado = RELATORIO_POR_LER
        motivo = "relatório sem registos"
    elif any(t not in {"erro", "aviso", "informação"} for t in tipos):
        estado = RELATORIO_POR_LER
        motivo = "Tipo de registo desconhecido"
    elif "aviso" in tipos:
        estado = ACEITE_COM_AVISOS
    else:
        estado = ACEITE
    return Relatorio(
        estado,
        registos,
        processamento=_texto_filho(raiz, "Processamento"),
        nome_do_ficheiro=_texto_filho(raiz, "NomeDoFicheiro"),
        data_de_validacao=_texto_filho(raiz, "DataDeValidacao"),
        motivo=motivo,
    )
