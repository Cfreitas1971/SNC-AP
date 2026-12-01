"""Validação por níveis, a parar no primeiro com erros de estrutura (T1.7, T1.8, T2.4; MEGA_PROMPT §8.2).

Nível 1 (nomenclatura e cabeçalho), nível 2 (XSD do perfil) e nível 3 (regras de conteúdo do catálogo do
perfil). Um erro no nível 1 ou 2 pára a validação: as regras de nível 3 ficam "não verificada". O estado
vem das ocorrências (F2-T4): algum erro -> `COM_ERROS`; senão algum aviso -> `COM_AVISOS`; senão `VALIDO`.
Um perfil sem catálogo (NT2026 até E4) fica `RECEBIDO` com o texto da Fase 1.
"""
from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from app.core.modelos import COM_AVISOS, COM_ERROS, RECEBIDO, VALIDO
from app.normas.perfis import Perfil
from app.rececao.nomes import IdentificacaoNome
from app.validacao.nomenclatura import validar_nomenclatura
from app.validacao.ocorrencias import AVISO, ERRO, Ocorrencia
from app.validacao.regras.motor import Contexto, ResultadoRegraCalc, avaliar
from app.validacao.xsd import validar_xsd

TEXTO_ESTRUTURA_VALIDA = "Estrutura válida; regras de conteúdo não verificadas pela aplicação"


@dataclass
class RelatorioValidacao:
    perfil: str | None
    ocorrencias: list[Ocorrencia]
    nivel_parado: int | None
    estado: str  # RECEBIDO | COM_ERROS | COM_AVISOS | VALIDO
    resultados_regras: list[ResultadoRegraCalc] | None = None  # None: perfil sem catálogo, ou sem perfil
    catalogo_sha256: str | None = None


def _parser() -> etree.XMLParser:
    # Sem entidades externas e sem rede: os XML vêm de fora.
    return etree.XMLParser(resolve_entities=False, no_network=True)


def _estado(ocorrencias: list[Ocorrencia]) -> str:
    if any(o.tipo == ERRO for o in ocorrencias):
        return COM_ERROS
    if any(o.tipo == AVISO for o in ocorrencias):
        return COM_AVISOS
    return VALIDO


def _periodo_do_cabecalho(raiz: etree._Element, ident: IdentificacaoNome) -> str:
    texto = (raiz.findtext("Cabecalho/Periodo") or "").strip()
    return texto or ident.periodo


def _nivel_3(
    arvore: etree._ElementTree | None,
    perfil: Perfil | None,
    ident: IdentificacaoNome,
    ocorrencias: list[Ocorrencia],
    parado_em: int | None,
    nao_verificadas: dict[str, str],
) -> RelatorioValidacao:
    """Fecha o relatório: corre o nível 3 (ou regista que não correu) e dá o estado."""
    codigo_perfil = perfil.codigo if perfil is not None else None
    if perfil is not None and arvore is not None:
        ano = int(arvore.getroot().findtext("Cabecalho/Ano").strip())
        ctx = Contexto(arvore, perfil, ano, _periodo_do_cabecalho(arvore.getroot(), ident), ident.tipo)
        nivel3 = avaliar(ctx, ocorrencias, parado_em, nao_verificadas_n1=nao_verificadas)
        if nivel3 is not None:
            todas = ocorrencias + nivel3.ocorrencias
            return RelatorioValidacao(
                codigo_perfil, todas, parado_em, _estado(todas), nivel3.resultados, nivel3.catalogo_sha256
            )
    # Sem perfil, ou perfil sem catálogo: o estado da Fase 1.
    estado = COM_ERROS if parado_em is not None else RECEBIDO
    return RelatorioValidacao(codigo_perfil, ocorrencias, parado_em, estado)


def validar(dados: bytes, ident: IdentificacaoNome) -> RelatorioValidacao:
    arvore = None
    erro_leitura = None
    try:
        arvore = etree.ElementTree(etree.fromstring(dados, _parser()))
    except etree.XMLSyntaxError as exc:
        erro_leitura = str(exc)

    raiz = arvore.getroot() if arvore is not None else None
    nao_verificadas: dict[str, str] = {}  # VG que o nível 1 não chegou a verificar (F2-T11)
    ocorrencias, perfil = validar_nomenclatura(raiz, erro_leitura, ident, nao_verificadas=nao_verificadas)

    if any(o.tipo == ERRO for o in ocorrencias):
        return _nivel_3(arvore, perfil, ident, ocorrencias, 1, nao_verificadas)

    ocorrencias_xsd = validar_xsd(arvore, perfil, ident.tipo)
    ocorrencias = ocorrencias + ocorrencias_xsd
    if ocorrencias_xsd:
        return _nivel_3(arvore, perfil, ident, ocorrencias, 2, nao_verificadas)
    return _nivel_3(arvore, perfil, ident, ocorrencias, None, nao_verificadas)
