"""O XML de uma versão de correção (F4a-T4, corrigida pelo E-129).

Gera-se a partir dos bytes da versão de partida: só muda o texto dos campos cujo valor muda, escrito com ponto e
exatamente 2 casas. Tudo o resto fica byte a byte como está (declaração XML, o que vem antes e depois da raiz, fins de
linha, tabulações e espaços entre elementos, cabeçalho, identificadores, ordem); nunca se acrescenta nem se remove um
elemento. Se a mesma operação, sem mudanças, não der exatamente os bytes de partida, levanta `FormaNaoReproduzivel`.
"""
from __future__ import annotations

import re
from decimal import Decimal
from typing import Mapping

from lxml import etree

from app.correcao.definicao import Formulario
from app.correcao.grelha import SOMA, Celula, elemento_da_coluna

# o que pode vir antes da etiqueta de abertura da raiz: espaços, declaração/instruções, comentários
_ANTES_DA_RAIZ = re.compile(rb"(?:\s+|<\?.*?\?>|<!--.*?-->)*", re.DOTALL)
_ABERTURA = re.compile(rb"<([^\s/>!?]+)")


class FormaNaoReproduzivel(Exception):
    """A forma do ficheiro de partida não se reproduz mudando só o texto das células; `motivo` não traz valores."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


def texto_do_valor(valor: Decimal) -> str:
    """Ponto decimal e exatamente 2 casas (restrição 7)."""
    return f"{valor:.2f}"


def _limites_da_raiz(dados: bytes) -> tuple[int, int]:
    """Onde começa a etiqueta de abertura da raiz e onde acaba a de fecho (fim exclusivo)."""
    inicio = _ANTES_DA_RAIZ.match(dados).end()
    abertura = _ABERTURA.match(dados, inicio)
    if abertura is None:
        raise FormaNaoReproduzivel("não se reconhece a etiqueta de abertura da raiz")
    fecho = dados.rfind(b"</" + abertura.group(1))
    fim = dados.find(b">", fecho) + 1 if fecho >= 0 else 0
    if fim == 0:
        raise FormaNaoReproduzivel("não se reconhece a etiqueta de fecho da raiz")
    return inicio, fim


def _montar(prefixo: bytes, raiz, sufixo: bytes, crlf: bool) -> bytes:
    corpo = etree.tostring(raiz, encoding="utf-8")
    return prefixo + (corpo.replace(b"\n", b"\r\n") if crlf else corpo) + sufixo


def gerar(
    dados_partida: bytes, formulario: Formulario, valores_partida: Mapping[Celula, Decimal],
    valores_novos: Mapping[Celula, Decimal],
) -> bytes:
    """Os bytes da versão nova: o prefixo e o sufixo da partida, a raiz com o texto das células que mudam alterado
    (UTF-8, com CRLF se a raiz da partida os tem). Sem escrever nenhuma declaração."""
    inicio, fim = _limites_da_raiz(dados_partida)
    prefixo, sufixo = dados_partida[:inicio], dados_partida[fim:]
    crlf = b"\r\n" in dados_partida[inicio:fim]
    raiz = etree.fromstring(dados_partida, etree.XMLParser(resolve_entities=False, no_network=True))
    reproduzido = _montar(prefixo, raiz, sufixo, crlf)
    if reproduzido != dados_partida:
        primeira = next(
            (i for i, (a, b) in enumerate(zip(reproduzido, dados_partida)) if a != b),
            min(len(reproduzido), len(dados_partida)),
        )
        raise FormaNaoReproduzivel(f"a primeira diferença está no byte {primeira}")
    itens = {
        bloco: {(i.findtext(definicao.chave) or "").strip(): i for i in raiz.findall(definicao.caminho)}
        for bloco, definicao in formulario.blocos()
    }
    for celula, valor in valores_novos.items():
        bloco, codigo, coluna = celula
        if bloco == SOMA or celula not in valores_partida or valores_partida[celula] == valor:
            continue
        elemento = itens[bloco][codigo].find(elemento_da_coluna(formulario, bloco, coluna))
        elemento.text = texto_do_valor(valor)
    return _montar(prefixo, raiz, sufixo, crlf)
