"""F5, lote 4 (T5.4; F5-T13), testes 29 e 30 (parte da fila): ordem, dependências e o que entra na fila.

Os ficheiros `PRONTO` constroem-se direto na base, com uma cópia sintética em `validados` (o conteúdo não se valida na
fila); só ficheiros sintéticos, base e pastas temporárias.
"""
from __future__ import annotations

import dataclasses
import hashlib
from datetime import date

import pytest

import construtores as construtor
from app.core.modelos import ACEITE, ACEITE_COM_AVISOS, A_SUBMETER, COM_ERROS, PRONTO, REJEITADO, Envio, Ficheiro, Preparacao, Versao
from app.envio.fila import ORDEM_TABELA_2, montar_fila
from conftest import config_temporaria, nova_base

HOJE = date(2026, 12, 5)


class Base:
    def __init__(self, tmp_path, modo="simulado"):
        self.config = dataclasses.replace(config_temporaria(tmp_path), modo_envio=modo)
        self.fabrica = nova_base(self.config)
        self.config.pasta_validados.mkdir(parents=True)

    def ficheiro(self, tipo, periodo, periodicidade="M", ano=2026, estado=PRONTO, copia=True) -> int:
        nome = construtor.nome_do_ficheiro(tipo, periodo, periodicidade, ano)
        dados = f"<{tipo}>{periodo}</{tipo}>".encode()
        sha = hashlib.sha256(dados).hexdigest()
        with self.fabrica() as sessao:
            f = Ficheiro(tipo=tipo, ano=ano, periodo=periodo, periodicidade=periodicidade, perfil="NT2017", estado=estado)
            sessao.add(f)
            sessao.flush()
            v = Versao(
                ficheiro_id=f.id, numero=1, origem="SAP", nome=nome, sha256=sha, tamanho=len(dados),
                caminho_arquivo=f"x/{nome}", autor="teste",
            )
            sessao.add(v)
            sessao.flush()
            if estado == PRONTO:
                sessao.add(Preparacao(ficheiro_id=f.id, versao_id=v.id, sha256=sha, destino=nome, autor="teste"))
            sessao.commit()
            if copia and estado == PRONTO:
                (self.config.pasta_validados / nome).write_bytes(dados)
            return f.id

    def envio(self, ficheiro_id, estado, modo="simulado") -> None:
        with self.fabrica() as sessao:
            f = sessao.get(Ficheiro, ficheiro_id)
            v = f.versoes[-1]
            sessao.add(
                Envio(
                    ficheiro_id=f.id, versao_id=v.id, modo=modo, autor="teste", ano=f.ano, tipo_ficheiro=f.tipo,
                    periodo=f.periodo, designacao=v.nome, sha256=v.sha256, tamanho=v.tamanho, estado=estado,
                    n_consultas=0,
                )
            )
            sessao.commit()

    def fila(self):
        return montar_fila(self.config, self.fabrica, HOJE)

    def entrada(self, tipo):
        return next(e for g in self.fila().grupos for e in g.entradas if e.tipo == tipo)


@pytest.fixture
def base(tmp_path):
    return Base(tmp_path)


def _quinze(base: Base) -> None:
    """Os 15 tipos de um período sintético (012 de 2026): CPLC do ano, mensais de 012, trimestrais de T004."""
    for tipo in reversed(ORDEM_TABELA_2):  # criados pela ordem inversa: a ordem da fila não vem da base
        if tipo == "CPLC":
            base.ficheiro(tipo, "000", "A")
        elif tipo in ("AI", "AFT", "PI"):
            base.ficheiro(tipo, "004", "T")
        else:
            base.ficheiro(tipo, "012")


def test_ordem_da_tabela_2_com_os_15_tipos_e_t004_junto_de_012(base):
    _quinze(base)
    grupos = base.fila().grupos
    assert [(g.ano, g.mes) for g in grupos] == [(2026, 0), (2026, 12)]
    assert tuple(e.tipo for g in grupos for e in g.entradas) == ORDEM_TABELA_2
    assert ORDEM_TABELA_2 == (
        "CPLC", "BA", "DDORC", "DOREC", "DTAS", "DR", "EC", "DODES", "BLC", "DFC", "DAPL", "AI", "AFT", "PI", "DPPI",
    )
    rotulos = {e.tipo: e.rotulo_periodo for e in grupos[1].entradas}
    assert rotulos["AI"] == rotulos["AFT"] == rotulos["PI"] == "T004" and rotulos["BLC"] == "012"
    assert grupos[0].titulo == "2026 · início do ano (CPLC)" and grupos[1].titulo == "2026 · período 012"


def test_grupos_por_ano_e_periodo_do_mais_antigo_para_o_mais_recente(base):
    base.ficheiro("DTAS", "012")
    base.ficheiro("DTAS", "011")
    base.ficheiro("AI", "003", "T")
    base.ficheiro("DTAS", "001", ano=2027)
    assert [(g.ano, g.mes) for g in base.fila().grupos] == [(2026, 9), (2026, 11), (2026, 12), (2027, 1)]


def test_prazo_na_entrada_da_fila(base):
    base.ficheiro("DTAS", "011")
    base.ficheiro("CPLC", "000", "A")
    dtas = base.entrada("DTAS")
    assert dtas.prazo.data == date(2026, 12, 21) and not dtas.fora_de_prazo
    assert base.entrada("CPLC").prazo.sem_prazo == "sem prazo nas fontes lidas"
    assert dtas.prazo.marca_feriados == "feriados de 2026 não configurados: confirmar"
    base.config = dataclasses.replace(base.config, feriados=(date(2026, 12, 25),))  # feriado de teste
    assert base.entrada("DTAS").prazo.marca_feriados is None


def test_dodes_com_o_dorec_sem_envio_aceite_da_aviso(base):
    ba = base.ficheiro("BA", "005")
    dorec = base.ficheiro("DOREC", "005")
    base.ficheiro("DODES", "005")
    base.envio(ba, ACEITE)
    avisos = base.entrada("DODES").dependencias
    assert len(avisos) == 1 and "DOREC 005/2026" in avisos[0] and "modo simulado" in avisos[0]
    base.envio(dorec, REJEITADO)
    assert len(base.entrada("DODES").dependencias) == 1


@pytest.mark.parametrize("estado", [ACEITE, ACEITE_COM_AVISOS])
def test_dodes_com_o_dorec_aceite_no_modo_atual_sem_aviso(base, estado):
    ba = base.ficheiro("BA", "005")
    dorec = base.ficheiro("DOREC", "005")
    base.ficheiro("DODES", "005")
    base.envio(ba, ACEITE)
    base.envio(dorec, estado)
    assert base.entrada("DODES").dependencias == ()


def test_dodes_com_o_dorec_aceite_noutro_modo_da_aviso(base):
    ba = base.ficheiro("BA", "005")
    dorec = base.ficheiro("DOREC", "005")
    base.ficheiro("DODES", "005")
    base.envio(ba, ACEITE)
    base.envio(dorec, ACEITE, modo="pre_producao")
    avisos = base.entrada("DODES").dependencias
    assert len(avisos) == 1 and "DOREC 005/2026" in avisos[0]


def test_dependencia_que_nao_esta_na_aplicacao_da_aviso(base):
    base.ficheiro("DODES", "005")
    avisos = base.entrada("DODES").dependencias
    assert avisos == (
        "Depende do BA 005/2026, que não está na aplicação.",
        "Depende do DOREC 005/2026, que não está na aplicação.",
    )


def test_trimestrais_dependem_do_blc_do_ultimo_mes_do_trimestre(base):
    base.ficheiro("AI", "001", "T")
    blc = base.ficheiro("BLC", "003")
    assert base.entrada("AI").dependencias == (
        "Depende do BLC 003/2026, que ainda não tem um envio aceite da última versão no modo simulado.",
    )
    base.envio(blc, ACEITE)
    assert base.entrada("AI").dependencias == ()


def test_ba_depende_do_cplc_do_ano(base):
    base.ficheiro("BA", "001")
    assert base.entrada("BA").dependencias == ("Depende do CPLC de 2026, que não está na aplicação.",)
    cplc = base.ficheiro("CPLC", "000", "A")
    base.envio(cplc, ACEITE)
    assert base.entrada("BA").dependencias == ()


def test_dependencia_aceite_numa_versao_antiga_nao_conta(base):
    ba = base.ficheiro("BA", "005")
    base.ficheiro("DTAS", "005")
    base.envio(ba, ACEITE)
    with base.fabrica() as sessao:
        sessao.add(
            Versao(ficheiro_id=ba, numero=2, origem="SAP", nome="x", sha256="0" * 64, tamanho=1, caminho_arquivo="x",
                   autor="teste")
        )
        sessao.commit()
    assert len(base.entrada("DTAS").dependencias) == 1


def test_o_que_nao_entra_na_fila(base):
    """T5.4: com erros não entra; 014 nunca entra; cópia em validados com outro SHA-256 ou ausente não entra."""
    base.ficheiro("DTAS", "001", estado=COM_ERROS)
    base.ficheiro("DTAS", "014")  # PRONTO posto à mão num 014
    base.ficheiro("DTAS", "002", copia=False)
    base.ficheiro("DTAS", "003")
    (base.config.pasta_validados / construtor.nome_do_ficheiro("DTAS", "003")).write_bytes(b"<outro/>")
    vista = base.fila()
    assert vista.grupos == ()
    motivos = {f.rotulo_periodo: f.motivo for f in vista.fora}
    assert set(motivos) == {"014", "002", "003"}  # o COM_ERROS não é PRONTO: nem aparece
    assert "eContas" in motivos["014"]
    assert "Não se consegue ler" in motivos["002"]
    assert "não tem o SHA-256 da versão pronta" in motivos["003"]


def test_versao_preparada_que_ja_nao_e_a_ultima_nao_entra(base):
    fid = base.ficheiro("DTAS", "005")
    with base.fabrica() as sessao:
        sessao.add(
            Versao(ficheiro_id=fid, numero=2, origem="SAP", nome="x", sha256="1" * 64, tamanho=1, caminho_arquivo="x",
                   autor="teste")
        )
        sessao.commit()
    vista = base.fila()
    assert vista.grupos == () and "já não é a última" in vista.fora[0].motivo


def test_envio_em_curso_aparece_na_entrada_e_na_lista(base):
    fid = base.ficheiro("DTAS", "005")
    base.envio(fid, A_SUBMETER)
    base.envio(fid, A_SUBMETER, modo="pre_producao")
    entrada = base.entrada("DTAS")
    assert entrada.em_curso is not None and entrada.em_curso.modo == "simulado"
    vista = base.fila()
    assert [e.modo for e in vista.em_curso] == ["simulado", "pre_producao"]
    assert [e.id for e in vista.ultimos] == [2, 1]
    assert "noutro PC" in vista.nota
