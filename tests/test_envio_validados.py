"""F5, lote 3 (T5.7; F5-T6, F5-T12): preparação para envio, cópia para `validados` e revalidação dos estados novos.

Só ficheiros sintéticos do construtor, base e pastas temporárias (`config_temporaria`); nada de reais nem do posto.
Os testes 24 a 27 são os do `docs/planos/F5_plano.md`, 9.1; os outros são os da linha T5.7 do `docs/PLANO.md`.
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import replace
from pathlib import Path

import pytest
from sqlalchemy import func, select

import app.envio.validados as modulo_validados
import app.rececao.leitura as modulo_leitura
import construtores as construtor
from app.core.modelos import Auditoria, Envio, Ficheiro, Preparacao, Versao
from app.correcao import gravacao
from app.envio.validados import (
    MENSAGEM_SEM_CATALOGO,
    ConfirmacaoNecessaria,
    ErroPreparacao,
    Preparado,
    preparar,
)
from app.rececao.leitura import ErroRevalidacao, ler_entrada, revalidar
from conftest import config_temporaria, impressoes, nova_base

NOME = construtor.nome_do_ficheiro("DTAS")


def _sha(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


class Amb:
    """Uma base e pastas temporárias com os ficheiros dados lidos da `entrada`."""

    def __init__(self, tmp_path, ficheiros: dict[str, bytes] | None = None):
        self.config = config_temporaria(tmp_path)
        self.config.pasta_entrada.mkdir(parents=True)
        for nome, dados in (ficheiros or {NOME: construtor.dtas()}).items():
            (self.config.pasta_entrada / nome).write_bytes(dados)
        self.fabrica = nova_base(self.config)
        ler_entrada(self.config, self.fabrica, autor="teste")

    def ler(self) -> None:
        ler_entrada(self.config, self.fabrica, autor="teste")

    @property
    def id(self) -> int:
        with self.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro.id)).one()

    def estado(self) -> str:
        with self.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro)).one().estado

    def pôr_estado(self, estado: str) -> None:
        with self.fabrica() as sessao:
            sessao.scalars(select(Ficheiro)).one().estado = estado
            sessao.commit()

    def versoes(self) -> list[Versao]:
        with self.fabrica() as sessao:
            return list(sessao.scalars(select(Versao).order_by(Versao.numero)))

    def preparacoes(self) -> list[Preparacao]:
        with self.fabrica() as sessao:
            return list(sessao.scalars(select(Preparacao).order_by(Preparacao.id)))

    def auditoria(self, acao: str) -> list[Auditoria]:
        with self.fabrica() as sessao:
            return list(sessao.scalars(select(Auditoria).where(Auditoria.acao == acao).order_by(Auditoria.id)))

    def retiradas(self) -> list[Auditoria]:
        return self.auditoria("retirada_validados")

    def validados(self) -> dict[str, tuple[str, int]]:
        pasta = self.config.pasta_validados
        return impressoes(pasta) if pasta.is_dir() else {}

    def arquivo(self) -> dict[str, tuple[str, int]]:
        return {
            str(p.relative_to(self.config.pasta_arquivo)): (_sha(p.read_bytes()), p.stat().st_mtime_ns)
            for p in sorted(self.config.pasta_arquivo.rglob("*"))
            if p.is_file()
        }

    def instantaneo(self) -> dict:
        with self.fabrica() as sessao:
            return {
                "estado": self.estado(),
                "preparacoes": sessao.scalar(select(func.count()).select_from(Preparacao)),
                "envios": sessao.scalar(select(func.count()).select_from(Envio)),
                "auditoria": sessao.scalar(select(func.count()).select_from(Auditoria)),
                "versoes": sessao.scalar(select(func.count()).select_from(Versao)),
                "entrada": impressoes(self.config.pasta_entrada),
                "arquivo": self.arquivo(),
                "validados": self.validados(),
            }

    def preparar(self, **kw):
        return preparar(self.config, self.fabrica, self.id, "ana", **kw)


@pytest.fixture
def amb(tmp_path):
    a = Amb(tmp_path)
    assert a.estado() == "VALIDO"
    return a


def _recusa(amb: Amb, codigo: int = 409, **kw) -> ErroPreparacao:
    antes = amb.instantaneo()
    with pytest.raises(ErroPreparacao) as erro:
        amb.preparar(**kw)
    assert erro.value.codigo_http == codigo
    assert amb.instantaneo() == antes
    return erro.value


# T5.7: VALIDO e COM_AVISOS ficam PRONTO, com o SHA-256 da versão em validados --------------------------------


@pytest.mark.parametrize("estado", ["VALIDO", "COM_AVISOS"])
def test_valido_e_com_avisos_ficam_prontos_e_validados_tem_os_bytes_da_versao(amb, estado):
    amb.pôr_estado(estado)
    entrada, arquivo = impressoes(amb.config.pasta_entrada), amb.arquivo()
    versao = amb.versoes()[-1]

    resultado = amb.preparar()

    assert resultado == Preparado("PRONTO", 1, versao.sha256, NOME, True, None)
    assert amb.estado() == "PRONTO"
    copia = (amb.config.pasta_validados / NOME).read_bytes()
    assert _sha(copia) == versao.sha256
    # o original do SAP sem alterações segue byte a byte (restrição 4)
    assert copia == (amb.config.pasta_entrada / NOME).read_bytes()
    assert list(amb.validados()) == [NOME]  # nem temporários nem outros ficheiros
    # a entrada e o arquivo não mudam
    assert impressoes(amb.config.pasta_entrada) == entrada and amb.arquivo() == arquivo

    [linha] = amb.preparacoes()
    assert (linha.ficheiro_id, linha.versao_id, linha.sha256, linha.destino, linha.sha256_substituido, linha.autor) == (
        amb.id, versao.id, versao.sha256, NOME, None, "ana"
    )
    [registo] = amb.auditoria("preparacao")
    assert registo.autor == "ana" and registo.ficheiro_id == amb.id and registo.versao_id == versao.id
    assert versao.sha256 in registo.detalhe and f"validados/{NOME}" in registo.detalhe
    assert f"estado anterior {estado}, agora PRONTO" in registo.detalhe


# T5.7: COM_ERROS, RECEBIDO e os outros estados são recusados; uma versão que não é a última também ------------


def test_com_erros_e_recusado(tmp_path):
    dados = construtor.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    amb = Amb(tmp_path, {NOME: dados})
    assert amb.estado() == "COM_ERROS"
    erro = _recusa(amb)
    assert "estado COM_ERROS" in erro.mensagem and "Nada foi alterado" in erro.mensagem


@pytest.mark.parametrize(
    "estado", ["RECEBIDO", "COM_ERROS", "CORRIGIDO", "PRONTO", "VALIDADO_PARA_TDC", "ENVIADO", "REJEITADO"]
)
def test_os_estados_que_nao_sao_valido_nem_com_avisos_sao_recusados(amb, estado):
    amb.pôr_estado(estado)
    erro = _recusa(amb)
    assert f"estado {estado}" in erro.mensagem and "VALIDO ou COM_AVISOS" in erro.mensagem


def test_uma_versao_que_nao_e_a_ultima_e_recusada(amb):
    (amb.config.pasta_entrada / NOME).write_bytes(construtor.dtas(registos={"DTAS111": {"Excecoes": "1.00"}}))
    amb.ler()
    v1, v2 = amb.versoes()
    erro = _recusa(amb, versao_id=v1.id)
    assert "versão 2" in erro.mensagem and amb.estado() == "VALIDO"
    resultado = amb.preparar(versao_id=v2.id)
    assert resultado.versao_numero == 2 and amb.preparacoes()[-1].versao_id == v2.id
    assert _sha((amb.config.pasta_validados / NOME).read_bytes()) == v2.sha256


def test_ficheiro_inexistente_da_404(amb):
    with pytest.raises(ErroPreparacao) as erro:
        preparar(amb.config, amb.fabrica, 999, "ana")
    assert erro.value.codigo_http == 404


# T5.7: períodos 013 e 014 ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "tipo, periodo, dados",
    [("DTAS", "014", construtor.dtas(periodo="014")), ("BA", "013", construtor.ba(periodo="013"))],
)
def test_periodos_013_e_014_ficam_validado_para_tdc_e_nada_se_escreve_em_validados(tmp_path, tipo, periodo, dados):
    amb = Amb(tmp_path, {construtor.nome_do_ficheiro(tipo, periodo=periodo): dados})
    assert amb.estado() == "VALIDO"
    entrada, arquivo = impressoes(amb.config.pasta_entrada), amb.arquivo()
    versao = amb.versoes()[-1]

    resultado = amb.preparar()

    assert resultado == Preparado("VALIDADO_PARA_TDC", 1, versao.sha256, None, False, None)
    assert amb.estado() == "VALIDADO_PARA_TDC"
    assert not amb.config.pasta_validados.exists()
    assert impressoes(amb.config.pasta_entrada) == entrada and amb.arquivo() == arquivo
    [linha] = amb.preparacoes()
    assert linha.destino is None and linha.versao_id == versao.id
    [registo] = amb.auditoria("preparacao")
    assert "Tribunal de Contas" in registo.detalhe and "nada copiado" in registo.detalhe


# T5.7: ficheiro diferente já presente em validados --------------------------------------------------------------


def test_ficheiro_diferente_em_validados_so_se_substitui_com_confirmacao(amb):
    outro = construtor.dtas(registos={"DTAS111": {"Excecoes": "9.00"}})
    amb.config.pasta_validados.mkdir(parents=True)
    (amb.config.pasta_validados / NOME).write_bytes(outro)
    versao = amb.versoes()[-1]
    entrada, arquivo = impressoes(amb.config.pasta_entrada), amb.arquivo()

    antes = amb.instantaneo()
    pedido = amb.preparar()
    assert isinstance(pedido, ConfirmacaoNecessaria)
    assert (pedido.sha256_existente, pedido.sha256_versao, pedido.versao_id) == (_sha(outro), versao.sha256, versao.id)
    assert amb.instantaneo() == antes

    # uma confirmação para outro conteúdo (o ficheiro mudou entretanto) volta a pedir confirmação
    assert isinstance(amb.preparar(substituir_sha256="0" * 64), ConfirmacaoNecessaria)
    assert amb.instantaneo() == antes

    resultado = amb.preparar(substituir_sha256=_sha(outro))
    assert resultado.estado == "PRONTO" and resultado.escrito and resultado.sha256_substituido == _sha(outro)
    assert _sha((amb.config.pasta_validados / NOME).read_bytes()) == versao.sha256
    [linha] = amb.preparacoes()
    assert linha.sha256_substituido == _sha(outro)
    [registo] = amb.auditoria("preparacao")
    assert _sha(outro) in registo.detalhe and versao.sha256 in registo.detalhe and "confirmação" in registo.detalhe
    assert impressoes(amb.config.pasta_entrada) == entrada and amb.arquivo() == arquivo


def test_revalidar_e_preparar_de_novo_volta_a_copiar(amb):
    amb.preparar()
    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")  # PRONTO -> VALIDO (F5-T12)
    assert amb.estado() == "VALIDO"
    assert amb.validados() == {}  # a cópia saiu com o PRONTO (P-54, decisão 1)

    resultado = amb.preparar()

    assert resultado.estado == "PRONTO" and resultado.escrito
    assert "copiado" in amb.auditoria("preparacao")[-1].detalhe
    assert len(amb.preparacoes()) == 2
    assert _sha((amb.config.pasta_validados / NOME).read_bytes()) == amb.versoes()[-1].sha256


def test_um_ficheiro_igual_ja_presente_nao_se_reescreve(amb):
    amb.config.pasta_validados.mkdir(parents=True)
    (amb.config.pasta_validados / NOME).write_bytes((amb.config.pasta_entrada / NOME).read_bytes())
    copia = amb.validados()
    assert not amb.preparar().escrito
    assert amb.validados() == copia and amb.estado() == "PRONTO"


# conferências do arquivo e do caminho ---------------------------------------------------------------------------


def test_arquivo_que_nao_confere_com_o_sha256_e_recusado(amb):
    versao = amb.versoes()[-1]
    (amb.config.pasta_arquivo / versao.caminho_arquivo).write_bytes(b"<adulterado/>")
    erro = _recusa(amb)
    assert "não confere com o SHA-256" in erro.mensagem


def test_caminho_demasiado_longo_em_validados_e_recusado(amb):
    longa = amb.config.pasta_validados / ("x" * 240)
    amb.config = replace(amb.config, pasta_validados=longa)
    erro = _recusa(amb)
    assert "SNCAP_PASTA_VALIDADOS" in erro.mensagem
    assert not longa.exists()


# T5.7: cópia em validados que não confere ou que não se grava (E-174; P-54, decisão 2) --------------------------------

ESTRAGADO = b"<estragado/>"
OUTRO = construtor.dtas(registos={"DTAS111": {"Excecoes": "9.00"}})


class _OsGuiado:
    """O `os` de um módulo da aplicação com um guião para `replace` e `remove`; o resto é o verdadeiro. Cada chamada
    segue o passo seguinte do seu guião; sem passo, faz a operação verdadeira. replace: "certo", "estraga" (troca
    verdadeira e depois escreve ESTRAGADO no destino), "some" (troca verdadeira e depois apaga o destino) ou "falha"
    (PermissionError, nada feito); remove: "certo" ou "falha"."""

    def __init__(self, replace=(), remove=()):
        self.guiao = {"replace": list(replace), "remove": list(remove)}
        self.chamadas: dict[str, list[Path]] = {"replace": [], "remove": []}

    def __getattr__(self, nome):
        return getattr(os, nome)

    def _passo(self, operacao, caminho):
        self.chamadas[operacao].append(Path(caminho))
        return self.guiao[operacao].pop(0) if self.guiao[operacao] else "certo"

    def replace(self, origem, destino):
        passo = self._passo("replace", destino)
        if passo == "falha":
            raise PermissionError(13, "ficheiro aberto noutro programa (teste)")
        os.replace(origem, destino)
        if passo == "estraga":
            Path(destino).write_bytes(ESTRAGADO)
        elif passo == "some":
            os.remove(destino)

    def remove(self, caminho):
        if self._passo("remove", caminho) == "falha":
            raise PermissionError(13, "ficheiro aberto noutro programa (teste)")
        os.remove(caminho)


class _OsQueFalha:
    """O os.replace falha como se o destino estivesse aberto noutro programa; o resto do os é o verdadeiro."""

    def __init__(self):
        self.chamadas = 0

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        self.chamadas += 1
        raise PermissionError(13, "ficheiro aberto noutro programa (teste)")


def _com_ou_sem_anterior(amb: Amb, presente: bool) -> dict:
    """Sem `presente`, nada em validados; com ele, já lá está OUTRO e o pedido confirma a substituição."""
    if not presente:
        return {}
    amb.config.pasta_validados.mkdir(parents=True)
    (amb.config.pasta_validados / NOME).write_bytes(OUTRO)
    return {"substituir_sha256": _sha(OUTRO)}


@pytest.mark.parametrize("passo", ["estraga", "some"])
@pytest.mark.parametrize("presente", [False, True])
def test_copia_que_nao_confere_em_validados_e_recusada(amb, monkeypatch, presente, passo):
    kw = _com_ou_sem_anterior(amb, presente)
    antes = amb.instantaneo()
    versao = amb.versoes()[-1]
    falso = _OsGuiado(replace=(passo,))
    monkeypatch.setattr(modulo_validados, "os", falso)

    with pytest.raises(ErroPreparacao) as erro:
        amb.preparar(**kw)

    destino = amb.config.pasta_validados / NOME
    mensagem = erro.value.mensagem
    assert erro.value.codigo_http == 409
    assert "O ficheiro gravado em validados não confere com o SHA-256 da versão" in mensagem
    assert str(destino) in mensagem
    assert "O estado do ficheiro não mudou" in mensagem
    if presente:
        assert "Foi reposto o ficheiro que lá estava" in mensagem and _sha(OUTRO) in mensagem
        assert falso.chamadas == {"replace": [destino, destino], "remove": []}  # a reposição passa pelo os.replace
    else:
        assert "Foi retirado" in mensagem
        assert falso.chamadas == {"replace": [destino], "remove": [destino]}
    assert amb.estado() == "VALIDO"
    assert amb.preparacoes() == []
    assert amb.auditoria("preparacao") == []
    [registo] = amb.auditoria("preparacao_falhada")
    assert (registo.autor, registo.ficheiro_id, registo.versao_id) == ("ana", amb.id, versao.id)
    assert versao.sha256 in registo.detalhe and f"validados/{NOME}" in registo.detalhe
    assert (_sha(ESTRAGADO) if passo == "estraga" else "ilegível") in registo.detalhe
    assert (_sha(OUTRO) if presente else "antes não havia ficheiro") in registo.detalhe
    depois = amb.instantaneo()
    fora = ("validados", "auditoria")
    assert {k: v for k, v in depois.items() if k not in fora} == {k: v for k, v in antes.items() if k not in fora}
    assert depois["auditoria"] == antes["auditoria"] + 1
    # validados fica como estava antes da tentativa (P-54, decisão 2), sem temporários
    if presente:
        assert list(amb.validados()) == [NOME] and (amb.config.pasta_validados / NOME).read_bytes() == OUTRO
    else:
        assert amb.validados() == {}


@pytest.mark.parametrize(
    "presente, replace_, remove_",
    [
        (True, ("estraga", "falha"), ()),
        (True, ("estraga", "estraga"), ()),
        (False, ("estraga",), ("falha",)),
    ],
)
def test_reposicao_que_falha_e_dita_na_mensagem_e_na_auditoria(amb, monkeypatch, presente, replace_, remove_):
    kw = _com_ou_sem_anterior(amb, presente)
    monkeypatch.setattr(modulo_validados, "os", _OsGuiado(replace=replace_, remove=remove_))

    with pytest.raises(ErroPreparacao) as erro:
        amb.preparar(**kw)

    destino = amb.config.pasta_validados / NOME
    mensagem = erro.value.mensagem
    assert erro.value.codigo_http == 409
    assert "não confere com o SHA-256 da versão" in mensagem and "Não foi possível repor o que lá estava" in mensagem
    assert str(destino) in mensagem and "O estado do ficheiro não mudou" in mensagem
    assert amb.estado() == "VALIDO"
    assert amb.preparacoes() == []
    [registo] = amb.auditoria("preparacao_falhada")
    assert "a reposição falhou" in registo.detalhe
    # o que fica, e que a mensagem manda conferir; sem temporários
    assert list(amb.validados()) == [NOME] and destino.read_bytes() == ESTRAGADO


@pytest.mark.parametrize("presente", [False, True])
def test_falha_ao_gravar_em_validados_e_recusada_e_nada_muda(amb, monkeypatch, presente):
    kw = _com_ou_sem_anterior(amb, presente)
    falso = _OsQueFalha()
    monkeypatch.setattr(modulo_validados, "os", falso)

    erro = _recusa(amb, **kw)  # 409 e tudo igual, validados incluído: sem temporário e, com presente, ainda OUTRO

    assert falso.chamadas == 1
    assert "Não foi possível gravar" in erro.mensagem
    assert str(amb.config.pasta_validados / NOME) in erro.mensagem


# P-54, decisão 1: a cópia sai de validados quando o ficheiro deixa de estar PRONTO (F5-T15) ------------------------

VERSAO_NOVA = construtor.dtas(registos={"DTAS111": {"Excecoes": "1.00"}})
VERSAO_NOVA_COM_ERROS = construtor.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")


def _entrada_e_arquivo(amb: Amb) -> tuple[dict, dict]:
    return impressoes(amb.config.pasta_entrada), amb.arquivo()


def test_revalidar_um_pronto_retira_a_copia_e_regista(amb):
    amb.preparar()
    versao = amb.versoes()[-1]
    antes = _entrada_e_arquivo(amb)

    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")

    assert amb.estado() == "VALIDO"
    assert not (amb.config.pasta_validados / NOME).exists() and amb.validados() == {}
    [registo] = amb.retiradas()
    assert (registo.autor, registo.ficheiro_id, registo.versao_id) == ("ana", amb.id, versao.id)
    for parte in (f"validados/{NOME}", versao.sha256, "retirada", "motivo: revalidação"):
        assert parte in registo.detalhe
    assert "estado anterior PRONTO, agora VALIDO" in registo.detalhe
    assert _entrada_e_arquivo(amb) == antes


@pytest.mark.parametrize("com_erros", [False, True])
def test_uma_versao_nova_depois_de_pronto_tira_o_pronto(amb, com_erros):
    amb.preparar()
    assert amb.estado() == "PRONTO"
    v1 = amb.versoes()[-1]
    (amb.config.pasta_entrada / NOME).write_bytes(VERSAO_NOVA_COM_ERROS if com_erros else VERSAO_NOVA)
    entrada, arquivo = _entrada_e_arquivo(amb)

    amb.ler()

    assert len(amb.versoes()) == 2
    assert amb.estado() == ("COM_ERROS" if com_erros else "VALIDO")  # o estado da validação da versão nova
    assert amb.validados() == {}
    [registo] = amb.retiradas()
    assert "versão 2 recebida da entrada" in registo.detalhe and registo.versao_id == v1.id
    assert impressoes(amb.config.pasta_entrada) == entrada
    assert all(amb.arquivo()[k] == v for k, v in arquivo.items())  # o arquivo só ganha o original da versão 2
    if com_erros:
        return

    # a função usa a última preparação: a cópia da versão 2 também sai
    v2 = amb.versoes()[-1]
    amb.preparar()
    assert _sha((amb.config.pasta_validados / NOME).read_bytes()) == v2.sha256
    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    assert amb.validados() == {}
    primeira, segunda = amb.retiradas()
    assert segunda.versao_id == v2.id and "motivo: revalidação" in segunda.detalhe and "retirada" in segunda.detalhe


def test_a_copia_retirada_e_a_do_nome_da_preparacao_e_nao_a_do_nome_da_versao_nova(tmp_path):
    """E-182: um CPLC preparado com uma forma do nome (A-19) e uma versão nova recebida com a outra. Sai de
    `validados` a cópia com o nome da preparação; o nome da versão nova não se procura."""
    nome_preparado = construtor.nome_do_ficheiro("CPLC", "000", "A")
    nome_novo = f"{construtor.NIF}20260115CPLC.xml"  # a forma com mês e dia, do mesmo reporte
    amb = Amb(tmp_path, {nome_preparado: construtor.cplc()})
    assert amb.estado() in ("VALIDO", "COM_AVISOS")
    amb.preparar()
    assert amb.estado() == "PRONTO" and list(amb.validados()) == [nome_preparado]
    v1 = amb.versoes()[-1]
    # A-19: com as duas formas na entrada nada se recebia; a aplicação nunca apaga na entrada, o teste sim
    (amb.config.pasta_entrada / nome_preparado).unlink()
    (amb.config.pasta_entrada / nome_novo).write_bytes(
        construtor.cplc(contas=[("01", [("01", "Conta sintética", "A")])])
    )

    amb.ler()

    versoes = amb.versoes()
    assert [v.nome for v in versoes] == [nome_preparado, nome_novo]
    assert amb.estado() != "PRONTO"
    assert amb.validados() == {}  # saiu a cópia com o nome da preparação
    [registo] = amb.retiradas()
    assert f"validados/{nome_preparado}" in registo.detalhe and "retirada" in registo.detalhe
    assert "já não estava" not in registo.detalhe and registo.versao_id == v1.id


@pytest.mark.parametrize("caminho", ["revalidar", "versao_nova"])
def test_uma_copia_com_outro_conteudo_nao_se_retira(amb, caminho):
    amb.preparar()
    (amb.config.pasta_validados / NOME).write_bytes(OUTRO)  # outro PC escreveu no mesmo nome (D-55)
    if caminho == "versao_nova":
        (amb.config.pasta_entrada / NOME).write_bytes(VERSAO_NOVA)
    entrada, arquivo = _entrada_e_arquivo(amb)

    if caminho == "revalidar":
        revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    else:
        amb.ler()
        assert len(amb.versoes()) == 2

    assert amb.estado() == "VALIDO"
    assert (amb.config.pasta_validados / NOME).read_bytes() == OUTRO
    [registo] = amb.retiradas()
    assert "não retirada" in registo.detalhe and _sha(OUTRO) in registo.detalhe
    assert impressoes(amb.config.pasta_entrada) == entrada
    assert all(amb.arquivo()[k] == v for k, v in arquivo.items())  # na versão nova, ganha o original dela


def test_uma_copia_que_ja_nao_esta_em_validados_regista_e_revalida(amb):
    amb.preparar()
    (amb.config.pasta_validados / NOME).unlink()
    antes = _entrada_e_arquivo(amb)

    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")

    assert amb.estado() == "VALIDO"
    [registo] = amb.retiradas()
    assert "já não estava em validados" in registo.detalhe
    assert _entrada_e_arquivo(amb) == antes


def test_falha_ao_retirar_a_copia_recusa_a_revalidacao_e_nada_muda(amb, monkeypatch):
    amb.preparar()
    destino = amb.config.pasta_validados / NOME
    falso = _OsGuiado(remove=("falha",))
    monkeypatch.setattr(modulo_leitura, "os", falso)
    antes = amb.instantaneo()

    with pytest.raises(ErroRevalidacao) as erro:
        revalidar(amb.config, amb.fabrica, amb.id, autor="ana")

    assert erro.value.codigo_http == 409
    for parte in ("Não foi possível retirar de validados", str(destino), "Não se revalida e nada foi alterado"):
        assert parte in erro.value.mensagem
    assert amb.instantaneo() == antes  # PRONTO, auditoria, validados e o resto
    assert falso.chamadas["remove"] == [destino]


def test_falha_ao_retirar_a_copia_nao_recebe_a_versao_nova_e_tenta_de_novo(amb, monkeypatch):
    amb.preparar()
    destino = amb.config.pasta_validados / NOME
    (amb.config.pasta_entrada / NOME).write_bytes(VERSAO_NOVA)
    validados, arquivo = amb.validados(), amb.arquivo()
    rececoes = len(amb.auditoria("rececao"))
    monkeypatch.setattr(modulo_leitura, "os", _OsGuiado(remove=("falha",)))

    r = ler_entrada(amb.config, amb.fabrica, autor="teste")

    [(nome, mensagem)] = r.erros
    assert nome == NOME
    for parte in ("Não foi possível retirar de validados", str(destino), "Nenhuma versão foi criada"):
        assert parte in mensagem
    assert len(amb.versoes()) == 1 and amb.estado() == "PRONTO"
    assert amb.validados() == validados
    assert amb.retiradas() == [] and len(amb.auditoria("rececao")) == rececoes
    assert "Não foi possível retirar de validados" in amb.auditoria("leitura_entrada")[-1].detalhe
    # o arquivo ganha o original da versão nova (F5-T15, efeito (b)); o que lá estava não muda
    arquivo_depois = amb.arquivo()
    assert all(arquivo_depois[k] == v for k, v in arquivo.items())

    monkeypatch.undo()
    amb.ler()

    assert len(amb.versoes()) == 2 and amb.validados() == {}
    assert len(amb.retiradas()) == 1
    assert len(amb.arquivo()) == len(arquivo_depois)  # reutilizado, endereçado pelo SHA-256


def test_revalidar_um_validado_para_tdc_nao_toca_em_validados(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", periodo="014")
    amb = Amb(tmp_path, {nome: construtor.dtas(periodo="014")})
    amb.preparar()
    assert amb.estado() == "VALIDADO_PARA_TDC"
    amb.config.pasta_validados.mkdir(parents=True)
    (amb.config.pasta_validados / nome).write_bytes(construtor.dtas(periodo="014"))
    validados, antes = amb.validados(), _entrada_e_arquivo(amb)

    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")

    assert amb.estado() == "VALIDO"
    assert amb.validados() == validados
    assert amb.retiradas() == []
    assert _entrada_e_arquivo(amb) == antes


def test_um_ficheiro_que_ja_nao_esta_pronto_nao_toca_em_validados(amb):
    amb.preparar()
    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")  # a cópia sai
    # outro PC preparou a mesma versão
    (amb.config.pasta_validados / NOME).write_bytes((amb.config.pasta_entrada / NOME).read_bytes())
    validados, antes = amb.validados(), _entrada_e_arquivo(amb)

    revalidar(amb.config, amb.fabrica, amb.id, autor="ana")  # VALIDO -> VALIDO

    assert amb.estado() == "VALIDO"
    assert amb.validados() == validados
    assert len(amb.retiradas()) == 1
    assert _entrada_e_arquivo(amb) == antes


def test_um_pronto_nao_se_corrige_e_a_copia_fica(amb):
    amb.preparar()
    antes = amb.instantaneo()

    r = gravacao.gravar(amb.config, amb.fabrica, amb.id, 1, {}, "x", autor="ana")

    assert r.recusa is not None and r.recusa.codigo_http == 409 and "estado PRONTO" in r.recusa.motivo
    assert amb.instantaneo() == antes


# 24 a 26 (F5-T12): revalidar PRONTO e VALIDADO_PARA_TDC; ENVIADO continua recusado ---------------------------------


def test_24_revalidar_um_pronto_da_o_estado_da_validacao_e_a_auditoria(amb):
    amb.preparar()
    relatorio = revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    assert relatorio.estado == "VALIDO" and amb.estado() == "VALIDO"
    [registo] = amb.auditoria("revalidacao")
    assert registo.autor == "ana" and "estado anterior PRONTO, agora VALIDO" in registo.detalhe


def test_25_revalidar_um_validado_para_tdc_da_o_estado_da_validacao_e_a_auditoria(tmp_path):
    amb = Amb(tmp_path, {construtor.nome_do_ficheiro("DTAS", periodo="014"): construtor.dtas(periodo="014")})
    amb.preparar()
    assert amb.estado() == "VALIDADO_PARA_TDC"
    relatorio = revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    assert relatorio.estado == "VALIDO" and amb.estado() == "VALIDO"
    [registo] = amb.auditoria("revalidacao")
    assert "estado anterior VALIDADO_PARA_TDC, agora VALIDO" in registo.detalhe


def test_26_a_revalidacao_continua_a_recusar_enviado(amb):
    amb.pôr_estado("ENVIADO")
    antes = amb.instantaneo()
    with pytest.raises(ErroRevalidacao) as erro:
        revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    assert erro.value.codigo_http == 409 and "estado ENVIADO" in erro.value.mensagem
    assert "PRONTO" in erro.value.mensagem and "VALIDADO_PARA_TDC" in erro.value.mensagem
    assert amb.instantaneo() == antes


# 27: perfil sem catálogo -------------------------------------------------------------------------------------------


def test_27_um_ficheiro_de_perfil_sem_catalogo_nao_se_prepara(tmp_path):
    nome = construtor.nome_do_ficheiro("DTAS", ano=2027)
    amb = Amb(tmp_path, {nome: construtor.dtas(ano=2027)})
    assert amb.estado() == "RECEBIDO"
    erro = _recusa(amb)
    assert MENSAGEM_SEM_CATALOGO in erro.mensagem and "NT2026" in erro.mensagem
    # mesmo com o estado posto à mão em VALIDO, o perfil sem catálogo recusa
    amb.pôr_estado("VALIDO")
    assert MENSAGEM_SEM_CATALOGO in _recusa(amb).mensagem
