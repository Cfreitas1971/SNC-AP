"""Modelo de dados da Fase 1 (T1.3). Só tipos portáveis; datas em UTC com fuso (`DataHoraUTC`); sem `Float`."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    TypeDecorator,
    UniqueConstraint,
    create_engine,
    event,
)
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

# Estados do ciclo de vida (MEGA_PROMPT §7.4). Na Fase 2 usam-se RECEBIDO (perfil sem catálogo de regras),
# COM_ERROS, COM_AVISOS e VALIDO; os outros chegam com as fases seguintes.
RECEBIDO = "RECEBIDO"
CONVERTIDO = "CONVERTIDO"
COM_ERROS = "COM_ERROS"
COM_AVISOS = "COM_AVISOS"
VALIDO = "VALIDO"
CORRIGIDO = "CORRIGIDO"
PRONTO = "PRONTO"
ENVIADO = "ENVIADO"
EM_VALIDACAO_S3CP = "EM_VALIDACAO_S3CP"
ACEITE = "ACEITE"
ACEITE_COM_AVISOS = "ACEITE_COM_AVISOS"
REJEITADO = "REJEITADO"
VALIDADO_PARA_TDC = "VALIDADO_PARA_TDC"

# Estados que a validação dá (F2-T4); a revalidação a pedido só se faz neles (F2-T8; E-100). As fases que criam os
# outros estados decidem se a alargam, com teste.
ESTADOS_DE_VALIDACAO = frozenset({RECEBIDO, COM_ERROS, COM_AVISOS, VALIDO})
# A revalidação a pedido também se faz em `CORRIGIDO`: versão de correção gravada e ainda não revalidada (F4a-T7).
ESTADOS_REVALIDAVEIS = ESTADOS_DE_VALIDACAO | {CORRIGIDO}


def agora() -> datetime:
    return datetime.now(timezone.utc)


class DataHoraUTC(TypeDecorator):
    """Data e hora sempre em UTC e sempre com fuso, em SQLite e em PostgreSQL (E-034).

    Ao gravar, recusa uma data sem fuso e converte para UTC (o SQLite guarda a hora de relógio,
    sem o fuso). Ao ler, uma data sem fuso (SQLite) recebe o fuso UTC; uma com fuso
    (PostgreSQL) passa para UTC.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Data/hora sem fuso horário: não se grava (use agora()).")
        return value.astimezone(timezone.utc)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class Base(DeclarativeBase):
    pass


class Ficheiro(Base):
    __tablename__ = "ficheiro"
    __table_args__ = (UniqueConstraint("tipo", "ano", "periodo", "periodicidade"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tipo: Mapped[str] = mapped_column(String(5))
    ano: Mapped[int] = mapped_column(Integer)
    periodo: Mapped[str] = mapped_column(String(3))
    periodicidade: Mapped[str] = mapped_column(String(1))
    perfil: Mapped[str | None] = mapped_column(String(6), nullable=True)
    estado: Mapped[str] = mapped_column(String(20))
    criado_em: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora)

    versoes: Mapped[list["Versao"]] = relationship(
        back_populates="ficheiro", order_by="Versao.numero"
    )


class Versao(Base):
    __tablename__ = "versao"
    __table_args__ = (UniqueConstraint("ficheiro_id", "numero"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ficheiro_id: Mapped[int] = mapped_column(ForeignKey("ficheiro.id"))
    numero: Mapped[int] = mapped_column(Integer)
    origem: Mapped[str] = mapped_column(String(10))  # SAP; CONVERSAO e CORRECAO previstos
    nome: Mapped[str] = mapped_column(String(64))
    sha256: Mapped[str] = mapped_column(String(64))
    tamanho: Mapped[int] = mapped_column(Integer)
    caminho_arquivo: Mapped[str] = mapped_column(String(400))  # relativo à pasta do arquivo
    recebida_em: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora)
    autor: Mapped[str] = mapped_column(String(100))

    ficheiro: Mapped[Ficheiro] = relationship(back_populates="versoes")
    resultados: Mapped[list["ResultadoValidacao"]] = relationship(back_populates="versao")
    resultados_regras: Mapped[list["ResultadoRegra"]] = relationship(back_populates="versao")


class ResultadoValidacao(Base):
    __tablename__ = "resultado_validacao"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    versao_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))
    nivel: Mapped[int] = mapped_column(Integer)
    codigo: Mapped[str] = mapped_column(String(20))
    tipo: Mapped[str] = mapped_column(String(10))  # erro | aviso
    mensagem: Mapped[str] = mapped_column(Text)
    caminho: Mapped[str | None] = mapped_column(String(400), nullable=True)
    linha: Mapped[int | None] = mapped_column(Integer, nullable=True)
    id_registo: Mapped[str | None] = mapped_column(String(60), nullable=True)
    detalhe_tecnico: Mapped[str | None] = mapped_column(Text, nullable=True)

    versao: Mapped[Versao] = relationship(back_populates="resultados")


class ResultadoRegra(Base):
    """O resultado de cada regra do catálogo para uma versão (F2-T3)."""

    __tablename__ = "resultado_regra"
    __table_args__ = (UniqueConstraint("versao_id", "codigo"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    versao_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))
    codigo: Mapped[str] = mapped_column(String(20))
    # passou | passou_parcial | erro | aviso | nao_verificada | nao_aplicavel
    resultado: Mapped[str] = mapped_column(String(20))
    motivo: Mapped[str | None] = mapped_column(Text, nullable=True)
    catalogo: Mapped[str] = mapped_column(String(64))  # SHA-256 do regras.yaml

    versao: Mapped[Versao] = relationship(back_populates="resultados_regras")


class Alteracao(Base):
    """Cada campo que muda numa versão de correção (MEGA_PROMPT §7.5; F4a-T6). Sem `relationship`: duas chaves
    para `versao`."""

    __tablename__ = "alteracao"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    versao_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))  # a versão CORRECAO criada
    versao_base_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))  # a versão de partida
    campo: Mapped[str] = mapped_column(String(200))  # ex. "Registos/Registo[Rubrica=X]/Campo"
    valor_anterior: Mapped[str] = mapped_column(String(40))  # "10.00"
    valor_novo: Mapped[str] = mapped_column(String(40))
    tipo: Mapped[str] = mapped_column(String(10))  # editado | calculado | revertido
    autor: Mapped[str] = mapped_column(String(100))
    data_hora: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora)
    justificacao: Mapped[str] = mapped_column(Text)


class Auditoria(Base):
    __tablename__ = "auditoria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    data_hora: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora)
    autor: Mapped[str] = mapped_column(String(100))
    acao: Mapped[str] = mapped_column(String(40))
    ficheiro_id: Mapped[int | None] = mapped_column(ForeignKey("ficheiro.id"), nullable=True)
    versao_id: Mapped[int | None] = mapped_column(ForeignKey("versao.id"), nullable=True)
    detalhe: Mapped[str] = mapped_column(Text)


def criar_motor(caminho: Path) -> Engine:
    """Cria a pasta-mãe, o motor SQLite (chaves estrangeiras ligadas) e as tabelas."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    motor = create_engine(f"sqlite:///{caminho.as_posix()}")

    @event.listens_for(motor, "connect")
    def _ligar_chaves_estrangeiras(ligacao, _registo):
        cursor = ligacao.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(motor)
    return motor


def fabrica_sessoes(motor: Engine) -> sessionmaker:
    return sessionmaker(motor, expire_on_commit=False)
