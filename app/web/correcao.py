"""Rotas e vistas do formulário de correção (F4a-T2, F4a-T3, F4a-T11; PLANO da Fase 4, parte NT2017, 5.7).

A página só mostra e envia: o servidor recalcula sempre (a equipa nunca envia o valor de uma célula calculada) e as
regras em tempo real são as da validação sobre o XML que se gravaria. Nada aqui conhece um tipo de ficheiro: as
linhas, as colunas e as designações vêm do `Formulario` e da tabela do perfil.
"""
from __future__ import annotations

import asyncio
from typing import Any, Callable
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy import select

from app.core.modelos import ESTADOS_DE_VALIDACAO, Ficheiro, ResultadoValidacao
from app.correcao import gravacao
from app.correcao.definicao import Formulario, carregar_formularios
from app.correcao.grelha import AGREGADORAS, CODIGO_SOMA, MACROS, REGISTOS, SOMA, Celula
from app.correcao.gravacao import RegraVista, Recusa, Vista
from app.correcao.xml import texto_do_valor
from app.normas.perfis import PERFIS
from app.normas.tabelas import tabela_rubricas

MAXIMO_DE_BYTES = 1_000_000  # o corpo de um pedido do formulário (140 células e uma justificação)
MAXIMO_DE_CAMPOS = 2000

# Resultado de uma regra -> (classe do selo, legenda)
_SELO_DA_REGRA = {
    "passou": ("ok", "Passou"),
    "passou_parcial": ("ok", "Passou, em parte"),
    "erro": ("erro", "Erro"),
    "aviso": ("parcial", "Aviso"),
    "nao_verificada": ("neutro", "Não verificada pela aplicação"),
    "nao_aplicavel": ("neutro", "Não aplicável"),
}


class PedidoInvalido(ValueError):
    """Um pedido do formulário que não se pode interpretar (422); a mensagem é para a equipa."""


# --- a condição para a ligação no relatório (F4a-T7) -----------------------------------------------------------


def pode_corrigir(sessao, ficheiro: Ficheiro) -> bool:
    """O formulário abre para este ficheiro? As condições da F4a-T7 que se leem da base, sem tocar no arquivo: o
    perfil tem formulário para o tipo, o estado é um dos da validação, há versão SAP e a última versão não tem erros
    de nível 1 ou 2. (A leitura do arquivo e a estrutura da tabela verificam-se ao abrir.)"""
    if ficheiro.estado not in ESTADOS_DE_VALIDACAO or not ficheiro.versoes:
        return False
    perfil = PERFIS.get(ficheiro.perfil or "")
    formularios = carregar_formularios(perfil) if perfil is not None else None
    if not formularios or ficheiro.tipo not in formularios:
        return False
    if not any(v.origem == "SAP" for v in ficheiro.versoes):
        return False
    com_erro_de_estrutura = sessao.scalars(
        select(ResultadoValidacao.id).where(
            ResultadoValidacao.versao_id == ficheiro.versoes[-1].id,
            ResultadoValidacao.nivel.in_((1, 2)),
            ResultadoValidacao.tipo == "erro",
        )
    ).first()
    return com_erro_de_estrutura is None


# --- o pedido ---------------------------------------------------------------------------------------------------


def _chave(celula: Celula) -> str:
    return ":".join(celula)


def _celula_do_pedido(texto: str, onde: str) -> Celula:
    """`<código>:<coluna>` -> uma célula provisória de um registo; o formulário resolve-a para a célula editável com
    esse código e essa coluna, em qualquer bloco (F4a-T20; `grelha.resolver_entradas`)."""
    partes = texto.split(":")
    if len(partes) != 2 or not all(partes):
        raise PedidoInvalido(f"{onde}: a célula «{texto}» não tem a forma <código>:<coluna>.")
    return (REGISTOS, partes[0], partes[1])


def _inteiro(valor: Any, onde: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.")
    if isinstance(valor, str) and not (valor.isascii() and valor.isdigit()):
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.")
    try:
        return int(valor)
    except ValueError:  # mais de 4300 dígitos (limite do Python)
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.") from None


def _ler_corpo_do_formulario(corpo: bytes) -> tuple[int, str, str, dict[Celula, str]]:
    """(versão de partida, justificação, ação, entradas) de um corpo `application/x-www-form-urlencoded`."""
    if len(corpo) > MAXIMO_DE_BYTES:
        raise PedidoInvalido("O pedido é demasiado grande.")
    try:
        campos = parse_qs(
            corpo.decode("utf-8"), keep_blank_values=True, strict_parsing=True, max_num_fields=MAXIMO_DE_CAMPOS
        )
    except (UnicodeDecodeError, ValueError):
        raise PedidoInvalido("O pedido não está bem formado.") from None
    for nome, valores in campos.items():
        if len(valores) != 1:
            raise PedidoInvalido(f"O campo «{nome}» vem repetido.")
    um = {nome: valores[0] for nome, valores in campos.items()}
    if "versao_base" not in um:
        raise PedidoInvalido("Falta a versão de partida (versao_base).")
    acao = um.get("acao", "")
    if acao not in ("recalcular", "gravar"):
        raise PedidoInvalido("A ação tem de ser «recalcular» ou «gravar».")
    entradas = {
        _celula_do_pedido(nome[2:], f"Campo {nome}"): texto for nome, texto in um.items() if nome.startswith("v:")
    }
    return _inteiro(um["versao_base"], "versao_base"), um.get("justificacao", ""), acao, entradas


def _ler_json_de_calculo(dados: Any) -> tuple[int, dict[Celula, str]]:
    if not isinstance(dados, dict):
        raise PedidoInvalido("O pedido tem de ser um objeto JSON.")
    valores = dados.get("valores")
    if "versao_base" not in dados or not isinstance(valores, dict):
        raise PedidoInvalido("O pedido tem de ter «versao_base» e «valores».")
    entradas: dict[Celula, str] = {}
    for nome, texto in valores.items():
        if not isinstance(texto, str):
            raise PedidoInvalido(f"O valor de «{nome}» tem de ser um texto.")
        entradas[_celula_do_pedido(nome, "Valores")] = texto
    return _inteiro(dados["versao_base"], "versao_base"), entradas


# --- a vista para a página e para o JSON -----------------------------------------------------------------------


def _designacoes(formulario: Formulario, perfil_codigo: str) -> dict[tuple[str, str], str]:
    tabela = tabela_rubricas(PERFIS[perfil_codigo], formulario.tabela)
    saida = {(REGISTOS, c): designacao for c, (designacao, _) in tabela.rubricas.items()}
    saida.update({(AGREGADORAS, c): a.designacao for c, a in tabela.agregadoras.items()})
    saida.update({(MACROS, c): m.designacao for c, m in tabela.macros.items()})
    saida[(SOMA, CODIGO_SOMA)] = "Soma"
    return saida


def _celula_para_pagina(vista: Vista, celula: Celula, repetida: bool = False) -> dict:
    """`repetida`: a mesma célula mostrada noutra posição (F4a-T17): só texto, sem campo nem `data-celula`."""
    c = vista.celulas[celula]
    return {
        "chave": _chave(celula),
        "campo": f"v:{celula[1]}:{celula[2]}" if c.editavel and not repetida else None,
        "texto": c.texto if c.erro is not None and c.texto is not None else texto_do_valor(c.valor),
        "sap": texto_do_valor(c.sap) if c.sap is not None else "",
        "difere": c.difere,
        "editavel": c.editavel and not repetida,
        "tipo": "leitura" if repetida else c.tipo,
        "repetida": repetida,
        "erro": c.erro,
    }


def _linhas_para_pagina(vista: Vista) -> list[dict]:
    designacoes = _designacoes(vista.formulario, vista.perfil)
    linhas = []
    for linha in vista.formulario.linhas:
        chaves = {
            "macro": (MACROS, linha.macro), "agregadora": (AGREGADORAS, linha.agregadora),
            "rubrica": (REGISTOS, linha.rubrica), "agregadora_rubrica": (REGISTOS, linha.rubrica),
            "rubrica_repetida": (REGISTOS, linha.rubrica),
            "soma": (SOMA, CODIGO_SOMA), "titulo": None,
        }[linha.tipo]
        if linha.tipo == "titulo":
            linhas.append({"tipo": "titulo", "classificacao": linha.classificacao or "", "codigo": "",
                           "designacao": linha.texto or "", "celulas": []})
            continue
        bloco, codigo = chaves
        codigos = codigo if linha.tipo != "agregadora_rubrica" else f"{linha.agregadora} · {linha.rubrica}"
        designacao = designacoes[(AGREGADORAS, linha.agregadora)] if linha.tipo == "agregadora_rubrica" else designacoes[chaves]
        linhas.append(
            {
                "tipo": linha.tipo,
                "classificacao": linha.classificacao or "",
                "codigo": "" if linha.tipo == "soma" else codigos,
                "designacao": designacao,
                "celulas": [
                    _celula_para_pagina(vista, (bloco, codigo, col.id), linha.tipo == "rubrica_repetida")
                    for col in vista.formulario.colunas
                ],
            }
        )
    return linhas


def _grupos_de_colunas(formulario: Formulario) -> list[dict]:
    """Os segmentos do cabeçalho: colunas seguidas com o mesmo grupo juntam-se; uma coluna sem grupo ocupa as duas
    linhas do cabeçalho."""
    grupos: list[dict] = []
    for coluna in formulario.colunas:
        if coluna.grupo is not None and grupos and grupos[-1]["grupo"] == coluna.grupo:
            grupos[-1]["colunas"].append(coluna)
        else:
            grupos.append({"grupo": coluna.grupo, "colunas": [coluna]})
    return grupos


def _regras_para_pagina(regras: list[RegraVista] | None) -> list[dict] | None:
    if regras is None:
        return None
    saida = []
    for r in regras:
        classe, legenda = _SELO_DA_REGRA.get(r.resultado, ("neutro", r.resultado))
        saida.append(
            {
                "codigo": r.codigo,
                "descricao": r.descricao,
                "resultado": r.resultado,
                "classe": classe,
                "legenda": legenda,
                "motivo": r.motivo or "",
                "mensagens": list(r.mensagens),
            }
        )
    return saida


def _diferencas_para_pagina(vista: Vista) -> list[dict]:
    designacoes = _designacoes(vista.formulario, vista.perfil)
    saida = []
    for (bloco, codigo, coluna), sap, atual in vista.diferencas_sap:
        c = vista.formulario.coluna(coluna)
        saida.append(
            {
                "codigo": "Soma" if bloco == SOMA else codigo,
                "designacao": designacoes[(bloco, codigo)],
                "coluna": f"[{c.id}] {c.grupo + ' · ' if c.grupo else ''}{c.titulo}",
                "sap": texto_do_valor(sap),
                "atual": texto_do_valor(atual),
            }
        )
    return saida


def _contexto_da_pagina(vista: Vista, justificacao: str, mensagem: str | None, detalhes: tuple[str, ...]) -> dict:
    return {
        "vista": vista,
        "formulario": vista.formulario,
        "grupos": _grupos_de_colunas(vista.formulario),
        "linhas": _linhas_para_pagina(vista),
        "mostrar_classificacao": any(linha.classificacao for linha in vista.formulario.linhas),
        "regras": _regras_para_pagina(vista.regras),
        "estado_previsto": vista.estado_previsto,
        "ocorrencias_estrutura": [o.mensagem for o in vista.ocorrencias_estrutura],
        "diferencas": _diferencas_para_pagina(vista),
        "erros": {_chave(c): e for c, e in vista.erros.items()},
        # erros de células que a página não mostra como campo (um pedido que não veio desta página)
        "erros_soltos": [
            f"{_chave(c)}: {e}" for c, e in vista.erros.items() if c not in vista.celulas or not vista.celulas[c].editavel
        ],
        "por_gravar": len(vista.diferencas_partida),
        "justificacao": justificacao,
        "mensagem": mensagem,
        "detalhes": list(detalhes),
    }


def _json_da_vista(vista: Vista) -> dict:
    return {
        "versao_base": vista.versao_base,
        "celulas": {
            _chave(celula): {
                "valor": texto_do_valor(c.valor),
                "sap": texto_do_valor(c.sap) if c.sap is not None else None,
                "difere": c.difere,
                "editavel": c.editavel,
                "tipo": c.tipo,
                "erro": c.erro,
            }
            for celula, c in vista.celulas.items()
        },
        "erros": {_chave(c): e for c, e in vista.erros.items()},
        "regras": _regras_para_pagina(vista.regras),
        "estado_previsto": vista.estado_previsto,
        "ocorrencias_estrutura": [o.mensagem for o in vista.ocorrencias_estrutura],
        "por_gravar": len(vista.diferencas_partida),
    }


# --- as rotas ---------------------------------------------------------------------------------------------------


def registar_rotas(
    app: FastAPI,
    config,
    fabrica,
    templates,
    pagina: Callable[..., HTMLResponse],
    pagina_de_erro: Callable[..., HTMLResponse],
    classe_selo: Callable[..., str],
    id_maximo: int,
) -> None:
    """Regista as três rotas do formulário (PLANO 5.7) na aplicação, com a mesma `config` e a mesma fábrica."""

    def fragmento(nome: str, contexto: dict) -> str:
        return templates.get_template(nome).render({**contexto, "classe_selo": classe_selo})

    def pagina_do_formulario(request: Request, contexto: dict, estado: int = 200) -> HTMLResponse:
        return pagina(request, "formulario.html", contexto, estado)

    def erro_de_recusa(request: Request, ficheiro_id: int, recusa: Recusa) -> HTMLResponse:
        if recusa.codigo_http == 404:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", recusa.motivo)
        return pagina_de_erro(
            request, recusa.codigo_http, "O formulário não está disponível", recusa.motivo,
            detalhes=recusa.detalhes, ligacao=(f"/ficheiros/{ficheiro_id}", "Ver o ficheiro"),
        )

    @app.get("/ficheiros/{ficheiro_id}/formulario", response_class=HTMLResponse)
    def abrir_formulario(request: Request, ficheiro_id: int):
        if not 1 <= ficheiro_id <= id_maximo:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        vista = gravacao.abrir(config, fabrica, ficheiro_id)
        if isinstance(vista, Recusa):
            return erro_de_recusa(request, ficheiro_id, vista)
        return pagina_do_formulario(request, _contexto_da_pagina(vista, "", None, ()))

    @app.post("/ficheiros/{ficheiro_id}/formulario", response_class=HTMLResponse)
    async def enviar_formulario(request: Request, ficheiro_id: int):
        if not 1 <= ficheiro_id <= id_maximo:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        try:
            versao_base, justificacao, acao, entradas = _ler_corpo_do_formulario(await request.body())
        except PedidoInvalido as erro:
            return pagina_de_erro(request, 422, "Pedido inválido", str(erro))
        if acao == "gravar":
            resultado = await asyncio.to_thread(
                gravacao.gravar, config, fabrica, ficheiro_id, versao_base, entradas, justificacao
            )
            if resultado.gravado:
                return RedirectResponse(f"/ficheiros/{ficheiro_id}", status_code=303)
            recusa = resultado.recusa
            if recusa.codigo_http != 422:  # ficheiro inexistente, estado ou versão que já não permitem
                return erro_de_recusa(request, ficheiro_id, recusa)
            mensagem, detalhes, estado = recusa.motivo, recusa.detalhes, 422
        else:
            mensagem, detalhes, estado = None, (), 200
        vista = await asyncio.to_thread(gravacao.calcular, config, fabrica, ficheiro_id, versao_base, entradas)
        if isinstance(vista, Recusa):
            return erro_de_recusa(request, ficheiro_id, vista)
        return pagina_do_formulario(request, _contexto_da_pagina(vista, justificacao, mensagem, detalhes), estado)

    @app.post("/ficheiros/{ficheiro_id}/formulario/calcular")
    async def calcular_formulario(request: Request, ficheiro_id: int):
        if not 1 <= ficheiro_id <= id_maximo:
            return JSONResponse({"erro": f"Não existe o ficheiro {ficheiro_id}.", "detalhes": []}, 404)
        try:
            try:
                dados = await request.json()
            except ValueError:
                raise PedidoInvalido("O corpo do pedido não é JSON.") from None
            versao_base, entradas = _ler_json_de_calculo(dados)
        except PedidoInvalido as erro:
            return JSONResponse({"erro": str(erro), "detalhes": []}, 422)
        vista = await asyncio.to_thread(gravacao.calcular, config, fabrica, ficheiro_id, versao_base, entradas)
        if isinstance(vista, Recusa):
            return JSONResponse({"erro": vista.motivo, "detalhes": list(vista.detalhes)}, vista.codigo_http)
        resposta = _json_da_vista(vista)
        contexto = _contexto_da_pagina(vista, "", None, ())
        resposta["html_regras"] = fragmento("formulario_regras.html", contexto)
        resposta["html_diferencas"] = fragmento("formulario_diferencas.html", contexto)
        return JSONResponse(resposta)
