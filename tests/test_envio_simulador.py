"""F5, lote 2 (T5.3): o simulador local do S3CP pelo cliente (testes 14, 15, 16 e 23 do plano).

Sem rede: o simulador é a função de tratamento de um `httpx.MockTransport`. Relatórios fictícios.
"""
import base64

import httpx
import pytest
from lxml import etree

from app.core.modelos import ACEITE, ACEITE_COM_AVISOS, ENVIADO, REJEITADO
from app.envio import CENARIOS_SIMULADOR
from app.envio.cliente import ERRO_SUBMISSAO, FALHA_COMUNICACAO
from app.envio.contrato import (
    NS_S3CP,
    NS_SOAP,
    OPERACAO_CONSULTAR,
    OPERACAO_SUBMETER,
    RELATORIO_POR_LER,
    ErroDoServico,
    cabecalhos,
    envelope_consultar,
    envelope_submeter,
    ler_relatorio,
)
from app.envio.simulador import Simulador
from conftest import RelogioFalso, cliente_simulado

DOCUMENTO = b"\xef\xbb\xbf<?xml version=\"1.0\" encoding=\"utf-8\"?>\r\n<DTAS>\r\n</DTAS>\r\n"
PARAMETROS = (2026, "DTAS", "011", "5034501892026011DTAS.xml", DOCUMENTO)

# Estado final do relatório de cada cenário com identificador.
FINAIS = {
    "aceite": ACEITE,
    "aceite_com_avisos": ACEITE_COM_AVISOS,
    "rejeitado": REJEITADO,
    "tipo_desconhecido": RELATORIO_POR_LER,
}


def _ciclo(cenario: str, atraso_s: int = 20):
    relogio = RelogioFalso()
    simulador = Simulador(cenario, atraso_s=atraso_s, relogio=relogio)
    return simulador, relogio, cliente_simulado(simulador)


# 14 ----------------------------------------------------------------------------------------------


def test_os_cenarios_cobrem_a_lista_da_configuracao():
    assert set(FINAIS) | {"resultado_0", "erro_submissao", "falha_rede", "falha_depois_de_receber"} == set(
        CENARIOS_SIMULADOR
    )


@pytest.mark.parametrize("cenario", sorted(FINAIS))
def test_ciclo_dos_cenarios_com_relatorio(cenario):
    simulador, relogio, cliente = _ciclo(cenario)
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ENVIADO
    assert resultado.identificador.startswith(f"SIMULADO-{cenario}-")
    assert resultado.mensagem is None
    [recebida] = simulador.submissoes
    assert recebida.documento == DOCUMENTO  # byte a byte
    assert (recebida.ano, recebida.tipo_ficheiro, recebida.periodo, recebida.designacao) == PARAMETROS[:4]
    relogio.avancar(20)
    linha = cliente.consultar(resultado.identificador)
    assert linha.resultado == "1"
    assert "simulado" in linha.mensagem
    lido = ler_relatorio(linha.relatorio)
    assert lido.estado == FINAIS[cenario]
    assert all("simulado" in r.mensagem for r in lido.registos)
    if cenario == "tipo_desconhecido":
        # Alteração da F5-T7 (plano, secção 14): um Tipo desconhecido e um Aviso, sem Erro.
        tipos = [r.tipo for r in lido.registos]
        assert "Aviso" in tipos and "Erro" not in tipos
        assert lido.motivo == "Tipo de registo desconhecido"
    assert simulador.pedidos == 2


def test_ciclo_resultado_0():
    simulador, relogio, cliente = _ciclo("resultado_0")
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ENVIADO
    relogio.avancar(3600)
    linha = cliente.consultar(resultado.identificador)
    assert linha.resultado == "0"
    assert "simulado" in linha.mensagem
    assert linha.relatorio is None


def test_ciclo_erro_submissao():
    simulador, _, cliente = _ciclo("erro_submissao")
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ERRO_SUBMISSAO
    assert resultado.identificador is None
    assert resultado.mensagem.startswith("Erro")
    assert "simulado" in resultado.mensagem
    assert len(simulador.submissoes) == 1  # o serviço recebeu e recusou


def test_ciclo_falha_rede_nao_regista_nada():
    simulador, _, cliente = _ciclo("falha_rede")
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert resultado.identificador is None
    assert resultado.mensagem
    assert simulador.submissoes == []
    assert simulador.pedidos == 1  # sem repetição


def test_ciclo_falha_depois_de_receber_regista_uma_e_nao_repete():
    simulador, _, cliente = _ciclo("falha_depois_de_receber")
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == FALHA_COMUNICACAO
    assert resultado.identificador is None
    assert "tempo de espera esgotado" in resultado.mensagem
    assert len(simulador.submissoes) == 1
    assert simulador.pedidos == 1


def test_identificador_desconhecido_da_resultado_0():
    _, _, cliente = _ciclo("aceite")
    for identificador in ("ID-QUALQUER", "SIMULADO-erro_submissao-1-0123abcd", ""):
        linha = cliente.consultar(identificador)
        assert linha.resultado == "0"
        assert "simulado" in linha.mensagem


# 15 ----------------------------------------------------------------------------------------------


def test_resposta_demorada():
    simulador, relogio, cliente = _ciclo("aceite", atraso_s=120)
    identificador = cliente.submeter(*PARAMETROS).identificador
    for passo in (0, 60, 59):
        relogio.avancar(passo)
        linha = cliente.consultar(identificador)
        assert linha.resultado == "1"
        assert linha.relatorio == b""  # ainda sem relatório
        assert linha.estado_do_ficheiro
    relogio.avancar(1)
    linha = cliente.consultar(identificador)
    assert linha.resultado == "1"
    assert ler_relatorio(linha.relatorio).estado == ACEITE
    assert simulador.consultas == [identificador] * 4


# 16 ----------------------------------------------------------------------------------------------


def test_identificador_sobrevive_ao_reinicio():
    relogio = RelogioFalso()
    primeiro = Simulador("rejeitado", atraso_s=30, relogio=relogio)
    identificador = cliente_simulado(primeiro).submeter(*PARAMETROS).identificador
    relogio.avancar(30)
    antes = cliente_simulado(primeiro).consultar(identificador)

    # Instância nova (reinício), mesmo relógio e até com outro cenário configurado: o identificador manda.
    segundo = Simulador("aceite", atraso_s=30, relogio=relogio)
    depois = cliente_simulado(segundo).consultar(identificador)
    assert segundo.submissoes == []
    assert depois.resultado == antes.resultado == "1"
    assert ler_relatorio(depois.relatorio).estado == ler_relatorio(antes.relatorio).estado == REJEITADO
    assert [r.numero_da_regra for r in ler_relatorio(depois.relatorio).registos] == [
        r.numero_da_regra for r in ler_relatorio(antes.relatorio).registos
    ]


# 23 ----------------------------------------------------------------------------------------------


def _pedido(envelope: bytes, operacao: str = OPERACAO_SUBMETER, soapaction: str | None = None) -> httpx.Request:
    headers = cabecalhos(operacao)
    if soapaction is not None:
        headers["SOAPAction"] = soapaction
    return httpx.Request("POST", "https://simulador.invalid/x", content=envelope, headers=headers)


def _sem_auth(envelope: bytes) -> bytes:
    raiz = etree.fromstring(envelope)
    cabecalho = raiz.find(f"{{{NS_SOAP}}}Header")
    cabecalho.remove(cabecalho[0])
    return etree.tostring(raiz)


def _trocado(envelope: bytes) -> bytes:
    raiz = etree.fromstring(envelope)
    corpo = raiz.find(f"{{{NS_SOAP}}}Body")[0]
    corpo.insert(0, corpo[1])  # TipoFicheiro antes de Ano
    return etree.tostring(raiz)


def _ano_invalido(envelope: bytes) -> bytes:
    raiz = etree.fromstring(envelope)
    raiz.find(f"{{{NS_SOAP}}}Body")[0].find(f"{{{NS_S3CP}}}Ano").text = "dois mil"
    return etree.tostring(raiz)


VALIDO = envelope_submeter("u", "s", *PARAMETROS)


@pytest.mark.parametrize(
    "pedido",
    [
        pytest.param(_pedido(_sem_auth(VALIDO)), id="sem-AuthUser"),
        pytest.param(_pedido(VALIDO, soapaction=f'"{NS_S3CP}{OPERACAO_CONSULTAR}"'), id="soapaction-de-outra-operacao"),
        pytest.param(_pedido(VALIDO, soapaction=f"{NS_S3CP}{OPERACAO_SUBMETER}"), id="soapaction-sem-aspas"),
        pytest.param(_pedido(VALIDO, soapaction=""), id="soapaction-vazio"),
        pytest.param(_pedido(_trocado(VALIDO)), id="ordem-trocada"),
        pytest.param(_pedido(_ano_invalido(VALIDO)), id="ano-nao-inteiro"),
        pytest.param(_pedido(envelope_submeter("", "s", *PARAMETROS)), id="sem-utilizador"),
        pytest.param(_pedido(b"isto nao e XML"), id="ilegivel"),
        pytest.param(
            _pedido(envelope_consultar("u", "s", "x").replace(OPERACAO_CONSULTAR.encode(), b"Outra_Operacao")),
            id="operacao-desconhecida",
        ),
    ],
)
def test_o_simulador_recusa_com_soap_fault(pedido):
    simulador = Simulador("aceite")
    resposta = simulador.tratar(pedido)
    assert resposta.status_code == 500
    raiz = etree.fromstring(resposta.content)
    falha = raiz.find(f"{{{NS_SOAP}}}Body/{{{NS_SOAP}}}Fault")
    assert falha is not None
    assert falha.findtext("faultstring").startswith("simulado: ")
    assert simulador.submissoes == []
    assert simulador.consultas == []


def test_o_envelope_valido_passa_e_o_documento_chega_byte_a_byte():
    simulador = Simulador("aceite")
    resposta = simulador.tratar(_pedido(VALIDO))
    assert resposta.status_code == 200
    assert simulador.submissoes[0].documento == DOCUMENTO
    assert base64.b64encode(DOCUMENTO) in VALIDO


def test_fault_do_simulador_chega_ao_cliente_como_erro_de_submissao():
    simulador = Simulador("aceite", senha_esperada="outra")
    cliente = cliente_simulado(simulador)
    resultado = cliente.submeter(*PARAMETROS)
    assert resultado.estado == ERRO_SUBMISSAO
    assert resultado.mensagem == "simulado: autenticação recusada"
    with pytest.raises(ErroDoServico):
        cliente.consultar("SIMULADO-aceite-1-0123abcd")
    assert simulador.submissoes == []
