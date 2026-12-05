"""Prazo de entrega de um reporte (T5.4; F5-T14). Uma só função, reutilizada pelo calendário da Fase 6 (T6.2).

O dia do prazo e a prorrogação ao fim de semana são do perfil (`Perfil.dia_prazo`, `Perfil.prorroga_fim_de_semana`):
no NT2017, o dia 20 do mês seguinte, prorrogado para o dia útil seguinte quando calha ao fim de semana (resposta à
P-35); no NT2026, o dia 15, sem prorrogação, assinalado (MEGA_PROMPT §8.7; pressuposto da P-36). Mensal: mês seguinte
ao período; trimestral: mês seguinte ao fim do trimestre. Os períodos 013 e 014 e o CPLC (anual) não têm prazo nas
fontes lidas.

Os feriados vêm da configuração (`SNCAP_FERIADOS`), fornecida pela equipa: aqui não há nenhum (restrição 6; D-57,
P-37). Sem feriados configurados para o ano do prazo, o prazo leva a marca "feriados de AAAA não configurados:
confirmar". Um feriado num dia de semana que seja o dia do prazo assinala-se sem mudar a data (pressuposto da P-37,
interpretação (a)).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable

from app.normas.perfis import perfil_para_ano

DIAS_DA_SEMANA = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
PERIODOS_SEM_PRAZO = ("013", "014")
SEM_PRAZO = "sem prazo nas fontes lidas"
# D-10, pressuposto da P-19: nunca bloqueia
AVISO_FORA_DE_PRAZO = (
    "Fora do prazo: o S3CP pode rejeitar; o envio fora de prazo só é admissível a título excecional (VG-012)."
)


def texto_data(dia: date) -> str:
    """"21/12/2026 (segunda-feira)"."""
    return f"{dia:%d/%m/%Y} ({DIAS_DA_SEMANA[dia.weekday()]})"


def _fim_de_semana(dia: date) -> bool:
    return dia.weekday() >= 5


@dataclass(frozen=True)
class Prazo:
    """`data`: o dia em que o prazo termina (None: sem prazo); `data_original`: o dia do perfil, antes da prorrogação;
    `motivo`: porque se prorrogou; `assinalado`: fim de semana ou feriado que não mudou a data; `anos_sem_feriados`:
    anos do prazo sem feriados na configuração; `sem_prazo`: o texto quando não há prazo."""

    data: date | None
    data_original: date | None = None
    motivo: str | None = None
    assinalado: tuple[str, ...] = ()
    anos_sem_feriados: tuple[int, ...] = ()
    sem_prazo: str | None = None

    @property
    def marca_feriados(self) -> str | None:
        if not self.anos_sem_feriados:
            return None
        anos = " e ".join(str(a) for a in self.anos_sem_feriados)
        return f"feriados de {anos} não configurados: confirmar"

    def fora_de_prazo(self, hoje: date) -> bool:
        return self.data is not None and hoje > self.data


def calcular_prazo(ano: int, periodo: str, periodicidade: str, feriados: Iterable[date] = ()) -> Prazo:
    """O prazo do reporte do `ano` e `periodo` (`"001"` a `"014"`) com a `periodicidade` do nome (`M`, `T` ou `A`)."""
    if periodicidade == "A" or periodo in PERIODOS_SEM_PRAZO:
        return Prazo(None, sem_prazo=SEM_PRAZO)
    numero = int(periodo)
    if periodicidade == "T":
        mes = numero * 3
    elif periodicidade == "M":
        mes = numero
    else:
        raise ValueError(f"periodicidade sem prazo conhecido: {periodicidade!r}")
    if not 1 <= mes <= 12:
        raise ValueError(f"período sem prazo conhecido: {periodo!r} ({periodicidade})")
    perfil = perfil_para_ano(ano)
    ano_prazo, mes_prazo = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    original = date(ano_prazo, mes_prazo, perfil.dia_prazo)
    feriados = frozenset(feriados)

    data, motivo, assinalado = original, None, []
    nome_do_dia = DIAS_DA_SEMANA[original.weekday()]
    if _fim_de_semana(original):
        if perfil.prorroga_fim_de_semana:
            saltados = []
            data = original + timedelta(days=1)
            while _fim_de_semana(data) or data in feriados:
                if data in feriados:
                    saltados.append(data)
                data += timedelta(days=1)
            motivo = f"o dia {perfil.dia_prazo} é {nome_do_dia}: prorrogado para o dia útil seguinte"
            if saltados:
                motivo += " (" + ", ".join(f"{texto_data(d)} é feriado na configuração" for d in saltados) + ")"
        else:
            assinalado.append(f"o dia {perfil.dia_prazo} é {nome_do_dia}: sem prorrogação (pressuposto da P-36)")
    elif original in feriados:
        assinalado.append(
            f"o dia {perfil.dia_prazo} é feriado na configuração: o prazo não muda, só o fim de semana prorroga "
            "(pressuposto da P-37)"
        )

    anos = sorted({original.year, data.year})
    com_feriados = {f.year for f in feriados}
    em_falta = tuple(a for a in anos if a not in com_feriados)
    return Prazo(data, original, motivo, tuple(assinalado), em_falta)
