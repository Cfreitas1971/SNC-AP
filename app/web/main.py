"""Interface mínima (T1.9; Fase 2): lista de ficheiros, relatório de validação, leitura da entrada, página do
catálogo de regras (T2.7) e revalidação a pedido (F2-T8).

Sem aplicação criada ao importar o módulo: `criar_app` monta tudo. O modo de envio vem da configuração
(`simulado` ou `pre_producao`, F5-T1) e aparece em todas as páginas.
"""
from __future__ import annotations

import asyncio
import logging
from collections import Counter
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from starlette.exceptions import HTTPException as HTTPExceptionStarlette
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.core.auditoria import autor_atual
from app.core.config import Config, carregar_config
from app.core.modelos import (
    COM_AVISOS,
    COM_ERROS,
    ESTADOS_REVALIDAVEIS,
    PRONTO,
    RECEBIDO,
    VALIDO,
    Alteracao,
    Envio,
    Ficheiro,
    ResultadoRegra,
    ResultadoValidacao,
    Versao,
    criar_motor,
    fabrica_sessoes,
)
from app.normas.catalogo import IMPLEMENTACOES, NIVEIS, Catalogo, Regra, carregar_catalogo, motivo_nao_verificada
from app.normas.perfis import PERFIS, TIPOS
from app.rececao.leitura import ErroRevalidacao, ler_entrada, revalidar
from app.envio.servico import fechar_submissoes_interrompidas
from app.envio.validados import PERIODOS_TDC, pode_preparar
from app.web import envio as rotas_envio
from app.web.correcao import pode_corrigir, registar_rotas
from app.web.origem import MENSAGEM_PEDIDO_DE_OUTRO_SITIO, motivo_de_recusa
from app.validacao.niveis import TEXTO_ESTRUTURA_VALIDA

log = logging.getLogger(__name__)

PASTA_WEB = Path(__file__).resolve().parent

# Maior valor de uma coluna Integer em PostgreSQL (no SQLite vai até 2**63 - 1): um id fora de
# 1..ID_MAXIMO não existe e não chega à base (E-063).
ID_MAXIMO = 2**31 - 1

_CLASSE_SELO = {RECEBIDO: "neutro", COM_ERROS: "erro", COM_AVISOS: "parcial", VALIDO: "ok"}

# Resultados das regras pela ordem em que o relatório os mostra (PLANO 5.8): título e se mostra o motivo.
_GRUPOS_REGRAS = (
    ("erro", "Com erro", False),
    ("aviso", "Com aviso", False),
    ("passou_parcial", "Passou, em parte (a parte restante não é verificada)", True),
    ("nao_verificada", "Não verificada pela aplicação", True),
    ("passou", "Passou", False),
    ("nao_aplicavel", "Não aplicável a este ficheiro", True),
)


# Título da coluna do motivo: nos grupos onde só aparecem regras parciais é a parte não verificada (E-098)
_TITULO_COLUNA_MOTIVO = {
    chave: "Parte não verificada pela aplicação" for chave in ("erro", "aviso", "passou_parcial")
}


def _e_da_aplicacao(codigo: str) -> bool:
    """As verificações da aplicação (`APP-…`) não são regras da norma: ficam fora do cartão e das contagens das
    regras (F1-D5; F2-T9; E-092)."""
    return codigo.startswith("APP-")


def _vista_verificacoes_app(resultados: list[ResultadoRegra], ocorrencias: list[ResultadoValidacao]) -> list[dict]:
    """O bloco "Verificações da aplicação": uma linha por verificação, com o resultado, o motivo e as ocorrências."""
    titulos = {chave: titulo for chave, titulo, _ in _GRUPOS_REGRAS}
    n_ocorrencias = Counter(o.codigo for o in ocorrencias)
    return [
        {
            "codigo": r.codigo,
            "resultado": titulos.get(r.resultado, r.resultado),
            "motivo": r.motivo or "",
            "ocorrencias": n_ocorrencias.get(r.codigo, 0),
        }
        for r in resultados
        if _e_da_aplicacao(r.codigo)
    ]


def _vista_regras(ficheiro: Ficheiro, resultados: list[ResultadoRegra], ocorrencias: list[ResultadoValidacao]) -> dict:
    """O cartão "Regras de conteúdo (nível 3)": contagens e uma tabela por resultado (PLANO 5.8). Só as regras do
    catálogo: as linhas `APP-` têm o seu bloco."""
    resultados = [r for r in resultados if not _e_da_aplicacao(r.codigo)]
    perfil = PERFIS.get(ficheiro.perfil or "")
    catalogo = carregar_catalogo(perfil) if perfil is not None else None
    n_ocorrencias = Counter(o.codigo for o in ocorrencias)
    por_resultado: dict[str, list[dict]] = {chave: [] for chave, _, _ in _GRUPOS_REGRAS}
    provisorias = 0
    for r in resultados:
        regra = catalogo.por_codigo.get(r.codigo) if catalogo is not None else None
        descricao, e_resumo = "", False
        if regra is not None:
            if regra.descricao_transcrita and regra.descricao.strip():
                descricao = regra.descricao
            else:
                descricao, e_resumo = regra.resumo, True
                provisorias += 1
        por_resultado[r.resultado].append(
            {
                "codigo": r.codigo,
                "descricao": descricao,
                "e_resumo": e_resumo,
                "motivo": r.motivo or "",
                "ocorrencias": n_ocorrencias.get(r.codigo, 0),
            }
        )
    n = {chave: len(linhas) for chave, linhas in por_resultado.items()}
    passou = n["passou"] + n["passou_parcial"]
    return {
        "catalogo": ficheiro.perfil,
        "versao_catalogo": resultados[0].catalogo[:12],
        "verificadas": passou + n["erro"] + n["aviso"],
        "passou": passou,
        "com_erro": n["erro"],
        "com_aviso": n["aviso"],
        "nao_verificadas": n["nao_verificada"],
        "nao_aplicaveis": n["nao_aplicavel"],
        "provisorias": provisorias,
        "grupos": [
            (
                titulo,
                por_resultado[chave],
                # E-098: numa regra parcial que falha, a parte não verificada também se mostra
                mostra_motivo or (chave in ("erro", "aviso") and any(l["motivo"] for l in por_resultado[chave])),
                chave,
                _TITULO_COLUNA_MOTIVO.get(chave, "Motivo"),
            )
            for chave, titulo, mostra_motivo in _GRUPOS_REGRAS
            if por_resultado[chave]
        ],
    }


# Legendas da página do catálogo (T2.7)
_IMPLEMENTACAO = {
    "nao": "não implementada",
    "nivel_1": "nível 1 (nomenclatura e cabeçalho)",
    "nivel_2": "nível 2 (XSD)",
    "nivel_3": "nível 3 (regras de conteúdo)",
}
_FICHEIRO_VG = "todos"  # as VG valem para todos os tipos de ficheiro


def _descrever_tipo(regra: Regra) -> str:
    """O tipo de mensagem como o catálogo o guarda: esquema, valor e origem."""
    tm = regra.tipo_mensagem
    if tm.esquema == "fixo":
        texto = f"fixo: {tm.valor}"
    elif tm.esquema == "trimestral":
        texto = "trimestral: erro em 003, 006, 009, 012 e 014; aviso nos outros períodos"
    elif tm.esquema == "dois_primeiros_meses":
        texto = "aviso nos períodos 001 e 002; erro nos outros"
    elif tm.esquema == "datado":
        texto = "datado: " + "; ".join(f"{valor} desde {ano}/{periodo}" for (ano, periodo), valor in tm.datas)
    elif tm.esquema == "em_branco":
        texto = "em branco no documento"
    elif tm.esquema == "NA":
        texto = "sem tipo (não aplicável)"
    else:
        texto = "por definir"
    return f"{texto} (origem: {tm.origem})"


def _linha_do_catalogo(regra: Regra) -> dict:
    if regra.descricao_transcrita and regra.descricao.strip():
        descricao, e_resumo = regra.descricao, False
    else:
        descricao, e_resumo = regra.resumo, True
    motivo = motivo_nao_verificada(regra) if regra.implementacao == "nao" else ""
    if regra.parte_nao_verificada:
        motivo = f"Parte não verificada: {regra.parte_nao_verificada}"
    return {
        "codigo": regra.codigo,
        "ficheiro": "VG" if regra.ficheiro == _FICHEIRO_VG else regra.ficheiro,
        "pagina": regra.pagina,
        "descricao": descricao,
        "e_resumo": e_resumo,
        "estado": regra.estado_literal or regra.estado,
        "tipo": _descrever_tipo(regra),
        "nivel": regra.nivel + (f" (+ {regra.nivel_secundario})" if regra.nivel_secundario else ""),
        "implementacao": _IMPLEMENTACAO[regra.implementacao],
        "motivo": motivo or "",
        "notas": regra.notas,
    }


def _vista_catalogo(catalogo: Catalogo, ficheiro: str, nivel: str, implementacao: str) -> dict:
    regras = [
        r for r in catalogo.regras
        if (not ficheiro or r.ficheiro == ficheiro)
        and (not nivel or r.nivel == nivel)
        and (not implementacao or r.implementacao == implementacao)
    ]
    return {"linhas": [_linha_do_catalogo(r) for r in regras], "total": len(catalogo.regras)}


ANFITRIOES_LOCAIS = ("127.0.0.1", "localhost")


def anfitrioes_aceites(config: Config) -> list[str]:
    """Os nomes aceites no `Host` (lote 7 da Fase 5; P-52): 127.0.0.1, localhost e o `SNCAP_ANFITRIAO`."""
    return list(dict.fromkeys((*ANFITRIOES_LOCAIS, config.anfitriao)))


def _data_local(valor: datetime | None) -> str:
    if valor is None:
        return ""
    return valor.astimezone().strftime("%Y-%m-%d %H:%M")


async def _ciclo_leitura(app: FastAPI) -> None:
    config: Config = app.state.config
    while True:
        try:
            app.state.ultima_leitura = await asyncio.to_thread(ler_entrada, config, app.state.fabrica)
        except Exception:  # a leitura periódica não pode parar por um erro
            log.exception("Falha na leitura periódica da pasta de entrada")
        await asyncio.sleep(config.intervalo_leitura_s)


def criar_app(config: Config | None = None) -> FastAPI:
    config = config or carregar_config()
    fabrica = fabrica_sessoes(criar_motor(config.base_dados))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:  # F5-T9: um envio que ficou A_SUBMETER passa a FALHA_COMUNICACAO; nada se submete
            await asyncio.to_thread(fechar_submissoes_interrompidas, app.state.fabrica)
        except Exception:
            log.exception("Falha ao fechar os envios que ficaram a meio da submissão")
        tarefas = [asyncio.create_task(rotas_envio.ciclo_consulta(app))]  # F5-T10
        if config.intervalo_leitura_s > 0:
            tarefas.append(asyncio.create_task(_ciclo_leitura(app)))
        try:
            yield
        finally:
            for tarefa in tarefas:
                tarefa.cancel()
                try:
                    await tarefa
                except asyncio.CancelledError:
                    pass

    app = FastAPI(title="SNC-AP Report", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.config = config
    app.state.fabrica = fabrica
    app.state.ultima_leitura = None
    app.mount("/static", StaticFiles(directory=PASTA_WEB / "static"), name="static")

    templates = Jinja2Templates(directory=str(PASTA_WEB / "templates"))
    templates.env.filters["data_local"] = _data_local

    def pagina(
        request: Request, nome: str, contexto: dict, estado: int = 200, cabecalhos: dict | None = None
    ) -> HTMLResponse:
        contexto = {
            **contexto,
            "autor": autor_atual(),
            "modo_envio": config.modo_envio,
            "classe_selo": _CLASSE_SELO.get,
        }
        return templates.TemplateResponse(request, nome, contexto, status_code=estado, headers=cabecalhos)

    def pagina_de_erro(
        request: Request, estado: int, titulo: str, mensagem: str, cabecalhos: dict | None = None,
        detalhes: tuple[str, ...] = (), ligacao: tuple[str, str] | None = None,
    ) -> HTMLResponse:
        contexto = {"titulo": titulo, "mensagem": mensagem, "detalhes": list(detalhes), "ligacao": ligacao}
        return pagina(request, "erro.html", contexto, estado, cabecalhos)

    # E-131 (F4a-T13): um só ponto de verificação para todos os pedidos que mudam estado, antes de qualquer rota
    # (o corpo nem se lê). Uma rota `POST` nova fica protegida sem código próprio.
    @app.middleware("http")
    async def recusar_pedidos_de_outros_sitios(request: Request, seguinte):
        motivo = motivo_de_recusa(request.method, request.headers, request.url.scheme)
        if motivo is not None:
            log.warning("Pedido %s %s recusado (de outro sítio): %s", request.method, request.url.path, motivo)
            return pagina_de_erro(request, 403, "Pedido recusado", MENSAGEM_PEDIDO_DE_OUTRO_SITIO)
        return await seguinte(request)

    # Lote 7 da Fase 5 (E-131 1.11; P-52): contra a religação de DNS, só se responde a pedidos cujo `Host` seja
    # 127.0.0.1, localhost ou o anfitrião configurado; os outros recebem 400 antes de qualquer rota. Acrescentado
    # depois do middleware de cima, fica por fora dele e corre primeiro.
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=anfitrioes_aceites(config))

    # E-049: as respostas de erro são páginas em português, com o cabeçalho de todas as páginas.
    @app.exception_handler(HTTPExceptionStarlette)
    async def tratar_http(request: Request, exc: HTTPExceptionStarlette):
        if exc.status_code == 404:
            titulo = "Página não encontrada"
            mensagem = f"A página pedida não existe: {request.url.path}."
        elif exc.status_code == 405:
            titulo = "Pedido não permitido"
            mensagem = (
                f"Esta página não aceita pedidos {request.method}. "
                "Para ler a pasta de entrada, use o botão na lista de ficheiros."
            )
        else:
            titulo = "Pedido não atendido"
            mensagem = f"O pedido não pôde ser atendido (código {exc.status_code})."
        return pagina_de_erro(request, exc.status_code, titulo, mensagem, dict(exc.headers or {}) or None)

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(request: Request, exc: RequestValidationError):
        nomes = []
        for erro in exc.errors():
            nome = str(erro["loc"][-1]) if erro.get("loc") else "?"
            if nome not in nomes:
                nomes.append(nome)
        return pagina_de_erro(
            request, 422, "Pedido inválido", f"O pedido tem um valor inválido em: {', '.join(nomes)}."
        )

    @app.exception_handler(Exception)
    async def tratar_excecao(request: Request, exc: Exception):
        log.exception("Erro interno ao tratar %s %s", request.method, request.url.path, exc_info=exc)
        return pagina_de_erro(
            request,
            500,
            "Erro interno",
            "Ocorreu um erro interno na aplicação. O pormenor ficou no registo (log) do servidor; "
            "nada foi enviado ao S3CP.",
        )

    @app.get("/", response_class=HTMLResponse)
    def lista(request: Request):
        with fabrica() as sessao:
            ficheiros = sessao.scalars(
                select(Ficheiro).order_by(Ficheiro.ano.desc(), Ficheiro.periodo.desc(), Ficheiro.tipo)
            ).all()
            linhas = []
            for f in ficheiros:
                ultima = f.versoes[-1] if f.versoes else None
                n_regras = n_nao_verificadas = 0
                if ultima is not None:
                    n_regras = sessao.scalar(
                        select(func.count()).select_from(ResultadoRegra).where(ResultadoRegra.versao_id == ultima.id)
                    )
                    n_nao_verificadas = sessao.scalar(
                        select(func.count())
                        .select_from(ResultadoRegra)
                        .where(
                            ResultadoRegra.versao_id == ultima.id,
                            ResultadoRegra.resultado == "nao_verificada",
                            ~ResultadoRegra.codigo.startswith("APP-"),
                        )
                    )
                linhas.append(
                    {
                        "id": f.id,
                        "nome": ultima.nome if ultima else "",
                        "tipo": f.tipo,
                        "ano": f.ano,
                        "periodo": f.periodo,
                        "periodicidade": f.periodicidade,
                        "perfil": f.perfil or "",
                        "estado": f.estado,
                        "n_versoes": len(f.versoes),
                        "nao_verificadas": n_nao_verificadas if n_regras else None,
                        "recebida_em": ultima.recebida_em if ultima else None,
                    }
                )
        return pagina(request, "lista.html", {"linhas": linhas, "leitura": request.app.state.ultima_leitura})

    @app.post("/ler-entrada")
    async def ler_agora(request: Request):
        request.app.state.ultima_leitura = await asyncio.to_thread(ler_entrada, config, fabrica)
        return RedirectResponse("/", status_code=303)

    @app.get("/ficheiros/{ficheiro_id}", response_class=HTMLResponse)
    def relatorio(request: Request, ficheiro_id: int, versao: int | None = None):
        if not 1 <= ficheiro_id <= ID_MAXIMO:
            return pagina(
                request, "relatorio.html", {"ficheiro": None, "mensagem": f"Não existe o ficheiro {ficheiro_id}."}, 404
            )
        with fabrica() as sessao:
            ficheiro = sessao.get(Ficheiro, ficheiro_id)
            escolhida = None
            if ficheiro is not None:
                escolhida = (
                    ficheiro.versoes[-1]
                    if versao is None and ficheiro.versoes
                    else next((v for v in ficheiro.versoes if v.numero == versao), None)
                )
            if ficheiro is None or escolhida is None:
                mensagem = (
                    f"Não existe o ficheiro {ficheiro_id}."
                    if ficheiro is None
                    else f"O ficheiro {ficheiro_id} não tem a versão {versao}."
                )
                return pagina(request, "relatorio.html", {"ficheiro": None, "mensagem": mensagem}, 404)
            ocorrencias = sessao.scalars(
                select(ResultadoValidacao)
                .where(ResultadoValidacao.versao_id == escolhida.id)
                .order_by(ResultadoValidacao.id)
            ).all()
            resultados = sessao.scalars(
                select(ResultadoRegra).where(ResultadoRegra.versao_id == escolhida.id).order_by(ResultadoRegra.id)
            ).all()
            da_aplicacao = [o for o in ocorrencias if o.nivel == 3 and o.codigo.startswith("APP-")]
            alteracoes: list[Alteracao] = []
            versao_de_partida = None
            if escolhida.origem == "CORRECAO":
                alteracoes = list(
                    sessao.scalars(
                        select(Alteracao).where(Alteracao.versao_id == escolhida.id).order_by(Alteracao.id)
                    ).all()
                )
                if alteracoes:
                    versao_de_partida = sessao.get(Versao, alteracoes[0].versao_base_id)
            contexto = {
                "ficheiro": ficheiro,
                "versoes": list(ficheiro.versoes),
                "escolhida": escolhida,
                "e_a_ultima": escolhida.id == ficheiro.versoes[-1].id,
                "pode_revalidar": ficheiro.estado in ESTADOS_REVALIDAVEIS,
                "pode_corrigir": escolhida.id == ficheiro.versoes[-1].id and pode_corrigir(sessao, ficheiro),
                "pode_preparar": escolhida.id == ficheiro.versoes[-1].id and pode_preparar(ficheiro),
                "periodo_tdc": ficheiro.periodo in PERIODOS_TDC,
                # I-114 (lote 5): «Enviar…» abre a confirmação (GET, não envia nada) de um PRONTO, na última versão
                "pode_enviar": escolhida.id == ficheiro.versoes[-1].id
                and ficheiro.estado == PRONTO
                and ficheiro.periodo not in PERIODOS_TDC,
                "envios": list(
                    sessao.scalars(select(Envio).where(Envio.ficheiro_id == ficheiro.id).order_by(Envio.id.desc())).all()
                ),
                "versoes_por_id": {v.id: v.numero for v in ficheiro.versoes},
                "alteracoes": alteracoes,
                "versao_de_partida": versao_de_partida,
                "ocorrencias": [o for o in ocorrencias if o not in da_aplicacao],
                "ocorrencias_app": da_aplicacao,
                "sem_erros": not any(o.tipo == "erro" for o in ocorrencias),
                "texto_estrutura_valida": TEXTO_ESTRUTURA_VALIDA,
                "regras": _vista_regras(ficheiro, list(resultados), list(ocorrencias)) if resultados else None,
                "verificacoes_app": _vista_verificacoes_app(list(resultados), list(ocorrencias)),
            }
            return pagina(request, "relatorio.html", contexto)

    @app.get("/catalogo", response_class=HTMLResponse)
    def catalogo(
        request: Request, perfil: str = "NT2017", ficheiro: str = "", nivel: str = "", implementacao: str = ""
    ):
        """T2.7: o catálogo de regras do perfil, com filtros por formulário GET (sem JavaScript)."""
        escolhas = {
            "ficheiro": (ficheiro, (_FICHEIRO_VG, *TIPOS)),
            "nivel": (nivel, NIVEIS),
            "implementacao": (implementacao, IMPLEMENTACOES),
            "perfil": (perfil, tuple(PERFIS)),
        }
        for nome, (valor, validos) in escolhas.items():
            if valor and valor not in validos:
                return pagina_de_erro(
                    request, 422, "Filtro inválido", f"O valor «{valor}» não é válido no filtro «{nome}»."
                )
        contexto = {
            "perfil": perfil,
            "perfis": list(PERFIS),
            "ficheiro": ficheiro,
            "nivel": nivel,
            "implementacao": implementacao,
            "ficheiros": [(_FICHEIRO_VG, "VG (todos os ficheiros)"), *((t, t) for t in TIPOS)],
            "niveis": NIVEIS,
            "implementacoes": [(i, _IMPLEMENTACAO[i]) for i in IMPLEMENTACOES],
            "vista": None,
        }
        cat = carregar_catalogo(PERFIS[perfil])
        if cat is not None:
            contexto["vista"] = _vista_catalogo(cat, ficheiro, nivel, implementacao)
            contexto["sha256"] = cat.sha256[:12]
        return pagina(request, "catalogo.html", contexto)

    @app.post("/ficheiros/{ficheiro_id}/revalidar")
    def revalidar_ficheiro(request: Request, ficheiro_id: int):
        """F2-T8: revalida a última versão a partir do arquivo, com o catálogo de agora."""
        if not 1 <= ficheiro_id <= ID_MAXIMO:
            return pagina_de_erro(request, 404, "Ficheiro não encontrado", f"Não existe o ficheiro {ficheiro_id}.")
        try:
            revalidar(config, fabrica, ficheiro_id)
        except ErroRevalidacao as erro:
            titulo = "Ficheiro não encontrado" if erro.codigo_http == 404 else "Não foi possível revalidar"
            return pagina_de_erro(request, erro.codigo_http, titulo, erro.mensagem)
        return RedirectResponse(f"/ficheiros/{ficheiro_id}", status_code=303)

    registar_rotas(app, config, fabrica, templates, pagina, pagina_de_erro, _CLASSE_SELO.get, ID_MAXIMO)
    rotas_envio.registar_rotas(app, config, fabrica, pagina, pagina_de_erro, ID_MAXIMO)
    return app
