"""Pedidos vindos de outros sítios (E-131; decisão F4a-T13).

Só a regra, sem FastAPI, para se testar sozinha: o middleware está em `app/web/main.py` (`criar_app`).

Os pedidos que mudam estado (todos os que não sejam `GET`, `HEAD` ou `OPTIONS`) só se aceitam se vierem das
páginas da própria aplicação. Quem faz o pedido é o navegador da pessoa, e uma página não consegue mudar os
cabeçalhos `Sec-Fetch-Site` e `Origin` que ele põe. Pela ordem:

1. método seguro: aceite, sem olhar para os cabeçalhos;
2. com `Sec-Fetch-Site`: aceite só se for `same-origin` ou `none`;
3. sem `Sec-Fetch-Site` e com `Origin`: aceite só se for `<esquema>://<Host>` do próprio pedido;
4. sem nenhum dos dois (cliente que não é navegador, como o `TestClient` ou um script no PC): aceite.
"""
from __future__ import annotations

from typing import Mapping

METODOS_SEGUROS = frozenset({"GET", "HEAD", "OPTIONS"})
SITIOS_ACEITES = frozenset({"same-origin", "none"})

MENSAGEM_PEDIDO_DE_OUTRO_SITIO = (
    "Este pedido veio de uma página que não é desta aplicação (um sítio na Internet, outra aplicação neste PC "
    "ou um ficheiro aberto do disco) e foi recusado. Nada foi gravado, lido nem enviado. Para fazer esta "
    "operação, use os botões das páginas da aplicação."
)


def motivo_de_recusa(metodo: str, cabecalhos: Mapping[str, str], esquema: str) -> str | None:
    """None se o pedido se aceita; senão, o motivo da recusa (para o registo), pela tabela da F4a-T13.

    `cabecalhos` lê-se pelas chaves em minúsculas (`sec-fetch-site`, `origin`, `host`), como em
    `starlette.datastructures.Headers`. O motivo nunca leva o corpo do pedido."""
    if metodo.upper() in METODOS_SEGUROS:
        return None
    sitio = cabecalhos.get("sec-fetch-site")
    if sitio is not None:
        if sitio.strip().lower() in SITIOS_ACEITES:
            return None
        return f"Sec-Fetch-Site: {sitio.strip()}"
    origem = cabecalhos.get("origin")
    if origem is None:
        return None
    anfitriao = cabecalhos.get("host")
    if anfitriao and origem.strip().lower() == f"{esquema}://{anfitriao.strip()}".lower():
        return None
    return f"Origin: {origem.strip()}"
