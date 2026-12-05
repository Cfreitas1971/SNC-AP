"""T1.9: interface mínima e arranque."""
from __future__ import annotations

import re
import sys
import threading
import time
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from starlette.routing import Route

from app.core.modelos import Envio, Ficheiro
from app.envio.cliente import ENDERECO_SIMULADOR, Cliente
from app.envio.simulador import Simulador
from app.web.main import criar_app
import construtores as construtor
from conftest import RAIZ, SINTETICOS, RelogioFalso, config_temporaria, copiar_sintetico

BA = "5034501892026001MBA.xml"
DTAS = "5034501892026001MDTAS.xml"
DTAS_VALIDO = construtor.nome_do_ficheiro("DTAS", "002")  # E-130: um DTAS que o formulário de correção abre
DTAS_PRONTO = construtor.nome_do_ficheiro("DTAS", "003")  # F5, lote 4: um DTAS PRONTO, que a confirmação de envio abre


def _entrada_de_teste(config):
    copiar_sintetico(BA, config.pasta_entrada)
    alvo = copiar_sintetico(DTAS, config.pasta_entrada)
    # erro de XSD no DTAS: rubrica fora da lista (registo 1)
    alvo.write_bytes(alvo.read_bytes().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>"))
    (config.pasta_entrada / "x_ant.xml").write_bytes(b"x")


def _ids(app):
    with app.state.fabrica() as sessao:
        return {f.tipo: f.id for f in sessao.scalars(select(Ficheiro)).all()}


@pytest.fixture
def app_e_cliente(tmp_path):
    config = config_temporaria(tmp_path)
    _entrada_de_teste(config)
    app = criar_app(config)
    with TestClient(app, follow_redirects=False) as cliente:
        yield app, cliente


# 1 e 2 ---------------------------------------------------------------------------------------

def test_ler_entrada_e_lista(app_e_cliente):
    app, cliente = app_e_cliente
    r = cliente.post("/ler-entrada")
    assert r.status_code == 303 and r.headers["location"] == "/"
    pagina = cliente.get("/")
    assert pagina.status_code == 200
    html = pagina.text
    assert BA in html and DTAS in html
    assert "x_ant.xml" in html and "sufixo _ant" in html
    assert "simulado" in html


def test_relatorios(app_e_cliente):
    app, cliente = app_e_cliente
    cliente.post("/ler-entrada")
    ids = _ids(app)
    dtas = cliente.get(f"/ficheiros/{ids['DTAS']}")
    assert dtas.status_code == 200
    assert "VG-000" in dtas.text and "ID_Registo=1" in dtas.text and "DTAS999" in dtas.text
    ba = cliente.get(f"/ficheiros/{ids['BA']}")
    assert ba.status_code == 200 and "Regras de conteúdo (nível 3)" in ba.text
    assert cliente.get("/ficheiros/99999").status_code == 404
    assert cliente.get(f"/ficheiros/{ids['BA']}?versao=7").status_code == 404


# 3 -------------------------------------------------------------------------------------------

def test_simulado_em_todas_as_paginas(app_e_cliente):
    app, cliente = app_e_cliente
    cliente.post("/ler-entrada")
    ids = _ids(app)
    for caminho, estado in [("/", 200), (f"/ficheiros/{ids['BA']}", 200), (f"/ficheiros/{ids['DTAS']}", 200),
                            ("/ficheiros/99999", 404)]:
        r = cliente.get(caminho)
        assert r.status_code == estado
        assert "Envio: simulado" in r.text, caminho


def test_404_em_portugues(app_e_cliente):
    _, cliente = app_e_cliente
    r = cliente.get("/ficheiros/99999")
    assert "Não existe o ficheiro 99999" in r.text


@pytest.mark.parametrize("identificador", [
    "0", "-1", "2147483648", "9223372036854775808", "-9223372036854775809", "99999999999999999999999999",
])
def test_id_fora_do_intervalo_da_404(tmp_path, identificador):
    """E-063: um id que a base não aceita é um ficheiro que não existe (404), nunca um 500."""
    config = config_temporaria(tmp_path)
    with TestClient(criar_app(config), raise_server_exceptions=False) as cliente:
        r = cliente.get(f"/ficheiros/{identificador}")
    assert r.status_code == 404
    assert "Não existe o ficheiro" in r.text and "Envio: simulado" in r.text
    assert "Erro interno" not in r.text


def test_todas_as_rotas_get_tem_simulado_e_nada_externo(app_e_cliente):
    """E-045: percorre as rotas da aplicação, não uma lista escrita à mão. E-130: uma rota que só serve certos
    ficheiros recebe, numa lista explícita, o id de um que serve; as outras recebem o id do BA."""
    app, cliente = app_e_cliente
    (app.state.config.pasta_entrada / DTAS_VALIDO).write_bytes(construtor.dtas("002"))
    (app.state.config.pasta_entrada / DTAS_PRONTO).write_bytes(construtor.dtas("003"))
    cliente.post("/ler-entrada")
    ids = _ids(app)
    with app.state.fabrica() as sessao:
        dtas_valido = sessao.scalars(select(Ficheiro).where(Ficheiro.tipo == "DTAS", Ficheiro.periodo == "002")).one()
        assert dtas_valido.estado == "VALIDO"  # senão o 200 do formulário deixava de ser o que se testa
        id_dtas_valido = dtas_valido.id
        dtas_pronto = sessao.scalars(select(Ficheiro).where(Ficheiro.tipo == "DTAS", Ficheiro.periodo == "003")).one()
        id_dtas_pronto, versao_pronta = dtas_pronto.id, dtas_pronto.versoes[-1].id
    r = cliente.post(
        f"/ficheiros/{id_dtas_pronto}/preparar", content=f"versao_id={versao_pronta}",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 303  # senão o 200 da confirmação de envio deixava de ser o que se testa
    # lote 5: um envio rejeitado (simulador local, MockTransport) dá o `{envio_id}` do detalhe, com o relatório
    simulador = Simulador("rejeitado", 0, RelogioFalso())
    app.state.criar_cliente_envio = lambda: Cliente(
        httpx.Client(transport=httpx.MockTransport(simulador.tratar)), ENDERECO_SIMULADOR, lambda: ("u", "s"), "simulado"
    )
    confirmacao = cliente.get(f"/ficheiros/{id_dtas_pronto}/enviar").text
    campos = dict(re.findall(r'name="(versao_id|sha256|ultima_tentativa)" value="([^"]*)"', confirmacao))
    r = cliente.post(
        f"/ficheiros/{id_dtas_pronto}/enviar", content="&".join(f"{k}={v}" for k, v in campos.items()) + "&confirmo=sim",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 303 and r.headers["location"].startswith("/envios/")
    envio_id = r.headers["location"].removeprefix("/envios/")
    assert cliente.post(f"/envios/{envio_id}/verificar").status_code == 303
    with app.state.fabrica() as sessao:
        assert sessao.get(Envio, int(envio_id)).estado == "REJEITADO"  # senão o relatório não se percorria
    valores = {"ficheiro_id": str(ids["BA"]), "envio_id": envio_id}
    # rotas que só servem certos ficheiros recebem o id de um que serve (E-130); as outras, o do BA
    valores_por_rota = {
        "/ficheiros/{ficheiro_id}/formulario": {"ficheiro_id": str(id_dtas_valido)},
        "/ficheiros/{ficheiro_id}/enviar": {"ficheiro_id": str(id_dtas_pronto)},  # F5-T11: só um PRONTO
    }
    caminhos_get = set()
    percorridas = 0
    for rota in app.routes:
        if not isinstance(rota, Route) or "GET" not in (rota.methods or ()):
            continue
        caminhos_get.add(rota.path)
        valores_da_rota = {**valores, **valores_por_rota.get(rota.path, {})}
        caminho = rota.path
        for nome in re.findall(r"\{(\w+)(?::\w+)?\}", rota.path):
            if nome not in valores_da_rota:
                pytest.fail(f"rota {rota.path}: parâmetro sem valor de teste; acrescente-o ao teste")
            caminho = re.sub(r"\{" + nome + r"(?::\w+)?\}", valores_da_rota[nome], caminho)
        r = cliente.get(caminho)
        assert r.status_code == 200, caminho
        assert r.headers["content-type"].startswith("text/html"), caminho
        assert "Envio: simulado" in r.text, caminho
        assert not re.search(r"https?://", r.text), caminho
        percorridas += 1
    # `/`, `/ficheiros/{ficheiro_id}`, `/catalogo`, `/ficheiros/{ficheiro_id}/formulario`, `/envio`,
    # `/ficheiros/{ficheiro_id}/enviar` e `/envios/{envio_id}`
    assert percorridas >= 7
    assert set(valores_por_rota) <= caminhos_get  # uma entrada para uma rota que deixou de existir falha

    proibidas = {"/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"}
    assert not proibidas & {getattr(r, "path", None) for r in app.routes}
    for caminho in sorted(proibidas):
        assert cliente.get(caminho).status_code == 404, caminho


def test_paginas_de_erro_em_portugues_com_simulado(tmp_path, monkeypatch):
    """E-049: 404, 405, 422 e 500 são a página `erro.html`, não JSON nem texto em inglês."""

    def falha(*a, **k):
        raise RuntimeError("falha simulada")

    monkeypatch.setattr("app.web.main.ler_entrada", falha)
    config = config_temporaria(tmp_path)
    cliente = TestClient(criar_app(config), raise_server_exceptions=False, follow_redirects=False)
    casos = [
        ("get", "/nao-existe", 404),
        ("get", "/ler-entrada", 405),
        ("get", "/ficheiros/abc", 422),
        ("post", "/ler-entrada", 500),
        ("get", "/static/nao-existe.css", 404),
        ("get", "/docs", 404),
    ]
    for metodo, caminho, codigo in casos:
        r = getattr(cliente, metodo)(caminho)
        rotulo = f"{metodo} {caminho}"
        assert r.status_code == codigo, rotulo
        assert r.headers["content-type"].startswith("text/html"), rotulo
        assert "Envio: simulado" in r.text, rotulo
        assert "detail" not in r.text, rotulo
        for ingles in ("Not Found", "Method Not Allowed", "Internal Server Error", "Input should"):
            assert ingles not in r.text, (rotulo, ingles)
        assert not re.search(r"https?://", r.text), rotulo
        if codigo == 405:
            assert "POST" in r.headers["allow"], rotulo
        if codigo == 422:
            assert "ficheiro_id" in r.text, rotulo
        if codigo == 500:
            assert "falha simulada" not in r.text, rotulo


# 4 -------------------------------------------------------------------------------------------

def test_sem_ligacoes_externas_e_fontes_presentes():
    web = RAIZ / "app" / "web"
    for caminho in [*(web / "templates").glob("*.html"), *(web / "static").rglob("*.css"), *(web / "static").rglob("*.js")]:
        assert not re.search(r"https?://", caminho.read_text(encoding="utf-8")), caminho.name
    for nome in ("manrope-latin", "manrope-latin-ext", "public-sans-latin", "public-sans-latin-ext"):
        assert (web / "static" / "fonts" / f"{nome}.woff2").is_file()
    assert (web / "static" / "img" / "edia.jpg").is_file()


def test_estaticos_servidos(app_e_cliente):
    _, cliente = app_e_cliente
    assert cliente.get("/static/fonts/manrope-latin.woff2").status_code == 200
    assert cliente.get("/static/style.css").status_code == 200


# 5 -------------------------------------------------------------------------------------------

def test_arrancar_usa_anfitriao_local_e_a_porta_da_configuracao(tmp_path, monkeypatch):
    sys.path.insert(0, str(RAIZ))
    import arrancar
    import uvicorn

    chamadas = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **kw: chamadas.append(kw))
    for nome in ("SNCAP_ANFITRIAO", "SNCAP_PORTA"):
        monkeypatch.delenv(nome, raising=False)
    monkeypatch.setenv("SNCAP_BASE_DADOS", str(tmp_path / "bd" / "x.sqlite3"))
    monkeypatch.setenv("SNCAP_PASTA_ENTRADA", str(tmp_path / "entrada"))
    monkeypatch.setenv("SNCAP_PASTA_ARQUIVO", str(tmp_path / "arquivo"))
    monkeypatch.setenv("SNCAP_PORTA", "8123")
    arrancar.main()
    assert chamadas == [{"host": "127.0.0.1", "port": 8123}]


# 6 -------------------------------------------------------------------------------------------

def _corre_leitura_periodica(tmp_path, monkeypatch, intervalo: int, espera: float) -> bool:
    assinalou = threading.Event()
    monkeypatch.setattr("app.web.main.ler_entrada", lambda *a, **k: assinalou.set())
    config = replace(config_temporaria(tmp_path), intervalo_leitura_s=intervalo)
    with TestClient(criar_app(config)):
        return assinalou.wait(espera)


def test_leitura_periodica_corre(tmp_path, monkeypatch):
    assert _corre_leitura_periodica(tmp_path, monkeypatch, 1, 5.0)


def test_leitura_periodica_desligada_com_zero(tmp_path, monkeypatch):
    assert not _corre_leitura_periodica(tmp_path, monkeypatch, 0, 2.0)


def test_leitura_periodica_sobrevive_a_uma_excecao(tmp_path, monkeypatch):
    chamadas = []

    def falha_depois_assinala(*a, **k):
        chamadas.append(1)
        if len(chamadas) == 1:
            raise RuntimeError("falha simulada")

    monkeypatch.setattr("app.web.main.ler_entrada", falha_depois_assinala)
    config = replace(config_temporaria(tmp_path), intervalo_leitura_s=1)
    with TestClient(criar_app(config)):
        fim = time.time() + 6
        while len(chamadas) < 2 and time.time() < fim:
            time.sleep(0.1)
    assert len(chamadas) >= 2


# Fase 2: relatório com o nível 3 ---------------------------------------------------------------------------

def _cliente_com(tmp_path, ficheiros: dict[str, bytes]):
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True, exist_ok=True)
    for nome, dados in ficheiros.items():
        (config.pasta_entrada / nome).write_bytes(dados)
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    cliente.post("/ler-entrada")
    return app, cliente


def _pagina_do(app, cliente, tipo: str) -> str:
    r = cliente.get(f"/ficheiros/{_ids(app)[tipo]}")
    assert r.status_code == 200
    return r.text


def _seccao_do_grupo(html: str, titulo: str) -> str:
    """O texto entre o título do grupo e o título seguinte (h3 ou details)."""
    inicio = html.index(titulo)
    fim = [i for i in (html.find("<h3>", inicio + 1), html.find("<details", inicio + 1), html.find("</section>", inicio)) if i != -1]
    return html[inicio:min(fim)]


def test_ba_valido_mostra_valido_e_as_regras_nao_verificadas(tmp_path):
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MBA.xml": construtor.ba()})
    lista = cliente.get("/").text
    assert "VALIDO" in lista and "selo-estado ok" in lista
    assert "Regras não verificadas" in lista
    with app.state.fabrica() as sessao:
        from app.core.modelos import ResultadoRegra

        # só as regras do catálogo: as linhas APP- não contam para o número mostrado (E-092)
        n = len(
            sessao.scalars(
                select(ResultadoRegra).where(
                    ResultadoRegra.resultado == "nao_verificada", ~ResultadoRegra.codigo.startswith("APP-")
                )
            ).all()
        )
    assert n > 0 and f'<td class="num">{n}</td>' in lista
    html = _pagina_do(app, cliente, "BA")
    assert "Regras de conteúdo (nível 3)" in html and f"{n} regras não verificadas pela aplicação" in html
    assert "nunca como «passou»" in html
    # BA-020 em "passou" (dentro do <details>); BA-019 em "não verificada" com "Fase 7"
    passou = html[html.index("<summary>Passou ("):]
    assert 'id="regra-BA-020"' in passou
    nao_verificada = _seccao_do_grupo(html, "<h3>Não verificada pela aplicação")
    assert 'id="regra-BA-019"' in nao_verificada and "Fase 7" in nao_verificada


def test_dtas_com_erro_de_regra_mostra_com_erros_e_a_ocorrencia(tmp_path):
    dados = construtor.dtas(registos={"DTAS111": {"TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"}})
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MDTAS.xml": dados})
    html = _pagina_do(app, cliente, "DTAS")
    assert "COM_ERROS" in html and "selo-estado erro" in html
    assert "DTAS-001" in html and "ID_Registo=1" in html and "14.00" in html
    assert 'href="#regra-DTAS-001"' in html  # a ocorrência liga à linha da regra
    assert 'id="regra-DTAS-001"' in _seccao_do_grupo(html, "<h3>Com erro")


def test_dorec_com_aviso_em_novembro_da_com_avisos(tmp_path):
    dados = construtor.dorec("011", registos=[{"ReceitasLiquidadas": "1.00"}])
    app, cliente = _cliente_com(tmp_path, {"5034501892026011MDOREC.xml": dados})
    html = _pagina_do(app, cliente, "DOREC")
    assert "COM_AVISOS" in html and "selo-estado parcial" in html
    assert "COM_ERROS" not in html


def test_todas_as_regras_mostram_a_descricao_literal_e_nao_ha_catalogo_provisorio(tmp_path):
    # fim do A-18: as 261 regras do NT2017 têm a descrição literal
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MBA.xml": construtor.ba()})
    html = _pagina_do(app, cliente, "BA")
    assert "Catálogo provisório" not in html and "(resumo)" not in html
    nao_verificada = _seccao_do_grupo(html, "<h3>Não verificada pela aplicação")
    assert "BA-002" in nao_verificada and "Deve ser assegurado o equilíbrio dos saldos iniciais" in nao_verificada
    passou = html[html.index("<summary>Passou ("):]
    assert "Os valores relativos aos saldos Iniciais" in passou  # BA-020, descrição literal
    assert 'id="regra-BA-020"' in passou


def test_regra_sem_descricao_literal_mostra_o_resumo_e_a_marca(tmp_path, monkeypatch):
    # o mecanismo mantém-se para catálogos futuros: com BA-002 sem transcrição, mostra o resumo e avisa
    import dataclasses

    from app.normas.catalogo import Catalogo, carregar_catalogo
    from app.normas.perfis import PERFIS
    from app.web import main as principal

    original = carregar_catalogo(PERFIS["NT2017"])
    regras = tuple(
        dataclasses.replace(r, descricao="", descricao_transcrita=False) if r.codigo == "BA-002" else r
        for r in original.regras
    )
    provisorio = Catalogo(original.perfil, regras, {r.codigo: r for r in regras}, original.sha256)
    monkeypatch.setattr(principal, "carregar_catalogo", lambda perfil: provisorio)
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MBA.xml": construtor.ba()})
    html = _pagina_do(app, cliente, "BA")
    assert "Catálogo provisório: 1 regras" in html and "(A-18)" in html
    nao_verificada = _seccao_do_grupo(html, "<h3>Não verificada pela aplicação")
    assert "BA-002" in nao_verificada and "(resumo)" in nao_verificada


def test_nt2026_mostra_o_texto_da_fase_1_e_recebido(tmp_path):
    sintetico = (SINTETICOS / "5034501892026001MDTAS.xml").read_bytes().replace(b"<Ano>2026</Ano>", b"<Ano>2027</Ano>")
    app, cliente = _cliente_com(tmp_path, {"5034501892027001MDTAS.xml": sintetico})
    html = _pagina_do(app, cliente, "DTAS")
    assert "RECEBIDO" in html and "selo-estado neutro" in html
    assert "regras de conteúdo não verificadas pela aplicação" in html
    assert "Regras de conteúdo (nível 3)" not in html
    lista = cliente.get("/").text
    assert "—" in lista  # sem catálogo, a coluna das regras não verificadas fica vazia


# --- lote 2a: página do catálogo (T2.7), revalidação (F2-T8) e verificações da aplicação ---------------------------


def _linhas_do_catalogo(html: str) -> int:
    return html.count('<tr id="catalogo-')


def test_catalogo_lista_as_261_regras_do_nt2017(tmp_path):
    app, cliente = _cliente_com(tmp_path, {})
    r = cliente.get("/catalogo")
    assert r.status_code == 200
    html = r.text
    assert _linhas_do_catalogo(html) == 261
    assert "261 regras (de 261)" in html
    assert "Envio: simulado" in html and not re.search(r"https?://", html)
    assert "(resumo)" not in html  # A-18 fechado: descrição literal em todas
    # as colunas do plano: código, ficheiro, página, descrição, estado, tipo (esquema, valor, origem), nível, implementação
    assert 'id="catalogo-DTAS-001"' in html and "fixo: erro (origem: documento 2026" in html
    assert "trimestral: erro em 003, 006, 009, 012 e 014; aviso nos outros períodos" in html
    assert "aviso nos períodos 001 e 002; erro nos outros" in html
    assert "Inativada" in html and "nível 3 (regras de conteúdo)" in html and "não implementada" in html
    assert "Parte não verificada: validação da chave orçamental" in html  # BA-010
    assert "Redação com mais de uma leitura" in html  # motivo de BA-002


def test_catalogo_filtros(tmp_path):
    app, cliente = _cliente_com(tmp_path, {})
    html = cliente.get("/catalogo", params={"perfil": "NT2017", "ficheiro": "DTAS"}).text
    assert _linhas_do_catalogo(html) == 5 and "5 regras (de 261)" in html
    html = cliente.get("/catalogo", params={"implementacao": "nivel_3"}).text
    assert _linhas_do_catalogo(html) == 72 and 'id="catalogo-BA-001"' in html and 'id="catalogo-BA-002"' not in html
    html = cliente.get("/catalogo", params={"ficheiro": "todos"}).text
    assert _linhas_do_catalogo(html) == 23  # as VG
    html = cliente.get("/catalogo", params={"nivel": "X-BA", "ficheiro": "DOREC"}).text
    assert _linhas_do_catalogo(html) == 17
    assert _linhas_do_catalogo(cliente.get("/catalogo", params={"ficheiro": "", "nivel": ""}).text) == 261


def test_catalogo_do_nt2026_ainda_nao_existe_e_filtro_invalido_da_422(tmp_path):
    app, cliente = _cliente_com(tmp_path, {})
    html = cliente.get("/catalogo", params={"perfil": "NT2026"}).text
    assert "O catálogo deste perfil ainda não existe (etapa E4)" in html and _linhas_do_catalogo(html) == 0
    assert "Envio: simulado" in html
    r = cliente.get("/catalogo", params={"nivel": "XX"})
    assert r.status_code == 422 and "Filtro inválido" in r.text and "Envio: simulado" in r.text
    assert cliente.get("/catalogo", params={"perfil": "NT1999"}).status_code == 422


def test_todas_as_paginas_ligam_ao_catalogo(tmp_path):
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MBA.xml": construtor.ba()})
    for caminho in ("/", f"/ficheiros/{_ids(app)['BA']}", "/catalogo", "/ficheiros/99999", "/nao-existe"):
        assert 'href="/catalogo"' in cliente.get(caminho).text, caminho


def _revalidavel(tmp_path):
    dados = construtor.dtas(registos={"DTAS111": {"TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"}})
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MDTAS.xml": dados})
    return app, cliente, dados, _ids(app)["DTAS"]


def test_revalidar_muda_o_resultado_regista_na_auditoria_e_nao_toca_no_original(tmp_path, monkeypatch):
    from app.core.modelos import Auditoria, ResultadoRegra, ResultadoValidacao, Versao
    from app.validacao.regras import nt2017

    app, cliente, dados, ficheiro_id = _revalidavel(tmp_path)
    assert "COM_ERROS" in cliente.get(f"/ficheiros/{ficheiro_id}").text
    arquivado = app.state.config.pasta_arquivo
    antes = {p: p.read_bytes() for p in arquivado.rglob("*") if p.is_file()}
    assert antes and list(antes.values()) == [dados]

    # a regra é corrigida depois da análise: a mesma versão, revalidada, deixa de dar erro
    monkeypatch.setitem(nt2017.REGRAS, "DTAS-001", lambda ctx: [])
    pagina = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert f'action="/ficheiros/{ficheiro_id}/revalidar"' in pagina and "Revalidar com o catálogo atual" in pagina
    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{ficheiro_id}"
    html = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert "VALIDO" in html and "COM_ERROS" not in html

    with app.state.fabrica() as sessao:
        versao = sessao.scalars(select(Versao)).one()  # a mesma versão, não uma nova
        assert sessao.scalars(select(ResultadoValidacao).where(ResultadoValidacao.versao_id == versao.id)).all() == []
        linhas = sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == versao.id)).all()
        assert len({x.codigo for x in linhas}) == len(linhas) == 30  # 23 VG + 5 do DTAS + APP-TAB-01 e APP-ID-01: substituídas, não duplicadas
        assert next(x for x in linhas if x.codigo == "DTAS-001").resultado == "passou"
        (linha,) = sessao.scalars(select(Auditoria).where(Auditoria.acao == "revalidacao")).all()
        assert linha.ficheiro_id == int(ficheiro_id) and linha.versao_id == versao.id
        assert "estado anterior COM_ERROS, agora VALIDO" in linha.detalhe
        assert "DTAS-001 erro ×1" in linha.detalhe and "depois: nenhuma" in linha.detalhe
        assert "14.00" not in linha.detalhe  # só contagens, nunca valores
    assert {p: p.read_bytes() for p in arquivado.rglob("*") if p.is_file()} == antes  # o original não se tocou


def test_revalidar_nao_revalida_se_o_arquivo_nao_confere_com_o_sha256(tmp_path):
    from app.core.modelos import Auditoria, ResultadoValidacao

    app, cliente, dados, ficheiro_id = _revalidavel(tmp_path)
    arquivado = next(p for p in app.state.config.pasta_arquivo.rglob("*.xml"))
    arquivado.write_bytes(dados + b" ")  # o arquivo já não confere com o registado
    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 409 and "Não foi possível revalidar" in r.text
    assert "não confere com o SHA-256 registado" in r.text and "Envio: simulado" in r.text
    with app.state.fabrica() as sessao:
        assert len(sessao.scalars(select(ResultadoValidacao)).all()) >= 1  # nada foi substituído
        assert sessao.scalars(select(Auditoria).where(Auditoria.acao == "revalidacao")).all() == []
    assert "COM_ERROS" in cliente.get(f"/ficheiros/{ficheiro_id}").text


def test_revalidar_com_o_original_em_falta_ou_ficheiro_inexistente(tmp_path):
    app, cliente, dados, ficheiro_id = _revalidavel(tmp_path)
    assert cliente.post("/ficheiros/99999/revalidar").status_code == 404
    assert cliente.post("/ficheiros/0/revalidar").status_code == 404
    next(p for p in app.state.config.pasta_arquivo.rglob("*.xml")).unlink()
    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 409 and "Não foi possível ler o original arquivado" in r.text
    assert cliente.get(f"/ficheiros/{ficheiro_id}/revalidar").status_code == 405


def test_revalidar_so_se_oferece_na_ultima_versao(tmp_path):
    app, cliente, dados, ficheiro_id = _revalidavel(tmp_path)
    (app.state.config.pasta_entrada / "5034501892026001MDTAS.xml").write_bytes(construtor.dtas())
    cliente.post("/ler-entrada")  # versão 2
    assert "Revalidar com o catálogo atual" in cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert "Revalidar com o catálogo atual" not in cliente.get(f"/ficheiros/{ficheiro_id}?versao=1").text


def test_verificacoes_da_aplicacao_aparecem_num_bloco_a_parte(tmp_path):
    dados = construtor.dtas().replace(b"<ID_Registo>2</ID_Registo>", b"<ID_Registo>1</ID_Registo>", 1)
    app, cliente = _cliente_com(tmp_path, {"5034501892026001MDTAS.xml": dados})
    html = _pagina_do(app, cliente, "DTAS")
    assert "Verificações da aplicação (sem regra numerada na norma)" in html
    bloco = html[html.index("Verificações da aplicação (sem regra numerada"):]
    assert "APP-ID-01" in bloco and "ID_Registo = 1 repetido" in bloco
    assert "COM_AVISOS" in html and "Sem ocorrências registadas" not in html
    assert "<td>Com aviso</td>" in bloco  # a linha da APP-ID-01 (E-092)

    # DTAS válido: o bloco aparece com as duas em "Passou" e sem tabela de ocorrências; nunca no cartão das regras
    outro = _pagina_do(*_cliente_com(tmp_path / "b", {"5034501892026001MDTAS.xml": construtor.dtas()}), "DTAS")
    bloco = _bloco_das_verificacoes_da_aplicacao(outro)
    for codigo in ("APP-TAB-01", "APP-ID-01"):
        assert re.search(rf'{codigo}</td>\s*<td>Passou</td>', bloco), codigo
    assert "<th>Mensagem</th>" not in bloco
    assert 'id="regra-APP-' not in outro

    # DTAS com erro de XSD: a validação pára no nível 2 e as duas ficam "não verificadas", com o motivo
    com_erro = construtor.dtas().replace(b"<Rubrica>DTAS112</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    html = _pagina_do(*_cliente_com(tmp_path / "c", {"5034501892026001MDTAS.xml": com_erro}), "DTAS")
    bloco = _bloco_das_verificacoes_da_aplicacao(html)
    for codigo in ("APP-TAB-01", "APP-ID-01"):
        assert re.search(rf'{codigo}</td>\s*<td>Não verificada pela aplicação</td>\s*<td>[^<]*parou no nível 2', bloco), codigo
    assert 'id="regra-APP-' not in html


def test_parcial_que_falha_diz_o_que_ficou_por_verificar(tmp_path):
    """E-098: numa regra parcial que falha, o relatório diz a parte que a aplicação não verifica."""
    from app.normas.catalogo import carregar_catalogo
    from app.normas.perfis import PERFIS

    catalogo = carregar_catalogo(PERFIS["NT2017"])
    parte = {c: catalogo.por_codigo[c].parte_nao_verificada for c in ("BA-010", "BA-013", "BA-014")}
    assert all(parte.values())
    dados = construtor.ba("011", registos=[
        {"ContaLocal": "02.1", "TipoEconomica": "R"},                 # BA-013: erro
        {"ContaLocal": "31", "BA04": ("5.00", "0.00")},               # BA-003: erro, regra completa
        {"ContaLocal": "01", "Economica": ""},                        # BA-010: aviso
    ])
    app, cliente = _cliente_com(tmp_path, {"5034501892026011MBA.xml": dados})
    html = _pagina_do(app, cliente, "BA")
    titulo = "<th>Parte não verificada pela aplicação</th>"

    com_erro = _seccao_do_grupo(html, "<h3>Com erro")
    assert titulo in com_erro
    linha_013 = re.search(r'<tr id="regra-BA-013">.*?</tr>', com_erro, re.S).group(0)
    assert html_escapado(parte["BA-013"]) in linha_013
    linha_003 = re.search(r'<tr id="regra-BA-003">.*?</tr>', com_erro, re.S).group(0)
    assert not any(html_escapado(p) in linha_003 for p in parte.values())  # regra completa: célula vazia

    com_aviso = _seccao_do_grupo(html, "<h3>Com aviso")
    assert titulo in com_aviso
    linha_010 = re.search(r'<tr id="regra-BA-010">.*?</tr>', com_aviso, re.S).group(0)
    assert html_escapado(parte["BA-010"]) in linha_010

    # sem regras parciais a falhar, a coluna não aparece: DTAS com a DTAS-001 em erro (regra completa)
    dtas, cliente_dtas, _, ficheiro_id = _revalidavel(tmp_path / "d")
    outra = cliente_dtas.get(f"/ficheiros/{ficheiro_id}").text
    assert "Parte não verificada pela aplicação" not in _seccao_do_grupo(outra, "<h3>Com erro")


def html_escapado(texto: str) -> str:
    """O texto como o Jinja o escreve no HTML."""
    from markupsafe import escape

    return str(escape(texto))


ESTADOS_DEPOIS_DA_VALIDACAO = [  # MEGA_PROMPT §7.4, menos PRONTO e VALIDADO_PARA_TDC, que se revalidam (F5-T12)
    "CONVERTIDO", "ENVIADO", "EM_VALIDACAO_S3CP", "ACEITE", "ACEITE_COM_AVISOS", "REJEITADO",
]


def _estado_na_base(app, ficheiro_id: int, estado: str) -> None:
    with app.state.fabrica() as sessao:
        sessao.get(Ficheiro, ficheiro_id).estado = estado
        sessao.commit()


@pytest.mark.parametrize("estado", ESTADOS_DEPOIS_DA_VALIDACAO)
def test_revalidar_recusa_os_estados_depois_da_validacao(tmp_path, estado):
    """E-100: fora dos estados que a validação dá, a revalidação a pedido é recusada (409) e nada muda."""
    from app.core.modelos import Auditoria, ResultadoRegra, ResultadoValidacao

    app, cliente, _, ficheiro_id = _revalidavel(tmp_path)
    _estado_na_base(app, ficheiro_id, estado)

    def instantaneo():
        with app.state.fabrica() as sessao:
            regras = sessao.scalars(select(ResultadoRegra).order_by(ResultadoRegra.id)).all()
            ocorrencias = sessao.scalars(select(ResultadoValidacao).order_by(ResultadoValidacao.id)).all()
            return (
                sessao.get(Ficheiro, ficheiro_id).estado,
                [(x.codigo, x.resultado, x.motivo) for x in regras],
                [(x.id, x.codigo, x.tipo, x.mensagem) for x in ocorrencias],
            )

    antes = instantaneo()
    assert antes[0] == estado and antes[1] and antes[2]
    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 409
    assert "Não foi possível revalidar" in r.text and f"estado {estado}" in r.text
    assert "Nada foi alterado" in r.text and "Envio: simulado" in r.text
    assert instantaneo() == antes
    with app.state.fabrica() as sessao:
        assert sessao.scalars(select(Auditoria).where(Auditoria.acao == "revalidacao")).all() == []
    assert "Revalidar com o catálogo atual" not in cliente.get(f"/ficheiros/{ficheiro_id}").text


@pytest.mark.parametrize("estado", ["RECEBIDO", "COM_ERROS", "COM_AVISOS", "VALIDO", "CORRIGIDO"])
def test_revalidar_aceita_os_estados_da_validacao(tmp_path, estado):
    from app.core.modelos import Auditoria

    app, cliente, _, ficheiro_id = _revalidavel(tmp_path)
    _estado_na_base(app, ficheiro_id, estado)
    assert "Revalidar com o catálogo atual" in cliente.get(f"/ficheiros/{ficheiro_id}").text
    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 303
    with app.state.fabrica() as sessao:
        assert len(sessao.scalars(select(Auditoria).where(Auditoria.acao == "revalidacao")).all()) == 1


def test_revalidar_oferece_se_sem_resultados_de_regras(tmp_path):
    """E-143: uma versão recebida antes do catálogo (sem `ResultadoRegra` nem `ResultadoValidacao` de nível 3,
    `RECEBIDO`) também oferece a revalidação."""
    from app.core.modelos import Auditoria, ResultadoRegra, ResultadoValidacao, Versao

    app, cliente, dados, ficheiro_id = _revalidavel(tmp_path)
    accao = f'action="/ficheiros/{ficheiro_id}/revalidar"'
    arquivado = app.state.config.pasta_arquivo
    antes = {p: p.read_bytes() for p in arquivado.rglob("*") if p.is_file()}
    with app.state.fabrica() as sessao:
        versao = sessao.scalars(select(Versao)).one()
        for linha in sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == versao.id)).all():
            sessao.delete(linha)
        for linha in sessao.scalars(
            select(ResultadoValidacao).where(ResultadoValidacao.versao_id == versao.id, ResultadoValidacao.nivel == 3)
        ).all():
            sessao.delete(linha)  # o que a validação do nível 3 tinha gravado: antes do catálogo não havia nada disto
        sessao.get(Ficheiro, int(ficheiro_id)).estado = "RECEBIDO"
        sessao.commit()

    pagina = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert pagina.count(accao) == 1 and "Revalidar com o catálogo atual" in pagina
    assert "Estrutura válida; regras de conteúdo não verificadas pela aplicação" in pagina
    assert "Regras de conteúdo (nível 3)" not in pagina

    r = cliente.post(f"/ficheiros/{ficheiro_id}/revalidar")
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{ficheiro_id}"
    with app.state.fabrica() as sessao:
        versao = sessao.scalars(select(Versao)).one()
        assert sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == versao.id)).all()
        assert sessao.get(Ficheiro, int(ficheiro_id)).estado == "COM_ERROS"  # a DTAS-001 do `_revalidavel`
        assert len(sessao.scalars(select(Auditoria).where(Auditoria.acao == "revalidacao")).all()) == 1
    assert {p: p.read_bytes() for p in arquivado.rglob("*") if p.is_file()} == antes
    depois = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert "Regras de conteúdo (nível 3)" in depois and depois.count(accao) == 1


@pytest.mark.parametrize("estado", ["RECEBIDO", "COM_ERROS", "COM_AVISOS", "VALIDO", "CORRIGIDO"])
def test_o_botao_de_revalidar_aparece_uma_so_vez(tmp_path, estado):
    """E-143: um só botão, no cartão do topo, com resultados de regras e em qualquer estado revalidável."""
    from app.core.modelos import ResultadoRegra

    app, cliente, _, ficheiro_id = _revalidavel(tmp_path)
    _estado_na_base(app, ficheiro_id, estado)
    with app.state.fabrica() as sessao:
        assert sessao.scalars(select(ResultadoRegra)).first() is not None  # há resultados de regras
    texto = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert "Regras de conteúdo (nível 3)" in texto
    assert texto.count(f'action="/ficheiros/{ficheiro_id}/revalidar"') == 1
    assert texto.count("Revalidar com o catálogo atual") == 1
    assert ("Versão gravada; revalidação por fazer." in texto) == (estado == "CORRIGIDO")


def _bloco_das_verificacoes_da_aplicacao(html: str) -> str:
    inicio = html.index("Verificações da aplicação (sem regra numerada")
    return html[inicio:html.index("</section>", inicio)]
