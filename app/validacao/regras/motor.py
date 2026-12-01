"""Motor das regras de conteúdo (T2.4; F2-T4, F2-T6).

Percorre o catálogo do perfil e dá a cada regra um resultado: `passou`, `passou_parcial`, `erro`, `aviso`,
`nao_verificada` ou `nao_aplicavel`. Nunca dá `passou` a uma regra que a aplicação não verificou. O motor não
conhece o perfil nem o ano: o catálogo vem de `perfil.catalogo` e os verificadores do registo do perfil.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Callable, Mapping

from lxml import etree

from app.normas.catalogo import (
    Catalogo,
    Regra,
    aplica,
    carregar_catalogo,
    motivo_nao_verificada,
    tipo_mensagem,
)
from app.normas.perfis import Perfil
from app.validacao.ocorrencias import AVISO, ERRO, Ocorrencia

log = logging.getLogger(__name__)

NIVEL = 3

PASSOU = "passou"
PASSOU_PARCIAL = "passou_parcial"
NAO_VERIFICADA = "nao_verificada"
NAO_APLICAVEL = "nao_aplicavel"

MOTIVO_ERRO_INTERNO = "erro interno ao verificar (ver o registo)"

# O XSD verifica a VG-021 e a VG-022, mas o S3CP reporta os seus erros como VG-000 (DT-06). Só conta a
# VG-000 do nível 2: a do nível 1 é do cabeçalho e não diz nada sobre estas regras (F2-T11).
_VIA_VG_000 = {"VG-021": "VG-000", "VG-022": "VG-000"}


@dataclass(frozen=True)
class Falha:
    """O que um verificador devolve; não sabe o tipo de mensagem (erro ou aviso)."""

    mensagem: str
    caminho: str | None = None
    linha: int | None = None
    id_registo: str | None = None


@dataclass(frozen=True)
class Contexto:
    arvore: etree._ElementTree
    perfil: Perfil
    ano: int
    periodo: str
    tipo: str


Verificador = Callable[[Contexto], list[Falha]]
# Verificação da aplicação (F2-T9): (tipo da ocorrência, verificador, tipos de ficheiro a que se aplica; None = todos)
VerificacaoApp = tuple[str, Verificador, frozenset[str] | None]


@dataclass(frozen=True)
class ResultadoRegraCalc:
    codigo: str
    resultado: str  # passou | passou_parcial | erro | aviso | nao_verificada | nao_aplicavel
    motivo: str | None


@dataclass
class Nivel3:
    ocorrencias: list[Ocorrencia] = field(default_factory=list)
    resultados: list[ResultadoRegraCalc] = field(default_factory=list)
    catalogo_sha256: str = ""


def _registo_do_perfil(perfil: Perfil) -> Mapping[str, Verificador]:
    from app.validacao.regras import REGISTOS  # import tardio: o pacote importa este módulo

    return REGISTOS.get(perfil.codigo, {})


def _verificacoes_app_do_perfil(perfil: Perfil) -> Mapping[str, VerificacaoApp]:
    from app.validacao.regras import VERIFICACOES_APP  # import tardio, como acima

    return VERIFICACOES_APP.get(perfil.codigo, {})


def _verificacoes_da_aplicacao(
    ctx: Contexto,
    verificacoes: Mapping[str, VerificacaoApp],
    parado_em: int | None,
    novas: list[Ocorrencia],
) -> list[ResultadoRegraCalc]:
    """Corre as verificações da aplicação sem regra numerada (F2-T9; E-092) e devolve uma linha de resultado por
    verificação que se aplica ao tipo do ficheiro (as outras não têm linha). Com a estrutura com erros não correm:
    `nao_verificada`. Uma exceção também dá `nao_verificada` (motivo "erro interno"), vai ao log e não deixa
    ocorrência: um erro interno não é uma constatação sobre o ficheiro (F2-T6)."""
    resultados: list[ResultadoRegraCalc] = []
    for codigo, (tipo, verificador, tipos) in verificacoes.items():
        if tipos is not None and ctx.tipo not in tipos:
            continue
        if parado_em is not None:
            resultados.append(
                ResultadoRegraCalc(codigo, NAO_VERIFICADA, f"A validação parou no nível {parado_em} (erros de estrutura)")
            )
            continue
        try:
            falhas = verificador(ctx)
        except Exception:  # F2-T6: nunca se passa em silêncio
            log.exception("Erro na verificação %s", codigo)
            resultados.append(ResultadoRegraCalc(codigo, NAO_VERIFICADA, MOTIVO_ERRO_INTERNO))
            continue
        resultados.append(ResultadoRegraCalc(codigo, tipo if falhas else PASSOU, None))
        for f in falhas:
            novas.append(
                Ocorrencia(
                    nivel=NIVEL,
                    codigo=codigo,
                    tipo=tipo,
                    mensagem=f.mensagem,
                    caminho=f.caminho,
                    linha=f.linha,
                    id_registo=f.id_registo,
                )
            )
    return resultados


def _pelo_nivel_1_ou_2(
    regra: Regra,
    por_codigo: Mapping[str, list[Ocorrencia]],
    parado_em: int | None,
    nao_verificadas_n1: Mapping[str, str],
) -> ResultadoRegraCalc:
    """Regra verificada pelos níveis 1 e 2: o resultado vem das ocorrências já dadas (PLANO 5.4, linha 7).

    `passou` só se a verificação correu (F2-T11).
    """
    # 7a: erro ou aviso por ocorrência do próprio código (VG-021 e VG-022: só a VG-000 do nível 2)
    if regra.codigo in _VIA_VG_000:
        ocorrencias = [o for o in por_codigo.get(_VIA_VG_000[regra.codigo], []) if o.nivel == 2]
    else:
        ocorrencias = por_codigo.get(regra.codigo, [])
    if any(o.tipo == ERRO for o in ocorrencias):
        return ResultadoRegraCalc(regra.codigo, ERRO, None)
    if any(o.tipo == AVISO for o in ocorrencias):
        return ResultadoRegraCalc(regra.codigo, AVISO, None)
    # 7b: o nível 1 não chegou a fazer a verificação
    if regra.implementacao == "nivel_1" and regra.codigo in nao_verificadas_n1:
        return ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, nao_verificadas_n1[regra.codigo])
    # 7c: o XSD não chegou a correr
    if regra.implementacao == "nivel_2" and parado_em == 1:
        return ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, "A validação parou no nível 1 (erros de estrutura)")
    return ResultadoRegraCalc(regra.codigo, PASSOU, None)


def _pelo_nivel_3(
    regra: Regra, ctx: Contexto, registo: Mapping[str, Verificador], novas: list[Ocorrencia]
) -> ResultadoRegraCalc:
    tipo = tipo_mensagem(regra, ctx.ano, ctx.periodo)
    if tipo is None:
        return ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, "Tipo de mensagem por definir")
    verificador = registo.get(regra.codigo)
    if verificador is None:
        log.error("A regra %s está no catálogo como nivel_3 mas não tem verificador registado", regra.codigo)
        return ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, MOTIVO_ERRO_INTERNO)
    try:
        falhas = verificador(ctx)
    except Exception:  # F2-T6: nunca "passou"
        log.exception("Erro ao verificar a regra %s", regra.codigo)
        return ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, MOTIVO_ERRO_INTERNO)
    if not falhas:
        if regra.parte_nao_verificada:
            return ResultadoRegraCalc(regra.codigo, PASSOU_PARCIAL, regra.parte_nao_verificada)
        return ResultadoRegraCalc(regra.codigo, PASSOU, None)
    for f in falhas:
        novas.append(
            Ocorrencia(
                nivel=NIVEL,
                codigo=regra.codigo,
                tipo=tipo,
                mensagem=f.mensagem,
                caminho=f.caminho,
                linha=f.linha,
                id_registo=f.id_registo,
            )
        )
    return ResultadoRegraCalc(regra.codigo, tipo, regra.parte_nao_verificada)


def avaliar(
    ctx: Contexto,
    ocorrencias_n12: list[Ocorrencia],
    parado_em: int | None,
    catalogo: Catalogo | None = None,
    registo: Mapping[str, Verificador] | None = None,
    *,
    nao_verificadas_n1: Mapping[str, str] | None = None,
    verificacoes_app: Mapping[str, VerificacaoApp] | None = None,
) -> Nivel3 | None:
    """Dá um resultado a cada regra do catálogo aplicável ao tipo do ficheiro.

    `None` se o perfil não tiver catálogo (NT2026 até E4). `catalogo` e `registo` só se passam nos testes.
    `nao_verificadas_n1`: código -> motivo das verificações que o nível 1 não chegou a fazer (E-075).
    `verificacoes_app`: as verificações da aplicação sem regra numerada (`APP-…`); por omissão as do perfil, e só
    quando nem o `catalogo` nem o `registo` são dados (os testes que injetam um catálogo não as correm). Correm
    sempre depois das regras e cada uma tem uma linha de resultado nos tipos a que se aplica (E-092).
    Para cada regra, pela ordem do catálogo, vale o primeiro caso que se aplica (PLANO 5.4).
    """
    injetado = catalogo is not None or registo is not None
    catalogo = catalogo or carregar_catalogo(ctx.perfil)
    if catalogo is None:
        return None
    registo = registo if registo is not None else _registo_do_perfil(ctx.perfil)
    if verificacoes_app is None:
        verificacoes_app = {} if injetado else _verificacoes_app_do_perfil(ctx.perfil)

    por_codigo: dict[str, list[Ocorrencia]] = {}
    for o in ocorrencias_n12:
        por_codigo.setdefault(o.codigo, []).append(o)

    saida = Nivel3(catalogo_sha256=catalogo.sha256)
    for regra in catalogo.do_ficheiro(ctx.tipo):
        se_aplica, motivo = aplica(regra, ctx.ano, ctx.periodo)
        if not se_aplica:
            resultado = ResultadoRegraCalc(regra.codigo, NAO_APLICAVEL, motivo)
        elif parado_em is not None and regra.implementacao == "nivel_3":
            resultado = ResultadoRegraCalc(
                regra.codigo, NAO_VERIFICADA, f"A validação parou no nível {parado_em} (erros de estrutura)"
            )
        elif regra.implementacao == "nao":
            resultado = ResultadoRegraCalc(regra.codigo, NAO_VERIFICADA, motivo_nao_verificada(regra))
        elif regra.implementacao in ("nivel_1", "nivel_2"):
            resultado = _pelo_nivel_1_ou_2(regra, por_codigo, parado_em, nao_verificadas_n1 or {})
        else:
            resultado = _pelo_nivel_3(regra, ctx, registo, saida.ocorrencias)
        saida.resultados.append(resultado)
    saida.resultados.extend(_verificacoes_da_aplicacao(ctx, verificacoes_app, parado_em, saida.ocorrencias))
    return saida
