"""Simulador local do webservice do S3CP (Fase 5, lote 2; F5-T4; T5.3).

Função de tratamento para `httpx.MockTransport`: não abre sockets nem contacta ninguém. Valida o envelope
contra o esquema tirado do `s:schema` do WSDL (`docs/webservice/catalogoEE3A77.wsdl`, l. 4–52), o `SOAPAction`
e a presença de `AuthUser`; regista cada submissão recebida, com os bytes do `Documento` decodificados.

O identificador não guarda estado: `SIMULADO-<cenário>-<instante em ms>-<8 hex>`. A consulta deduz do
identificador e do relógio (injetável) se já há relatório, por isso sobrevive ao reinício da aplicação.

Os relatórios e o DataSet são **fictícios**, sintéticos, com "simulado" na `Mensagem`. A forma do DataSet
(`xs:schema` + `diffgr:diffgram` + `NewDataSet/Table`, com o `Relatorio` como texto XML) é uma hipótese, por
confirmar no primeiro contacto com a pré-produção (D-46; lote 6).

A senha recebida no `AuthUser` nunca se guarda: só se compara com `senha_esperada`, se for dada.
"""
from __future__ import annotations

import base64
import binascii
import copy
import re
import secrets
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Callable
from xml.sax.saxutils import escape

import httpx
from lxml import etree

from app.envio import CENARIOS_SIMULADOR
from app.envio.contrato import NS_S3CP, NS_SOAP, OPERACAO_CONSULTAR, OPERACAO_SUBMETER, SOAPACTION

WSDL = Path(__file__).resolve().parents[2] / "docs" / "webservice" / "catalogoEE3A77.wsdl"

_NS_WSDL = "http://schemas.xmlsoap.org/wsdl/"
_NS_XS = "http://www.w3.org/2001/XMLSchema"

# Elementos do `s:schema` que o `lxml` carrega (o `Obter_…Response` usa `ref="s:schema"`; I-95).
_ELEMENTOS_DO_ESQUEMA = (
    "Submeter_Ficheiro",
    "Submeter_FicheiroResponse",
    "AuthUser",
    "Obter_RelatorioDoFicheiroSubmetido",
)
_OPERACOES = (OPERACAO_SUBMETER, OPERACAO_CONSULTAR)
_CAMPOS_SUBMETER = ("Ano", "TipoFicheiro", "Periodo", "DesignacaoFicheiro", "Documento")

_IDENTIFICADOR = re.compile(r"SIMULADO-([a-z0-9_]+)-(\d+)-([0-9a-f]{8})")

# Cenários que devolvem um identificador (os outros recusam ou falham na submissão).
_COM_IDENTIFICADOR = ("aceite", "aceite_com_avisos", "rejeitado", "resultado_0", "tipo_desconhecido")

# Registos fictícios de cada cenário: (Tipo, NumeroDaRegra, Mensagem). O `tipo_desconhecido` traz um `Tipo`
# fora de "Erro", "Aviso" e "Informação" e um "Aviso", sem "Erro" (F5-T7 alterada; plano, secção 14).
_REGISTOS = {
    "aceite": (("Informação", "0", "Ficheiro processado (simulado)."),),
    "aceite_com_avisos": (
        ("Informação", "0", "Ficheiro processado (simulado)."),
        ("Aviso", "SIM-01", "Aviso fictício do simulador (simulado)."),
    ),
    "rejeitado": (
        ("Informação", "0", "Ficheiro processado (simulado)."),
        ("Erro", "SIM-02", "Erro fictício do simulador (simulado)."),
    ),
    "tipo_desconhecido": (
        ("Alerta", "SIM-03", "Registo com um Tipo fictício desconhecido (simulado)."),
        ("Aviso", "SIM-01", "Aviso fictício do simulador (simulado)."),
    ),
}

# Esquema do DataSet (hipótese, D-46).
_ESQUEMA_DATASET = (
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
_NS_DIFFGR = "urn:schemas-microsoft-com:xml-diffgram-v1"
_NS_MSDATA = "urn:schemas-microsoft-com:xml-msdata"


class _Recusa(Exception):
    """O pedido não cumpre o contrato: o simulador responde HTTP 500 com um SOAP Fault."""


@dataclass(frozen=True)
class Submissao:
    """Uma submissão recebida pelo simulador (sem a senha)."""

    identificador: str | None
    utilizador: str
    ano: int
    tipo_ficheiro: str
    periodo: str
    designacao: str
    documento: bytes
    cenario: str


def _parser() -> etree.XMLParser:
    return etree.XMLParser(resolve_entities=False, no_network=True)


@lru_cache(maxsize=1)
def esquema_do_wsdl() -> etree.XMLSchema:
    """O `s:schema` do WSDL só com os elementos que o `lxml` carrega (como o teste 6 do plano)."""
    original = etree.parse(str(WSDL), _parser()).getroot().find(f"{{{_NS_WSDL}}}types/{{{_NS_XS}}}schema")
    schema = etree.Element(original.tag, attrib=dict(original.attrib), nsmap=original.nsmap)
    for el in original:
        if el.tag != f"{{{_NS_XS}}}element" or el.get("name") in _ELEMENTOS_DO_ESQUEMA:
            schema.append(copy.deepcopy(el))
    return etree.XMLSchema(schema)


def _fault(texto: str) -> httpx.Response:
    envelope = etree.Element(etree.QName(NS_SOAP, "Envelope"), nsmap={"soap": NS_SOAP})
    falha = etree.SubElement(etree.SubElement(envelope, etree.QName(NS_SOAP, "Body")), etree.QName(NS_SOAP, "Fault"))
    etree.SubElement(falha, "faultcode").text = "soap:Client"
    etree.SubElement(falha, "faultstring").text = f"simulado: {texto}"
    return _resposta(500, envelope)


def _resposta(estado: int, envelope: etree._Element) -> httpx.Response:
    return httpx.Response(
        estado,
        headers={"Content-Type": "text/xml; charset=utf-8"},
        content=etree.tostring(envelope, xml_declaration=True, encoding="utf-8"),
    )


def _envelope_resposta(corpo: etree._Element) -> httpx.Response:
    envelope = etree.Element(etree.QName(NS_SOAP, "Envelope"), nsmap={"soap": NS_SOAP})
    etree.SubElement(envelope, etree.QName(NS_SOAP, "Body")).append(corpo)
    return _resposta(200, envelope)


def _valida(esquema: etree.XMLSchema, elemento: etree._Element) -> bool:
    return esquema.validate(etree.ElementTree(copy.deepcopy(elemento)))


class Simulador:
    """Simulador do S3CP para `httpx.MockTransport(simulador.tratar)`.

    `cenario` decide o resultado das submissões novas (um dos `CENARIOS_SIMULADOR`); a consulta segue o cenário
    gravado no identificador. `atraso_s`: segundos entre a submissão e o relatório final. `relogio`: segundos
    desde a época (por omissão `time.time`). `senha_esperada`: se dada, um `AuthUser` com outra senha é recusado.
    """

    def __init__(
        self,
        cenario: str = "aceite",
        atraso_s: int = 20,
        relogio: Callable[[], float] = time.time,
        senha_esperada: str | None = None,
    ):
        if cenario not in CENARIOS_SIMULADOR:
            raise ValueError(f"cenário do simulador desconhecido: {cenario!r}")
        if atraso_s < 0:
            raise ValueError("o atraso do simulador não pode ser negativo")
        self.cenario = cenario
        self.atraso_s = atraso_s
        self.relogio = relogio
        self._senha_esperada = senha_esperada
        self.pedidos = 0  # todos os pedidos que chegaram, válidos ou não
        self.submissoes: list[Submissao] = []
        self.consultas: list[str] = []

    # --- entrada ----------------------------------------------------------------------------------

    def tratar(self, pedido: httpx.Request) -> httpx.Response:
        self.pedidos += 1
        if self.cenario == "falha_rede":
            raise httpx.ConnectError("simulado: falha de rede antes de o servidor receber o pedido", request=pedido)
        try:
            operacao, utilizador, corpo = self._ler_pedido(pedido)
            if operacao == OPERACAO_SUBMETER:
                return self._submeter(pedido, utilizador, corpo)
            return self._consultar(corpo)
        except _Recusa as e:
            return _fault(str(e))

    def _ler_pedido(self, pedido: httpx.Request) -> tuple[str, str, etree._Element]:
        try:
            raiz = etree.fromstring(pedido.content, _parser())
        except etree.XMLSyntaxError:
            raise _Recusa("o pedido não é XML legível") from None
        if raiz.tag != f"{{{NS_SOAP}}}Envelope":
            raise _Recusa("o pedido não é um envelope SOAP 1.1")
        cabecalho = raiz.find(f"{{{NS_SOAP}}}Header")
        corpo = raiz.find(f"{{{NS_SOAP}}}Body")
        auth = None if cabecalho is None else cabecalho.find(f"{{{NS_S3CP}}}AuthUser")
        if auth is None:
            raise _Recusa("falta o cabeçalho AuthUser")
        filhos = [] if corpo is None else [f for f in corpo if isinstance(f.tag, str)]
        if len(filhos) != 1:
            raise _Recusa("o soap:Body tem de ter exatamente um elemento")
        operacao = next((o for o in _OPERACOES if filhos[0].tag == f"{{{NS_S3CP}}}{o}"), None)
        if operacao is None:
            raise _Recusa("operação desconhecida")
        if pedido.headers.get("SOAPAction") != f'"{SOAPACTION[operacao]}"':
            raise _Recusa("SOAPAction diferente do da operação")
        esquema = esquema_do_wsdl()
        if not _valida(esquema, auth) or not _valida(esquema, filhos[0]):
            raise _Recusa("o envelope não valida no esquema do WSDL")
        utilizador = (auth.findtext(f"{{{NS_S3CP}}}UserName") or "").strip()
        senha = auth.findtext(f"{{{NS_S3CP}}}Password") or ""
        if not utilizador or not senha:
            raise _Recusa("AuthUser sem utilizador ou sem senha")
        if self._senha_esperada is not None and senha != self._senha_esperada:
            raise _Recusa("autenticação recusada")
        return operacao, utilizador, filhos[0]

    # --- submissão ---------------------------------------------------------------------------------

    def _submeter(self, pedido: httpx.Request, utilizador: str, corpo: etree._Element) -> httpx.Response:
        campos = {}
        for nome in _CAMPOS_SUBMETER:
            elemento = corpo.find(f"{{{NS_S3CP}}}{nome}")
            if elemento is None:
                raise _Recusa(f"falta o parâmetro {nome}")
            campos[nome] = elemento.text or ""
        try:
            documento = base64.b64decode(campos["Documento"], validate=True)
        except (binascii.Error, ValueError):
            raise _Recusa("Documento não é base64 válido") from None
        identificador = None
        if self.cenario in _COM_IDENTIFICADOR:
            instante_ms = int(self.relogio() * 1000)
            identificador = f"SIMULADO-{self.cenario}-{instante_ms}-{secrets.token_hex(4)}"
        self.submissoes.append(
            Submissao(
                identificador=identificador,
                utilizador=utilizador,
                ano=int(campos["Ano"]),
                tipo_ficheiro=campos["TipoFicheiro"],
                periodo=campos["Periodo"],
                designacao=campos["DesignacaoFicheiro"],
                documento=documento,
                cenario=self.cenario,
            )
        )
        if self.cenario == "falha_depois_de_receber":
            raise httpx.ReadTimeout("simulado: tempo esgotado depois de o servidor receber o pedido", request=pedido)
        if self.cenario == "erro_submissao":
            texto = "Erro: ficheiro recusado na submissão (simulado)."
        else:
            texto = identificador
        resposta = etree.Element(etree.QName(NS_S3CP, "Submeter_FicheiroResponse"), nsmap={None: NS_S3CP})
        etree.SubElement(resposta, etree.QName(NS_S3CP, "Submeter_FicheiroResult")).text = texto
        return _envelope_resposta(resposta)

    # --- consulta ----------------------------------------------------------------------------------

    def _consultar(self, corpo: etree._Element) -> httpx.Response:
        identificador = (corpo.findtext(f"{{{NS_S3CP}}}IdentificadorDoFicheiro") or "").strip()
        self.consultas.append(identificador)
        lido = _IDENTIFICADOR.fullmatch(identificador)
        if lido is None or lido.group(1) not in _COM_IDENTIFICADOR:
            return self._dataset({"Resultado": "0", "Mensagem": "Identificador desconhecido (simulado)."})
        cenario, instante = lido.group(1), int(lido.group(2)) / 1000
        if cenario == "resultado_0":
            return self._dataset(
                {"Resultado": "0", "Mensagem": "Não foi possível obter a informação do ficheiro (simulado)."}
            )
        if self.relogio() - instante < self.atraso_s:
            return self._dataset(
                {
                    "Resultado": "1",
                    "EstadoDoFicheiro": "Em validação (simulado)",
                    "NomeDoFicheiro": "(simulado)",
                    "Relatorio": "",
                    "Mensagem": "simulado",
                }
            )
        return self._dataset(
            {
                "Resultado": "1",
                "EstadoDoFicheiro": "Validado (simulado)",
                "NomeDoFicheiro": "(simulado)",
                "Relatorio": _relatorio(cenario, identificador, instante + self.atraso_s),
                "Mensagem": "simulado",
            }
        )

    def _dataset(self, colunas: dict[str, str]) -> httpx.Response:
        # Montado em texto: o `NewDataSet` sem namespace precisa de `xmlns=""` dentro de um elemento com
        # namespace por omissão, e o `lxml` não o escreve num elemento criado à mão.
        celulas = "".join(
            f"<{nome}>{escape(colunas[nome])}</{nome}>" if colunas[nome] else f"<{nome} />"
            for nome in ("Resultado", "EstadoDoFicheiro", "NomeDoFicheiro", "Relatorio", "Mensagem")
            if nome in colunas
        )
        texto = (
            '<?xml version="1.0" encoding="utf-8"?>'
            f'<soap:Envelope xmlns:soap="{NS_SOAP}"><soap:Body>'
            f'<{OPERACAO_CONSULTAR}Response xmlns="{NS_S3CP}"><{OPERACAO_CONSULTAR}Result>{_ESQUEMA_DATASET}'
            f'<diffgr:diffgram xmlns:msdata="{_NS_MSDATA}" xmlns:diffgr="{_NS_DIFFGR}">'
            f'<NewDataSet xmlns=""><Table diffgr:id="Table1" msdata:rowOrder="0">{celulas}</Table></NewDataSet>'
            f"</diffgr:diffgram></{OPERACAO_CONSULTAR}Result></{OPERACAO_CONSULTAR}Response>"
            "</soap:Body></soap:Envelope>"
        )
        return httpx.Response(
            200, headers={"Content-Type": "text/xml; charset=utf-8"}, content=texto.encode("utf-8")
        )


def _relatorio(cenario: str, identificador: str, instante: float) -> str:
    """Texto do `<Relatorio>` fictício (com declaração, como um texto XML numa coluna do DataSet)."""
    raiz = etree.Element("Relatorio")
    etree.SubElement(raiz, "Processamento").text = identificador
    etree.SubElement(raiz, "NomeDoFicheiro").text = "(simulado)"
    etree.SubElement(raiz, "DataDeValidacao").text = (
        datetime.fromtimestamp(instante, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    )
    registos = etree.SubElement(raiz, "Registos")
    for tipo, regra, mensagem in _REGISTOS[cenario]:
        registo = etree.SubElement(registos, "Registo")
        etree.SubElement(registo, "Tipo").text = tipo
        etree.SubElement(registo, "NumeroDaRegra").text = regra
        etree.SubElement(registo, "Mensagem").text = mensagem
        etree.SubElement(registo, "ReferenteAosIDs")
    return etree.tostring(raiz, xml_declaration=True, encoding="utf-8").decode("utf-8")
