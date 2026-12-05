"""Fila de envio (T5.4; F5-T13): os ficheiros `PRONTO`, por ano e período, pela ordem da F5-T13 (as dependências da
Tabela 2), com o prazo e os avisos de dependência.

Só entra na fila a última versão de um ficheiro `PRONTO` cuja cópia em `validados` tem o SHA-256 da última preparação
(T5.7); os períodos 013 e 014 nunca entram (restrição 11). Os trimestrais (AI, AFT, PI) ficam junto do último mês do
trimestre e o CPLC no início do ano (CPLC-003). Uma dependência conta como aceite se houver, no modo de envio atual, um
envio `ACEITE` ou `ACEITE_COM_AVISOS` da última versão do ficheiro de que depende; senão, aviso, que nunca bloqueia
(`PLANO.md` 2.5; pressuposto A-06). Os envios feitos noutro PC ou no portal não se veem (D-55).
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date

from sqlalchemy import func, select

from app.core.config import Config
from app.core.modelos import (
    A_SUBMETER,
    ACEITE,
    ACEITE_COM_AVISOS,
    EM_VALIDACAO_S3CP,
    ENVIADO,
    PRONTO,
    Envio,
    Ficheiro,
    Preparacao,
    Versao,
)
from app.envio.cliente import periodo_proibido
from app.normas.prazos import Prazo, calcular_prazo

# Ordem da F5-T13 (`docs/planos/F5_plano.md` 4.2): cada tipo depois daqueles de que depende na Tabela 2 dos requisitos
# (2026 p. 8; 2017 p. 10). Não é a ordem das linhas da Tabela 2 (`docs/PLANO.md` 2.5). Sem os semanais, que a EDIA não
# envia.
ORDEM_TABELA_2 = (
    "CPLC", "BA", "DDORC", "DOREC", "DTAS", "DR", "EC", "DODES", "BLC", "DFC", "DAPL", "AI", "AFT", "PI", "DPPI",
)
DEPENDENCIAS = {
    "BA": ("CPLC",),
    "DDORC": ("BA",),
    "DOREC": ("BA",),
    "DTAS": ("BA",),
    "DR": ("BA",),
    "EC": ("BA",),
    "DODES": ("BA", "DOREC"),
    "BLC": ("BA", "DR"),
    "DFC": ("BA", "DDORC"),
    "DAPL": ("BLC",),
    "AI": ("BLC",),
    "AFT": ("BLC",),
    "PI": ("BLC",),
}
ESTADOS_EM_CURSO = (A_SUBMETER, ENVIADO, EM_VALIDACAO_S3CP)
ESTADOS_ACEITES = (ACEITE, ACEITE_COM_AVISOS)
NOTA_OUTROS_PC = (
    "Só se veem os envios feitos nesta aplicação, neste PC: os envios feitos noutro PC ou no portal do S3CP não "
    "aparecem aqui (D-55). Confirme com a equipa quem envia cada ficheiro."
)
LIMITE_ULTIMOS = 50


class NaoEnviavel(Exception):
    """O ficheiro não está pronto a enviar; a mensagem diz porquê, em português."""

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


@dataclass(frozen=True)
class Pronto:
    """A versão pronta de um ficheiro e os bytes da sua cópia em `validados`, conferidos pelo SHA-256."""

    versao: Versao
    preparacao: Preparacao
    dados: bytes


def rotulo_periodo(periodo: str, periodicidade: str) -> str:
    return f"T{periodo}" if periodicidade == "T" else periodo


def ler_pronto(sessao, config: Config, ficheiro: Ficheiro) -> Pronto:
    """Confere que o ficheiro se pode enviar e lê os bytes de `validados`. Levanta `NaoEnviavel`."""
    if ficheiro.estado != PRONTO:
        raise NaoEnviavel(
            f"O ficheiro está no estado {ficheiro.estado}: só se envia um ficheiro {PRONTO} (prepare-o para envio no "
            "relatório do ficheiro)."
        )
    if periodo_proibido(ficheiro.periodo):
        raise NaoEnviavel(
            f"O período {ficheiro.periodo} (prestação de contas) não se envia por webservice: segue para o Tribunal "
            "de Contas pelo eContas."
        )
    preparacao = sessao.scalars(
        select(Preparacao).where(Preparacao.ficheiro_id == ficheiro.id).order_by(Preparacao.id.desc())
    ).first()
    if preparacao is None or preparacao.destino is None:
        raise NaoEnviavel("Não há registo da cópia em validados deste ficheiro: prepare-o de novo para envio.")
    ultima = ficheiro.versoes[-1]
    if preparacao.versao_id != ultima.id or preparacao.sha256 != ultima.sha256:
        raise NaoEnviavel(
            f"A versão preparada já não é a última do ficheiro (a última é a versão {ultima.numero}): prepare-o de "
            "novo para envio."
        )
    caminho = config.pasta_validados / preparacao.destino
    try:
        dados = caminho.read_bytes()
    except OSError:
        raise NaoEnviavel(f"Não se consegue ler {caminho}: prepare o ficheiro de novo para envio.") from None
    lido = hashlib.sha256(dados).hexdigest()
    if lido != preparacao.sha256:
        raise NaoEnviavel(
            f"O ficheiro {caminho} não tem o SHA-256 da versão pronta (pronta {preparacao.sha256}, lido {lido}): "
            "prepare o ficheiro de novo para envio."
        )
    return Pronto(ultima, preparacao, dados)


def _ficheiro_da_dependencia(sessao, ficheiro: Ficheiro, tipo: str) -> tuple[Ficheiro | None, str]:
    """O ficheiro de que `ficheiro` depende, do tipo `tipo` (pressuposto A-06), e o rótulo para a mensagem."""
    if tipo == "CPLC":
        periodo, periodicidade, rotulo = "000", "A", f"de {ficheiro.ano}"
    elif ficheiro.periodicidade == "T":  # AI, AFT e PI: o BLC do último mês do trimestre; o 014T, o BLC 014
        periodo = ficheiro.periodo if ficheiro.periodo == "014" else f"{int(ficheiro.periodo) * 3:03d}"
        periodicidade, rotulo = "M", f"{periodo}/{ficheiro.ano}"
    else:
        periodo, periodicidade, rotulo = ficheiro.periodo, ficheiro.periodicidade, f"{ficheiro.periodo}/{ficheiro.ano}"
    dependencia = sessao.scalars(
        select(Ficheiro).where(
            Ficheiro.tipo == tipo,
            Ficheiro.ano == ficheiro.ano,
            Ficheiro.periodo == periodo,
            Ficheiro.periodicidade == periodicidade,
        )
    ).first()
    return dependencia, f"{tipo} {rotulo}"


def dependencias_nao_aceites(sessao, ficheiro: Ficheiro, modo: str) -> list[str]:
    """Um aviso por dependência sem envio aceite da sua última versão no `modo`."""
    avisos = []
    for tipo in DEPENDENCIAS.get(ficheiro.tipo, ()):
        dependencia, rotulo = _ficheiro_da_dependencia(sessao, ficheiro, tipo)
        if dependencia is None or not dependencia.versoes:
            avisos.append(f"Depende do {rotulo}, que não está na aplicação.")
            continue
        aceites = sessao.scalar(
            select(func.count())
            .select_from(Envio)
            .where(
                Envio.ficheiro_id == dependencia.id,
                Envio.versao_id == dependencia.versoes[-1].id,
                Envio.modo == modo,
                Envio.estado.in_(ESTADOS_ACEITES),
            )
        )
        if not aceites:
            avisos.append(
                f"Depende do {rotulo}, que ainda não tem um envio aceite da última versão no modo {modo}."
            )
    return avisos


def envio_em_curso(sessao, versao_id: int, modo: str) -> Envio | None:
    return sessao.scalars(
        select(Envio)
        .where(Envio.versao_id == versao_id, Envio.modo == modo, Envio.estado.in_(ESTADOS_EM_CURSO))
        .order_by(Envio.id.desc())
    ).first()


def prazo_do_ficheiro(config: Config, ficheiro: Ficheiro) -> Prazo:
    return calcular_prazo(ficheiro.ano, ficheiro.periodo, ficheiro.periodicidade, config.feriados)


def _mes_do_grupo(ficheiro: Ficheiro) -> int:
    """O mês junto do qual o ficheiro fica na fila: o CPLC no início do ano (0), os trimestrais no último mês."""
    if ficheiro.periodicidade == "A":
        return 0
    numero = int(ficheiro.periodo)
    return numero * 3 if ficheiro.periodicidade == "T" else numero


@dataclass(frozen=True)
class EntradaFila:
    ficheiro_id: int
    tipo: str
    nome: str
    ano: int
    rotulo_periodo: str
    versao_numero: int
    versao_origem: str
    sha256: str
    tamanho: int
    prazo: Prazo
    fora_de_prazo: bool
    dependencias: tuple[str, ...]
    em_curso: Envio | None


@dataclass(frozen=True)
class GrupoFila:
    ano: int
    mes: int
    entradas: tuple[EntradaFila, ...]

    @property
    def titulo(self) -> str:
        if self.mes == 0:
            return f"{self.ano} · início do ano (CPLC)"
        return f"{self.ano} · período {self.mes:03d}"


@dataclass(frozen=True)
class ForaDaFila:
    ficheiro_id: int
    nome: str
    tipo: str
    ano: int
    rotulo_periodo: str
    motivo: str


@dataclass(frozen=True)
class VistaFila:
    modo: str
    grupos: tuple[GrupoFila, ...]
    fora: tuple[ForaDaFila, ...]
    em_curso: tuple[Envio, ...]
    ultimos: tuple[Envio, ...]
    nota: str = NOTA_OUTROS_PC


def montar_fila(config: Config, fabrica_sessoes, hoje: date) -> VistaFila:
    modo = config.modo_envio
    with fabrica_sessoes() as sessao:
        prontos = sessao.scalars(select(Ficheiro).where(Ficheiro.estado == PRONTO)).all()
        por_grupo: dict[tuple[int, int], list[EntradaFila]] = {}
        fora = []
        for ficheiro in prontos:
            if not ficheiro.versoes:
                continue
            rotulo = rotulo_periodo(ficheiro.periodo, ficheiro.periodicidade)
            try:
                pronto = ler_pronto(sessao, config, ficheiro)
            except NaoEnviavel as motivo:
                fora.append(
                    ForaDaFila(ficheiro.id, ficheiro.versoes[-1].nome, ficheiro.tipo, ficheiro.ano, rotulo, motivo.mensagem)
                )
                continue
            prazo = prazo_do_ficheiro(config, ficheiro)
            entrada = EntradaFila(
                ficheiro.id,
                ficheiro.tipo,
                pronto.versao.nome,
                ficheiro.ano,
                rotulo,
                pronto.versao.numero,
                pronto.versao.origem,
                pronto.preparacao.sha256,
                len(pronto.dados),
                prazo,
                prazo.fora_de_prazo(hoje),
                tuple(dependencias_nao_aceites(sessao, ficheiro, modo)),
                envio_em_curso(sessao, pronto.versao.id, modo),
            )
            por_grupo.setdefault((ficheiro.ano, _mes_do_grupo(ficheiro)), []).append(entrada)
        grupos = tuple(
            GrupoFila(
                ano,
                mes,
                tuple(sorted(entradas, key=lambda e: (ORDEM_TABELA_2.index(e.tipo), e.rotulo_periodo))),
            )
            for (ano, mes), entradas in sorted(por_grupo.items())
        )
        em_curso = tuple(
            sessao.scalars(select(Envio).where(Envio.estado.in_(ESTADOS_EM_CURSO)).order_by(Envio.id)).all()
        )
        ultimos = tuple(sessao.scalars(select(Envio).order_by(Envio.id.desc()).limit(LIMITE_ULTIMOS)).all())
    fora.sort(key=lambda f: (f.ano, f.rotulo_periodo, f.tipo))
    return VistaFila(modo, grupos, tuple(fora), em_curso, ultimos)
