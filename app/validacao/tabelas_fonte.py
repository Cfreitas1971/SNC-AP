"""Validações pelas tabelas fonte e pelos IDs (T2.5; F2-T9): `APP-TAB-01` e `APP-ID-01`.

São verificações da aplicação sem regra numerada na norma: não entram no catálogo das 261 regras, mas têm uma linha
em `resultado_regra` nos tipos a que se aplicam (E-092); o relatório mostra-as num bloco à parte. As regras
numeradas que usam tabelas fonte (VG-002, EC-003, DPPI-006) usam a família `pertence_a_tabela` (`regras/verificadores.py`).
"""
from __future__ import annotations

from typing import Callable, Mapping

from lxml import etree

from app.normas.tabelas import tabela_rubricas, valores_tabela_pequena
from app.validacao.regras.motor import Contexto, Falha, Verificador
from app.validacao.regras.verificadores import falhas_de_valores_fora

# Elementos de rubricas e o nível da tabela a que pertencem (A-09, D-24).
_NIVEIS = (("Rubrica", "rubricas"), ("RubricaAgregadora", "agregadoras"), ("MacroRubrica", "macros"))


def rubricas_nas_tabelas(
    tabelas_por_tipo: Mapping[str, str],
    pequenas_por_tipo: Mapping[str, tuple[tuple[str, str, Callable[[str], object] | None], ...]],
    saldos_por_tipo: Mapping[str, str] | None = None,
) -> Verificador:
    """`APP-TAB-01`: um código fora da tabela fonte do perfil (A-09).

    `tabelas_por_tipo`: tipo de ficheiro -> tabela de rubricas; cada `Rubrica`, `RubricaAgregadora` e `MacroRubrica`
    do ficheiro tem de constar do nível respetivo. `saldos_por_tipo`: tipo -> tabela cujo nível `rubricas` é o dos
    `SaldosEMovimentos` (BA). `pequenas_por_tipo`: tipo -> triplos (tabela pequena, elemento, conversão)
    (`TipoReceitaDespesa`, `TipoConta`).

    F2-T12: um campo compara-se com a tabela no espaço de valores do seu tipo no XSD. Com `conversão`, o valor do
    ficheiro e os valores da tabela convertem-se (`xs:integer`: `01`, `+1` e `1` são o mesmo valor); um valor do
    ficheiro que não converta é achado. Sem conversão (tipos de texto), compara-se o texto com `strip`. A mensagem
    mostra o valor como está no ficheiro.
    """
    saldos_por_tipo = saldos_por_tipo or {}

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        achados: list[tuple[str, str, etree._Element]] = []
        onde: list[str] = []
        if ctx.tipo in tabelas_por_tipo:
            nome = tabelas_por_tipo[ctx.tipo]
            t = tabela_rubricas(ctx.perfil, nome)
            onde.append(nome)
            niveis = {"rubricas": t.rubricas, "agregadoras": t.agregadoras, "macros": t.macros}
            for elemento, nivel in _NIVEIS:
                for el in raiz.iter(elemento):
                    valor = (el.text or "").strip()
                    if valor not in niveis[nivel]:
                        achados.append((elemento, valor, el))
        if ctx.tipo in saldos_por_tipo:
            nome = saldos_por_tipo[ctx.tipo]
            t = tabela_rubricas(ctx.perfil, nome)
            onde.append(nome)
            for el in raiz.iter("SaldosEMovimentos"):
                valor = (el.text or "").strip()
                if valor not in t.rubricas:
                    achados.append(("SaldosEMovimentos", valor, el))
        for nome, elemento, conversao in pequenas_por_tipo.get(ctx.tipo, ()):
            validos = valores_tabela_pequena(ctx.perfil, nome)
            if conversao is not None:
                # um valor da tabela que não converta é erro da aplicação (F2-T6): a exceção sobe
                validos = {conversao(v) for v in validos}
            onde.append(nome)
            for el in raiz.iter(elemento):
                valor = (el.text or "").strip()
                if conversao is not None:
                    try:
                        igual = conversao(valor) in validos
                    except ValueError:
                        igual = False
                else:
                    igual = valor in validos
                if not igual:
                    achados.append((elemento, valor, el))
        return falhas_de_valores_fora(ctx, achados, " / ".join(onde))

    return verificar


def ids_unicos() -> Verificador:
    """`APP-ID-01`: em cada elemento cujo primeiro filho se chama `ID_…`, o valor (com `strip`, comparado como inteiro)
    é único entre os irmãos com o mesmo nome debaixo do mesmo pai. Os `ID_…` seguintes (referências ao pai) não se
    verificam (D-04, P-05)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas: list[Falha] = []
        for pai in ctx.arvore.getroot().iter():
            vistos: dict[tuple[str, int], etree._Element] = {}
            for el in pai:
                if not isinstance(el.tag, str) or len(el) == 0:
                    continue
                primeiro = el[0]
                if not isinstance(primeiro.tag, str) or not primeiro.tag.startswith("ID_"):
                    continue
                try:
                    valor = int((primeiro.text or "").strip())
                except ValueError:
                    continue  # o XSD já exige um inteiro maior do que zero
                anterior = vistos.get((el.tag, valor))
                if anterior is None:
                    vistos[(el.tag, valor)] = el
                    continue
                falhas.append(
                    Falha(
                        mensagem=(
                            f"{primeiro.tag} = {valor} repetido em {pai.tag}/{el.tag}: já usado na linha "
                            f"{anterior.sourceline}."
                        ),
                        caminho=ctx.arvore.getpath(el),
                        linha=el.sourceline,
                        id_registo=f"{primeiro.tag}={valor}",
                    )
                )
        return falhas

    return verificar
