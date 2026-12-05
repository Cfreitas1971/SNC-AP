"""F5, lote 3 (T5.7): o botão "Preparar para envio" no relatório, a rota `POST /ficheiros/{id}/preparar` e a página de
confirmação da substituição. Lote 4 (T5.4): a fila, a confirmação e a submissão, com o simulador local injetado
(`httpx.MockTransport`, sem sockets). `TestClient` sobre `criar_app` com configuração temporária; só ficheiros
sintéticos."""
from __future__ import annotations

import hashlib
import re
import sqlite3
from dataclasses import replace

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.exc import OperationalError

import construtores as construtor
from app.core.modelos import Auditoria, Envio, Ficheiro, Preparacao, Versao
from app.envio import ANFITRIAO_PRE_PRODUCAO
from app.envio.cliente import ENDERECO_SIMULADOR, Cliente
from app.envio.simulador import Simulador
from app.web.main import criar_app
from conftest import SENHA_SENTINELA, LeitorFalso, RelogioFalso, config_temporaria, impressoes
from test_web_formulario import A_111, JUSTIFICACAO, Ambiente

NOME = construtor.nome_do_ficheiro("DTAS")
FORMULARIO = {"Content-Type": "application/x-www-form-urlencoded"}


def _sha(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _falhar_a_gravacao_da_resposta(fabrica, vezes: int | None = None) -> dict:
    """E-184: faz falhar o `commit` que grava a resposta do serviço (um `Envio` alterado com estado diferente de
    A_SUBMETER), `vezes` vezes ou sempre. A linha A_SUBMETER e a auditoria gravam-se. Desligar com `event.remove`."""
    contagem = {"falhas": 0}

    def falhar(sessao, contexto, instancias):
        if any(isinstance(o, Envio) and o.estado != "A_SUBMETER" for o in sessao.dirty):
            if vezes is None or contagem["falhas"] < vezes:
                contagem["falhas"] += 1
                raise OperationalError("UPDATE envio", {}, Exception("database is locked (teste)"))

    event.listen(fabrica, "before_flush", falhar)
    contagem["desligar"] = lambda: event.remove(fabrica, "before_flush", falhar)
    return contagem


class AmbWeb:
    def __init__(self, tmp_path, ficheiros: dict[str, bytes] | None = None):
        self.config = config_temporaria(tmp_path)
        self.config.pasta_entrada.mkdir(parents=True)
        for nome, dados in (ficheiros or {NOME: construtor.dtas()}).items():
            (self.config.pasta_entrada / nome).write_bytes(dados)
        self.app = criar_app(self.config)
        self.cliente = TestClient(self.app, follow_redirects=False)
        assert self.cliente.post("/ler-entrada").status_code == 303

    @property
    def id(self) -> int:
        with self.app.state.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro.id)).one()

    def versao_id(self) -> int:
        with self.app.state.fabrica() as sessao:
            return sessao.scalars(select(Versao.id).order_by(Versao.numero.desc())).first()

    def estado(self) -> str:
        with self.app.state.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro)).one().estado

    def pagina(self) -> str:
        r = self.cliente.get(f"/ficheiros/{self.id}")
        assert r.status_code == 200
        return r.text

    def preparar(self, corpo: str):
        return self.cliente.post(f"/ficheiros/{self.id}/preparar", content=corpo, headers=FORMULARIO)

    def instantaneo(self) -> dict:
        pasta = self.config.pasta_validados
        with self.app.state.fabrica() as sessao:
            return {
                "estado": self.estado(),
                "preparacoes": sessao.scalar(select(func.count()).select_from(Preparacao)),
                "auditoria": sessao.scalar(select(func.count()).select_from(Auditoria)),
                "entrada": impressoes(self.config.pasta_entrada),
                "validados": impressoes(pasta) if pasta.is_dir() else {},
            }


@pytest.fixture
def amb(tmp_path):
    return AmbWeb(tmp_path)


def _campos_do_formulario(html: str, acao: str) -> dict[str, str]:
    formulario = re.search(rf'<form method="post" action="{re.escape(acao)}">(.*?)</form>', html, re.S)
    assert formulario, acao
    return dict(re.findall(r'<input type="hidden" name="(\w+)" value="([^"]*)">', formulario.group(1)))


def test_o_botao_aparece_num_valido_e_preparar_pela_pagina_poe_pronto(amb):
    html = amb.pagina()
    assert "Preparar para envio" in html
    campos = _campos_do_formulario(html, f"/ficheiros/{amb.id}/preparar")
    assert campos == {"versao_id": str(amb.versao_id())}

    r = amb.preparar(f"versao_id={campos['versao_id']}")
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{amb.id}"
    assert amb.estado() == "PRONTO"
    copia = (amb.config.pasta_validados / NOME).read_bytes()
    assert copia == (amb.config.pasta_entrada / NOME).read_bytes()

    depois = amb.pagina()
    assert "PRONTO" in depois and "Preparar para envio" not in depois
    assert "Revalidar com o catálogo atual" in depois  # F5-T12


NOTA_REVALIDAR_PRONTO = (
    "Este ficheiro está PRONTO: revalidar tira-o de PRONTO e retira da pasta validados a cópia preparada para envio."
)


def test_a_nota_junto_de_revalidar_so_aparece_num_pronto(amb):
    """E-183: num PRONTO, a página avisa que revalidar tira o PRONTO e retira a cópia de validados (P-54)."""
    assert amb.estado() == "VALIDO"
    html = amb.pagina()
    assert "Revalidar com o catálogo atual" in html and NOTA_REVALIDAR_PRONTO not in html

    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    assert amb.estado() == "PRONTO"
    html = amb.pagina()
    assert "Revalidar com o catálogo atual" in html and NOTA_REVALIDAR_PRONTO in html


def test_o_botao_nao_aparece_num_ficheiro_com_erros_e_a_rota_recusa(tmp_path):
    dados = construtor.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    amb = AmbWeb(tmp_path, {NOME: dados})
    assert amb.estado() == "COM_ERROS" and "Preparar para envio" not in amb.pagina()
    antes = amb.instantaneo()
    r = amb.preparar(f"versao_id={amb.versao_id()}")
    assert r.status_code == 409
    assert "Não foi possível preparar o ficheiro" in r.text and "estado COM_ERROS" in r.text
    assert "Envio: simulado" in r.text
    assert amb.instantaneo() == antes


def test_o_botao_nao_aparece_num_ficheiro_de_perfil_sem_catalogo(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", ano=2027)
    amb = AmbWeb(tmp_path, {nome: construtor.dtas(ano=2027)})
    assert "Preparar para envio" not in amb.pagina()
    antes = amb.instantaneo()
    r = amb.preparar(f"versao_id={amb.versao_id()}")
    assert r.status_code == 409 and "este perfil ainda não tem regras de conteúdo" in r.text
    assert amb.instantaneo() == antes


def test_o_botao_nao_aparece_num_ficheiro_de_perfil_sem_catalogo_em_valido(tmp_path):
    """E-175: com o estado posto à mão em VALIDO, o que esconde o botão é só o perfil sem catálogo."""
    nome = construtor.nome_do_ficheiro("DTAS", ano=2027)
    amb = AmbWeb(tmp_path, {nome: construtor.dtas(ano=2027)})
    with amb.app.state.fabrica() as sessao:
        sessao.scalars(select(Ficheiro)).one().estado = "VALIDO"
        sessao.commit()
    assert amb.estado() == "VALIDO"
    assert "Preparar para envio" not in amb.pagina()


def test_o_botao_nao_aparece_na_pagina_de_uma_versao_antiga(amb):
    """E-175: o botão só aparece na página da última versão."""
    (amb.config.pasta_entrada / NOME).write_bytes(construtor.dtas(registos={"DTAS111": {"Excecoes": "1.00"}}))
    assert amb.cliente.post("/ler-entrada").status_code == 303
    assert amb.estado() == "VALIDO"
    assert "Preparar para envio" in amb.pagina()  # a última versão (2) mostra-o
    r = amb.cliente.get(f"/ficheiros/{amb.id}?versao=1")
    assert r.status_code == 200 and "Preparar para envio" not in r.text


def test_no_periodo_014_a_pagina_avisa_e_preparar_da_validado_para_tdc(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", periodo="014")
    amb = AmbWeb(tmp_path, {nome: construtor.dtas(periodo="014")})
    html = amb.pagina()
    assert "Preparar para envio" in html and "Tribunal de Contas" in html
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    assert amb.estado() == "VALIDADO_PARA_TDC" and not amb.config.pasta_validados.exists()


def test_substituir_pela_pagina_de_confirmacao(amb):
    outro = construtor.dtas(registos={"DTAS111": {"Excecoes": "9.00"}})
    amb.config.pasta_validados.mkdir(parents=True)
    (amb.config.pasta_validados / NOME).write_bytes(outro)
    antes = amb.instantaneo()

    r = amb.preparar(f"versao_id={amb.versao_id()}")
    assert r.status_code == 409
    assert _sha(outro) in r.text and _sha((amb.config.pasta_entrada / NOME).read_bytes()) in r.text
    assert amb.instantaneo() == antes
    campos = _campos_do_formulario(r.text, f"/ficheiros/{amb.id}/preparar")
    assert campos == {"versao_id": str(amb.versao_id()), "substituir": "sim", "sha256_existente": _sha(outro)}

    r = amb.preparar("&".join(f"{k}={v}" for k, v in campos.items()))
    assert r.status_code == 303 and amb.estado() == "PRONTO"
    assert (amb.config.pasta_validados / NOME).read_bytes() == (amb.config.pasta_entrada / NOME).read_bytes()


@pytest.mark.parametrize(
    "corpo",
    [
        "",
        "versao_id=",
        "versao_id=abc",
        "versao_id=0",
        "versao_id=1&versao_id=1",
        "versao_id=1&substituir=nao",
        "versao_id=1&substituir=nao&sha256_existente=" + "a" * 64,  # E-176: recusado pelo valor de substituir
        "versao_id=1&substituir=sim",
        "versao_id=1&substituir=sim&sha256_existente=xyz",
        "versao_id=" + "9" * 5000,
    ],
)
def test_pedido_invalido_da_422_e_nada_muda(amb, corpo):
    antes = amb.instantaneo()
    r = amb.preparar(corpo)
    assert r.status_code == 422 and "Pedido inválido" in r.text
    assert amb.instantaneo() == antes


def test_uma_versao_antiga_vinda_da_pagina_e_recusada(amb):
    antiga = amb.versao_id()
    (amb.config.pasta_entrada / NOME).write_bytes(construtor.dtas(registos={"DTAS111": {"Excecoes": "1.00"}}))
    assert amb.cliente.post("/ler-entrada").status_code == 303
    antes = amb.instantaneo()
    r = amb.preparar(f"versao_id={antiga}")
    assert r.status_code == 409 and "já não é a última" in r.text
    assert amb.instantaneo() == antes


def test_get_na_rota_de_preparar_nao_muda_nada(amb):
    antes = amb.instantaneo()
    r = amb.cliente.get(f"/ficheiros/{amb.id}/preparar")
    assert r.status_code == 405
    assert amb.instantaneo() == antes


def test_ficheiro_inexistente_da_404(amb):
    r = amb.cliente.post("/ficheiros/999/preparar", content="versao_id=1", headers=FORMULARIO)
    assert r.status_code == 404 and "Não existe o ficheiro 999" in r.text
    r = amb.cliente.post(f"/ficheiros/{2**31}/preparar", content="versao_id=1", headers=FORMULARIO)
    assert r.status_code == 404


# --- Lote 4 (T5.4): fila, confirmação e submissão ------------------------------------------------------------------


def _injetar_simulador(app, cenario="aceite", modo="simulado", senha_esperada=None):
    """O cliente de cada envio passa a ser o do simulador local (MockTransport, sem sockets), com um leitor falso."""
    simulador = Simulador(cenario, 0, RelogioFalso(), senha_esperada=senha_esperada)
    leitor = LeitorFalso()
    app.state.criar_cliente_envio = lambda: Cliente(
        httpx.Client(transport=httpx.MockTransport(simulador.tratar)), ENDERECO_SIMULADOR,
        lambda: leitor("SNCAP_TESTE"), modo,
    )
    return simulador, leitor


def _envios(app) -> list[Envio]:
    with app.state.fabrica() as sessao:
        return list(sessao.scalars(select(Envio).order_by(Envio.id)).all())


@pytest.fixture
def pronto(amb):
    """O DTAS sintético preparado (PRONTO) e o simulador injetado."""
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303 and amb.estado() == "PRONTO"
    amb.simulador, amb.leitor = _injetar_simulador(amb.app)
    return amb


def _confirmar(amb) -> dict[str, str]:
    r = amb.cliente.get(f"/ficheiros/{amb.id}/enviar")
    assert r.status_code == 200, r.text
    return _campos_do_formulario(r.text, f"/ficheiros/{amb.id}/enviar")


def _enviar(amb, corpo: str):
    return amb.cliente.post(f"/ficheiros/{amb.id}/enviar", content=corpo, headers=FORMULARIO)


def test_a_fila_mostra_o_pronto_com_a_ligacao_para_enviar(pronto):
    r = pronto.cliente.get("/envio")
    assert r.status_code == 200 and "Envio: simulado" in r.text
    assert NOME in r.text and f'href="/ficheiros/{pronto.id}/enviar"' in r.text
    assert "2026 · período 001" in r.text and "Nenhum envio em curso." in r.text
    assert "noutro PC" in r.text
    assert 'href="/envio"' in pronto.pagina()  # a navegação leva à fila


def test_a_confirmacao_mostra_o_que_se_envia(pronto):
    r = pronto.cliente.get(f"/ficheiros/{pronto.id}/enviar")
    html = r.text
    assert r.status_code == 200
    copia = (pronto.config.pasta_validados / NOME).read_bytes()
    assert "Modo de envio: simulado." in html and NOME in html and "DTAS" in html
    assert _sha(copia) in html and f"{len(copia)} bytes" in html and "1 (SAP)" in html
    assert "Nenhuma: envia-se o original do SAP byte a byte." in html
    assert "Erros: 0" in html and "PRONTO" in html
    assert "20/02/2026" in html  # prazo de 001/2026 (sexta-feira: sem prorrogação)
    assert "feriados de 2026 não configurados: confirmar" in html
    assert "Fora do prazo: o S3CP pode rejeitar" in html  # hoje é depois de 20/02/2026
    assert "Depende do BA 001/2026, que não está na aplicação." in html
    assert "noutro PC" in html
    assert "Ano 2026 · TipoFicheiro DTAS · Periodo 001 · DesignacaoFicheiro " + NOME in html
    assert _confirmar(pronto) == {"versao_id": str(pronto.versao_id()), "sha256": _sha(copia), "ultima_tentativa": "0"}
    assert 'name="confirmo" value="sim" required' in html
    assert pronto.simulador.pedidos == 0 and _envios(pronto.app) == []


def test_enviar_pela_pagina_regista_e_mostra_o_envio(pronto):
    campos = _confirmar(pronto)
    r = _enviar(pronto, "&".join(f"{k}={v}" for k, v in campos.items()) + "&confirmo=sim")
    assert r.status_code == 303
    [envio] = _envios(pronto.app)
    assert r.headers["location"] == f"/envios/{envio.id}"  # lote 5 (I-114): o detalhe do envio
    assert envio.estado == "ENVIADO" and pronto.estado() == "PRONTO"  # F5-T5
    assert pronto.simulador.submissoes[0].documento == (pronto.config.pasta_entrada / NOME).read_bytes()
    pagina = pronto.cliente.get(r.headers["location"]).text
    assert envio.identificador in pagina and f"Envio {envio.id}" in pagina and "ENVIADO" in pagina


def test_sem_confirmo_ou_com_versao_antiga_da_409_e_nada_se_envia(pronto):
    campos = _confirmar(pronto)
    base = "&".join(f"{k}={v}" for k, v in campos.items())
    for corpo in (base, base + "&confirmo=nao", base + "&confirmo="):
        r = _enviar(pronto, corpo)
        assert r.status_code == 409 and "Falta a confirmação" in r.text, corpo
    r = _enviar(pronto, f"versao_id={campos['versao_id']}&sha256={'0' * 64}&confirmo=sim&ultima_tentativa=0")
    assert r.status_code == 409 and "já não são os da versão pronta" in r.text
    assert pronto.simulador.pedidos == 0 and _envios(pronto.app) == []


@pytest.mark.parametrize(
    "corpo",
    ["", "confirmo=sim", "versao_id=1&confirmo=sim", "versao_id=1&sha256=xyz&confirmo=sim",
     "versao_id=abc&sha256=" + "a" * 64 + "&confirmo=sim", "versao_id=1&versao_id=1&sha256=" + "a" * 64,
     # E-185: a última tentativa mostrada na confirmação é obrigatória
     "versao_id=1&sha256=" + "a" * 64 + "&confirmo=sim",
     "versao_id=1&sha256=" + "a" * 64 + "&confirmo=sim&ultima_tentativa=abc",
     "versao_id=1&sha256=" + "a" * 64 + "&confirmo=sim&ultima_tentativa=" + "9" * 11],
)
def test_pedido_de_envio_invalido_da_422(pronto, corpo):
    r = _enviar(pronto, corpo)
    assert r.status_code == 422 and "Pedido inválido" in r.text
    assert pronto.simulador.pedidos == 0 and _envios(pronto.app) == []


def test_get_na_confirmacao_nao_envia_nada(pronto):
    for _ in range(3):
        assert pronto.cliente.get(f"/ficheiros/{pronto.id}/enviar").status_code == 200
    assert pronto.cliente.get("/envio").status_code == 200
    assert pronto.simulador.pedidos == 0 and _envios(pronto.app) == []


def test_um_ficheiro_que_nao_esta_pronto_nao_abre_a_confirmacao(amb):
    simulador, _ = _injetar_simulador(amb.app)
    r = amb.cliente.get(f"/ficheiros/{amb.id}/enviar")
    assert r.status_code == 409 and "só se envia um ficheiro PRONTO" in r.text and "Envio: simulado" in r.text
    r = _enviar(amb, f"versao_id={amb.versao_id()}&sha256={'0' * 64}&confirmo=sim&ultima_tentativa=0")
    assert r.status_code == 409 and simulador.pedidos == 0 and _envios(amb.app) == []


def test_inexistente_da_404(pronto):
    assert pronto.cliente.get("/ficheiros/999/enviar").status_code == 404
    assert pronto.cliente.get(f"/ficheiros/{2**31}/enviar").status_code == 404
    r = pronto.cliente.post(
        "/ficheiros/999/enviar", content="versao_id=1&sha256=" + "a" * 64 + "&confirmo=sim&ultima_tentativa=0",
        headers=FORMULARIO,
    )
    assert r.status_code == 404 and pronto.simulador.pedidos == 0


def test_falha_de_rede_e_a_segunda_confirmacao_mostra_a_tentativa(amb):
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    simulador, _ = _injetar_simulador(amb.app, cenario="falha_depois_de_receber")
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(amb).items()) + "&confirmo=sim"
    assert _enviar(amb, corpo).status_code == 303
    assert [e.estado for e in _envios(amb.app)] == ["FALHA_COMUNICACAO"] and len(simulador.submissoes) == 1
    html = amb.cliente.get(f"/ficheiros/{amb.id}/enviar").text
    assert "FALHA_COMUNICACAO" in html
    assert "o S3CP pode ter recebido o ficheiro: confirme no portal antes de voltar a enviar" in html
    assert "o S3CP pode ter recebido o ficheiro" in amb.cliente.get("/envio").text
    assert len(simulador.submissoes) == 1  # não há reenvio automático


def test_o_mesmo_formulario_depois_de_uma_falha_e_recusado_e_uma_confirmacao_nova_envia(amb):
    """E-185 (F5-T8): um envio novo é sempre uma confirmação nova."""
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    simulador, _ = _injetar_simulador(amb.app, cenario="falha_depois_de_receber")
    campos = _confirmar(amb)
    assert campos["ultima_tentativa"] == "0"
    corpo = "&".join(f"{k}={v}" for k, v in campos.items()) + "&confirmo=sim"
    assert _enviar(amb, corpo).status_code == 303
    [primeiro] = _envios(amb.app)
    r = _enviar(amb, corpo)
    assert r.status_code == 409
    assert f"envio {primeiro.id}" in r.text and "FALHA_COMUNICACAO" in r.text and "abra de novo a confirmação" in r.text
    assert len(simulador.submissoes) == 1 and len(_envios(amb.app)) == 1
    novos = _confirmar(amb)
    assert novos["ultima_tentativa"] == str(primeiro.id)
    assert _enviar(amb, "&".join(f"{k}={v}" for k, v in novos.items()) + "&confirmo=sim").status_code == 303
    assert len(simulador.submissoes) == 2


def test_segundo_post_com_o_primeiro_enviado_da_409(pronto):
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(pronto).items()) + "&confirmo=sim"
    assert _enviar(pronto, corpo).status_code == 303
    r = _enviar(pronto, corpo)
    assert r.status_code == 409 and "em curso" in r.text
    assert len(pronto.simulador.submissoes) == 1 and len(_envios(pronto.app)) == 1
    assert pronto.cliente.get(f"/ficheiros/{pronto.id}/enviar").status_code == 409  # a confirmação também recusa
    assert "em curso (ENVIADO)" in pronto.cliente.get("/envio").text


def test_um_pronto_do_014_e_recusado_pela_rota(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", periodo="014")
    amb = AmbWeb(tmp_path, {nome: construtor.dtas(periodo="014")})
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    with amb.app.state.fabrica() as sessao:
        sessao.scalars(select(Ficheiro)).one().estado = "PRONTO"
        sessao.commit()
    simulador, _ = _injetar_simulador(amb.app)
    assert amb.cliente.get(f"/ficheiros/{amb.id}/enviar").status_code == 409
    with amb.app.state.fabrica() as sessao:
        sha = sessao.scalars(select(Versao)).one().sha256
    r = _enviar(amb, f"versao_id={amb.versao_id()}&sha256={sha}&confirmo=sim&ultima_tentativa=0")
    assert r.status_code == 409 and "eContas" in r.text
    assert simulador.pedidos == 0 and _envios(amb.app) == []


def test_auditoria_que_falha_e_dita_na_pagina(pronto, monkeypatch):
    def falha(*args, **kwargs):
        raise RuntimeError("auditoria forçada a falhar")

    monkeypatch.setattr("app.envio.servico.registar", falha)
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(pronto).items()) + "&confirmo=sim"
    r = _enviar(pronto, corpo)
    assert r.status_code == 303 and r.headers["location"].endswith("?auditoria=falhou")
    assert "linha de auditoria não se gravou" in pronto.cliente.get(r.headers["location"]).text
    assert _envios(pronto.app)[0].estado == "ENVIADO"


def test_resposta_nao_gravada_a_pagina_mostra_o_identificador_e_nao_diz_que_nada_foi_enviado(pronto, monkeypatch):
    """E-184: a base não grava a resposta; a página mostra o que o S3CP devolveu."""
    monkeypatch.setattr("app.envio.servico.PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(pronto).items()) + "&confirmo=sim"
    contagem = _falhar_a_gravacao_da_resposta(pronto.app.state.fabrica)
    try:
        r = _enviar(pronto, corpo)
    finally:
        contagem["desligar"]()
    assert r.status_code == 500
    for texto in (pronto.simulador.submissoes[0].identificador, "A resposta do S3CP não ficou gravada", "A_SUBMETER",
                  "confirme no portal antes de voltar a enviar", "A linha de auditoria do envio guardou estes dados.",
                  "Envio: simulado"):
        assert texto in r.text, texto
    assert "nada foi enviado" not in r.text.casefold()
    assert len(pronto.simulador.submissoes) == 1


def test_erro_inesperado_no_envio_nao_diz_que_nada_foi_enviado(pronto, monkeypatch, caplog):
    def inesperado(*args, **kwargs):
        raise RuntimeError("inesperado (teste)")

    monkeypatch.setattr("app.web.envio.submeter_envio", inesperado)
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(pronto).items()) + "&confirmo=sim"
    r = _enviar(pronto, corpo)
    assert r.status_code == 500
    assert "Erro interno durante o envio" in r.text and "confirme no portal antes de voltar a enviar" in r.text
    assert "nada foi enviado" not in r.text.casefold()
    assert "RuntimeError" in caplog.text


def test_uma_versao_correcao_segue_com_os_bytes_do_arquivo(tmp_path):
    """Teste 31: a versão `CORRECAO` envia-se igual aos bytes dessa versão no arquivo."""
    amb = Ambiente(tmp_path)
    corpo = amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "123,00"}, justificacao=JUSTIFICACAO)
    assert amb.enviar(corpo).status_code == 303
    assert amb.cliente.post(f"/ficheiros/{amb.id}/revalidar").status_code == 303
    with amb.app.state.fabrica() as sessao:
        f = sessao.scalars(select(Ficheiro)).one()
        assert f.estado in ("VALIDO", "COM_AVISOS")
        versao = f.versoes[-1]
        assert versao.origem == "CORRECAO"
    r = amb.cliente.post(f"/ficheiros/{amb.id}/preparar", content=f"versao_id={versao.id}", headers=FORMULARIO)
    assert r.status_code == 303
    simulador, _ = _injetar_simulador(amb.app)
    html = amb.cliente.get(f"/ficheiros/{amb.id}/enviar").text
    assert "Registos/Registo" in html and JUSTIFICACAO in html and "123.00" in html  # as alterações da versão
    campos = _campos_do_formulario(html, f"/ficheiros/{amb.id}/enviar")
    corpo = "&".join(f"{k}={v}" for k, v in campos.items()) + "&confirmo=sim"
    r = amb.cliente.post(f"/ficheiros/{amb.id}/enviar", content=corpo, headers=FORMULARIO)
    assert r.status_code == 303
    arquivada = (amb.config.pasta_arquivo / versao.caminho_arquivo).read_bytes()
    assert simulador.submissoes[0].documento == arquivada
    assert simulador.submissoes[0].designacao == versao.nome


def test_senha_sentinela_nunca_fica_na_base_nos_ficheiros_nem_nas_paginas(tmp_path):
    """Teste 37: modo `pre_producao` com o cliente do simulador injetado e a senha sentinela no leitor falso."""
    config = replace(
        config_temporaria(tmp_path), modo_envio="pre_producao",
        s3cp_endereco=f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx",
    )
    config.pasta_entrada.mkdir(parents=True)
    (config.pasta_entrada / NOME).write_bytes(construtor.dtas())
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    paginas = [cliente.post("/ler-entrada")]
    with app.state.fabrica() as sessao:
        f = sessao.scalars(select(Ficheiro)).one()
        fid, vid = f.id, f.versoes[-1].id
    cliente.post(f"/ficheiros/{fid}/preparar", content=f"versao_id={vid}", headers=FORMULARIO)
    simulador, leitor = _injetar_simulador(app, modo="pre_producao", senha_esperada=SENHA_SENTINELA)
    confirmar = cliente.get(f"/ficheiros/{fid}/enviar")
    assert "Modo de envio: pré-produção do S3CP." in confirmar.text
    campos = _campos_do_formulario(confirmar.text, f"/ficheiros/{fid}/enviar")
    r = cliente.post(
        f"/ficheiros/{fid}/enviar", content="&".join(f"{k}={v}" for k, v in campos.items()) + "&confirmo=sim",
        headers=FORMULARIO,
    )
    assert r.status_code == 303 and len(simulador.submissoes) == 1  # a senha sentinela chegou ao simulador
    assert leitor.nomes == ["SNCAP_TESTE"] and _envios(app)[0].modo == "pre_producao"
    paginas += [confirmar, r, cliente.get(r.headers["location"]), cliente.get("/envio"), cliente.get(f"/ficheiros/{fid}"),
                cliente.get(f"/ficheiros/{fid}/enviar"), cliente.get("/")]
    for pagina in paginas:
        assert SENHA_SENTINELA not in pagina.text
    for pasta in (config.pasta_arquivo, config.pasta_validados, config.pasta_entrada):
        for ficheiro in pasta.rglob("*"):
            if ficheiro.is_file():
                assert SENHA_SENTINELA.encode() not in ficheiro.read_bytes(), ficheiro
    app.state.fabrica.kw["bind"].dispose()
    ligacao = sqlite3.connect(config.base_dados)
    try:
        tabelas = [t for (t,) in ligacao.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        assert "envio" in tabelas and "auditoria" in tabelas
        for tabela in tabelas:
            for linha in ligacao.execute(f'SELECT * FROM "{tabela}"'):
                for valor in linha:
                    assert SENHA_SENTINELA not in str(valor), tabela
    finally:
        ligacao.close()
    assert SENHA_SENTINELA.encode() not in config.base_dados.read_bytes()


# --- Lote 5 (T5.5): detalhe do envio, «Verificar agora», botão «Enviar…» e bloco «Envios» no relatório -------------


def _enviar_pela_pagina(amb) -> int:
    corpo = "&".join(f"{k}={v}" for k, v in _confirmar(amb).items()) + "&confirmo=sim"
    r = _enviar(amb, corpo)
    assert r.status_code == 303 and r.headers["location"].startswith("/envios/"), r.text
    return int(r.headers["location"].removeprefix("/envios/"))


def _inserir_envio(amb, **campos) -> int:
    with amb.app.state.fabrica() as sessao:
        f = sessao.scalars(select(Ficheiro)).one()
        valores = dict(
            ficheiro_id=f.id, versao_id=f.versoes[-1].id, modo="simulado", autor="teste", ano=2026,
            tipo_ficheiro="DTAS", periodo="001", designacao=NOME, sha256="0" * 64, tamanho=1, estado="ENVIADO",
            identificador="SIMULADO-aceite-1800000000000-0123abcd", n_consultas=0,
        )
        valores.update(campos)
        envio = Envio(**valores)
        sessao.add(envio)
        sessao.commit()
        return envio.id


def test_enviar_no_relatorio_so_num_pronto_e_o_bloco_dos_envios(amb):
    """I-114: o botão «Enviar…» abre a confirmação (GET); o bloco «Envios» liga ao detalhe."""
    assert f'action="/ficheiros/{amb.id}/enviar"' not in amb.pagina()  # VALIDO: ainda não se envia
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    html = amb.pagina()
    assert f'<form method="get" action="/ficheiros/{amb.id}/enviar">' in html and "Enviar…" in html
    assert 'id="envios"' not in html
    amb.simulador, _ = _injetar_simulador(amb.app)
    envio_id = _enviar_pela_pagina(amb)
    html = amb.pagina()
    assert 'id="envios"' in html and f'href="/envios/{envio_id}"' in html and "ENVIADO" in html
    assert len(amb.simulador.submissoes) == 1  # abrir o relatório não envia nada
    assert amb.cliente.post(f"/ficheiros/{amb.id}/revalidar").status_code == 303
    html = amb.pagina()  # revalidado: deixa de estar PRONTO; os envios continuam à vista
    assert f'action="/ficheiros/{amb.id}/enviar"' not in html and f'href="/envios/{envio_id}"' in html


def test_enviar_nao_aparece_num_pronto_do_014(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", periodo="014")
    amb = AmbWeb(tmp_path, {nome: construtor.dtas(periodo="014")})
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    with amb.app.state.fabrica() as sessao:
        sessao.scalars(select(Ficheiro)).one().estado = "PRONTO"  # posto à mão (o 014 fica VALIDADO_PARA_TDC)
        sessao.commit()
    assert f'action="/ficheiros/{amb.id}/enviar"' not in amb.pagina()


def test_o_detalhe_de_um_envio_rejeitado_mostra_o_relatorio_por_regra(amb):
    """Teste 39 (página): os `Registo` do relatório, o relatório guardado e os parâmetros."""
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    simulador, _ = _injetar_simulador(amb.app, cenario="rejeitado")
    envio_id = _enviar_pela_pagina(amb)
    html = amb.cliente.get(f"/envios/{envio_id}").text
    assert "ENVIADO" in html and 'action="/envios/' + str(envio_id) + '/verificar"' in html
    r = amb.cliente.post(f"/envios/{envio_id}/verificar")
    assert r.status_code == 303 and r.headers["location"] == f"/envios/{envio_id}"
    html = amb.cliente.get(r.headers["location"]).text
    for texto in ("REJEITADO", "Validado (simulado)", "Erro", "SIM-02", "Erro fictício do simulador (simulado).",
                  "Relatório XML guardado", "&lt;Relatorio&gt;", "Envio: simulado",
                  f"Ano 2026 · TipoFicheiro DTAS · Periodo 001 · DesignacaoFicheiro {NOME}"):
        assert texto in html, texto
    assert "/verificar" not in html  # final: sem «Verificar agora»
    assert 'href="/catalogo?' not in html  # SIM-02 não existe no catálogo
    assert len(simulador.submissoes) == 1 and amb.estado() == "PRONTO"


def test_o_numero_da_regra_liga_ao_catalogo_quando_existe(amb):
    relatorio = (
        "<?xml version='1.0' encoding='utf-8'?><Relatorio><Processamento>x</Processamento><Registos>"
        "<Registo><Tipo>Aviso</Tipo><NumeroDaRegra>DTAS-001</NumeroDaRegra><Mensagem>m1</Mensagem>"
        "<ReferenteAosIDs><ID>7</ID><ID>8</ID></ReferenteAosIDs></Registo>"
        "<Registo><Tipo>Erro</Tipo><NumeroDaRegra>SIM-02</NumeroDaRegra><Mensagem>m2</Mensagem>"
        "<ReferenteAosIDs/></Registo></Registos></Relatorio>"
    )
    envio_id = _inserir_envio(amb, estado="REJEITADO", relatorio_xml=relatorio)
    html = amb.cliente.get(f"/envios/{envio_id}").text
    assert '<a href="/catalogo?perfil=NT2017#catalogo-DTAS-001">DTAS-001</a>' in html
    assert ">SIM-02<" in html and "catalogo-SIM-02" not in html
    assert "7, 8" in html
    assert 'id="catalogo-DTAS-001"' in amb.cliente.get("/catalogo?perfil=NT2017").text


def test_verificar_agora_consulta_e_num_envio_final_nao(amb):
    """Teste 43."""
    assert amb.preparar(f"versao_id={amb.versao_id()}").status_code == 303
    simulador, _ = _injetar_simulador(amb.app)
    envio_id = _enviar_pela_pagina(amb)
    assert simulador.consultas == []
    r = amb.cliente.post(f"/envios/{envio_id}/verificar")
    assert r.status_code == 303 and r.headers["location"] == f"/envios/{envio_id}"
    assert len(simulador.consultas) == 1 and _envios(amb.app)[0].estado == "ACEITE"
    r = amb.cliente.post(f"/envios/{envio_id}/verificar")
    assert r.status_code == 303 and len(simulador.consultas) == 1  # já final: não consulta
    assert len(simulador.submissoes) == 1
    assert amb.cliente.get(f"/envios/{envio_id}/verificar").status_code == 405
    assert amb.cliente.post("/envios/999/verificar").status_code == 404
    assert amb.cliente.post(f"/envios/{2**31}/verificar").status_code == 404
    assert amb.cliente.get("/envios/999").status_code == 404 and amb.cliente.get(f"/envios/{2**31}").status_code == 404
    assert simulador.consultas == [simulador.submissoes[0].identificador]


def test_um_envio_de_outro_modo_diz_porque_nao_se_consulta(amb):
    """Teste 42 (página)."""
    simulador, _ = _injetar_simulador(amb.app)
    envio_id = _inserir_envio(amb, modo="pre_producao")
    html = amb.cliente.get(f"/envios/{envio_id}").text
    assert "foi feito no modo pre_producao e a aplicação está no modo simulado" in html
    assert "/verificar" not in html and "pré-produção do S3CP" in html
    r = amb.cliente.post(f"/envios/{envio_id}/verificar")
    assert r.status_code == 409 and "foi feito no modo pre_producao" in r.text and "Nada foi consultado." in r.text
    assert simulador.pedidos == 0 and _envios(amb.app)[0].n_consultas == 0


def test_o_detalhe_de_uma_falha_de_comunicacao_avisa_para_confirmar_no_portal(amb):
    envio_id = _inserir_envio(amb, estado="FALHA_COMUNICACAO", identificador=None, mensagem="falha na ligação")
    html = amb.cliente.get(f"/envios/{envio_id}").text
    assert "Resultado desconhecido: o S3CP pode ter recebido o ficheiro: confirme no portal" in html
    assert "falha na ligação" in html and "/verificar" not in html
