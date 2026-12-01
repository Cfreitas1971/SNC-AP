"""T1.3: base de dados e auditoria."""
import getpass
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import DateTime, Float, select
from sqlalchemy.dialects import postgresql
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.schema import CreateTable

from app.core import modelos
from app.core.auditoria import autor_atual, registar
from app.core.modelos import (
    Auditoria,
    Base,
    DataHoraUTC,
    Ficheiro,
    RECEBIDO,
    Versao,
    agora,
    criar_motor,
    fabrica_sessoes,
)


@pytest.fixture()
def fabrica(tmp_path):
    caminho = tmp_path / "ainda_nao_existe" / "snc_ap.sqlite3"
    assert not caminho.parent.exists()
    motor = criar_motor(caminho)
    assert caminho.parent.is_dir()
    yield fabrica_sessoes(motor)
    motor.dispose()


def _ficheiro(**extra):
    dados = dict(tipo="BA", ano=2026, periodo="001", periodicidade="M", estado=RECEBIDO)
    dados.update(extra)
    return Ficheiro(**dados)


def test_gravar_e_ler_de_volta(fabrica):
    with fabrica() as s:
        f = _ficheiro()
        s.add(f)
        s.flush()
        v = Versao(
            ficheiro_id=f.id, numero=1, origem="SAP", nome="x.xml", sha256="a" * 64,
            tamanho=10, caminho_arquivo="2026/001/aaa/x.xml", autor="alguem",
        )
        s.add(v)
        s.flush()
        registar(s, "rececao", "teste", autor="alguem", ficheiro=f, versao=v)
        s.commit()
    with fabrica() as s:
        f = s.scalars(select(Ficheiro)).one()
        assert (f.tipo, f.ano, f.periodo, f.periodicidade) == ("BA", 2026, "001", "M")
        assert f.versoes[0].sha256 == "a" * 64
        a = s.scalars(select(Auditoria)).one()
        assert a.autor == "alguem" and a.acao == "rececao"
        assert a.ficheiro_id == f.id and a.versao_id == f.versoes[0].id


def test_chave_do_ficheiro_e_unica(fabrica):
    with fabrica() as s:
        s.add(_ficheiro())
        s.commit()
    with fabrica() as s:
        s.add(_ficheiro())
        with pytest.raises(IntegrityError):
            s.commit()


def test_chaves_estrangeiras_ligadas(fabrica):
    with fabrica() as s:
        s.add(Versao(
            ficheiro_id=999, numero=1, origem="SAP", nome="x", sha256="a" * 64,
            tamanho=1, caminho_arquivo="x", autor="a",
        ))
        with pytest.raises(IntegrityError):
            s.commit()


def test_nenhuma_coluna_float():
    assert Base.metadata.tables
    for tabela in Base.metadata.tables.values():
        for coluna in tabela.columns:
            assert not isinstance(coluna.type, Float), f"{tabela.name}.{coluna.name}"


def test_autor_atual():
    assert autor_atual() == getpass.getuser()
    assert autor_atual()


def test_registar_sem_autor_usa_autor_atual(fabrica):
    with fabrica() as s:
        a = registar(s, "teste", "detalhe")
        assert a.autor == autor_atual()


def test_estados_do_ciclo_de_vida():
    esperados = {
        "RECEBIDO", "CONVERTIDO", "COM_ERROS", "COM_AVISOS", "VALIDO", "CORRIGIDO", "PRONTO",
        "ENVIADO", "EM_VALIDACAO_S3CP", "ACEITE", "ACEITE_COM_AVISOS", "REJEITADO",
        "VALIDADO_PARA_TDC",
    }
    assert {getattr(modelos, e) for e in esperados} == esperados


# E-034: as datas lêem-se sempre em UTC e com fuso, em SQLite e em PostgreSQL.

def test_datas_lidas_da_base_tem_fuso_utc(fabrica):
    with fabrica() as s:
        f = _ficheiro()
        s.add(f)
        s.flush()
        v = Versao(
            ficheiro_id=f.id, numero=1, origem="SAP", nome="x.xml", sha256="a" * 64,
            tamanho=10, caminho_arquivo="x", autor="alguem",
        )
        s.add(v)
        s.flush()
        registar(s, "rececao", "teste", autor="alguem", ficheiro=f, versao=v)
        s.commit()
    with fabrica() as s:
        valores = [
            s.scalars(select(Ficheiro)).one().criado_em,
            s.scalars(select(Versao)).one().recebida_em,
            s.scalars(select(Auditoria)).one().data_hora,
        ]
    for valor in valores:
        assert valor.tzinfo is not None
        assert valor.utcoffset() == timedelta(0)
        assert agora() >= valor


def test_data_noutro_fuso_grava_o_mesmo_instante(fabrica):
    with fabrica() as s:
        s.add(_ficheiro(criado_em=datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=1)))))
        s.commit()
    with fabrica() as s:
        assert s.scalars(select(Ficheiro)).one().criado_em == datetime(
            2026, 1, 1, 11, 0, tzinfo=timezone.utc
        )


def test_data_sem_fuso_recusada(fabrica):
    with fabrica() as s:
        s.add(_ficheiro(criado_em=datetime(2026, 1, 1, 12, 0)))
        with pytest.raises(StatementError):
            s.commit()


def test_colunas_de_data_usam_DataHoraUTC():
    for tabela in Base.metadata.tables.values():
        for coluna in tabela.columns:
            assert not isinstance(coluna.type, DateTime), f"{tabela.name}.{coluna.name}"
    tabelas = Base.metadata.tables
    assert isinstance(tabelas["ficheiro"].c.criado_em.type, DataHoraUTC)
    assert isinstance(tabelas["versao"].c.recebida_em.type, DataHoraUTC)
    assert isinstance(tabelas["auditoria"].c.data_hora.type, DataHoraUTC)


@pytest.mark.parametrize("tabela", ["ficheiro", "versao", "auditoria"])
def test_ddl_portavel(tabela):
    ddl = str(CreateTable(Base.metadata.tables[tabela]).compile(dialect=postgresql.dialect()))
    assert "TIMESTAMP WITH TIME ZONE" in ddl
