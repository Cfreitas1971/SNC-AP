"""F5, lote 4 (T5.4; F5-T5, F5-T8, F5-T9, F5-T11), testes 30, 31, 33 a 36: a submissão (`app/envio/servico.py`).

Só o simulador local, ligado por `httpx.MockTransport` (sem sockets), e um leitor de credenciais falso; ficheiros
sintéticos, base e pastas temporárias.
"""
from __future__ import annotations

import ast
import dataclasses
import hashlib
import logging
import ssl
import threading
from datetime import date
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import event, func, select
from sqlalchemy.exc import OperationalError

import construtores as construtor
from app.core import modelos
from app.core.modelos import (
    A_SUBMETER,
    ACEITE,
    ENVIADO,
    ERRO_SUBMISSAO,
    FALHA_COMUNICACAO,
    PRONTO,
    Auditoria,
    Envio,
    Ficheiro,
    Preparacao,
    ResultadoRegra,
)
from app.envio import servico
from app.envio.cliente import ENDERECO_SIMULADOR, LIMITE_CORPO_BYTES, MENSAGEM_CERTIFICADO, Cliente
from app.envio.credenciais import CredencialEmFalta
from app.envio.servico import ErroEnvio, Parametros, confirmacao, parametros_do_documento, submeter_envio
from app.envio.simulador import Simulador
from app.envio.validados import preparar
from app.rececao.leitura import ler_entrada
from conftest import (
    RAIZ,
    SENHA_SENTINELA,
    LeitorFalso,
    RelogioFalso,
    config_temporaria,
    copiar_sintetico,
    nova_base,
)

NOME = construtor.nome_do_ficheiro("DTAS")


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


class Amb:
    """Uma base com o DTAS sintético recebido e preparado (PRONTO), o simulador e um leitor falso."""

    def __init__(self, tmp_path, modo="simulado", ficheiros=None, cenario="aceite"):
        self.config = dataclasses.replace(config_temporaria(tmp_path), modo_envio=modo)
        self.config.pasta_entrada.mkdir(parents=True)
        for nome, dados in (ficheiros or {NOME: construtor.dtas()}).items():
            (self.config.pasta_entrada / nome).write_bytes(dados)
        self.fabrica = nova_base(self.config)
        ler_entrada(self.config, self.fabrica, autor="teste")
        self.simulador = Simulador(cenario, 0, RelogioFalso())
        self.leitor = LeitorFalso()

    def id_de(self, tipo="DTAS", periodo="001") -> int:
        with self.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro.id).where(Ficheiro.tipo == tipo, Ficheiro.periodo == periodo)).one()

    def preparar(self, ficheiro_id=None):
        return preparar(self.config, self.fabrica, ficheiro_id or self.id_de(), "teste")

    def pronta(self, ficheiro_id=None) -> tuple[int, str]:
        with self.fabrica() as sessao:
            v = sessao.get(Ficheiro, ficheiro_id or self.id_de()).versoes[-1]
            return v.id, v.sha256

    def cliente(self, transporte=None) -> Cliente:
        http = httpx.Client(transport=transporte or httpx.MockTransport(self.simulador.tratar))
        return Cliente(http, ENDERECO_SIMULADOR, lambda: self.leitor("SNCAP_TESTE"), self.config.modo_envio)

    def enviar(self, ficheiro_id=None, versao_id=None, sha256=None, cliente=None, ultima_tentativa=None):
        """Com `ultima_tentativa` None, a do envio mais recente do ficheiro (ou 0), como uma confirmação aberta
        nesse momento."""
        ficheiro_id = ficheiro_id or self.id_de()
        pronta_id, pronta_sha = self.pronta(ficheiro_id)
        if ultima_tentativa is None:
            with self.fabrica() as sessao:
                ultima_tentativa = (
                    sessao.scalar(select(func.max(Envio.id)).where(Envio.ficheiro_id == ficheiro_id)) or 0
                )
        with cliente or self.cliente() as c:
            return submeter_envio(
                self.config, self.fabrica, c, ficheiro_id, versao_id or pronta_id, sha256 or pronta_sha, "teste",
                ultima_tentativa=ultima_tentativa,
            )

    def envios(self) -> list[Envio]:
        with self.fabrica() as sessao:
            return list(sessao.scalars(select(Envio).order_by(Envio.id)).all())

    def estado(self, ficheiro_id=None) -> str:
        with self.fabrica() as sessao:
            return sessao.get(Ficheiro, ficheiro_id or self.id_de()).estado


@pytest.fixture
def amb(tmp_path):
    a = Amb(tmp_path)
    a.preparar()
    assert a.estado() == PRONTO
    return a


# 31 ---------------------------------------------------------------------------------------------------------


def test_o_original_do_sap_segue_byte_a_byte(amb):
    resultado = amb.enviar()
    assert resultado.estado == ENVIADO and resultado.identificador.startswith("SIMULADO-aceite-")
    [recebida] = amb.simulador.submissoes
    assert recebida.documento == (amb.config.pasta_entrada / NOME).read_bytes()
    assert (recebida.ano, recebida.tipo_ficheiro, recebida.periodo, recebida.designacao) == (2026, "DTAS", "001", NOME)
    [envio] = amb.envios()
    assert (envio.estado, envio.identificador, envio.modo) == (ENVIADO, resultado.identificador, "simulado")
    assert (envio.ano, envio.tipo_ficheiro, envio.periodo, envio.designacao) == (2026, "DTAS", "001", NOME)
    assert envio.sha256 == _sha(recebida.documento) and envio.tamanho == len(recebida.documento)


def test_bytes_com_bom_e_crlf_seguem_byte_a_byte(tmp_path):
    dados = b"\xef\xbb\xbf" + construtor.dtas().replace(b"\n", b"\r\n")
    a = Amb(tmp_path, ficheiros={NOME: dados})
    a.preparar()
    a.enviar()
    assert a.simulador.submissoes[0].documento == dados


# 30 ---------------------------------------------------------------------------------------------------------


def test_os_bytes_enviados_tem_o_sha256_do_ficheiro_em_validados(amb):
    copia = (amb.config.pasta_validados / NOME).read_bytes()
    amb.enviar()
    assert _sha(amb.simulador.submissoes[0].documento) == _sha(copia) == amb.pronta()[1]


def test_copia_em_validados_com_outro_conteudo_nao_se_envia(amb):
    (amb.config.pasta_validados / NOME).write_bytes(construtor.dtas(registos={"DTAS111": {"Excecoes": "9.00"}}))
    with pytest.raises(ErroEnvio, match="não tem o SHA-256 da versão pronta"):
        amb.enviar()
    assert amb.simulador.pedidos == 0 and amb.envios() == []


def test_ficheiro_com_erros_nao_se_envia(tmp_path):
    dados = construtor.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    a = Amb(tmp_path, ficheiros={NOME: dados})
    assert a.estado() == "COM_ERROS"
    with pytest.raises(ErroEnvio, match="estado COM_ERROS"):
        a.enviar()
    assert a.simulador.pedidos == 0 and a.envios() == []


def test_segunda_versao_do_cplc_entra_e_vai_com_o_mesmo_nome(tmp_path):
    """P-03: uma versão nova do CPLC, depois de a primeira estar aceite, envia-se com o mesmo `DesignacaoFicheiro`.
    O CPLC sintético não passa nas regras; o estado `VALIDO` põe-se à mão para o poder preparar."""
    a = Amb(tmp_path, ficheiros={})
    nome = "5034501892026000ACPLC.xml"
    copiar_sintetico(nome, a.config.pasta_entrada)

    def receber_e_preparar():
        ler_entrada(a.config, a.fabrica, autor="teste")
        fid = a.id_de("CPLC", "000")
        with a.fabrica() as sessao:
            sessao.get(Ficheiro, fid).estado = "VALIDO"
            sessao.commit()
        a.preparar(fid)
        return fid

    fid = receber_e_preparar()
    a.enviar(fid)
    with a.fabrica() as sessao:
        sessao.scalars(select(Envio)).one().estado = ACEITE  # o resultado da consulta é do lote 5
        sessao.commit()

    alvo = a.config.pasta_entrada / nome
    alvo.write_bytes(alvo.read_bytes() + b"<!-- contas locais novas -->\n")
    assert receber_e_preparar() == fid
    a.enviar(fid)
    primeira, segunda = a.simulador.submissoes
    assert primeira.designacao == segunda.designacao == nome
    assert segunda.documento == alvo.read_bytes() and primeira.documento != segunda.documento
    primeiro, segundo = a.envios()
    assert primeiro.versao_id != segundo.versao_id == a.pronta(fid)[0]
    assert primeiro.designacao == segundo.designacao == nome


# 32 (parte do serviço) e F5-T11 -------------------------------------------------------------------------------


def test_versao_ou_sha256_antigos_recusados(amb):
    versao_id, sha = amb.pronta()
    with pytest.raises(ErroEnvio, match="já não são os da versão pronta"):
        amb.enviar(versao_id=versao_id + 1)
    with pytest.raises(ErroEnvio, match="já não são os da versão pronta"):
        amb.enviar(sha256="0" * 64)
    assert amb.simulador.pedidos == 0 and amb.envios() == []


def test_ficheiro_inexistente(amb):
    with pytest.raises(ErroEnvio) as erro, amb.cliente() as c:
        submeter_envio(amb.config, amb.fabrica, c, 999, 1, "0" * 64, "teste", ultima_tentativa=0)
    assert erro.value.codigo_http == 404 and amb.simulador.pedidos == 0


# 33 ---------------------------------------------------------------------------------------------------------


def test_o_identificador_fica_gravado_mesmo_se_a_auditoria_falhar(amb, monkeypatch, caplog):
    def falha(*args, **kwargs):
        raise RuntimeError("auditoria forçada a falhar")

    monkeypatch.setattr(servico, "registar", falha)
    resultado = amb.enviar()
    assert resultado.auditoria_gravada is False
    [envio] = amb.envios()
    assert envio.estado == ENVIADO and envio.identificador == amb.simulador.submissoes[0].identificador
    assert "não se gravou" in caplog.text


def test_a_linha_fica_a_submeter_antes_da_chamada(amb):
    """F5-T9: quando o simulador recebe o pedido, a linha `envio` já está gravada (commit) como `A_SUBMETER`."""
    vistos = []

    def espiao(pedido):
        with amb.fabrica() as sessao:
            vistos.extend((e.estado, e.identificador) for e in sessao.scalars(select(Envio)).all())
        return amb.simulador.tratar(pedido)

    amb.enviar(cliente=amb.cliente(httpx.MockTransport(espiao)))
    assert vistos == [(A_SUBMETER, None)]
    assert amb.envios()[0].estado == ENVIADO


def test_a_auditoria_do_envio(amb):
    resultado = amb.enviar()
    with amb.fabrica() as sessao:
        [linha] = sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio")).all()
    assert f"envio {resultado.envio_id}" in linha.detalhe and resultado.identificador in linha.detalhe
    assert amb.pronta()[1] in linha.detalhe and "modo simulado" in linha.detalhe


# 33a (E-184) resposta que não se grava ------------------------------------------------------------------------


def test_a_resposta_que_falha_uma_vez_grava_se_na_tentativa_seguinte(amb, monkeypatch, caplog):
    monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))
    contagem = _falhar_a_gravacao_da_resposta(amb.fabrica, vezes=1)
    try:
        r = amb.enviar()
    finally:
        contagem["desligar"]()
    assert contagem["falhas"] == 1
    assert r.resposta_gravada is True
    [envio] = amb.envios()
    assert (envio.estado, envio.identificador) == (ENVIADO, amb.simulador.submissoes[0].identificador)
    assert len(amb.simulador.submissoes) == 1
    avisos = [x.getMessage() for x in caplog.records if x.levelname == "WARNING"]
    assert any(f"envio {r.envio_id}" in m and "tentativa 1" in m for m in avisos), avisos


@pytest.mark.parametrize("cenario", ["aceite", "erro_submissao", "falha_depois_de_receber"])
def test_a_resposta_que_nunca_se_grava_fica_no_resultado_no_log_e_na_auditoria(tmp_path, monkeypatch, caplog, cenario):
    a = Amb(tmp_path, cenario=cenario)
    a.preparar()
    monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))
    contagem = _falhar_a_gravacao_da_resposta(a.fabrica)
    try:
        r = a.enviar()  # não levanta
    finally:
        contagem["desligar"]()
    assert contagem["falhas"] == 1 + len(servico.PAUSAS_GRAVACAO_RESPOSTA_S)
    assert r.resposta_gravada is False
    assert [(e.estado, e.identificador) for e in a.envios()] == [(A_SUBMETER, None)]
    assert len(a.simulador.submissoes) == 1 and a.simulador.pedidos == 1  # nenhum reenvio
    assert not servico.BLOQUEIO_ENVIOS.locked()
    [erro] = [x.getMessage() for x in caplog.records if x.levelname == "ERROR"]
    assert f"envio {r.envio_id}" in erro and r.estado in erro
    if cenario == "aceite":
        assert r.identificador == a.simulador.submissoes[0].identificador and r.identificador in erro
    else:
        assert r.mensagem and r.mensagem in erro
    with a.fabrica() as sessao:
        [linha] = sessao.scalars(select(Auditoria).where(Auditoria.acao == "envio")).all()
    assert "a resposta não se gravou na linha do envio" in linha.detalhe
    if cenario == "aceite":
        assert r.identificador in linha.detalhe


MARCA_SUBMISSAO = "CORPO-DE-TESTE-SUBMISSAO"


def _transporte_fixo(estado: int, corpo: bytes, pedidos: list | None = None) -> httpx.MockTransport:
    """Responde sempre `estado` com `corpo`; afirma que o pedido leva a senha e regista cada pedido em `pedidos`."""

    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content
        if pedidos is not None:
            pedidos.append(pedido)
        return httpx.Response(estado, content=corpo)

    return httpx.MockTransport(tratar)


def _amb_pronto(tmp_path, nome="a", cenario="aceite") -> Amb:
    pasta = tmp_path / nome
    pasta.mkdir()
    a = Amb(pasta, cenario=cenario)
    a.preparar()
    return a


def test_a_resposta_da_submissao_e_o_corpo_nas_tentativas_de_gravar(tmp_path, monkeypatch, caplog):
    """I-128: o corpo grava-se com o estado, dentro das tentativas; se nenhuma gravar, nem um nem outro, e o corpo
    não vai para o log."""
    monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))
    corpo = f"<html>{MARCA_SUBMISSAO}</html>".encode("utf-8")

    a = _amb_pronto(tmp_path, "uma_falha")
    pedidos = []
    contagem = _falhar_a_gravacao_da_resposta(a.fabrica, vezes=1)
    try:
        r = a.enviar(cliente=a.cliente(_transporte_fixo(503, corpo, pedidos)))
    finally:
        contagem["desligar"]()
    assert contagem["falhas"] == 1 and r.resposta_gravada is True
    [envio] = a.envios()
    assert envio.estado == FALHA_COMUNICACAO and MARCA_SUBMISSAO in envio.resposta_bruta
    assert len(pedidos) == 1  # nenhum reenvio

    b = _amb_pronto(tmp_path, "nunca")
    contagem = _falhar_a_gravacao_da_resposta(b.fabrica)
    try:
        r = b.enviar(cliente=b.cliente(_transporte_fixo(503, corpo)))
    finally:
        contagem["desligar"]()
    assert r.resposta_gravada is False
    assert [(e.estado, e.resposta_bruta) for e in b.envios()] == [(A_SUBMETER, None)]
    assert MARCA_SUBMISSAO not in caplog.text


# 34 ---------------------------------------------------------------------------------------------------------


def test_erro_na_submissao_fica_erro_submissao_com_o_texto(tmp_path):
    a = Amb(tmp_path, cenario="erro_submissao")
    a.preparar()
    resultado = a.enviar()
    assert resultado.estado == ERRO_SUBMISSAO and resultado.mensagem.startswith("Erro:")
    [envio] = a.envios()
    assert envio.estado == ERRO_SUBMISSAO and envio.mensagem == resultado.mensagem and envio.identificador is None
    assert "Erro: ficheiro recusado" in envio.resposta_bruta


# I-128 (D2 do E-191): a submissão que falha com resposta grava o corpo na `resposta_bruta`.
_NS_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"
CORPO_SEM_RESULTADO = (
    f'<?xml version="1.0" encoding="utf-8"?><soap:Envelope xmlns:soap="{_NS_SOAP}"><soap:Body>'
    '<Obter_RelatorioDoFicheiroSubmetidoResponse xmlns="http://unileotempuri.org/">'
    "<Obter_RelatorioDoFicheiroSubmetidoResult><Outro/></Obter_RelatorioDoFicheiroSubmetidoResult>"
    "</Obter_RelatorioDoFicheiroSubmetidoResponse></soap:Body></soap:Envelope>"
).encode("utf-8")
CORPO_FAULT = (
    f'<?xml version="1.0" encoding="utf-8"?><soap:Envelope xmlns:soap="{_NS_SOAP}"><soap:Body><soap:Fault>'
    "<faultcode>soap:Server</faultcode><faultstring>Erro interno (teste)</faultstring>"
    "</soap:Fault></soap:Body></soap:Envelope>"
).encode("utf-8")
# caso → (cenário do simulador, estado HTTP, corpo fixo ou None para a resposta do simulador, estado esperado)
SUBMISSOES_COM_CORPO = {
    "http_503": ("aceite", 503, b"<html>Service Unavailable</html>", FALHA_COMUNICACAO),
    "corpo_vazio": ("aceite", 200, b"", FALHA_COMUNICACAO),
    "sem_resultado": ("aceite", 200, CORPO_SEM_RESULTADO, FALHA_COMUNICACAO),
    "fault_500": ("aceite", 500, CORPO_FAULT, ERRO_SUBMISSAO),
    "erro_no_texto": ("erro_submissao", None, None, ERRO_SUBMISSAO),
    "identificador_com_http_202": ("aceite", 202, None, FALHA_COMUNICACAO),
}


@pytest.mark.parametrize("caso", list(SUBMISSOES_COM_CORPO))
def test_a_submissao_que_falha_com_resposta_grava_o_corpo_na_resposta_bruta(tmp_path, caso):
    cenario, estado_http, corpo, esperado = SUBMISSOES_COM_CORPO[caso]
    a = Amb(tmp_path, cenario=cenario)
    a.preparar()
    devolvidos = []

    def tratar(pedido):
        assert SENHA_SENTINELA.encode("utf-8") in pedido.content
        if corpo is None:
            do_simulador = a.simulador.tratar(pedido)
            resposta = httpx.Response(estado_http or do_simulador.status_code, content=do_simulador.content)
        else:
            resposta = httpx.Response(estado_http, content=corpo)
        devolvidos.append(resposta.content)
        return resposta

    resultado = a.enviar(cliente=a.cliente(httpx.MockTransport(tratar)))
    [recebido] = devolvidos
    texto = recebido.decode("utf-8")
    [envio] = a.envios()
    assert envio.estado == resultado.estado == esperado
    assert envio.resposta_bruta is not None and envio.resposta_bruta == texto
    assert envio.mensagem == resultado.mensagem and envio.mensagem
    assert not texto or texto not in envio.mensagem
    assert envio.identificador is None and envio.n_consultas == 0 and envio.relatorio_xml is None
    if caso == "identificador_com_http_202":
        assert "SIMULADO-aceite-" in envio.resposta_bruta


@pytest.mark.parametrize("cenario", ["falha_rede", "falha_depois_de_receber", "aceite", "erro_inesperado"])
def test_a_submissao_sem_resposta_ou_com_exito_deixa_a_resposta_bruta_vazia(tmp_path, cenario):
    a = Amb(tmp_path, cenario="aceite" if cenario == "erro_inesperado" else cenario)
    a.preparar()
    cliente = None
    if cenario == "erro_inesperado":

        def tratar(pedido):
            raise ZeroDivisionError("inesperado")

        cliente = a.cliente(httpx.MockTransport(tratar))
    resultado = a.enviar(cliente=cliente)
    [envio] = a.envios()
    assert envio.resposta_bruta is None
    if cenario == "aceite":
        assert envio.estado == ENVIADO and envio.identificador == resultado.identificador
    else:
        assert envio.estado == FALHA_COMUNICACAO


def test_o_corpo_da_submissao_trata_nul_e_utf8_invalido_e_vai_limitado(tmp_path):
    a = _amb_pronto(tmp_path, "com_nul")  # "nul" é nome reservado no Windows
    a.enviar(cliente=a.cliente(_transporte_fixo(503, b"abc\x00\xff<x/>")))
    [envio] = a.envios()
    assert envio.resposta_bruta == "abc��<x/>" and "\x00" not in envio.resposta_bruta

    b = _amb_pronto(tmp_path, "grande")
    grande = b"x" * (LIMITE_CORPO_BYTES + 1000)
    marcador = b"\n[truncado: %d bytes no total]" % len(grande)
    b.enviar(cliente=b.cliente(_transporte_fixo(503, grande)))
    [envio] = b.envios()
    assert len(envio.resposta_bruta.encode("utf-8")) == LIMITE_CORPO_BYTES + len(marcador)
    assert envio.resposta_bruta.endswith(f"[truncado: {len(grande)} bytes no total]")


def _textos_da_base(a: Amb) -> dict[str, list[str]]:
    """Os valores, em texto, de cada coluna dos envios e o `detalhe` de cada auditoria."""
    textos: dict[str, list[str]] = {}
    with a.fabrica() as sessao:
        for envio in sessao.scalars(select(Envio)).all():
            for coluna in Envio.__table__.columns:
                textos.setdefault(f"envio.{coluna.name}", []).append(str(getattr(envio, coluna.key)))
        for linha in sessao.scalars(select(Auditoria)).all():
            textos.setdefault("auditoria.detalhe", []).append(str(linha.detalhe))
    return textos


@pytest.mark.parametrize(
    ("estado", "corpo", "marca"),
    [
        (503, f"<html>{MARCA_SUBMISSAO}</html>".encode("utf-8"), MARCA_SUBMISSAO),
        (500, CORPO_FAULT, "soap:Fault"),
    ],
    ids=["http_503", "fault_500"],
)
def test_o_corpo_da_submissao_nao_vai_para_o_log_nem_a_senha_para_a_base(tmp_path, caplog, estado, corpo, marca):
    caplog.set_level(logging.DEBUG)
    a = _amb_pronto(tmp_path)
    a.enviar(cliente=a.cliente(_transporte_fixo(estado, corpo)))
    assert SENHA_SENTINELA not in caplog.text and marca not in caplog.text
    textos = _textos_da_base(a)
    assert [marca in t for t in textos["envio.resposta_bruta"]] == [True]
    assert [c for c, valores in textos.items() if c != "envio.resposta_bruta" and any(marca in v for v in valores)] == []
    assert [c for c, valores in textos.items() if any(SENHA_SENTINELA in v for v in valores)] == []


@pytest.mark.parametrize("cenario, registadas", [("falha_rede", 0), ("falha_depois_de_receber", 1)])
def test_falha_de_rede_fica_falha_comunicacao_sem_repetir(tmp_path, cenario, registadas):
    a = Amb(tmp_path, cenario=cenario)
    a.preparar()
    resultado = a.enviar()
    assert resultado.estado == FALHA_COMUNICACAO
    assert len(a.simulador.submissoes) == registadas and a.simulador.pedidos == 1
    [envio] = a.envios()
    assert envio.estado == FALHA_COMUNICACAO and envio.mensagem
    assert envio.resposta_bruta is None  # nenhum dos dois cenários tem resposta (I-128)
    # um envio novo é uma confirmação nova, que mostra a tentativa anterior com o aviso de confirmar no portal
    vista = confirmacao(a.config, a.fabrica, a.id_de(), date(2026, 2, 1))
    assert [t.estado for t in vista.tentativas] == [FALHA_COMUNICACAO]
    assert vista.aviso_falha == "o S3CP pode ter recebido o ficheiro: confirme no portal antes de voltar a enviar"


def test_segundo_envio_da_mesma_versao_com_o_primeiro_enviado_e_recusado(amb):
    amb.enviar()
    with pytest.raises(ErroEnvio, match="em curso"):
        amb.enviar()
    assert len(amb.simulador.submissoes) == 1 and len(amb.envios()) == 1


def test_noutro_modo_o_envio_em_curso_nao_impede(amb):
    with amb.fabrica() as sessao:
        v = sessao.get(Ficheiro, amb.id_de()).versoes[-1]
        sessao.add(
            Envio(ficheiro_id=v.ficheiro_id, versao_id=v.id, modo="pre_producao", autor="t", ano=2026,
                  tipo_ficheiro="DTAS", periodo="001", designacao=NOME, sha256=v.sha256, tamanho=v.tamanho,
                  estado=ENVIADO, n_consultas=0)
        )
        sessao.commit()
    assert amb.enviar().estado == ENVIADO


def test_certificado_nao_validado_da_falha_comunicacao_com_a_mensagem(amb):
    def tratar(pedido):
        erro = httpx.ConnectError("certificado", request=pedido)
        erro.__cause__ = ssl.SSLCertVerificationError("certificado não validado (teste)")
        raise erro

    resultado = amb.enviar(cliente=amb.cliente(httpx.MockTransport(tratar)))
    assert resultado.estado == FALHA_COMUNICACAO and resultado.mensagem == MENSAGEM_CERTIFICADO
    assert amb.envios()[0].mensagem == MENSAGEM_CERTIFICADO


def test_erro_inesperado_no_cliente_fica_falha_comunicacao(amb):
    def tratar(pedido):
        raise ZeroDivisionError("inesperado")

    resultado = amb.enviar(cliente=amb.cliente(httpx.MockTransport(tratar)))
    assert resultado.estado == FALHA_COMUNICACAO and "ZeroDivisionError" in resultado.mensagem


def test_credencial_em_falta_nao_envia_nem_deixa_envio(amb):
    def leitor(nome):
        raise CredencialEmFalta(f"A credencial {nome} não existe no Gestor de Credenciais do Windows.")

    amb.leitor = leitor
    with pytest.raises(ErroEnvio, match="Nada foi enviado"):
        amb.enviar()
    assert amb.simulador.pedidos == 0 and amb.envios() == []
    with amb.fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Auditoria).where(Auditoria.acao == "envio_nao_feito")) == 1


def test_cliente_de_outro_modo_recusado(amb):
    with amb.cliente() as c:
        c.modo = "pre_producao"
        with pytest.raises(ValueError):
            submeter_envio(amb.config, amb.fabrica, c, amb.id_de(), *amb.pronta(), ultima_tentativa=0)
    assert amb.simulador.pedidos == 0 and amb.envios() == []


# 34a (E-185) confirmação nova depois de uma tentativa -----------------------------------------------------------


@pytest.mark.parametrize("cenario", ["falha_depois_de_receber", "falha_rede", "erro_submissao"])
def test_o_mesmo_formulario_depois_de_uma_tentativa_e_recusado(tmp_path, cenario):
    a = Amb(tmp_path, cenario=cenario)
    a.preparar()
    a.enviar(ultima_tentativa=0)
    [primeiro] = a.envios()
    with pytest.raises(ErroEnvio) as erro:
        a.enviar(ultima_tentativa=0)
    assert erro.value.codigo_http == 409
    for texto in (f"envio {primeiro.id}", primeiro.estado, "Nada foi enviado", "abra de novo a confirmação"):
        assert texto in erro.value.mensagem
    assert a.simulador.pedidos == 1 and len(a.envios()) == 1
    vista = confirmacao(a.config, a.fabrica, a.id_de(), date(2026, 2, 1))
    assert vista.ultima_tentativa == primeiro.id
    a.enviar(ultima_tentativa=vista.ultima_tentativa)
    assert a.simulador.pedidos == 2 and len(a.envios()) == 2


class _BloqueioEspiao:
    """Um Lock verdadeiro no lugar de servico.BLOQUEIO_ENVIOS, que assinala quando alguém o pede já tomado."""

    def __init__(self):
        self._real = threading.Lock()
        self.segundo_a_espera = threading.Event()

    def locked(self):
        return self._real.locked()

    def __enter__(self):
        if self._real.locked():
            self.segundo_a_espera.set()
        self._real.acquire()
        return self

    def __exit__(self, *exc):
        self._real.release()


def test_duplo_clique_concorrente_submete_uma_so_vez(tmp_path, monkeypatch):
    """E-185 e V01 (E-187): o segundo clique espera pelo bloqueio e encontra a tentativa do primeiro."""
    ESPERA_S = 5
    a = Amb(tmp_path, cenario="falha_depois_de_receber")
    a.preparar()
    espiao = _BloqueioEspiao()
    monkeypatch.setattr(servico, "BLOQUEIO_ENVIOS", espiao)
    verificacoes, na_chamada = [], []
    original = servico._verificar

    def verificar(*args, **kwargs):
        verificacoes.append(espiao.locked())
        return original(*args, **kwargs)

    monkeypatch.setattr(servico, "_verificar", verificar)
    dentro, libertar = threading.Event(), threading.Event()

    def tratar(pedido):
        na_chamada.append(espiao.locked())
        dentro.set()
        libertar.wait(ESPERA_S)
        return a.simulador.tratar(pedido)

    resultados = {}

    def clique(chave, **kwargs):
        try:
            resultados[chave] = a.enviar(ultima_tentativa=0, **kwargs)
        except Exception as erro:
            resultados[chave] = erro

    primeiro = threading.Thread(
        target=clique, args=("primeiro",), kwargs={"cliente": a.cliente(httpx.MockTransport(tratar))}
    )
    segundo = threading.Thread(target=clique, args=("segundo",))
    primeiro.start()
    try:
        assert dentro.wait(ESPERA_S)
        segundo.start()
        assert espiao.segundo_a_espera.wait(ESPERA_S)
    finally:
        libertar.set()
        primeiro.join(ESPERA_S)
        if segundo.ident is not None:
            segundo.join(ESPERA_S)
    assert not isinstance(resultados["primeiro"], Exception), resultados["primeiro"]
    assert resultados["primeiro"].estado == FALHA_COMUNICACAO
    assert isinstance(resultados["segundo"], ErroEnvio)
    assert "abra de novo a confirmação" in resultados["segundo"].mensagem
    assert len(a.simulador.submissoes) == 1 and len(a.envios()) == 1
    assert na_chamada == [True] and verificacoes == [True, True]
    assert not espiao.locked()


def test_ultima_tentativa_que_nao_e_a_mais_recente_e_recusada(amb):
    with pytest.raises(ErroEnvio, match="não corresponde às tentativas"):
        amb.enviar(ultima_tentativa=7)
    amb.enviar(ultima_tentativa=0)
    with amb.fabrica() as sessao:
        envio = sessao.scalars(select(Envio)).one()
        envio.estado = ACEITE  # o resultado da consulta é do lote 5
        sessao.commit()
        envio_id = envio.id
    with pytest.raises(ErroEnvio, match=f"envio {envio_id}"):
        amb.enviar(ultima_tentativa=0)
    with pytest.raises(ErroEnvio, match="não corresponde às tentativas"):
        amb.enviar(ultima_tentativa=envio_id + 1)
    assert amb.simulador.pedidos == 1


def test_a_ultima_tentativa_conta_as_de_todos_os_modos(amb):
    with amb.fabrica() as sessao:
        v = sessao.get(Ficheiro, amb.id_de()).versoes[-1]
        outro = Envio(ficheiro_id=v.ficheiro_id, versao_id=v.id, modo="pre_producao", autor="t", ano=2026,
                      tipo_ficheiro="DTAS", periodo="001", designacao=NOME, sha256=v.sha256, tamanho=v.tamanho,
                      estado=FALHA_COMUNICACAO, n_consultas=0)
        sessao.add(outro)
        sessao.commit()
        outro_id = outro.id
    assert confirmacao(amb.config, amb.fabrica, amb.id_de(), date(2026, 2, 1)).ultima_tentativa == outro_id
    with pytest.raises(ErroEnvio):
        amb.enviar(ultima_tentativa=0)
    assert amb.enviar(ultima_tentativa=outro_id).estado == ENVIADO


# D-45 parâmetros lidos do documento (E-186) ---------------------------------------------------------------------

FICHEIRO = SimpleNamespace(ano=2026, tipo="DTAS", periodo="001")


def test_parametros_lidos_do_cabecalho_e_do_elemento_raiz():
    assert parametros_do_documento(construtor.dtas(), FICHEIRO, NOME) == Parametros(2026, "DTAS", "001", NOME)


@pytest.mark.parametrize("dados", [b"isto nao e XML", b""])
def test_documento_ilegivel_e_recusado(dados):
    with pytest.raises(ErroEnvio, match="não é XML legível"):
        parametros_do_documento(dados, FICHEIRO, NOME)


@pytest.mark.parametrize(
    "troca",
    [
        ("<Ano>2026</Ano>", "<Ano>٢٠٢٦</Ano>"),  # algarismos árabe-índicos, que `int` aceita
        ("<Periodo>001</Periodo>", "<Periodo>01</Periodo>"),
        ("<Periodo>001</Periodo>", "<Periodo>0001</Periodo>"),
        ("<Periodo>001</Periodo>", "<Periodo>٠٠١</Periodo>"),
        ("<Ano>2026</Ano>", ""),
    ],
)
def test_ano_ou_periodo_mal_formados_sao_recusados(troca):
    antes, depois = (t.encode("utf-8") for t in troca)
    dados = construtor.dtas()
    assert dados.count(antes) == 1
    with pytest.raises(ErroEnvio, match="não tem um Ano e um Periodo de 3 dígitos"):
        parametros_do_documento(dados.replace(antes, depois), FICHEIRO, NOME)


@pytest.mark.parametrize(
    "ficheiro",
    [
        SimpleNamespace(ano=2025, tipo="DTAS", periodo="001"),
        SimpleNamespace(ano=2026, tipo="DOREC", periodo="001"),
        SimpleNamespace(ano=2026, tipo="DTAS", periodo="002"),
    ],
)
def test_documento_de_outro_ficheiro_e_recusado(ficheiro):
    with pytest.raises(ErroEnvio, match="não corresponde ao ficheiro"):
        parametros_do_documento(construtor.dtas(), ficheiro, NOME)


def test_a_submissao_recusa_um_documento_de_outro_periodo_sem_enviar(amb):
    outro = construtor.dtas(periodo="002")
    (amb.config.pasta_validados / NOME).write_bytes(outro)
    with amb.fabrica() as sessao:  # o SHA-256 posto à mão na versão e na preparação: o `ler_pronto` aceita a cópia
        sessao.get(Ficheiro, amb.id_de()).versoes[-1].sha256 = _sha(outro)
        sessao.scalars(select(Preparacao).order_by(Preparacao.id.desc())).first().sha256 = _sha(outro)
        sessao.commit()
    with pytest.raises(ErroEnvio, match="não corresponde ao ficheiro"):
        confirmacao(amb.config, amb.fabrica, amb.id_de(), date(2026, 2, 1))
    with pytest.raises(ErroEnvio, match="não corresponde ao ficheiro"):
        amb.enviar()
    assert amb.simulador.pedidos == 0 and amb.envios() == []


# V31 (E-187): as regras APP- não contam nas não verificadas da confirmação ---------------------------------------


def test_as_nao_verificadas_da_confirmacao_nao_contam_as_regras_app(amb):
    def contar():
        return confirmacao(amb.config, amb.fabrica, amb.id_de(), date(2026, 2, 1)).n_nao_verificadas

    versao_id = amb.pronta()[0]
    with amb.fabrica() as sessao:
        regras = sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == versao_id)).all()
        esperado = sum(1 for x in regras if x.resultado == "nao_verificada" and not x.codigo.startswith("APP-"))
    n0 = contar()
    assert n0 == esperado
    for codigo, n in (("APP-TESTE-01", n0), ("TESTE-NV-01", n0 + 1)):
        with amb.fabrica() as sessao:
            sessao.add(ResultadoRegra(versao_id=versao_id, codigo=codigo, resultado="nao_verificada", motivo=None,
                                      catalogo="0" * 64))
            sessao.commit()
        assert contar() == n, codigo


# 35 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("modo", ["simulado", "pre_producao"])
def test_o_ficheiro_continua_pronto_depois_do_envio(tmp_path, modo):
    """F5-T5. No `pre_producao`, o cliente é o do simulador, injetado (nenhum pedido sai do PC)."""
    a = Amb(tmp_path, modo=modo)
    a.preparar()
    resultado = a.enviar()
    assert resultado.estado == ENVIADO and a.estado() == PRONTO
    assert a.envios()[0].modo == modo
    if modo == "pre_producao":
        assert a.leitor.nomes == ["SNCAP_TESTE"]


# 36 ---------------------------------------------------------------------------------------------------------


def test_um_pronto_do_periodo_014_nunca_chega_ao_cliente(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", periodo="014")
    a = Amb(tmp_path, ficheiros={nome: construtor.dtas(periodo="014")})
    fid = a.id_de("DTAS", "014")
    a.preparar(fid)
    assert a.estado(fid) == "VALIDADO_PARA_TDC"
    with a.fabrica() as sessao:  # PRONTO posto à mão, com uma cópia em validados
        sessao.get(Ficheiro, fid).estado = PRONTO
        sessao.commit()
    with pytest.raises(ErroEnvio, match="eContas"):
        a.enviar(fid)
    assert a.simulador.pedidos == 0 and a.envios() == []

    class SemGuarda(Cliente):  # um cliente sem a guarda dele: a do serviço basta (restrição 11)
        def submeter(self, *args):
            raise AssertionError("a guarda do serviço devia ter recusado antes do cliente")

    sha = a.pronta(fid)[1]
    with pytest.raises(ErroEnvio, match="eContas"), SemGuarda(httpx.Client(), ENDERECO_SIMULADOR, a.leitor, "simulado") as c:
        submeter_envio(a.config, a.fabrica, c, fid, a.pronta(fid)[0], sha, "teste", ultima_tentativa=0)
    assert a.envios() == []
    with a.fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Auditoria).where(Auditoria.acao == "envio_nao_feito")) == 0


# I-96, I-105: constantes do envio num só sítio -----------------------------------------------------------------


def test_o_cliente_usa_as_constantes_de_modelos():
    arvore = ast.parse((RAIZ / "app" / "envio" / "cliente.py").read_text(encoding="utf-8"))
    atribuidos = {
        alvo.id
        for no in ast.walk(arvore)
        if isinstance(no, ast.Assign)
        for alvo in no.targets
        if isinstance(alvo, ast.Name)
    }
    assert not atribuidos & {"ERRO_SUBMISSAO", "FALHA_COMUNICACAO", "ENVIADO"}
    from app.envio import cliente

    assert cliente.ERRO_SUBMISSAO is modelos.ERRO_SUBMISSAO and cliente.FALHA_COMUNICACAO is modelos.FALHA_COMUNICACAO
