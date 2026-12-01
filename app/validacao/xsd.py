"""Validação de nível 2: esquema XSD de trabalho do perfil (T1.8; DT-06).

Os erros do `libxml2` traduzem-se para português por tipo de erro; a mensagem original fica em
`detalhe_tecnico`. O BA vem numa só linha, por isso cada ocorrência leva também o `ID_Registo` do
registo; fora de um `Registo`, o `ID_…` do elemento mais próximo.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from lxml import etree

from app.normas.perfis import Perfil
from app.validacao.ocorrencias import ERRO, Ocorrencia

NIVEL = 2
CODIGO = "VG-000"

_ESQUEMAS: dict[tuple[str, str], etree.XMLSchema] = {}


class _SoFicheirosLocais(etree.Resolver):
    """Recusa recursos com esquema de URL que não seja `file:` (http, https, ftp…): a aplicação não usa a rede."""

    def resolve(self, url, pubid, context):
        if "://" in url and not url.lower().startswith("file:"):
            raise OSError(f"Recurso externo recusado (a aplicação não usa a rede): {url}")
        return None


def _parser_xsd() -> etree.XMLParser:
    # O `no_network=True` do lxml não impede o XMLSchema de ir buscar um xs:include por HTTP (E-032).
    parser = etree.XMLParser(no_network=True)
    parser.resolvers.add(_SoFicheirosLocais())
    return parser


def esquema(perfil: Perfil, tipo: str) -> etree.XMLSchema:
    """O `XMLSchema` do tipo no perfil, em cache. Não é seguro entre threads: a receção serializa-o."""
    chave = (perfil.codigo, tipo)
    if chave not in _ESQUEMAS:
        caminho = perfil.pasta_xsd / perfil.xsd_por_tipo[tipo]
        _ESQUEMAS[chave] = etree.XMLSchema(etree.parse(str(caminho), _parser_xsd()))
    return _ESQUEMAS[chave]


def _elemento(texto: str) -> str:
    m = re.match(r"Element '([^']+)'", texto)
    return m.group(1) if m else "?"


def _valor(texto: str) -> str | None:
    m = re.search(r"[Tt]he value '([^']*)'", texto) or re.search(r"': '([^']*)' is not a valid value", texto)
    return m.group(1) if m else None


def _esperado(texto: str) -> str | None:
    m = re.search(r"Expected is (?:one of )?\( ?(.*?) ?\)\.?\s*$", texto)
    return m.group(1) if m else None


def _limite(texto: str) -> str | None:
    m = re.search(r"value allowed \('([^']*)'\)", texto)
    return m.group(1) if m else None


def _e_zero(valor: str) -> bool:
    try:
        return Decimal(valor) == 0
    except InvalidOperation:
        return False


def traduzir(tipo_erro: str, texto: str) -> str:
    """Tradução da mensagem do `libxml2` para português, por tipo de erro."""
    elemento = _elemento(texto)
    valor = _valor(texto)
    if valor:
        de_valor = f"O valor «{valor}» do elemento {elemento}"
    elif valor == "":
        de_valor = f"O valor vazio do elemento {elemento}"
    else:
        de_valor = f"O valor do elemento {elemento}"

    if tipo_erro == "SCHEMAV_ELEMENT_CONTENT":
        if "Missing child element" in texto:
            esperado = _esperado(texto)
            return f"Faltam elementos dentro de {elemento}" + (f" (esperado: {esperado})." if esperado else ".")
        if "is not expected" in texto:
            esperado = _esperado(texto)
            if esperado:
                return (
                    f"O elemento {elemento} não é esperado neste ponto: está fora de ordem, ou falta "
                    f"o elemento anterior (esperado: {esperado})."
                )
            return f"O elemento {elemento} não é esperado neste ponto: está a mais."
    elif tipo_erro == "SCHEMAV_CVC_COMPLEX_TYPE_2_3":
        return f"O elemento {elemento} só pode ter elementos dentro, não texto."
    elif tipo_erro == "SCHEMAV_CVC_DATATYPE_VALID_1_2_1":
        return f"{de_valor} não é válido para o tipo exigido."
    elif tipo_erro == "SCHEMAV_CVC_PATTERN_VALID":
        return f"{de_valor} não cumpre o formato exigido."
    elif tipo_erro == "SCHEMAV_CVC_ENUMERATION_VALID":
        return f"{de_valor} não está na lista de valores admitidos."
    elif tipo_erro == "SCHEMAV_CVC_MININCLUSIVE_VALID":
        minimo = _limite(texto)
        if minimo is not None and _e_zero(minimo):
            return f"{de_valor} é inferior ao mínimo admitido (este campo não admite valores negativos)."
        if minimo:
            return f"{de_valor} é inferior ao mínimo admitido ({minimo})."
        return f"{de_valor} é inferior ao mínimo admitido."
    elif tipo_erro == "SCHEMAV_CVC_MAXINCLUSIVE_VALID":
        maximo = _limite(texto)
        return f"{de_valor} é superior ao máximo admitido" + (f" ({maximo})." if maximo else ".")
    elif tipo_erro == "SCHEMAV_CVC_FRACTIONDIGITS_VALID":
        return f"{de_valor} tem casas decimais a mais (o formato exige 2)."
    elif tipo_erro == "SCHEMAV_CVC_TOTALDIGITS_VALID":
        return f"{de_valor} tem dígitos a mais."
    return f"Erro de estrutura: {texto}"


def _id_registo(arvore: etree._ElementTree, caminho: str | None) -> str | None:
    """O `ID_Registo` do `Registo` mais próximo (começa no próprio elemento); fora de um `Registo`, o
    primeiro filho `ID_…` do antepassado mais próximo que o tenha (E-047)."""
    if not caminho:
        return None
    try:
        encontrados = arvore.xpath(caminho)
    except etree.XPathError:
        return None
    if not encontrados or not isinstance(encontrados[0], etree._Element):
        return None
    inicio = encontrados[0]
    elemento = inicio
    while elemento is not None:
        if elemento.tag == "Registo":
            filho = elemento.find("ID_Registo")
            return _formatar_id(filho) if filho is not None else None
        elemento = elemento.getparent()
    elemento = inicio
    while elemento is not None:
        for filho in elemento:
            if isinstance(filho.tag, str) and filho.tag.startswith("ID_"):
                return _formatar_id(filho)
        elemento = elemento.getparent()
    return None


def _formatar_id(filho: etree._Element) -> str:
    return f"{filho.tag}={(filho.text or '').strip()}".replace(" ", "")[:60]


def validar_xsd(arvore: etree._ElementTree, perfil: Perfil, tipo: str) -> list[Ocorrencia]:
    schema = esquema(perfil, tipo)
    if schema.validate(arvore):
        return []
    ocorrencias = []
    for entrada in schema.error_log:
        ocorrencias.append(
            Ocorrencia(
                nivel=NIVEL,
                codigo=CODIGO,
                tipo=ERRO,
                mensagem=traduzir(entrada.type_name, entrada.message),
                caminho=entrada.path,
                linha=entrada.line or None,
                id_registo=_id_registo(arvore, entrada.path),
                detalhe_tecnico=entrada.message,
            )
        )
    return ocorrencias
