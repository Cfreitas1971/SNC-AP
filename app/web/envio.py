"""Rotas do envio (Fase 5; `docs/planos/F5_plano.md` 5.4). Lote 3: a preparação para envio (T5.7). Lote 4: a fila, a
página de confirmação e a submissão (T5.4). Lote 5: o detalhe de um envio, «Verificar agora» e a consulta em segundo
plano (T5.5; F5-T10).

Todas as rotas que mudam estado são `POST` e ficam protegidas pelo middleware de `criar_app` (F4a-T13), sem
verificação própria. O corpo lê-se com `parse_qs` (F4a-T11).
"""
from __future__ import annotations

import asyncio
import logging
import re
from datetime import date
from typing import Callable
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.modelos import ERRO_SUBMISSAO, FALHA_COMUNICACAO, RELATORIO_POR_LER, Envio, Ficheiro, Versao, agora
from app.envio.certificado import DIAS_AVISO_EXPIRACAO, estado, ler_certificados, resumo
from app.envio.cliente import criar_cliente
from app.envio.contrato import ler_relatorio
from app.envio.fila import montar_fila
from app.envio.servico import (
    AVISO_FALHA_COMUNICACAO,
    CICLO_CONSULTA_S,
    ErroEnvio,
    confirmacao,
    consultar_envio,
    consultar_pendentes,
    envios_a_consultar,
    motivo_sem_consulta,
    submeter_envio,
)
from app.envio.validados import ConfirmacaoNecessaria, ErroPreparacao, preparar
from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS

log = logging.getLogger(__name__)

MAXIMO_DE_BYTES = 10_000  # o corpo dos pedidos de preparação e de envio: poucos campos curtos
_SHA256 = re.compile(r"[0-9a-f]{64}")


class PedidoInvalido(ValueError):
    """Um pedido de preparação que não se pode interpretar (422); a mensagem é para a equipa."""


def _campos(corpo: bytes) -> dict[str, str]:
    """Os campos de um corpo `application/x-www-form-urlencoded`, cada um uma só vez."""
    if len(corpo) > MAXIMO_DE_BYTES:
        raise PedidoInvalido("O pedido é demasiado grande.")
    try:
        campos = parse_qs(corpo.decode("utf-8"), keep_blank_values=True, strict_parsing=bool(corpo), max_num_fields=10)
    except (UnicodeDecodeError, ValueError):
        raise PedidoInvalido("O pedido não está bem formado.") from None
    for nome, valores in campos.items():
        if len(valores) != 1:
            raise PedidoInvalido(f"O campo «{nome}» vem repetido.")
    return {nome: valores[0] for nome, valores in campos.items()}


def _versao_id(um: dict[str, str], id_maximo: int, acao: str) -> int:
    texto = um.get("versao_id", "")
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 10) or not 1 <= int(texto) <= id_maximo:
        raise PedidoInvalido(f"Falta a versão a {acao} (versao_id) ou não é um número válido.")
    return int(texto)


def _ler_corpo_da_preparacao(corpo: bytes, id_maximo: int) -> tuple[int, str | None]:
    """(versão vista, SHA-256 confirmado para substituir ou None) de um corpo `application/x-www-form-urlencoded`."""
    um = _campos(corpo)
    versao_id = _versao_id(um, id_maximo, "preparar")
    substituir = um.get("substituir", "")
    if substituir not in ("", "sim"):
        raise PedidoInvalido("O campo «substituir» só pode ser «sim».")
    if not substituir:
        return versao_id, None
    sha = um.get("sha256_existente", "")
    if not _SHA256.fullmatch(sha):
        raise PedidoInvalido("Para substituir, falta o SHA-256 do ficheiro de validados (sha256_existente).")
    return versao_id, sha


def _ler_corpo_do_envio(corpo: bytes, id_maximo: int) -> tuple[int, str, int, bool]:
    """(versão confirmada, SHA-256 confirmado, última tentativa mostrada, se veio `confirmo=sim`) do formulário de
    confirmação (F5-T11; E-185)."""
    um = _campos(corpo)
    versao_id = _versao_id(um, id_maximo, "enviar")
    sha = um.get("sha256", "")
    if not _SHA256.fullmatch(sha):
        raise PedidoInvalido("Falta o SHA-256 da versão a enviar (sha256) ou não é válido.")
    texto = um.get("ultima_tentativa", "")
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 10) or not 0 <= int(texto) <= id_maximo:
        raise PedidoInvalido(
            "Falta a última tentativa mostrada na confirmação (ultima_tentativa) ou não é um número válido."
        )
    return versao_id, sha, int(texto), um.get("confirmo") == "sim"


def registar_rotas(
    app: FastAPI,
    config,
    fabrica,
    pagina: Callable[..., HTMLResponse],
    pagina_de_erro: Callable[..., HTMLResponse],
    id_maximo: int,
) -> None:
    """Regista as rotas do envio na aplicação, com a mesma `config` e a mesma fábrica. O cliente do webservice
    cria-se a cada envio por `app.state.criar_cliente_envio` (os testes substituem-no por um com o simulador)."""
    app.state.criar_cliente_envio = lambda: criar_cliente(config)
    _registar_certificado(config)

    @app.post("/ficheiros/{ficheiro_id}/preparar", response_class=HTMLResponse)
    async def preparar_ficheiro(request: Request, ficheiro_id: int):
        """T5.7: "Preparar para envio"; com `substituir=sim&sha256_existente=…` substitui o ficheiro de validados."""
        if not 1 <= ficheiro_id <= id_maximo:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        try:
            versao_id, substituir = _ler_corpo_da_preparacao(await request.body(), id_maximo)
        except PedidoInvalido as erro:
            return pagina_de_erro(request, 422, "Pedido inválido", str(erro))
        try:
            resultado = await asyncio.to_thread(
                preparar, config, fabrica, ficheiro_id, None, substituir, versao_id
            )
        except ErroPreparacao as erro:
            if erro.codigo_http == 404:
                return pagina_de_erro(request, 404, "Ficheiro não encontrado", erro.mensagem)
            return pagina_de_erro(
                request, erro.codigo_http, "Não foi possível preparar o ficheiro", erro.mensagem,
                ligacao=(f"/ficheiros/{ficheiro_id}", "Ver o ficheiro"),
            )
        if isinstance(resultado, ConfirmacaoNecessaria):
            return pagina(request, "preparar_substituir.html", {"c": resultado}, 409)
        return RedirectResponse(f"/ficheiros/{ficheiro_id}", status_code=303)

    @app.get("/envio", response_class=HTMLResponse)
    def fila(request: Request):
        """T5.4: a fila (F5-T13), os envios em curso e os últimos envios."""
        vista = montar_fila(config, fabrica, date.today())
        return pagina(
            request, "envio_fila.html",
            {"vista": vista, "aviso_falha": AVISO_FALHA_COMUNICACAO, "certificado": _vista_certificado(config, agora())},
        )

    @app.get("/ficheiros/{ficheiro_id}/enviar", response_class=HTMLResponse)
    def confirmar_envio(request: Request, ficheiro_id: int):
        """F5-T11: a página de confirmação; não envia nada."""
        if not 1 <= ficheiro_id <= id_maximo:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        try:
            vista = confirmacao(config, fabrica, ficheiro_id, date.today())
        except ErroEnvio as erro:
            return _erro_de_envio(request, ficheiro_id, erro)
        return pagina(request, "envio_confirmar.html", {"c": vista})

    @app.post("/ficheiros/{ficheiro_id}/enviar", response_class=HTMLResponse)
    async def enviar_ficheiro(request: Request, ficheiro_id: int):
        """F5-T8, F5-T9, F5-T11: submete a versão confirmada; só com `confirmo=sim`, a versão e o SHA-256 da página."""
        if not 1 <= ficheiro_id <= id_maximo:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        try:
            versao_id, sha, ultima_tentativa, confirmado = _ler_corpo_do_envio(await request.body(), id_maximo)
        except PedidoInvalido as erro:
            return pagina_de_erro(request, 422, "Pedido inválido", str(erro))
        if not confirmado:
            return _erro_de_envio(
                request,
                ficheiro_id,
                ErroEnvio("Falta a confirmação: marque «Confirmo o envio» na página de confirmação. Nada foi enviado."),
            )
        cliente = request.app.state.criar_cliente_envio()
        try:
            resultado = await asyncio.to_thread(
                submeter_envio, config, fabrica, cliente, ficheiro_id, versao_id, sha, None,
                ultima_tentativa=ultima_tentativa,
            )
        except ErroEnvio as erro:
            return _erro_de_envio(request, ficheiro_id, erro)
        except Exception:  # E-184: depois do pedido não se sabe se a chamada se fez; nunca dizer «nada foi enviado»
            log.exception("Erro interno no envio do ficheiro %s", ficheiro_id)
            return pagina_de_erro(
                request, 500, "Erro interno durante o envio",
                "Ocorreu um erro interno na aplicação durante o envio; o pormenor ficou no registo (log) do servidor. "
                f"Não se sabe se o ficheiro chegou ao S3CP: {AVISO_FALHA_COMUNICACAO}.",
                ligacao=(f"/ficheiros/{ficheiro_id}", "Ver o ficheiro"),
            )
        finally:
            cliente.fechar()
        if not resultado.resposta_gravada:  # E-184: a página é o único sítio garantido do identificador
            detalhes = [f"Envio {resultado.envio_id}; estado devolvido: {resultado.estado}."]
            if resultado.identificador:
                detalhes.append(f"Identificador devolvido pelo S3CP: {resultado.identificador}")
            if resultado.mensagem:
                detalhes.append(f"Mensagem: {resultado.mensagem}")
            detalhes.append(
                "A linha de auditoria do envio guardou estes dados." if resultado.auditoria_gravada
                else "A linha de auditoria do envio também não se gravou: estes dados estão só nesta página e no "
                "registo (log) do servidor."
            )
            return pagina_de_erro(
                request, 500, "A resposta do S3CP não ficou gravada",
                f"O pedido chegou ao fim, mas a base de dados não gravou a resposta: anote o que está abaixo. O envio "
                f"{resultado.envio_id} ficou no estado A_SUBMETER e, enquanto lá estiver, esta versão não se volta a "
                f"enviar neste modo. {AVISO_FALHA_COMUNICACAO[0].upper()}{AVISO_FALHA_COMUNICACAO[1:]}.",
                detalhes=tuple(detalhes), ligacao=("/envio", "Ver a fila de envio"),
            )
        destino = f"/envios/{resultado.envio_id}"  # I-114: o detalhe do envio (lote 5)
        if not resultado.auditoria_gravada:
            destino += "?auditoria=falhou"
        return RedirectResponse(destino, status_code=303)

    @app.get("/envios/{envio_id}", response_class=HTMLResponse)
    def detalhe_envio(request: Request, envio_id: int, auditoria: str = ""):
        """T5.5: parâmetros, estado, `EstadoDoFicheiro`, mensagens, relatório por regra e o relatório guardado."""
        if not 1 <= envio_id <= id_maximo:
            return pagina_de_erro(request, 404, "Envio não encontrado", f"Não existe o envio {envio_id}.")
        vista = _vista_detalhe(fabrica, config.modo_envio, envio_id)
        if vista is None:
            return pagina_de_erro(request, 404, "Envio não encontrado", f"Não existe o envio {envio_id}.")
        contexto = {**vista, "auditoria_falhou": auditoria == "falhou", "aviso_falha": AVISO_FALHA_COMUNICACAO}
        return pagina(request, "envio_detalhe.html", contexto)

    @app.post("/envios/{envio_id}/verificar", response_class=HTMLResponse)
    async def verificar_envio(request: Request, envio_id: int):
        """F5-T10, «Verificar agora»: consulta já o relatório e volta ao detalhe (303). Num envio já final não
        consulta; num envio de outro modo recusa (409). Nunca submete."""
        if not 1 <= envio_id <= id_maximo:
            return pagina_de_erro(request, 404, "Envio não encontrado", f"Não existe o envio {envio_id}.")
        with fabrica() as sessao:
            envio = sessao.get(Envio, envio_id)
            if envio is None:
                return pagina_de_erro(request, 404, "Envio não encontrado", f"Não existe o envio {envio_id}.")
            motivo, outro_modo = motivo_sem_consulta(envio, config.modo_envio), envio.modo != config.modo_envio
        if outro_modo:
            return pagina_de_erro(
                request, 409, "Não foi possível consultar o envio", f"{motivo} Nada foi consultado.",
                ligacao=(f"/envios/{envio_id}", "Ver o envio"),
            )
        if motivo is None:
            cliente = request.app.state.criar_cliente_envio()
            try:
                await asyncio.to_thread(consultar_envio, config, fabrica, cliente, envio_id, agora())
            except ErroEnvio as erro:
                return pagina_de_erro(
                    request, erro.codigo_http, "Não foi possível consultar o envio", erro.mensagem,
                    ligacao=(f"/envios/{envio_id}", "Ver o envio"),
                )
            finally:
                cliente.fechar()
        return RedirectResponse(f"/envios/{envio_id}", status_code=303)

    def _erro_de_envio(request: Request, ficheiro_id: int, erro: ErroEnvio) -> HTMLResponse:
        if erro.codigo_http == 404:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", erro.mensagem)
        return pagina_de_erro(
            request, erro.codigo_http, "Não foi possível enviar o ficheiro", erro.mensagem,
            ligacao=(f"/ficheiros/{ficheiro_id}", "Ver o ficheiro"),
        )


def _vista_certificado(config, momento) -> dict | None:
    """O cartão do certificado na página `/envio` (F5-T17): só no `pre_producao`. O ficheiro lê-se a cada pedido
    (uma substituição vale sem reiniciar); um ficheiro ilegível não impede a página de abrir. Nunca leva o caminho."""
    if config.modo_envio != "pre_producao":
        return None
    vista = {"configurado": config.s3cp_ca is not None, "linhas": [], "resumo": None, "erro_leitura": False}
    if config.s3cp_ca is None:
        return vista
    try:
        infos = ler_certificados(config.s3cp_ca)
    except (OSError, ValueError):
        vista["erro_leitura"] = True
        return vista
    vista["linhas"] = [
        {
            "sha256": i.sha256,
            "valido_de": i.valido_de,
            "valido_ate": i.valido_ate,
            "estado": estado(i, momento),
            "dias": (i.valido_ate - momento).days,
        }
        for i in infos
    ]
    vista["resumo"] = resumo(infos, momento)
    return vista


def _registar_certificado(config) -> None:
    """Ao arrancar, no `pre_producao` com `SNCAP_S3CP_CA`: a impressão e o fim de cada certificado no registo, e um
    aviso se nenhum está válido ou se todos os válidos estão a expirar (F5-T17). Nunca impede o arranque."""
    if config.modo_envio != "pre_producao" or config.s3cp_ca is None:
        return
    momento = agora()
    try:
        infos = ler_certificados(config.s3cp_ca)
    except (OSError, ValueError):
        log.warning("Não foi possível ler o ficheiro de SNCAP_S3CP_CA: confira o caminho e o conteúdo.")
        return
    for i in infos:
        log.info(
            "Certificado de SNCAP_S3CP_CA: SHA-256 %s, válido até %s (UTC)",
            i.sha256, i.valido_ate.strftime("%Y-%m-%d %H:%M:%S"),
        )
    situacao = resumo(infos, momento)
    if situacao == "sem_valido":
        log.warning("nenhum certificado de SNCAP_S3CP_CA está válido")
    elif situacao == "a_expirar":
        log.warning("os certificados válidos de SNCAP_S3CP_CA expiram em menos de %d dias", DIAS_AVISO_EXPIRACAO)


def _vista_detalhe(fabrica, modo: str, envio_id: int) -> dict | None:
    """O que a página do detalhe mostra; `None` se o envio não existe."""
    with fabrica() as sessao:
        envio = sessao.get(Envio, envio_id)
        if envio is None:
            return None
        ficheiro = sessao.get(Ficheiro, envio.ficheiro_id)
        versao = sessao.get(Versao, envio.versao_id)
        relatorio = ler_relatorio(envio.relatorio_xml.encode("utf-8")) if envio.relatorio_xml else None
        perfil = PERFIS.get(ficheiro.perfil or "")
        catalogo = carregar_catalogo(perfil) if perfil is not None else None
        registos = [
            {
                "registo": r,
                # NumeroDaRegra com ligação ao catálogo do perfil quando o código lá existe (plano 9.3)
                "ligacao": (
                    f"/catalogo?perfil={perfil.codigo}#catalogo-{r.numero_da_regra}"
                    if catalogo is not None and r.numero_da_regra in catalogo.por_codigo
                    else None
                ),
            }
            for r in (relatorio.registos if relatorio is not None else ())
        ]
        motivo = motivo_sem_consulta(envio, modo)
        return {
            "envio": envio,
            "ficheiro": ficheiro,
            "versao": versao,
            "modo_atual": modo,
            "relatorio": relatorio,
            "registos": registos,
            "pode_verificar": motivo is None,
            "outro_modo": envio.modo != modo,
            "motivo_sem_consulta": motivo,
            "erro_submissao": ERRO_SUBMISSAO,
            "falha_comunicacao": FALHA_COMUNICACAO,
            "relatorio_por_ler": RELATORIO_POR_LER,
        }


def _consultar_pendentes_agora(app: FastAPI) -> None:
    """Uma passagem da consulta em segundo plano: só cria o cliente se houver envios a consultar."""
    config, fabrica = app.state.config, app.state.fabrica
    momento = agora()
    if not envios_a_consultar(config, fabrica, momento):
        return
    cliente = app.state.criar_cliente_envio()
    try:
        consultar_pendentes(config, fabrica, cliente, momento)
    finally:
        cliente.fechar()


async def ciclo_consulta(app: FastAPI) -> None:
    """F5-T10: a consulta em segundo plano, ao arrancar e depois a cada `CICLO_CONSULTA_S` segundos. Nunca submete."""
    while True:
        try:
            await asyncio.to_thread(_consultar_pendentes_agora, app)
        except Exception:  # a consulta periódica não pode parar por um erro
            log.exception("Falha na consulta periódica dos envios")
        await asyncio.sleep(CICLO_CONSULTA_S)
