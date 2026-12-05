"""F5, lote 5 (T5.5; F5-T7, F5-T9, F5-T10), testes 38 a 42 e 44: a consulta do relatório (`app/envio/servico.py`) e
o arranque da aplicação (`lifespan`).

Só o simulador local, ligado por `httpx.MockTransport` (sem sockets), e leitores de credenciais falsos; ficheiros
sintéticos, base e pastas temporárias. Consultar nunca submete: cada teste confere o que o simulador recebeu.
"""
from __future__ import annotations

import dataclasses
import logging
import sqlite3
import time
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.modelos import (
    A_SUBMETER,
    ACEITE,
    ACEITE_COM_AVISOS,
    EM_VALIDACAO_S3CP,
    ENVIADO,
    FALHA_COMUNICACAO,
    PRONTO,
    REJEITADO,
    RELATORIO_POR_LER,
    Auditoria,
    Envio,
)
from app.envio import ANFITRIAO_PRE_PRODUCAO, servico
from app.envio.cliente import ENDERECO_SIMULADOR, LIMITE_CORPO_BYTES, Cliente
from app.envio.credenciais import CredencialEmFalta
from app.envio.servico import (
    INTERVALOS_CONSULTA_S,
    MENSAGEM_SUBMISSAO_INTERROMPIDA,
    ErroEnvio,
    consultar_envio,
    consultar_pendentes,
    envios_a_consultar,
    fechar_submissoes_interrompidas,
    intervalo_seguinte,
)
from app.envio.simulador import Simulador
from app.web.main import criar_app
from conftest import SENHA_SENTINELA, LeitorFalso, RelogioFalso
from test_envio_cliente import CORPO_FAULT, RESPOSTAS_COM_CORPO
from test_envio_servico import Amb, _falhar_a_gravacao_da_resposta

T0 = datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)


def _cliente(simulador: Simulador, modo: str = "simulado", leitor=None) -> Cliente:
    leitor = leitor or LeitorFalso()
    http = httpx.Client(transport=httpx.MockTransport(simulador.tratar))
    return Cliente(http, ENDERECO_SIMULADOR, lambda: leitor("SNCAP_TESTE"), modo)


def _envio(amb: Amb, envio_id: int) -> Envio:
    with amb.fabrica() as sessao:
        return sessao.get(Envio, envio_id)


def _inserir_envio(amb: Amb, **campos) -> int:
    """Uma linha `envio` posta à mão (o ficheiro e a versão são os do DTAS sintético preparado)."""
    with amb.fabrica() as sessao:
        versao_id, sha = amb.pronta()
        valores = dict(
            ficheiro_id=amb.id_de(), versao_id=versao_id, modo="simulado", autor="teste", ano=2026,
            tipo_ficheiro="DTAS", periodo="001", designacao="x.xml", sha256=sha, tamanho=1, estado=ENVIADO,
            identificador="SIMULADO-aceite-1800000000000-0123abcd", n_consultas=0,
        )
        valores.update(campos)
        envio = Envio(**valores)
        sessao.add(envio)
        sessao.commit()
        return envio.id


@pytest.fixture
def amb(tmp_path):
    a = Amb(tmp_path)
    a.preparar()
    return a


# 38 ---------------------------------------------------------------------------------------------------------


def test_os_intervalos_da_f5_t10():
    assert [intervalo_seguinte(n) for n in range(1, 10)] == [30, 60, 120, 300, 600, 1800, 1800, 1800, 1800]
    assert INTERVALOS_CONSULTA_S == (30, 60, 120, 300, 600, 1800)


def test_resposta_demorada_enviado_em_validacao_aceite_com_intervalos_crescentes(amb):
    relogio = RelogioFalso()
    amb.simulador = Simulador("aceite", 100_000, relogio)
    resultado = amb.enviar()
    assert resultado.estado == ENVIADO and _envio(amb, resultado.envio_id).proxima_consulta_em is None
    agora = T0
    esperados = (30, 60, 120, 300, 600, 1800, 1800)
    with amb.cliente() as cliente:
        for n, intervalo in enumerate(esperados, start=1):
            assert envios_a_consultar(amb.config, amb.fabrica, agora) == [resultado.envio_id]
            [consulta] = consultar_pendentes(amb.config, amb.fabrica, cliente, agora)
            assert consulta.consultado and consulta.estado == EM_VALIDACAO_S3CP
            envio = _envio(amb, resultado.envio_id)
            assert (envio.estado, envio.n_consultas, envio.ultima_consulta_em) == (EM_VALIDACAO_S3CP, n, agora)
            assert envio.proxima_consulta_em - agora == timedelta(seconds=intervalo), n
            assert envio.estado_s3cp == "Em validação (simulado)" and envio.relatorio_xml is None
            # antes da próxima consulta, a passagem seguinte não o consulta
            antes = envio.proxima_consulta_em - timedelta(seconds=1)
            assert consultar_pendentes(amb.config, amb.fabrica, cliente, antes) == []
            agora = envio.proxima_consulta_em
        relogio.avancar(100_000)
        [consulta] = consultar_pendentes(amb.config, amb.fabrica, cliente, agora)
    envio = _envio(amb, resultado.envio_id)
    assert (consulta.estado, envio.estado, envio.n_consultas) == (ACEITE, ACEITE, len(esperados) + 1)
    assert envio.proxima_consulta_em is None and envio.estado_s3cp == "Validado (simulado)"
    assert "<Relatorio>" in envio.relatorio_xml and "Envelope" in envio.resposta_bruta
    assert envios_a_consultar(amb.config, amb.fabrica, agora + timedelta(days=1)) == []  # final: não se consulta
    assert len(amb.simulador.submissoes) == 1 and len(amb.simulador.consultas) == len(esperados) + 1
    assert amb.estado() == PRONTO  # F5-T5: o ficheiro não muda no modo simulado
    with amb.fabrica() as sessao:
        detalhes = [a.detalhe for a in sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio_consulta"))]
    assert len(detalhes) == 2  # ENVIADO → EM_VALIDACAO_S3CP e EM_VALIDACAO_S3CP → ACEITE
    assert f"passou de {ENVIADO} a {EM_VALIDACAO_S3CP}" in detalhes[0]
    assert f"passou de {EM_VALIDACAO_S3CP} a {ACEITE}" in detalhes[1]


# 39 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "cenario, estado",
    [
        ("aceite", ACEITE),
        ("aceite_com_avisos", ACEITE_COM_AVISOS),
        ("rejeitado", REJEITADO),
        ("tipo_desconhecido", RELATORIO_POR_LER),
    ],
)
def test_o_estado_final_vem_do_relatorio(tmp_path, cenario, estado):
    a = Amb(tmp_path, cenario=cenario)
    a.preparar()
    resultado = a.enviar()
    with a.cliente() as cliente:
        consulta = consultar_envio(a.config, a.fabrica, cliente, resultado.envio_id, T0)
    envio = _envio(a, resultado.envio_id)
    assert consulta.estado == envio.estado == estado
    assert envio.proxima_consulta_em is None and envio.n_consultas == 1
    if estado == RELATORIO_POR_LER:
        assert envio.mensagem == "Tipo de registo desconhecido"
    if estado == REJEITADO:
        assert "SIM-02" in envio.relatorio_xml
    assert len(a.simulador.submissoes) == 1 and a.estado() == PRONTO


def test_resultado_0_continua_pendente_com_a_mensagem(tmp_path):
    a = Amb(tmp_path, cenario="resultado_0")
    a.preparar()
    resultado = a.enviar()
    with a.cliente() as cliente:
        consultar_envio(a.config, a.fabrica, cliente, resultado.envio_id, T0)
        envio = _envio(a, resultado.envio_id)
        assert envio.estado == ENVIADO and envio.n_consultas == 1
        assert envio.mensagem == "Resultado 0: Não foi possível obter a informação do ficheiro (simulado)."
        assert envio.proxima_consulta_em == T0 + timedelta(seconds=30)
        consultar_pendentes(a.config, a.fabrica, cliente, envio.proxima_consulta_em)
    assert _envio(a, resultado.envio_id).n_consultas == 2 and len(a.simulador.submissoes) == 1


def test_um_envio_ja_final_nao_se_consulta(amb):
    resultado = amb.enviar()
    with amb.cliente() as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
        consultas = len(amb.simulador.consultas)
        segunda = consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    assert not segunda.consultado and segunda.estado == ACEITE and "não há relatório a consultar" in segunda.motivo
    assert len(amb.simulador.consultas) == consultas and _envio(amb, resultado.envio_id).n_consultas == 1


@pytest.mark.parametrize("estado", [A_SUBMETER, FALHA_COMUNICACAO, "ERRO_SUBMISSAO"])
def test_so_se_consultam_os_enviados_e_em_validacao(amb, estado):
    _inserir_envio(amb, estado=estado, identificador=None)
    with amb.cliente() as cliente:
        assert consultar_pendentes(amb.config, amb.fabrica, cliente, T0) == []
    assert amb.simulador.pedidos == 0


def test_envio_inexistente_da_404(amb):
    with amb.cliente() as cliente, pytest.raises(ErroEnvio) as erro:
        consultar_envio(amb.config, amb.fabrica, cliente, 999, T0)
    assert erro.value.codigo_http == 404


# 40 ---------------------------------------------------------------------------------------------------------


def _injetar(app, simulador: Simulador, modo: str = "simulado") -> None:
    app.state.criar_cliente_envio = lambda: _cliente(simulador, modo)


def _esperar(condicao, segundos: float = 10.0) -> bool:
    fim = time.time() + segundos
    while time.time() < fim:
        if condicao():
            return True
        time.sleep(0.05)
    return condicao()


def test_reinicio_a_meio_a_consulta_retoma_ao_arrancar_sem_nova_submissao(amb):
    relogio = RelogioFalso()
    amb.simulador = Simulador("aceite", 20, relogio)
    resultado = amb.enviar()
    with amb.cliente() as cliente:  # uma consulta antes de parar, numa hora já passada
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, datetime.now(timezone.utc) - timedelta(hours=1))
    assert _envio(amb, resultado.envio_id).estado == EM_VALIDACAO_S3CP
    amb.fabrica.kw["bind"].dispose()  # a aplicação A fecha-se

    relogio.avancar(30)
    novo = Simulador("aceite", 20, relogio)  # o simulador da aplicação B, com o mesmo relógio
    app = criar_app(amb.config)
    _injetar(app, novo)
    with TestClient(app):  # gestor de contexto: o `lifespan` corre
        assert _esperar(lambda: _envio(amb, resultado.envio_id).estado == ACEITE)
    envio = _envio(amb, resultado.envio_id)
    assert envio.n_consultas == 2 and envio.relatorio_xml
    assert novo.submissoes == [] and novo.consultas == [resultado.identificador]
    assert len(amb.simulador.submissoes) == 1


def test_a_consulta_em_segundo_plano_sobrevive_a_um_erro(amb, monkeypatch):
    resultado = amb.enviar()
    chamadas = []
    original = servico.consultar_pendentes

    def falha_uma_vez(*args, **kwargs):
        chamadas.append(1)
        if len(chamadas) == 1:
            raise RuntimeError("falha simulada")
        return original(*args, **kwargs)

    monkeypatch.setattr("app.web.envio.consultar_pendentes", falha_uma_vez)
    monkeypatch.setattr("app.web.envio.CICLO_CONSULTA_S", 0.05)
    app = criar_app(amb.config)
    _injetar(app, amb.simulador)
    with TestClient(app):
        assert _esperar(lambda: _envio(amb, resultado.envio_id).estado == ACEITE)
    assert len(chamadas) >= 2 and len(amb.simulador.submissoes) == 1


# 41 ---------------------------------------------------------------------------------------------------------


def _arrancar_e_parar(config, simulador: Simulador) -> None:
    app = criar_app(config)
    _injetar(app, simulador)
    with TestClient(app):
        pass


def test_a_submeter_no_arranque_passa_a_falha_comunicacao_sem_submeter(amb):
    envio_id = _inserir_envio(amb, estado=A_SUBMETER, identificador=None)
    simulador = Simulador("aceite", 0, RelogioFalso())
    _arrancar_e_parar(amb.config, simulador)
    envio = _envio(amb, envio_id)
    assert envio.estado == FALHA_COMUNICACAO and envio.mensagem == MENSAGEM_SUBMISSAO_INTERROMPIDA
    assert MENSAGEM_SUBMISSAO_INTERROMPIDA.startswith("a resposta da submissão não ficou gravada: ")
    assert simulador.pedidos == 0
    with amb.fabrica() as sessao:
        [auditoria] = sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio_interrompido")).all()
    assert f"envio {envio_id}" in auditoria.detalhe and "confirme no portal" in auditoria.detalhe
    _arrancar_e_parar(amb.config, simulador)  # um segundo arranque não muda nada
    assert _envio(amb, envio_id).estado == FALHA_COMUNICACAO and simulador.pedidos == 0
    with amb.fabrica() as sessao:
        assert len(sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio_interrompido")).all()) == 1


def test_a_submeter_de_pre_producao_no_arranque_de_uma_aplicacao_simulada_tambem_se_fecha(amb):
    """E-192, I-121: no arranque fecham-se os `A_SUBMETER` de qualquer modo, não só os do modo da aplicação."""
    assert amb.config.modo_envio == "simulado"
    ppr = _inserir_envio(amb, estado=A_SUBMETER, identificador=None, modo="pre_producao")
    simulado = _inserir_envio(amb, estado=A_SUBMETER, identificador=None, modo="simulado")
    simulador = Simulador("aceite", 0, RelogioFalso())
    _arrancar_e_parar(amb.config, simulador)
    for envio_id in (ppr, simulado):
        envio = _envio(amb, envio_id)
        assert envio.estado == FALHA_COMUNICACAO and envio.mensagem == MENSAGEM_SUBMISSAO_INTERROMPIDA, envio_id
    assert simulador.pedidos == 0
    with amb.fabrica() as sessao:
        auditorias = sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio_interrompido")).all()
    assert len(auditorias) == 2
    [do_ppr] = [a for a in auditorias if f"envio {ppr} " in a.detalhe]
    assert "modo pre_producao" in do_ppr.detalhe


def test_resposta_nao_gravada_fica_falha_comunicacao_no_arranque_e_a_versao_volta_a_poder_enviar(amb, monkeypatch):
    """E-184: a resposta não se gravou (a linha ficou A_SUBMETER); o arranque seguinte fecha-a."""
    monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))
    contagem = _falhar_a_gravacao_da_resposta(amb.fabrica)
    try:
        resultado = amb.enviar()
    finally:
        contagem["desligar"]()
    assert not resultado.resposta_gravada and _envio(amb, resultado.envio_id).estado == A_SUBMETER
    with pytest.raises(ErroEnvio, match="em curso"):
        amb.enviar()
    novo = Simulador("aceite", 0, RelogioFalso())
    _arrancar_e_parar(amb.config, novo)
    envio = _envio(amb, resultado.envio_id)
    assert envio.estado == FALHA_COMUNICACAO and envio.mensagem == MENSAGEM_SUBMISSAO_INTERROMPIDA
    assert novo.pedidos == 0 and len(amb.simulador.submissoes) == 1
    assert amb.enviar().estado == ENVIADO  # confirmação nova: já não está em curso
    assert len(amb.simulador.submissoes) == 2


def test_fechar_submissoes_interrompidas_so_mexe_nas_a_submeter(amb):
    ids = {estado: _inserir_envio(amb, estado=estado) for estado in (A_SUBMETER, ENVIADO, EM_VALIDACAO_S3CP, ACEITE)}
    assert fechar_submissoes_interrompidas(amb.fabrica) == 1
    assert {e: _envio(amb, i).estado for e, i in ids.items()} == {
        A_SUBMETER: FALHA_COMUNICACAO, ENVIADO: ENVIADO, EM_VALIDACAO_S3CP: EM_VALIDACAO_S3CP, ACEITE: ACEITE,
    }


# 42 ---------------------------------------------------------------------------------------------------------


def test_um_envio_de_pre_producao_nao_se_consulta_em_simulado(amb):
    envio_id = _inserir_envio(amb, modo="pre_producao")
    with amb.cliente() as cliente:
        assert envios_a_consultar(amb.config, amb.fabrica, T0) == []
        assert consultar_pendentes(amb.config, amb.fabrica, cliente, T0) == []
        with pytest.raises(ErroEnvio, match="modo pre_producao e a aplicação está no modo simulado") as erro:
            consultar_envio(amb.config, amb.fabrica, cliente, envio_id, T0)
    assert erro.value.codigo_http == 409
    assert amb.simulador.pedidos == 0 and _envio(amb, envio_id).n_consultas == 0


def test_um_envio_simulado_nao_se_consulta_em_pre_producao(amb):
    envio_id = _inserir_envio(amb, modo="simulado")
    config = dataclasses.replace(
        amb.config, modo_envio="pre_producao", s3cp_endereco=f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"
    )
    with _cliente(amb.simulador, "pre_producao") as cliente:
        assert consultar_pendentes(config, amb.fabrica, cliente, T0) == []
        with pytest.raises(ErroEnvio, match="modo simulado e a aplicação está no modo pre_producao"):
            consultar_envio(config, amb.fabrica, cliente, envio_id, T0)
    assert amb.simulador.pedidos == 0


def test_um_cliente_de_outro_modo_e_recusado(amb):
    _inserir_envio(amb)
    with _cliente(amb.simulador, "pre_producao") as cliente:
        with pytest.raises(ValueError, match="modo"):
            consultar_pendentes(amb.config, amb.fabrica, cliente, T0)
        with pytest.raises(ValueError, match="modo"):
            consultar_envio(amb.config, amb.fabrica, cliente, 1, T0)
    assert amb.simulador.pedidos == 0


# 44 ---------------------------------------------------------------------------------------------------------


def test_falha_de_rede_numa_consulta_continua_pendente_sem_submeter(amb):
    resultado = amb.enviar()
    falha = Simulador("falha_rede", 0, RelogioFalso())
    with _cliente(falha) as cliente:
        consulta = consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    envio = _envio(amb, resultado.envio_id)
    assert consulta.consultado and envio.estado == ENVIADO and envio.n_consultas == 1
    assert envio.resposta_bruta is None
    assert envio.mensagem.startswith("consulta 1 sem resposta: falha na ligação")
    assert envio.proxima_consulta_em == T0 + timedelta(seconds=30)
    assert falha.submissoes == [] and falha.pedidos == 1 and len(amb.simulador.submissoes) == 1
    with amb.cliente() as cliente:  # na consulta seguinte, com a rede de volta, termina
        consultar_pendentes(amb.config, amb.fabrica, cliente, T0 + timedelta(seconds=30))
    assert _envio(amb, resultado.envio_id).estado == ACEITE and len(amb.simulador.submissoes) == 1


def test_credencial_em_falta_ou_soap_fault_numa_consulta_continuam_pendentes(amb):
    resultado = amb.enviar()

    def sem_credencial(nome):
        raise CredencialEmFalta(f"A credencial {nome} não existe (teste).")

    with _cliente(amb.simulador, leitor=sem_credencial) as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    envio = _envio(amb, resultado.envio_id)
    assert envio.estado == ENVIADO and "A credencial SNCAP_TESTE não existe" in envio.mensagem
    assert envio.resposta_bruta is None
    assert amb.simulador.consultas == []  # nada saiu do PC
    recusa = Simulador("aceite", 0, RelogioFalso(), senha_esperada="outra")
    with _cliente(recusa) as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    envio = _envio(amb, resultado.envio_id)
    assert envio.estado == ENVIADO and envio.n_consultas == 2
    assert "o S3CP recusou a consulta: simulado: autenticação recusada" in envio.mensagem
    assert "autenticação recusada" in envio.resposta_bruta
    assert recusa.submissoes == [] and len(amb.simulador.submissoes) == 1


def test_erro_inesperado_numa_consulta_so_deixa_o_tipo(amb, caplog):
    resultado = amb.enviar()

    def rebenta(pedido):
        raise ZeroDivisionError("pormenor que não deve aparecer")

    http = httpx.Client(transport=httpx.MockTransport(rebenta))
    with Cliente(http, ENDERECO_SIMULADOR, lambda: ("u", "s"), "simulado") as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    envio = _envio(amb, resultado.envio_id)
    assert envio.estado == ENVIADO and envio.mensagem.endswith("(ZeroDivisionError)")
    assert "pormenor que não deve aparecer" not in envio.mensagem + caplog.text


def _onde_esta(amb: Amb, texto: str) -> list[tuple[str, str]]:
    """(tabela, coluna) de cada valor da base que contém `texto` (fecha antes as ligações da fábrica)."""
    amb.fabrica.kw["bind"].dispose()
    achados = []
    ligacao = sqlite3.connect(amb.config.base_dados)
    try:
        for (tabela,) in ligacao.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
            cursor = ligacao.execute(f'SELECT * FROM "{tabela}"')
            colunas = [d[0] for d in cursor.description]
            for linha in cursor:
                achados += [(tabela, c) for c, valor in zip(colunas, linha) if texto in str(valor)]
    finally:
        ligacao.close()
    return achados


def _sem_senha_na_base(amb: Amb) -> None:
    assert _onde_esta(amb, SENHA_SENTINELA) == []


def test_senha_sentinela_nao_fica_da_consulta(amb, caplog):
    """Como o teste 37, nas consultas: a senha só vai no `AuthUser` (o simulador recusa-a se for outra)."""
    caplog.set_level(logging.DEBUG)
    amb.simulador = Simulador("rejeitado", 0, RelogioFalso(), senha_esperada=SENHA_SENTINELA)
    resultado = amb.enviar()
    with amb.cliente() as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    assert _envio(amb, resultado.envio_id).estado == REJEITADO  # a senha chegou ao simulador
    assert SENHA_SENTINELA not in caplog.text
    _sem_senha_na_base(amb)


def test_a_senha_e_o_corpo_na_consulta_que_falha(amb, caplog):
    """E-191, I-125: na consulta que falha, o corpo da resposta vai só para a `resposta_bruta`, nunca para o log; a
    senha não fica em lado nenhum."""
    caplog.set_level(logging.DEBUG)
    resultado = amb.enviar()
    marca = "CORPO-DE-TESTE-503"
    with _resposta(amb, 503, f"<html>{marca}</html>".encode("utf-8")) as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    assert marca in _envio(amb, resultado.envio_id).resposta_bruta
    assert SENHA_SENTINELA not in caplog.text and marca not in caplog.text
    _sem_senha_na_base(amb)
    assert _onde_esta(amb, marca) == [("envio", "resposta_bruta")]
    with _resposta(amb, 500, CORPO_FAULT) as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0 + timedelta(seconds=30))
    envio = _envio(amb, resultado.envio_id)
    assert envio.resposta_bruta == CORPO_FAULT.decode("utf-8") and envio.n_consultas == 2
    assert SENHA_SENTINELA not in caplog.text and marca not in caplog.text
    _sem_senha_na_base(amb)
    assert _onde_esta(amb, marca) == []
    assert ("envio", "resposta_bruta") in _onde_esta(amb, "<faultcode>soap:Server</faultcode>")


# E-191 ------------------------------------------------------------------------------------------------------


def _resposta(amb: Amb, estado_http: int, corpo: bytes) -> Cliente:
    """Cliente do `amb` com uma resposta fixa; confirma que o pedido leva a senha (a resposta não)."""

    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content
        return httpx.Response(estado_http, content=corpo)

    return amb.cliente(httpx.MockTransport(tratar))


_MENSAGENS_DA_FALHA = {
    "http_503": "consulta 1 sem resposta: resposta ilegível (HTTP 503)",
    "corpo_vazio": "consulta 1 sem resposta: resposta ilegível (HTTP 200)",
    "dataset_outra_forma": "consulta 1 sem resposta: resposta ilegível (HTTP 200)",
    "fault_500": "consulta 1 sem resposta: o S3CP recusou a consulta: Erro interno (teste)",
    "dataset_legivel_com_http_202": "consulta 1 sem resposta: resposta HTTP 202 inesperada",
}


@pytest.mark.parametrize("caso", list(_MENSAGENS_DA_FALHA))
def test_a_consulta_que_falha_guarda_a_resposta_recebida(amb, caso):
    resultado = amb.enviar()
    if caso == "dataset_legivel_com_http_202":  # o corpo de um relatório bom (atraso 0), com HTTP 202
        corpos = []

        def tratar(pedido):
            corpos.append(amb.simulador.tratar(pedido).content)
            return httpx.Response(202, content=corpos[-1])

        cliente = amb.cliente(httpx.MockTransport(tratar))
    else:
        estado_http, corpo, _ = RESPOSTAS_COM_CORPO[caso]
        cliente = _resposta(amb, estado_http, corpo)
    with cliente:
        consulta = consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    if caso == "dataset_legivel_com_http_202":
        [corpo] = corpos
        assert b"<Relatorio>" in corpo or b"&lt;Relatorio&gt;" in corpo  # o relatório existia
    envio = _envio(amb, resultado.envio_id)
    assert envio.resposta_bruta == corpo.decode("utf-8")
    if caso == "corpo_vazio":
        assert envio.resposta_bruta == "" and envio.resposta_bruta is not None
    assert consulta.estado == envio.estado == ENVIADO and envio.n_consultas == 1
    assert envio.mensagem.startswith(_MENSAGENS_DA_FALHA[caso])
    assert envio.relatorio_xml is None and envio.estado_s3cp is None  # o corpo legível não se interpreta
    assert envio.proxima_consulta_em == T0 + timedelta(seconds=30)


def test_a_resposta_anterior_fica_se_a_consulta_seguinte_nao_recebe_nada(amb):
    relogio = RelogioFalso()
    amb.simulador = Simulador("aceite", 100_000, relogio)
    resultado = amb.enviar()
    corpos = []

    def gravar(pedido):
        resposta = amb.simulador.tratar(pedido)
        corpos.append(resposta.content)
        return httpx.Response(resposta.status_code, content=resposta.content)

    def sem_ligacao(pedido):
        raise httpx.ConnectError("x", request=pedido)

    def sem_credencial(nome):
        raise CredencialEmFalta(f"A credencial {nome} não existe (teste).")

    def consultar(cliente, n):
        with cliente:
            consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0 + timedelta(minutes=n))
        return _envio(amb, resultado.envio_id)

    envio = consultar(amb.cliente(httpx.MockTransport(gravar)), 1)
    a = corpos[-1].decode("utf-8")
    assert envio.estado == EM_VALIDACAO_S3CP and envio.resposta_bruta == a
    envio = consultar(amb.cliente(httpx.MockTransport(sem_ligacao)), 2)
    assert envio.resposta_bruta == a and envio.mensagem.startswith("consulta 2 sem resposta: falha na ligação")
    envio = consultar(_resposta(amb, 503, b"<html>503 de teste</html>"), 3)
    assert envio.resposta_bruta == "<html>503 de teste</html>"
    envio = consultar(amb.cliente(httpx.MockTransport(gravar)), 4)
    assert envio.resposta_bruta == corpos[-1].decode("utf-8") and len(corpos) == 2
    envio = consultar(_cliente(amb.simulador, leitor=sem_credencial), 5)
    assert envio.resposta_bruta == corpos[-1].decode("utf-8")
    assert envio.mensagem.startswith("consulta 5 sem resposta: A credencial SNCAP_TESTE não existe")
    assert envio.estado == EM_VALIDACAO_S3CP and envio.n_consultas == 5


def test_o_corpo_grande_fica_truncado_e_o_que_nao_e_utf8_fica_legivel(amb):
    resultado = amb.enviar()
    grande = b"x" * (LIMITE_CORPO_BYTES + 1000)
    marcador = f"\n[truncado: {len(grande)} bytes no total]"
    with _resposta(amb, 503, grande) as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0)
    bruta = _envio(amb, resultado.envio_id).resposta_bruta
    assert len(bruta.encode("utf-8")) == LIMITE_CORPO_BYTES + len(marcador.encode("utf-8"))
    assert bruta.endswith(f"[truncado: {len(grande)} bytes no total]")
    with _resposta(amb, 503, b"abc\x00\xff<x/>") as cliente:
        consultar_envio(amb.config, amb.fabrica, cliente, resultado.envio_id, T0 + timedelta(seconds=30))
    bruta = _envio(amb, resultado.envio_id).resposta_bruta
    assert bruta == "abc\ufffd\ufffd<x/>" and "\x00" not in bruta
