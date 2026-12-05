"""F4a, lote 1a (7.5 e 7.6): abrir, calcular e gravar um formulário; versão CORRECAO; revalidação em CORRIGIDO.

Base e pastas temporárias (`config_temporaria`); o DTAS sintético entra por `ler_entrada`."""
import hashlib
import os
import pathlib
from datetime import timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import func, select

import construtores as construtor
from app.core.modelos import (
    Alteracao,
    Auditoria,
    Ficheiro,
    ResultadoRegra,
    ResultadoValidacao,
    Versao,
)
from app.correcao import gravacao
from app.correcao.gravacao import Recusa, Vista
from app.rececao import leitura
from app.rececao.leitura import ErroRevalidacao, ler_entrada, revalidar
from conftest import SINTETICOS, config_temporaria, impressoes, nova_base

NOME = construtor.nome_do_ficheiro("DTAS")
PREFIXO_B = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    b'<DTAS xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
)
D = Decimal
A_111 = ("registos", "DTAS111", "A")
JUSTIFICACAO = "Valor corrigido conforme a conciliação com a contabilidade."


class Ambiente:
    def __init__(self, tmp_path, dados: bytes | None = None, nome: str = NOME):
        self.config = config_temporaria(tmp_path)
        self.config.pasta_entrada.mkdir(parents=True)
        self.nome = nome
        self.dados = dados if dados is not None else construtor.dtas()
        (self.config.pasta_entrada / nome).write_bytes(self.dados)
        self.fabrica = nova_base(self.config)
        ler_entrada(self.config, self.fabrica, autor="teste")
        with self.fabrica() as sessao:
            self.id = sessao.scalars(select(Ficheiro)).one().id

    def instantaneo(self) -> dict:
        """Tudo o que uma recusa não pode mudar."""
        with self.fabrica() as sessao:
            return {
                "versoes": [(v.numero, v.origem, v.sha256) for v in sessao.scalars(select(Versao).order_by(Versao.id))],
                "alteracoes": sessao.scalar(select(func.count()).select_from(Alteracao)),
                "auditoria": [a.acao for a in sessao.scalars(select(Auditoria).order_by(Auditoria.id))],
                "estado": sessao.scalars(select(Ficheiro)).one().estado,
                "arquivo": sorted(
                    (p.relative_to(self.config.pasta_arquivo).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest())
                    for p in self.config.pasta_arquivo.rglob("*") if p.is_file()
                ),
                "entrada": impressoes(self.config.pasta_entrada),
            }

    def pôr_estado(self, estado: str) -> None:
        with self.fabrica() as sessao:
            sessao.scalars(select(Ficheiro)).one().estado = estado
            sessao.commit()

    def gravar(self, entradas, numero_base=None, justificacao=JUSTIFICACAO, autor="ana"):
        if numero_base is None:
            with self.fabrica() as sessao:
                numero_base = max(sessao.scalars(select(Versao.numero)))
        return gravacao.gravar(self.config, self.fabrica, self.id, numero_base, entradas, justificacao, autor)


@pytest.fixture
def amb(tmp_path):
    return Ambiente(tmp_path)


def _recusada(resultado, codigo_http: int | None = None):
    assert not resultado.gravado and resultado.recusa is not None, resultado
    if codigo_http is not None:
        assert resultado.recusa.codigo_http == codigo_http, resultado.recusa
    return resultado.recusa


# abrir e calcular -------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_abrir_mostra_os_valores_do_ficheiro_e_as_regras(amb):
    vista = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(vista, Vista)
    assert (vista.versao_base, vista.origem_base, vista.versao_sap, vista.tipo) == (1, "SAP", 1, "DTAS")
    assert len(vista.celulas) == (20 + 14 + 2 + 1) * 11  # com a Soma
    assert vista.diferencas_sap == [] and vista.diferencas_partida == [] and vista.erros == {}
    assert all(not c.difere for c in vista.celulas.values())
    assert {c for c, v in vista.celulas.items() if v.editavel} == {
        ("registos", r, col) for r in (l.rubrica for l in vista.formulario.linhas if l.rubrica)
        for col in ("A", "B", "1", "2", "3", "4", "D")
    }
    regras = {r.codigo: r for r in vista.regras}
    assert list(regras) == ["DTAS-001", "DTAS-002", "DTAS-005", "DTAS-003", "DTAS-004"]
    assert [regras[c].resultado for c in ("DTAS-001", "DTAS-002", "DTAS-005")] == ["passou"] * 3
    for codigo in ("DTAS-003", "DTAS-004"):
        assert regras[codigo].resultado == "nao_verificada" and regras[codigo].motivo
    assert vista.estado_previsto == "VALIDO" and vista.ocorrencias_estrutura == []


@pytest.mark.p40
def test_calcular_mostra_diferencas_face_ao_sap_sem_gravar(amb):
    antes = amb.instantaneo()
    vista = gravacao.calcular(amb.config, amb.fabrica, amb.id, 1, {A_111: "10,00"})
    assert isinstance(vista, Vista)
    c = vista.celulas
    assert c[A_111].valor == D("10.00") and c[A_111].sap == D("0.00") and c[A_111].difere
    for celula in (("registos", "DTAS111", "F"), ("agregadoras", "DTAS11", "H"), ("macros", "DTAS1", "A"),
                   ("soma", "SOMA", "F")):
        assert c[celula].valor == D("10.00") and c[celula].difere and not c[celula].editavel
    assert not c[("registos", "DTAS111", "B")].difere
    assert len(vista.diferencas_sap) == 12 and len(vista.diferencas_partida) == 9  # a Soma só se mostra
    assert amb.instantaneo() == antes


def test_calcular_com_valor_invalido_da_erro_na_celula_e_nao_corre_as_regras(amb):
    vista = gravacao.calcular(
        amb.config, amb.fabrica, amb.id, 1, {A_111: "1.234", ("registos", "DTAS111", "F"): "5.00"}
    )
    assert set(vista.erros) == {A_111, ("registos", "DTAS111", "F")}
    assert vista.celulas[A_111].erro and vista.celulas[A_111].texto == "1.234"
    assert vista.celulas[A_111].valor == D("0.00")
    assert vista.regras is None and vista.estado_previsto is None


def test_calcular_com_versao_de_partida_desatualizada(amb):
    r = gravacao.calcular(amb.config, amb.fabrica, amb.id, 7, {})
    assert isinstance(r, Recusa) and r.codigo_http == 409 and "reabra" in r.motivo


# 17 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("justificacao", ["", "   ", "\t\n", None])
def test_justificacao_vazia_e_recusada_e_nada_muda(amb, justificacao):
    antes = amb.instantaneo()
    r = _recusada(amb.gravar({A_111: "10.00"}, justificacao=justificacao), 422)
    assert "justificação" in r.motivo
    assert amb.instantaneo() == antes


# 18 ---------------------------------------------------------------------------------------------------------


def test_sem_diferencas_e_recusado_e_nada_muda(amb):
    antes = amb.instantaneo()
    _recusada(amb.gravar({}), 422)
    _recusada(amb.gravar({A_111: "0,00"}), 422)  # o mesmo valor
    assert amb.instantaneo() == antes


# 19 ---------------------------------------------------------------------------------------------------------


def test_partida_desatualizada_da_409_e_nada_muda(amb):
    assert amb.gravar({A_111: "10.00"}).gravado  # cria a versão 2 depois de "abrir" na 1
    antes = amb.instantaneo()
    r = _recusada(amb.gravar({A_111: "20.00"}, numero_base=1), 409)
    assert "mudou entretanto" in r.motivo
    assert amb.instantaneo() == antes


# 19a (E-128) ------------------------------------------------------------------------------------------------


def test_partida_desatualizada_por_outro_processo_nao_deixa_nada_no_arquivo(amb, monkeypatch):
    """Outro processo cria a versão 2 entre a primeira verificação (em `_carregar`) e a segunda: a gravação é
    recusada e nem o arquivo ganha um ficheiro."""
    verdadeiro = gravacao.validar
    chamadas = []

    def com_outro_processo(dados, ident):
        relatorio = verdadeiro(dados, ident)
        if not chamadas:  # `_gravar` chama `validar` entre as duas verificações
            chamadas.append(1)
            with amb.fabrica() as sessao:
                sessao.add(Versao(
                    ficheiro_id=amb.id, numero=2, origem="SAP", nome=NOME, sha256="f" * 64, tamanho=1,
                    caminho_arquivo="inventado", autor="outro",
                ))
                sessao.commit()
        return relatorio

    monkeypatch.setattr(gravacao, "validar", com_outro_processo)
    antes = amb.instantaneo()
    r = _recusada(amb.gravar({A_111: "10.00"}, numero_base=1), 409)
    assert chamadas and "mudou entretanto" in r.motivo
    depois = amb.instantaneo()
    assert depois == {**antes, "versoes": antes["versoes"] + [(2, "SAP", "f" * 64)]}  # incluindo o arquivo


# 19b (E-178, P-56) arquivado que não confere ----------------------------------------------------------------

ESTRAGADO = b"<estragado/>"


class _OsQueEstraga:
    """O `os` de app.rececao.leitura com um `replace` que faz a troca verdadeira e depois escreve outros bytes no
    destino (um arquivado que já não tem os bytes gravados); o `remove` é o verdadeiro, registado em `apagados`. O
    resto é o `os` verdadeiro."""

    def __init__(self, conteudo: bytes):
        self.conteudo = conteudo
        self.destinos: list[pathlib.Path] = []
        self.apagados: list[pathlib.Path] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        os.replace(origem, destino)
        self.destinos.append(pathlib.Path(destino))
        pathlib.Path(destino).write_bytes(self.conteudo)

    def remove(self, caminho):
        self.apagados.append(pathlib.Path(caminho))
        os.remove(caminho)


def test_correcao_cujo_arquivado_nao_confere_e_recusada_apagada_e_registada(amb, monkeypatch):
    antes = amb.instantaneo()
    falso = _OsQueEstraga(ESTRAGADO)
    monkeypatch.setattr(leitura, "os", falso)
    r = _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert len(falso.destinos) == 1 and falso.apagados == falso.destinos
    assert not falso.destinos[0].exists()
    assert "O ficheiro arquivado não confere com o SHA-256 lido" in r.motivo and str(falso.destinos[0]) in r.motivo
    assert "A cópia errada foi apagada do arquivo" in r.motivo
    assert r.motivo.endswith("Nenhuma versão foi gravada.")
    assert amb.instantaneo() == {**antes, "auditoria": antes["auditoria"] + ["arquivo_nao_confere"]}
    with amb.fabrica() as sessao:
        linha = sessao.scalars(select(Auditoria).where(Auditoria.acao == "arquivo_nao_confere")).one()
        assert linha.ficheiro_id == amb.id and linha.autor == "ana"
        assert NOME in linha.detalhe and "apagada do arquivo" in linha.detalhe

    # A tentativa seguinte, sem a falha, grava.
    monkeypatch.setattr(leitura, "os", os)
    assert amb.gravar({A_111: "10.00"}).gravado
    with amb.fabrica() as sessao:
        v2 = sessao.scalars(select(Versao).where(Versao.numero == 2)).one()
        caminho = amb.config.pasta_arquivo / v2.caminho_arquivo
        assert hashlib.sha256(caminho.read_bytes()).hexdigest() == v2.sha256


# 19c (E-180, E-189) falhas do arquivo que não são «não confere» -----------------------------------------------

OUTRO = b"<outro/>"


class _OsQueFalha:
    """O `os` de app.rececao.leitura com um `replace` que regista o destino e falha sem fazer nada; o resto é o
    verdadeiro."""

    def __init__(self):
        self.destinos: list[pathlib.Path] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        self.destinos.append(pathlib.Path(destino))
        raise PermissionError(13, "ficheiro aberto noutro programa (teste)")


class _OsQueTranca:
    """O `os` de app.rececao.leitura com um `replace` que faz a troca verdadeira e depois tranca o destino (como outro
    programa com o ficheiro aberto): a releitura em `arquivar` levanta `OSError`. O `remove` é o verdadeiro, registado
    em `apagados`. `soltar()` tira o bloqueio; chama-se sempre num `finally`. Só Windows, como o projeto."""

    def __init__(self):
        self.destinos: list[pathlib.Path] = []
        self.apagados: list[pathlib.Path] = []
        self._fd = None
        self._tamanho = 0

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        import msvcrt

        os.replace(origem, destino)
        self.destinos.append(pathlib.Path(destino))
        self._fd = os.open(destino, os.O_RDWR | os.O_BINARY)
        self._tamanho = max(1, os.fstat(self._fd).st_size)
        msvcrt.locking(self._fd, msvcrt.LK_NBLCK, self._tamanho)

    def remove(self, caminho):
        self.apagados.append(pathlib.Path(caminho))
        os.remove(caminho)

    def soltar(self):
        import msvcrt

        if self._fd is not None:
            os.lseek(self._fd, 0, os.SEEK_SET)
            msvcrt.locking(self._fd, msvcrt.LK_UNLCK, self._tamanho)
            os.close(self._fd)
            self._fd = None


def test_falha_ao_gravar_no_arquivo_e_recusada_e_nada_muda(amb, monkeypatch):
    antes = amb.instantaneo()
    falso = _OsQueFalha()
    monkeypatch.setattr(leitura, "os", falso)
    r = _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert len(falso.destinos) == 1
    assert r.motivo == "Não foi possível gravar no arquivo. Nada foi gravado."
    assert amb.instantaneo() == antes  # o `instantaneo` só conta ficheiros: as pastas vazias do `mkdir` não contam


def test_destino_do_arquivo_com_outro_conteudo_e_recusado_e_nao_se_sobrescreve(amb, monkeypatch):
    falso = _OsQueFalha()
    monkeypatch.setattr(leitura, "os", falso)
    _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert len(falso.destinos) == 1
    destino = falso.destinos[0]  # o caminho tem o SHA-256 dos bytes gerados

    monkeypatch.setattr(leitura, "os", os)
    destino.write_bytes(OUTRO)  # a pasta já existe: o `mkdir` de `arquivar` corre antes do `replace`
    antes = amb.instantaneo()
    r = _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert r.motivo == (
        f"O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: {destino} Nada foi gravado."
    )
    assert destino.read_bytes() == OUTRO
    assert amb.instantaneo() == antes


def test_arquivado_que_nao_se_rele_e_recusado_sem_remocao_e_fica_no_arquivo(amb, monkeypatch):
    """E178-T1 (assumida, à espera de aprovação): a releitura que levanta `OSError` sai pelo `except OSError` de
    `gravar`, sem remoção; o destino fica no arquivo. Se a pessoa decidir o contrário, este teste muda."""
    antes = amb.instantaneo()
    falso = _OsQueTranca()
    monkeypatch.setattr(leitura, "os", falso)
    try:
        r = _recusada(amb.gravar({A_111: "10.00"}), 409)
    finally:
        falso.soltar()
    assert len(falso.destinos) == 1
    destino = falso.destinos[0]
    assert falso.apagados == []
    assert r.motivo == "Não foi possível gravar no arquivo. Nada foi gravado."
    assert destino.exists()
    assert hashlib.sha256(destino.read_bytes()).hexdigest() == destino.parent.name  # a pasta tem o SHA-256 (F1-D3)
    relativo = destino.relative_to(amb.config.pasta_arquivo).as_posix()
    assert amb.instantaneo() == {**antes, "arquivo": sorted(antes["arquivo"] + [(relativo, destino.parent.name)])}


# 20 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "celula, texto",
    [
        (A_111, "1.234"),
        (A_111, "abc"),
        (A_111, ""),
        (("registos", "DTAS111", "F"), "5.00"),  # calculada
        pytest.param(("registos", "DTAS111", "E"), "5.00", marks=pytest.mark.p40),  # calculada só com o pressuposto da P-40
        (("agregadoras", "DTAS11", "A"), "5.00"),
        (("macros", "DTAS1", "A"), "5.00"),
        (("registos", "DTAS999", "A"), "5.00"),  # não existe
    ],
)
def test_valor_invalido_ou_para_celula_nao_editavel_e_recusado(amb, celula, texto):
    antes = amb.instantaneo()
    resultado = amb.gravar({celula: texto})
    _recusada(resultado, 422)
    assert set(resultado.erros) == {celula}
    assert amb.instantaneo() == antes


def test_uma_celula_invalida_recusa_tudo_mesmo_com_outras_validas(amb):
    antes = amb.instantaneo()
    r = amb.gravar({A_111: "10.00", ("registos", "DTAS112", "A"): "x"})
    _recusada(r, 422)
    assert amb.instantaneo() == antes


# 21 ---------------------------------------------------------------------------------------------------------


def test_xml_com_erro_de_xsd_e_recusado_e_nada_muda(amb):
    antes = amb.instantaneo()
    r = _recusada(amb.gravar({A_111: "1234567890123456789,00"}), 422)  # 19 dígitos inteiros
    assert r.detalhes, "devia dizer o erro de estrutura"
    assert amb.instantaneo() == antes


# 22 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_gravar_valido_cria_a_versao_correcao_com_alteracoes_e_revalidacao(amb):
    antes = amb.instantaneo()
    sha_sap = hashlib.sha256(amb.dados).hexdigest()
    resultado = amb.gravar({A_111: "10,00"}, autor="ana")
    assert resultado.gravado and resultado.numero_versao == 2 and resultado.estado == "VALIDO"
    assert not resultado.revalidacao_por_fazer
    assert (resultado.editados, resultado.calculados, resultado.revertidos) == (1, 8, 0)

    with amb.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v1.origem, v1.sha256) == ("SAP", sha_sap)
        assert (v2.numero, v2.origem, v2.nome, v2.autor) == (2, "CORRECAO", NOME, "ana")
        arquivado = amb.config.pasta_arquivo / v2.caminho_arquivo
        assert v2.caminho_arquivo == f"2026/001/{v2.sha256}/{NOME}"
        assert hashlib.sha256(arquivado.read_bytes()).hexdigest() == v2.sha256 and v2.tamanho == arquivado.stat().st_size
        assert v2.sha256 != sha_sap
        # o original SAP no arquivo, com o mesmo SHA-256 de antes
        assert (amb.config.pasta_arquivo / v1.caminho_arquivo).read_bytes() == amb.dados

        alteracoes = sessao.scalars(select(Alteracao).order_by(Alteracao.id)).all()
        assert len(alteracoes) == 9
        assert {a.versao_id for a in alteracoes} == {v2.id} and {a.versao_base_id for a in alteracoes} == {v1.id}
        por_campo = {a.campo: a for a in alteracoes}
        assert set(por_campo) == {
            "Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo",
            "Registos/Registo[Rubrica=DTAS111]/TotalDividaPorNaturezaDespesaCurtoPrazo",
            "Registos/Registo[Rubrica=DTAS111]/TotalDividaPorNaturezaDespesa",
            "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DTAS11]/TotalDividaVincendaCurtoPrazo",
            "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DTAS11]/TotalDividaPorNaturezaDespesaCurtoPrazo",
            "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DTAS11]/TotalGeralDividaPorNaturezaDespesa",
            "Resumo/ResumoMacroRubrica[MacroRubrica=DTAS1]/TotalDividaVincendaCurtoPrazo",
            "Resumo/ResumoMacroRubrica[MacroRubrica=DTAS1]/TotalDividaPorNaturezaDespesaCurtoPrazo",
            "Resumo/ResumoMacroRubrica[MacroRubrica=DTAS1]/TotalGeralDividaPorNaturezaDespesa",
        }
        assert [a.tipo for a in alteracoes].count("editado") == 1
        assert [a.tipo for a in alteracoes].count("calculado") == 8
        assert por_campo["Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo"].tipo == "editado"
        for a in alteracoes:
            assert (a.valor_anterior, a.valor_novo) == ("0.00", "10.00")
            assert a.autor == "ana" and a.justificacao == JUSTIFICACAO
            assert a.data_hora.tzinfo is not None and a.data_hora.utcoffset() == timedelta(0)
            assert a.data_hora.tzinfo == timezone.utc

        acoes = [a.acao for a in sessao.scalars(select(Auditoria).order_by(Auditoria.id))]
        assert acoes == antes["auditoria"] + ["correcao", "revalidacao"]
        correcao = sessao.scalars(select(Auditoria).where(Auditoria.acao == "correcao")).one()
        assert v2.sha256 in correcao.detalhe and JUSTIFICACAO in correcao.detalhe
        assert "1 editados, 8 calculados, 0 revertidos" in correcao.detalhe and "10.00" not in correcao.detalhe
        assert correcao.versao_id == v2.id and correcao.autor == "ana"
        assert sessao.scalars(select(Ficheiro)).one().estado == "VALIDO"
        # a revalidação gravou os resultados da versão nova (e só dela)
        assert sessao.scalar(select(func.count()).select_from(ResultadoRegra).where(ResultadoRegra.versao_id == v2.id)) == 30
    # a `entrada` igual
    assert amb.instantaneo()["entrada"] == antes["entrada"]
    # o arquivo ganhou só a versão nova
    depois = amb.instantaneo()["arquivo"]
    assert [c for c in depois if c not in antes["arquivo"]] == [(f"2026/001/{v2.sha256}/{NOME}", v2.sha256)]
    assert len(depois) == len(antes["arquivo"]) + 1


@pytest.mark.p40
def test_a_versao_gravada_e_a_que_o_formulario_abre_a_seguir(amb):
    assert amb.gravar({A_111: "10.00"}).gravado
    vista = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert (vista.versao_base, vista.origem_base, vista.versao_sap) == (2, "CORRECAO", 1)
    assert vista.celulas[A_111].valor == D("10.00") and vista.celulas[A_111].sap == D("0.00")
    assert vista.celulas[A_111].difere  # o destaque compara com o SAP, não com a partida
    assert vista.diferencas_partida == [] and len(vista.diferencas_sap) == 12


def test_nome_do_ficheiro_da_versao_de_correcao_e_o_oficial(amb):
    amb.gravar({A_111: "10.00"})
    with amb.fabrica() as sessao:
        assert {v.nome for v in sessao.scalars(select(Versao))} == {NOME}


# 22a e 22b (E-129) ------------------------------------------------------------------------------------------


def test_dtas_na_forma_b_grava_a_versao_com_a_mesma_declaracao_e_crlf(tmp_path):
    dados = construtor.forma_b(construtor.dtas())
    assert dados.startswith(PREFIXO_B)
    amb = Ambiente(tmp_path, dados)
    assert amb.instantaneo()["estado"] == "VALIDO"
    assert amb.gravar({A_111: "10.00"}).gravado
    with amb.fabrica() as sessao:
        v2 = sessao.scalars(select(Versao).where(Versao.numero == 2)).one()
        gravados = (amb.config.pasta_arquivo / v2.caminho_arquivo).read_bytes()
    assert gravados != dados
    assert gravados.startswith(PREFIXO_B)
    assert gravados.count(b"\r\n") == dados.count(b"\r\n")
    assert gravados.count(b"\n") == gravados.count(b"\r\n")  # nenhum LF sozinho


def test_ficheiro_que_nao_se_reproduz_nao_abre_e_nada_muda(tmp_path):
    # fins de linha mistos: um só LF sozinho dentro da raiz
    dados = construtor.forma_b(construtor.dtas()).replace(b"<Cabecalho>\r\n", b"<Cabecalho>\n", 1)
    amb = Ambiente(tmp_path, dados)
    assert amb.instantaneo()["estado"] == "VALIDO"  # passa no XSD e nas regras
    antes = amb.instantaneo()
    r = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(r, Recusa) and r.codigo_http == 409 and "byte a byte" in r.motivo
    r = gravacao.calcular(amb.config, amb.fabrica, amb.id, 1, {A_111: "10.00"})
    assert isinstance(r, Recusa) and r.codigo_http == 409 and "byte a byte" in r.motivo
    _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert amb.instantaneo() == antes


# 23 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_reversao_volta_ao_original_do_sap(amb):
    sha_sap = hashlib.sha256(amb.dados).hexdigest()
    amb.gravar({A_111: "10.00"})
    antes = amb.instantaneo()
    resultado = amb.gravar({A_111: "0.00"}, justificacao="Reposto o valor do SAP.", autor="rui")
    assert resultado.gravado and resultado.numero_versao == 3
    assert (resultado.editados, resultado.calculados, resultado.revertidos) == (0, 8, 1)
    with amb.fabrica() as sessao:
        v1, v2, v3 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert v3.origem == "CORRECAO" and v3.sha256 == sha_sap and v3.caminho_arquivo == v1.caminho_arquivo
        assert v3.tamanho == len(amb.dados)
        assert v3.sha256 != v2.sha256
        alteracoes = sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v3.id)).all()
        assert sorted(a.tipo for a in alteracoes) == ["calculado"] * 8 + ["revertido"]
        (rev,) = [a for a in alteracoes if a.tipo == "revertido"]
        assert (rev.valor_anterior, rev.valor_novo) == ("10.00", "0.00")
        assert rev.campo == "Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo" and rev.autor == "rui"
        assert all(a.versao_base_id == v2.id for a in alteracoes)
        assert sessao.scalars(select(Ficheiro)).one().estado == "VALIDO"
    # o arquivo não ganhou nenhum ficheiro: a versão 3 aponta para o original
    assert amb.instantaneo()["arquivo"] == antes["arquivo"]


def test_reverter_so_um_campo_de_dois_deixa_o_outro_como_editado(amb):
    outra = ("registos", "DTAS112", "B")
    amb.gravar({A_111: "10.00", outra: "3.00"})
    resultado = amb.gravar({A_111: "0.00"}, justificacao="Reposto um dos valores.")
    assert resultado.gravado
    with amb.fabrica() as sessao:
        v3 = sessao.scalars(select(Versao).where(Versao.numero == 3)).one()
        tipos = {a.campo.rsplit("/", 1)[1]: a.tipo for a in sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v3.id))}
        assert tipos["DividaVincendaCurtoPrazo"] == "revertido"
        assert "editado" not in tipos.values()


# 24 ---------------------------------------------------------------------------------------------------------


def test_revalidacao_que_falha_deixa_a_versao_gravada_em_corrigido(amb, monkeypatch):
    def avariada(dados, ident):
        raise RuntimeError("avaria na revalidação")

    monkeypatch.setattr("app.rececao.leitura.validar", avariada)
    resultado = amb.gravar({A_111: "10.00"})
    assert resultado.gravado and resultado.estado == "CORRIGIDO" and resultado.revalidacao_por_fazer
    with amb.fabrica() as sessao:
        assert [v.numero for v in sessao.scalars(select(Versao).order_by(Versao.numero))] == [1, 2]
        acoes = [a.acao for a in sessao.scalars(select(Auditoria))]
        assert "correcao" in acoes and "revalidacao" not in acoes
        v2 = sessao.scalars(select(Versao).where(Versao.numero == 2)).one()
        assert sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == v2.id)).all() == []
        assert sessao.scalars(select(Ficheiro)).one().estado == "CORRIGIDO"
    monkeypatch.undo()
    relatorio = revalidar(amb.config, amb.fabrica, amb.id, autor="ana")
    assert relatorio.estado == "VALIDO"
    with amb.fabrica() as sessao:
        assert sessao.scalars(select(Ficheiro)).one().estado == "VALIDO"
        assert [a.acao for a in sessao.scalars(select(Auditoria))].count("revalidacao") == 1
        v2 = sessao.scalars(select(Versao).where(Versao.numero == 2)).one()
        assert sessao.scalars(select(ResultadoRegra).where(ResultadoRegra.versao_id == v2.id)).all()


@pytest.mark.p40
def test_o_formulario_corrige_um_ficheiro_com_erro_de_regra_e_a_revalidacao_da_o_estado(tmp_path):
    """DTAS-001 em erro de origem ([F] do registo incoerente): ao pôr [A] a 14.00 o recálculo torna tudo coerente e a
    versão nova revalida-se como VALIDO; o estado vem da validação, não do formulário."""
    dados = construtor.dtas(registos={"DTAS111": {"TotalDividaPorNaturezaDespesaCurtoPrazo": "14.00"}})
    amb = Ambiente(tmp_path, dados)
    assert amb.instantaneo()["estado"] == "COM_ERROS"
    vista = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    # sem edições o recálculo já repõe a coerência: só [F] do registo (14.00 -> 0.00) difere do ficheiro aberto
    assert vista.estado_previsto == "VALIDO" and len(vista.diferencas_partida) == 1
    resultado = amb.gravar({A_111: "14.00"})
    assert resultado.gravado and resultado.estado == "VALIDO"
    assert (resultado.editados, resultado.calculados, resultado.revertidos) == (1, 7, 0)


# 25 ---------------------------------------------------------------------------------------------------------


ESTADOS_QUE_ABREM = ["RECEBIDO", "COM_ERROS", "COM_AVISOS", "VALIDO"]
ESTADOS_QUE_RECUSAM = [
    "CORRIGIDO", "CONVERTIDO", "PRONTO", "ENVIADO", "EM_VALIDACAO_S3CP", "ACEITE", "ACEITE_COM_AVISOS", "REJEITADO",
    "VALIDADO_PARA_TDC",
]


@pytest.mark.parametrize("estado", ESTADOS_QUE_RECUSAM)
def test_nos_outros_estados_nao_abre_nem_grava(amb, estado):
    amb.pôr_estado(estado)
    antes = amb.instantaneo()
    r = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(r, Recusa) and r.codigo_http == 409 and estado in r.motivo
    _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert amb.instantaneo() == antes


@pytest.mark.parametrize("estado", ESTADOS_QUE_ABREM)
def test_nos_estados_da_validacao_abre_e_grava(tmp_path, estado):
    amb = Ambiente(tmp_path)
    amb.pôr_estado(estado)
    assert isinstance(gravacao.abrir(amb.config, amb.fabrica, amb.id), Vista)
    assert amb.gravar({A_111: "10.00"}).gravado


def test_ficheiro_inexistente_da_404(amb):
    r = gravacao.abrir(amb.config, amb.fabrica, 999)
    assert isinstance(r, Recusa) and r.codigo_http == 404
    assert gravacao.gravar(amb.config, amb.fabrica, 999, 1, {}, "x").recusa.codigo_http == 404


def test_erro_de_nivel_1_ou_2_na_ultima_versao_recusa(tmp_path):
    dados = construtor.dtas().replace(b"<Rubrica>DTAS111</Rubrica>", b"<Rubrica>DTAS999</Rubrica>")
    amb = Ambiente(tmp_path, dados)
    assert amb.instantaneo()["estado"] == "COM_ERROS"
    antes = amb.instantaneo()
    r = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(r, Recusa) and r.codigo_http == 409 and "esquema" in r.motivo
    _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert amb.instantaneo() == antes


def test_dtas_de_outro_perfil_e_ba_nao_tem_formulario(tmp_path):
    amb = Ambiente(tmp_path / "a", construtor.dtas(ano=2027), construtor.nome_do_ficheiro("DTAS", ano=2027))
    r = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(r, Recusa) and "não tem formulário" in r.motivo
    _recusada(amb.gravar({A_111: "10.00"}))

    config = config_temporaria(tmp_path / "b")
    config.pasta_entrada.mkdir(parents=True)
    ba = "5034501892026001MBA.xml"
    (config.pasta_entrada / ba).write_bytes((SINTETICOS / ba).read_bytes())
    fabrica = nova_base(config)
    ler_entrada(config, fabrica, autor="teste")
    r = gravacao.abrir(config, fabrica, 1)
    assert isinstance(r, Recusa) and "não tem formulário de correção para o ficheiro BA" in r.motivo


def test_ficheiro_com_estrutura_diferente_da_tabela_nao_abre(tmp_path):
    dados = construtor.dtas(omitir=("DTAS251",))
    amb = Ambiente(tmp_path, dados)
    r = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(r, Recusa) and "estrutura" in r.motivo
    assert any("DTAS251" in d for d in r.detalhes)
    antes = amb.instantaneo()
    _recusada(amb.gravar({A_111: "10.00"}), 409)
    assert amb.instantaneo() == antes


def test_uma_versao_sap_nova_continua_a_ser_a_ultima_e_o_formulario_parte_dela(amb):
    """A receção não muda: a correção fica no histórico e a versão SAP nova é a última."""
    amb.gravar({A_111: "10.00"})
    # a nova versão SAP tem o registo de DTAS112 sem o resumo correspondente: o ficheiro abre e mostra a incoerência
    novo = construtor.dtas(registos={"DTAS112": {"DividaVincendaCurtoPrazo": "1.00",
                                                   "TotalDividaPorNaturezaDespesaCurtoPrazo": "1.00",
                                                   "TotalDividaPorNaturezaDespesa": "1.00"}})
    (amb.config.pasta_entrada / NOME).write_bytes(novo)
    ler_entrada(amb.config, amb.fabrica, autor="teste")
    vista = gravacao.abrir(amb.config, amb.fabrica, amb.id)
    assert isinstance(vista, Vista)
    assert (vista.versao_base, vista.origem_base, vista.versao_sap) == (3, "SAP", 3)
    assert vista.diferencas_partida and vista.diferencas_sap  # o recálculo difere do ficheiro aberto, que é o do SAP
    assert vista.celulas[A_111].valor == D("0.00")


# 26 ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("estado", ["RECEBIDO", "COM_ERROS", "COM_AVISOS", "VALIDO", "CORRIGIDO"])
def test_revalidar_aceita_corrigido_e_os_estados_da_validacao(amb, estado):
    amb.pôr_estado(estado)
    assert revalidar(amb.config, amb.fabrica, amb.id, autor="ana").estado == "VALIDO"


@pytest.mark.parametrize(
    "estado",
    # PRONTO e VALIDADO_PARA_TDC revalidam-se desde a F5-T12 (tests/test_envio_validados.py, testes 24 e 25)
    ["CONVERTIDO", "ENVIADO", "EM_VALIDACAO_S3CP", "ACEITE", "ACEITE_COM_AVISOS", "REJEITADO"],
)
def test_revalidar_continua_a_recusar_os_outros_estados(amb, estado):
    amb.pôr_estado(estado)
    antes = amb.instantaneo()
    with pytest.raises(ErroRevalidacao) as erro:
        revalidar(amb.config, amb.fabrica, amb.id)
    assert erro.value.codigo_http == 409 and estado in erro.value.mensagem and "CORRIGIDO" in erro.value.mensagem
    assert amb.instantaneo() == antes


def test_a_mensagem_da_guarda_lista_os_estados_pela_ordem_do_ciclo_de_vida():
    from app.rececao.leitura import ESTADOS_ORDENADOS

    assert ESTADOS_ORDENADOS == (
        "RECEBIDO", "COM_ERROS", "COM_AVISOS", "VALIDO", "CORRIGIDO", "PRONTO", "VALIDADO_PARA_TDC"
    )


# 50b (lote 2): o DDORC ----------------------------------------------------------------------------------------

NOME_DDORC = construtor.nome_do_ficheiro("DDORC")
R6_N1 = ("registos", "R6", "N1")
CALCULADAS_DE_R6 = ("RA02", "RA04", "RA06", "DA06", "DA07", "DA09", "DA11", "DA13", "DA14")


def test_ddorc_grava_r6_na_coluna_n1_com_uma_edicao_e_nove_calculadas(tmp_path):
    amb = Ambiente(tmp_path, construtor.ddorc(), NOME_DDORC)
    assert amb.instantaneo()["estado"] == "VALIDO"
    antes = amb.instantaneo()
    resultado = amb.gravar({R6_N1: "10.00"}, autor="ana")
    assert resultado.gravado and resultado.numero_versao == 2 and resultado.estado == "VALIDO"
    assert (resultado.editados, resultado.calculados, resultado.revertidos) == (1, 9, 0)
    with amb.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v2.origem, v2.nome, v2.autor) == ("CORRECAO", NOME_DDORC, "ana")
        assert (amb.config.pasta_arquivo / v1.caminho_arquivo).read_bytes() == amb.dados  # o original, intacto
        alteracoes = sessao.scalars(select(Alteracao).order_by(Alteracao.id)).all()
        assert len(alteracoes) == 10
        por_campo = {a.campo: a for a in alteracoes}
        assert set(por_campo) == {"Registos/Registo[Rubrica=R6]/TotalAnoAnterior"} | {
            f"Resumo/RubricasAgregadoras[RubricaAgregadora={a}]/TotalGeralAnoAnterior" for a in CALCULADAS_DE_R6
        }
        assert por_campo["Registos/Registo[Rubrica=R6]/TotalAnoAnterior"].tipo == "editado"
        assert [a.tipo for a in alteracoes].count("calculado") == 9
        for a in alteracoes:
            assert (a.valor_anterior, a.valor_novo) == ("0.00", "10.00") and a.justificacao == JUSTIFICACAO
        assert sessao.scalars(select(Ficheiro)).one().estado == "VALIDO"
    assert amb.instantaneo()["entrada"] == antes["entrada"]


def test_ddorc_valor_para_uma_celula_so_de_leitura_e_recusado_e_nada_muda(tmp_path):
    amb = Ambiente(tmp_path, construtor.ddorc(), NOME_DDORC)
    antes = amb.instantaneo()
    for celula in (("registos", "RI01", "RG"), ("registos", "R6", "TOTAL"), ("agregadoras", "RA02", "RP")):
        resultado = amb.gravar({celula: "1.00"})
        _recusada(resultado, 422)
        assert set(resultado.erros) == {celula} and "não é editável" in resultado.erros[celula]
    assert amb.instantaneo() == antes


# 63 e 67 (lote 3): o DFC ---------------------------------------------------------------------------------------

NOME_DFC = construtor.nome_do_ficheiro("DFC")
X08_N1 = ("agregadoras", "DFCX08", "N1")
CAMPO_X08 = "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX08]/TotalAnoAnterior"


def _amb_dfc(tmp_path):
    return Ambiente(tmp_path, construtor.dfc(conciliacao_em_registos=True), NOME_DFC)


def test_dfc_grava_dfcx08_com_uma_alteracao_e_repor_o_sap_devolve_o_original(tmp_path):
    amb = _amb_dfc(tmp_path)
    assert amb.instantaneo()["estado"] == "VALIDO"
    antes = amb.instantaneo()
    sha_sap = hashlib.sha256(amb.dados).hexdigest()
    r = amb.gravar({X08_N1: "10.00"}, autor="ana")
    assert r.gravado and r.numero_versao == 2 and r.estado == "VALIDO"
    assert (r.editados, r.calculados, r.revertidos) == (1, 0, 0)
    with amb.fabrica() as sessao:
        alteracoes = sessao.scalars(select(Alteracao)).all()
        assert [(a.campo, a.tipo, a.valor_anterior, a.valor_novo) for a in alteracoes] == [
            (CAMPO_X08, "editado", "0.00", "10.00")
        ]
    # repor o SAP e gravar: a versão 3 tem os bytes e o SHA-256 do original (F4a-T5)
    r = amb.gravar({X08_N1: "0.00"}, autor="ana")
    assert r.gravado and r.numero_versao == 3 and (r.editados, r.calculados, r.revertidos) == (0, 0, 1)
    with amb.fabrica() as sessao:
        v1, v2, v3 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert v3.sha256 == sha_sap == v1.sha256 and v2.sha256 != sha_sap
        assert (amb.config.pasta_arquivo / v3.caminho_arquivo).read_bytes() == amb.dados
        assert (amb.config.pasta_arquivo / v1.caminho_arquivo).read_bytes() == amb.dados  # o original, intacto (E-154)
    assert amb.instantaneo()["entrada"] == antes["entrada"]


def test_dfc_repor_um_valor_de_partida_nao_canonico_devolve_os_bytes_do_original(tmp_path):
    """F4a-T5 (E-149): com uma partida em forma não canónica, só os bytes do original SAP (e não XML gerado) dão o
    mesmo SHA-256 depois de repor o valor."""
    dados = construtor.dfc(conciliacao_em_registos=True, agregadoras={"DFCX08": {"TotalAnoAnterior": " 5.00"}})
    assert dados.count(b"<TotalAnoAnterior> 5.00</TotalAnoAnterior>") == 1
    amb = Ambiente(tmp_path, dados, NOME_DFC)
    assert amb.instantaneo()["estado"] == "VALIDO"
    antes = amb.instantaneo()
    sha_sap = hashlib.sha256(amb.dados).hexdigest()
    r = amb.gravar({X08_N1: "10.00"}, autor="ana")
    assert r.gravado and r.numero_versao == 2 and (r.editados, r.calculados, r.revertidos) == (1, 0, 0)
    arquivo_v2 = amb.instantaneo()["arquivo"]
    r = amb.gravar({X08_N1: "5.00"}, autor="ana")
    assert r.gravado and r.numero_versao == 3 and (r.editados, r.calculados, r.revertidos) == (0, 0, 1)
    with amb.fabrica() as sessao:
        v1, v2, v3 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert v3.sha256 == v1.sha256 == sha_sap and v2.sha256 != sha_sap
        assert v3.caminho_arquivo == v1.caminho_arquivo
        assert (amb.config.pasta_arquivo / v3.caminho_arquivo).read_bytes() == amb.dados  # com o espaço
        ultima = sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v3.id)).one()
        assert (ultima.tipo, ultima.valor_anterior, ultima.valor_novo) == ("revertido", "10.00", "5.00")
    depois = amb.instantaneo()
    assert depois["arquivo"] == arquivo_v2  # a versão 3 não acrescentou nenhum ficheiro ao arquivo
    assert depois["entrada"] == antes["entrada"]


def test_dfc_valor_para_uma_celula_so_de_leitura_e_recusado_e_nada_muda(tmp_path):
    amb = _amb_dfc(tmp_path)
    antes = amb.instantaneo()
    for celula in (("agregadoras", "DFCX11", "N"), ("agregadoras", "DFCX08", "N"), ("registos", "DFC31", "N")):
        resultado = amb.gravar({celula: "1.00"})
        _recusada(resultado, 422)
        assert set(resultado.erros) == {celula} and "não é editável" in resultado.erros[celula]
    assert amb.instantaneo() == antes


def test_d71_por_dados_uma_edicao_de_dfcx11_grava_se_com_a_leitura_c_injetada(tmp_path, monkeypatch):
    import yaml

    from app.correcao.definicao import carregar_formularios, carregar_formularios_de_bytes
    from app.normas.perfis import PERFIS

    perfil = PERFIS["NT2017"]
    bruto = yaml.safe_load((perfil.pasta / perfil.formularios).read_bytes())
    bruto["formularios"]["DFC"]["editaveis"] = [
        {"bloco": "agregadoras", "linhas": ["DFCX08", "DFCX09", "DFCX11", "DFCX12"], "colunas": ["N"]}
    ]
    injetados = carregar_formularios_de_bytes(perfil, yaml.safe_dump(bruto, allow_unicode=True).encode("utf-8"))
    monkeypatch.setattr(gravacao, "carregar_formularios", lambda p: injetados)
    amb = _amb_dfc(tmp_path)
    assert amb.gravar({("agregadoras", "DFCX11", "N"): "5.00"}).gravado
    with amb.fabrica() as sessao:
        campos = [a.campo for a in sessao.scalars(select(Alteracao))]
    assert campos == ["Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX11]/TotalAnoCorrente"]
