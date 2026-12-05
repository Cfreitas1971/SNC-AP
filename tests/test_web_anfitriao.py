"""Lote 7 da Fase 5 (E-131 1.11; P-52): defesa contra a religação de DNS pelo `Host` do pedido.

Uma página de outro sítio cujo nome passe a apontar para 127.0.0.1 manda o seu próprio nome no `Host` e, para o
navegador, tem a mesma origem que a aplicação (`Sec-Fetch-Site: same-origin`, `Origin` igual ao `Host`): a F4a-T13
deixa-a passar. O `TrustedHostMiddleware` só aceita 127.0.0.1, localhost e o `SNCAP_ANFITRIAO` configurado.
Só `TestClient` sobre `criar_app` com configuração temporária e o DTAS sintético do construtor.
"""
from __future__ import annotations

import re
from dataclasses import replace

import pytest
from sqlalchemy import select
from starlette.routing import Route

from app.core.modelos import Versao
from app.web.main import anfitrioes_aceites, criar_app
from conftest import cliente_web, config_temporaria
from test_web_formulario import A_111, JUSTIFICACAO
from test_web_origem import CORPO_MINIMO, FORMULARIO, AmbienteOrigem, _envio_pendente

ESTRANHO = "exemplo.invalid"
# O que o navegador manda a partir da página religada: o nome dela no `Host` e no `Origin`, e mesma origem.
RELIGADO = {"Host": ESTRANHO, "Origin": f"http://{ESTRANHO}", "Sec-Fetch-Site": "same-origin"}


@pytest.fixture
def amb(tmp_path):
    return AmbienteOrigem(tmp_path)


def _afirmar_recusa(r) -> None:
    assert r.status_code == 400, r.text
    assert "Invalid host header" in r.text


def test_os_anfitrioes_aceites_sao_os_locais_e_o_configurado(tmp_path):
    config = config_temporaria(tmp_path)
    assert anfitrioes_aceites(config) == ["127.0.0.1", "localhost"]
    assert anfitrioes_aceites(replace(config, anfitriao="posto-sncap.local")) == [
        "127.0.0.1", "localhost", "posto-sncap.local",
    ]


@pytest.mark.parametrize("caminho", ["/", "/catalogo", "/ficheiros/{id}", "/ficheiros/{id}/formulario"])
@pytest.mark.parametrize("anfitriao", [ESTRANHO, f"{ESTRANHO}:8000", "testserver", "127.0.0.2", "localhost.invalid"])
def test_get_com_anfitriao_estranho_e_recusado(amb, caminho, anfitriao):
    r = amb.cliente.get(caminho.format(id=amb.id), headers={"Host": anfitriao})
    _afirmar_recusa(r)
    assert "Envio" not in r.text  # nada da página passa


def test_post_ao_formulario_vindo_da_pagina_religada_e_recusado_e_nada_muda(amb):
    corpo = amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "123,00"}, justificacao=JUSTIFICACAO)
    antes = amb.instantaneo()
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario", content=corpo, headers={**FORMULARIO, **RELIGADO})
    _afirmar_recusa(r)
    assert amb.instantaneo() == antes
    # controlo: o mesmo corpo, com o `Host` da aplicação, grava (a recusa vem do `Host`, não do corpo)
    aceite = {**RELIGADO, "Host": "127.0.0.1", "Origin": "http://127.0.0.1"}
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario", content=corpo, headers={**FORMULARIO, **aceite})
    assert r.status_code == 303, r.text
    with amb.app.state.fabrica() as sessao:
        assert [v.origem for v in sessao.scalars(select(Versao).order_by(Versao.numero))] == ["SAP", "CORRECAO"]


def test_todas_as_rotas_post_recusam_a_pagina_religada_e_nada_muda(amb):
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
        r = amb.cliente.post(caminho, content=CORPO_MINIMO, headers={**FORMULARIO, **RELIGADO})
        _afirmar_recusa(r)
        percorridas += 1
    assert percorridas >= 7
    assert amb.instantaneo() == antes


def test_ler_entrada_vinda_da_pagina_religada_nao_le_nada(tmp_path):
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    app = criar_app(config)
    _afirmar_recusa(cliente_web(app, follow_redirects=False).post("/ler-entrada", headers=RELIGADO))
    assert app.state.ultima_leitura is None


@pytest.mark.parametrize("anfitriao", ["127.0.0.1", "127.0.0.1:8000", "localhost", "localhost:8000", "LOCALHOST"])
def test_os_anfitrioes_locais_sao_aceites(amb, anfitriao):
    for caminho in ("/", f"/ficheiros/{amb.id}", "/catalogo"):
        assert amb.cliente.get(caminho, headers={"Host": anfitriao}).status_code == 200, caminho
    origem = f"http://{anfitriao}"
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/revalidar", headers={"Host": anfitriao, "Origin": origem, "Sec-Fetch-Site": "same-origin"}
    )
    assert r.status_code == 303, r.text


def test_o_anfitriao_configurado_e_aceite_e_outro_nao(tmp_path):
    config = replace(config_temporaria(tmp_path), anfitriao="posto-sncap.local")
    config.pasta_entrada.mkdir(parents=True)
    cliente = cliente_web(criar_app(config), follow_redirects=False)
    assert cliente.get("/", headers={"Host": "posto-sncap.local:8000"}).status_code == 200
    r = cliente.post("/ler-entrada", headers={"Host": "posto-sncap.local", "Origin": "http://posto-sncap.local"})
    assert r.status_code == 303, r.text
    _afirmar_recusa(cliente.get("/", headers={"Host": "outro-posto.local"}))


def test_o_anfitriao_e_verificado_antes_da_origem(amb):
    """Um pedido de fora com `Host` estranho para no `Host` (400), antes da regra da F4a-T13 (403)."""
    antes = amb.instantaneo()
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/revalidar",
        headers={"Host": ESTRANHO, "Origin": "https://malicioso.example", "Sec-Fetch-Site": "cross-site"},
    )
    _afirmar_recusa(r)
    assert amb.instantaneo() == antes
