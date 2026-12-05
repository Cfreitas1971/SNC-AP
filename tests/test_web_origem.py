"""E-131 (F4a-T13; testes 35 a 38 do plano da Fase 4a, 7.7): pedidos que mudam estado vindos de outros sítios.

Só `TestClient` sobre `criar_app` com configuração temporária e o DTAS sintético do construtor (nada de reais, nada
do posto). Os cabeçalhos `Origin` e `Sec-Fetch-Site` que o navegador põe simulam-se à mão; o `TestClient` não os
manda, como qualquer cliente que não seja um navegador.
"""
from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from starlette.datastructures import Headers
from starlette.routing import Route

import construtores as construtor
from app.core.modelos import Envio, Ficheiro, Preparacao, ResultadoRegra, Versao
from app.web.main import criar_app
from app.web.origem import motivo_de_recusa
from conftest import config_temporaria
from test_web_formulario import A_111, JUSTIFICACAO, NOME, Ambiente

DE_FORA = {"Origin": "https://malicioso.example", "Sec-Fetch-Site": "cross-site"}
DE_DENTRO = {"Origin": "http://testserver", "Sec-Fetch-Site": "same-origin"}
CORPO_MINIMO = "versao_base=1&acao=gravar&justificacao=x&v%3ADTAS111%3AA=123.00"
FORMULARIO = {"Content-Type": "application/x-www-form-urlencoded"}


def _cabecalhos(**campos: str) -> Headers:
    """Os cabeçalhos de um pedido a `http://testserver` (o `Host` do `TestClient`), mais os dados."""
    base = {"host": "testserver"}
    base.update({k.replace("_", "-"): v for k, v in campos.items()})
    return Headers(base)


class AmbienteOrigem(Ambiente):
    """O `Ambiente` do formulário, com o instantâneo alargado a tudo o que um pedido recusado não pode mexer."""

    def instantaneo(self) -> dict:
        base = super().instantaneo()
        with self.app.state.fabrica() as sessao:
            base["ficheiros"] = sessao.scalar(select(func.count()).select_from(Ficheiro))
            base["resultados"] = sessao.scalar(select(func.count()).select_from(ResultadoRegra))
            base["preparacoes"] = sessao.scalar(select(func.count()).select_from(Preparacao))
            base["envios"] = sessao.scalar(select(func.count()).select_from(Envio))
            # lote 5: uma consulta («Verificar agora») mudaria estes campos
            base["consultas"] = [
                (e.estado, e.n_consultas, e.mensagem, e.ultima_consulta_em, e.resposta_bruta)
                for e in sessao.scalars(select(Envio).order_by(Envio.id))
            ]
        base["arquivo"] = sorted(
            str(p.relative_to(self.config.pasta_arquivo)) for p in self.config.pasta_arquivo.rglob("*") if p.is_file()
        )
        base["validados"] = sorted(
            str(p.relative_to(self.config.pasta_validados))
            for p in self.config.pasta_validados.rglob("*")
            if p.is_file()
        )
        return base


@pytest.fixture
def amb(tmp_path):
    return AmbienteOrigem(tmp_path)


def _envio_pendente(amb) -> int:
    """Lote 5: um envio `ENVIADO` do modo `simulado`, que «Verificar agora» consultaria, para o `{envio_id}`."""
    with amb.app.state.fabrica() as sessao:
        ficheiro = sessao.get(Ficheiro, amb.id)
        envio = Envio(
            ficheiro_id=ficheiro.id, versao_id=ficheiro.versoes[-1].id, modo="simulado", autor="teste", ano=2026,
            tipo_ficheiro="DTAS", periodo="001", designacao=NOME, sha256="0" * 64, tamanho=1, estado="ENVIADO",
            identificador="SIMULADO-aceite-1-0123abcd", n_consultas=0,
        )
        sessao.add(envio)
        sessao.commit()
        return envio.id


# 35 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("metodo", ["GET", "HEAD", "OPTIONS"])
def test_a_regra_aceita_os_metodos_seguros_mesmo_de_fora(metodo):
    assert motivo_de_recusa(metodo, _cabecalhos(origin=DE_FORA["Origin"], sec_fetch_site="cross-site"), "http") is None


@pytest.mark.parametrize(
    "campos, aceite",
    [
        ({"sec_fetch_site": "cross-site"}, False),
        ({"sec_fetch_site": "same-site"}, False),
        ({"sec_fetch_site": "qualquer"}, False),
        ({"sec_fetch_site": "same-origin"}, True),
        ({"sec_fetch_site": "none"}, True),
        ({"sec_fetch_site": "Same-Origin"}, True),
        ({"origin": "https://malicioso.example"}, False),
        ({"origin": "null"}, False),
        ({"origin": "http://testserver:8001"}, False),
        ({"origin": "http://testserver.malicioso.example"}, False),
        ({"origin": "https://testserver"}, False),
        ({"origin": "http://testserver"}, True),
        ({"origin": "HTTP://TESTSERVER"}, True),
        ({}, True),
    ],
)
def test_a_regra_pela_tabela_da_f4a_t13(campos, aceite):
    motivo = motivo_de_recusa("POST", _cabecalhos(**campos), "http")
    assert (motivo is None) is aceite, motivo


def test_a_regra_recusa_a_origem_sem_host():
    assert motivo_de_recusa("POST", Headers({"origin": "http://testserver"}), "http") is not None


def test_o_sec_fetch_site_manda_sobre_a_origem():
    """Com `Sec-Fetch-Site` o `Origin` já não conta (ordem da tabela)."""
    assert motivo_de_recusa("POST", _cabecalhos(sec_fetch_site="none", origin="https://malicioso.example"), "http") is None
    assert motivo_de_recusa("POST", _cabecalhos(sec_fetch_site="cross-site", origin="http://testserver"), "http")


@pytest.mark.parametrize("metodo", ["PUT", "PATCH", "DELETE", "POST", "post"])
def test_a_regra_recusa_qualquer_metodo_que_mude_estado_vindo_de_fora(metodo):
    cab = _cabecalhos(origin=DE_FORA["Origin"], sec_fetch_site="cross-site")
    assert motivo_de_recusa(metodo, cab, "http") is not None


def test_o_motivo_nao_leva_mais_que_o_cabecalho():
    motivo = motivo_de_recusa("POST", _cabecalhos(origin="https://malicioso.example"), "http")
    assert motivo == "Origin: https://malicioso.example"


# 36 ---------------------------------------------------------------------------------------------------------


def _afirmar_recusa(r) -> None:
    assert r.status_code == 403, r.text
    assert r.headers["content-type"].startswith("text/html")
    assert "Pedido recusado" in r.text and "Envio: simulado" in r.text


@pytest.mark.parametrize(
    "cabecalhos",
    [
        DE_FORA,
        {"Origin": "https://malicioso.example"},
        {"Origin": "null"},
        {"Sec-Fetch-Site": "same-site", "Origin": "http://testserver:8001"},
    ],
    ids=["cross-site", "so-origin-estranha", "so-origin-null", "same-site"],
)
def test_o_pedido_de_fora_ao_formulario_e_recusado_e_nada_muda(amb, cabecalhos):
    antes = amb.instantaneo()
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/formulario", content=CORPO_MINIMO, headers={**FORMULARIO, **cabecalhos}
    )
    _afirmar_recusa(r)
    assert amb.instantaneo() == antes
    assert antes["versoes"] == 1 and antes["alteracoes"] == 0


def test_o_pedido_de_fora_a_ler_entrada_e_recusado_antes_de_ler_seja_o_que_for(tmp_path):
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    (config.pasta_entrada / NOME).write_bytes(construtor.dtas())
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    _afirmar_recusa(cliente.post("/ler-entrada", headers=DE_FORA))
    assert app.state.ultima_leitura is None
    with app.state.fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Ficheiro)) == 0


def test_o_pedido_de_fora_a_revalidar_e_recusado_e_nada_muda(amb):
    antes = amb.instantaneo()
    _afirmar_recusa(amb.cliente.post(f"/ficheiros/{amb.id}/revalidar", headers=DE_FORA))
    assert amb.instantaneo() == antes


def test_o_pedido_de_fora_a_calcular_com_json_como_texto_simples_e_recusado(amb):
    antes = amb.instantaneo()
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/formulario/calcular", content='{"versao_base": 1, "valores": {}}',
        headers={"Content-Type": "text/plain", **DE_FORA},
    )
    _afirmar_recusa(r)
    assert amb.instantaneo() == antes


def test_os_get_de_fora_continuam_a_abrir_as_paginas(amb):
    for caminho in ("/", f"/ficheiros/{amb.id}"):
        assert amb.cliente.get(caminho, headers=DE_FORA).status_code == 200, caminho


def test_a_recusa_regista_o_motivo_sem_o_corpo(amb, caplog):
    corpo_secreto = "versao_base=1&acao=gravar&justificacao=SEGREDO-DO-CORPO&v%3ADTAS111%3AA=123.00"
    with caplog.at_level("WARNING"):
        r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario", content=corpo_secreto, headers={**FORMULARIO, **DE_FORA})
    assert r.status_code == 403
    texto = "\n".join(registo.getMessage() for registo in caplog.records)
    assert "recusado" in texto and "cross-site" in texto and f"/ficheiros/{amb.id}/formulario" in texto
    assert "SEGREDO-DO-CORPO" not in texto and "123.00" not in texto


# 37 ---------------------------------------------------------------------------------------------------------


def test_o_formulario_sem_javascript_com_cabecalhos_de_mesma_origem_grava(amb):
    corpo = amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "123,00"}, justificacao=JUSTIFICACAO)
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario", content=corpo, headers={**FORMULARIO, **DE_DENTRO})
    assert r.status_code == 303, r.text
    with amb.app.state.fabrica() as sessao:
        versoes = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert [(v.numero, v.origem) for v in versoes] == [(1, "SAP"), (2, "CORRECAO")]


def test_o_recalculo_do_javascript_com_cabecalhos_de_mesma_origem_responde(amb):
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/formulario/calcular", json={"versao_base": 1, "valores": {}}, headers=DE_DENTRO
    )
    assert r.status_code == 200, r.text
    assert "celulas" in r.json()


@pytest.mark.parametrize("cabecalhos", [{"Origin": "http://testserver"}, {"Sec-Fetch-Site": "none"}])
def test_ler_entrada_de_um_navegador_legitimo_funciona(tmp_path, cabecalhos):
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    cliente = TestClient(criar_app(config), follow_redirects=False)
    assert cliente.post("/ler-entrada", headers=cabecalhos).status_code == 303


# 38 ---------------------------------------------------------------------------------------------------------


def test_todas_as_rotas_post_recusam_pedidos_de_fora_e_nada_muda(amb):
    """Como o percurso das rotas GET (E-045, E-130): percorre as rotas da aplicação. Uma rota `POST` nova (por
    exemplo o envio, da Fase 5) entra aqui sozinha; um parâmetro de caminho sem valor de teste falha."""
    valores = {"ficheiro_id": str(amb.id), "envio_id": str(_envio_pendente(amb))}
    antes = amb.instantaneo()
    percorridas = 0
    for rota in amb.app.routes:
        if not isinstance(rota, Route) or "POST" not in (rota.methods or ()):
            continue
        caminho = rota.path
        for nome in re.findall(r"\{(\w+)(?::\w+)?\}", rota.path):
            if nome not in valores:
                pytest.fail(f"rota {rota.path}: parâmetro sem valor de teste; acrescente-o ao teste")
            caminho = re.sub(r"\{" + nome + r"(?::\w+)?\}", valores[nome], caminho)
        r = amb.cliente.post(caminho, content=CORPO_MINIMO, headers={**FORMULARIO, **DE_FORA})
        assert r.status_code == 403, caminho
        assert "Pedido recusado" in r.text and "Envio: simulado" in r.text, caminho
        percorridas += 1
    # `/ler-entrada`, `/ficheiros/{id}/revalidar`, `…/formulario`, `…/formulario/calcular`, `…/preparar`, `…/enviar`
    # e `/envios/{envio_id}/verificar`
    assert percorridas >= 7
    assert amb.instantaneo() == antes
