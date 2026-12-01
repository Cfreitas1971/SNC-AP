"""A grelha de um formulário: ler os valores de um ficheiro, recalcular, comparar e interpretar o que a equipa escreve
(F4a-T2, F4a-T8, F4a-T9, F4a-T12).

Uma célula identifica-se por `(bloco, código, coluna)`, com `bloco` em `registos`, `agregadoras` e `macros`, mais a
`soma`, que só existe na apresentação (não há elemento no ficheiro). Cada célula do formulário é editável, calculada
ou só de leitura (F4a-T15): a classificação vem do `Formulario`. Os valores são `Decimal`, nunca números de vírgula flutuante.
Nada aqui conhece o tipo de ficheiro: tudo vem do `Formulario` e da tabela de rubricas.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Mapping

from lxml import etree

from app.correcao.definicao import (
    AGREGADORAS,
    BLOCO_DO_TIPO,
    MACROS,
    REGISTOS,
    Celula,
    Formulario,
    ordem_do_layout,
)
from app.normas.perfis import Perfil
from app.normas.tabelas import tabela_rubricas

SOMA = "soma"
CODIGO_SOMA = "SOMA"

Valores = dict[Celula, Decimal]

DUAS_CASAS = Decimal("0.01")
MAXIMO_DE_CARATERES = 40


class EstruturaIncompativel(Exception):
    """O ficheiro não tem exatamente a estrutura da tabela do perfil (F4a-T9): `problemas` diz o que falta, o que
    sobra e o que se repete."""

    def __init__(self, problemas: list[str]):
        super().__init__("; ".join(problemas))
        self.problemas = problemas


MENSAGEM_CALCULADA = "Esta célula é calculada e não aceita valores."
MENSAGEM_SO_LEITURA = "Esta célula não é editável neste formulário: o valor vem do ficheiro do SAP."


class ErroEntrada(ValueError):
    """Um texto escrito pela equipa que não é um valor admitido (F4a-T8); a mensagem é para a equipa."""


def _raiz(arvore) -> etree._Element:
    return arvore.getroot() if hasattr(arvore, "getroot") else arvore


def elemento_da_coluna(formulario: Formulario, bloco: str, coluna_id: str) -> str:
    """O nome do elemento que traz a coluna no bloco (`registo` nos registos, `resumo` nos resumos)."""
    coluna = formulario.coluna(coluna_id)
    return coluna.registo if bloco == REGISTOS else coluna.resumo


def _codigos_esperados(formulario: Formulario, perfil: Perfil) -> dict[str, list[str]]:
    tabela = tabela_rubricas(perfil, formulario.tabela)
    return {REGISTOS: list(tabela.rubricas), AGREGADORAS: list(tabela.agregadoras), MACROS: list(tabela.macros)}


def _ordem_do_layout(formulario: Formulario) -> list[tuple[str, str]]:
    """Os (bloco, código) pela ordem das linhas do layout, sem repetir."""
    return ordem_do_layout(formulario.linhas)


def _decimal(texto: str, onde: str, problemas: list[str]) -> Decimal | None:
    try:
        valor = Decimal(texto.strip())
    except InvalidOperation:
        problemas.append(f"{onde}: o valor «{texto.strip()}» não é um número.")
        return None
    if not valor.is_finite():
        problemas.append(f"{onde}: o valor «{texto.strip()}» não é um número finito.")
        return None
    return valor


def ler(formulario: Formulario, perfil: Perfil, arvore) -> Valores:
    """Lê os valores de cada coluna de cada linha dos blocos (`strip` e `Decimal`).

    Levanta `EstruturaIncompativel` com a lista do que falta, sobra ou se repete (F4a-T9): o formulário não insere
    linhas, porque seria inventar dados.
    """
    raiz = _raiz(arvore)
    esperados = _codigos_esperados(formulario, perfil)
    problemas: list[str] = []
    lidos: dict[str, dict[str, etree._Element]] = {}
    rotulos = {REGISTOS: "a rubrica", AGREGADORAS: "o resumo da agregadora", MACROS: "o resumo da macro rubrica"}
    for bloco, definicao in formulario.blocos():
        por_codigo: dict[str, etree._Element] = {}
        repetidos: list[str] = []
        for item in raiz.findall(definicao.caminho):
            codigo = (item.findtext(definicao.chave) or "").strip()
            if codigo in por_codigo and codigo not in repetidos:
                repetidos.append(codigo)
            por_codigo.setdefault(codigo, item)
        problemas += [f"{rotulos[bloco]} {c} está em falta ({definicao.caminho})" for c in esperados[bloco] if c not in por_codigo]
        problemas += [f"{rotulos[bloco]} {c} não existe na tabela ({definicao.caminho})" for c in por_codigo if c not in esperados[bloco]]
        problemas += [f"{rotulos[bloco]} {c} repete-se ({definicao.caminho})" for c in repetidos]
        lidos[bloco] = por_codigo
    if formulario.espelho is not None:
        problemas += _problemas_do_espelho(formulario, raiz, lidos[REGISTOS])
    if problemas:
        raise EstruturaIncompativel(problemas)

    brutos: dict[Celula, Decimal] = {}
    for bloco, definicao in formulario.blocos():
        for codigo, item in lidos[bloco].items():
            for coluna in formulario.colunas:
                nome = elemento_da_coluna(formulario, bloco, coluna.id)
                filho = item.find(nome)
                onde = f"{definicao.caminho}[{definicao.chave}={codigo}]/{nome}"
                if filho is None:
                    problemas.append(f"{onde}: o elemento está em falta")
                    continue
                valor = _decimal(filho.text or "", onde, problemas)
                if valor is not None:
                    brutos[(bloco, codigo, coluna.id)] = valor
    if problemas:
        raise EstruturaIncompativel(problemas)
    # pela ordem do layout
    return {
        (bloco, codigo, coluna.id): brutos[(bloco, codigo, coluna.id)]
        for bloco, codigo in _ordem_do_layout(formulario)
        for coluna in formulario.colunas
    }


def _problemas_do_espelho(
    formulario: Formulario, raiz: etree._Element, registos: dict[str, etree._Element]
) -> list[str]:
    """F4a-T17: cada rubrica do espelho aparece uma vez no espelho e nenhuma outra; em cada coluna, o valor no espelho
    é igual ao do bloco dos registos. O espelho só se lê."""
    espelho = formulario.espelho
    problemas: list[str] = []
    por_codigo: dict[str, etree._Element] = {}
    repetidos: list[str] = []
    for item in raiz.findall(espelho.caminho):
        codigo = (item.findtext(espelho.chave) or "").strip()
        if codigo in por_codigo and codigo not in repetidos:
            repetidos.append(codigo)
        por_codigo.setdefault(codigo, item)
    esperadas = list(espelho.rubricas or ())
    problemas += [f"a rubrica {c} está em falta no espelho ({espelho.caminho})" for c in esperadas if c not in por_codigo]
    problemas += [f"a rubrica {c} não devia estar no espelho ({espelho.caminho})" for c in por_codigo if c not in esperadas]
    problemas += [f"a rubrica {c} repete-se no espelho ({espelho.caminho})" for c in repetidos]
    for codigo in esperadas:
        if codigo not in por_codigo or codigo not in registos:
            continue
        for coluna in formulario.colunas:
            no_espelho = por_codigo[codigo].find(coluna.registo)
            nos_registos = registos[codigo].find(coluna.registo)
            if no_espelho is None or nos_registos is None:
                problemas.append(
                    f"a rubrica {codigo}, coluna {coluna.id}: o elemento {coluna.registo} está em falta no espelho "
                    "ou nos registos"
                )
                continue
            a, b = _decimal(no_espelho.text or "", "", []), _decimal(nos_registos.text or "", "", [])
            if a is None or b is None or a != b:
                problemas.append(
                    f"a rubrica {codigo}, coluna {coluna.id}: o valor no espelho ({espelho.caminho}) não coincide com "
                    f"o dos registos ({formulario.registos.caminho})"
                )
    return problemas


def editaveis(formulario: Formulario) -> frozenset[Celula]:
    """As células editáveis do formulário (F4a-T14)."""
    return frozenset(formulario.editaveis)


def valores_editaveis(formulario: Formulario, valores: Mapping[Celula, Decimal]) -> dict[Celula, Decimal]:
    """Os valores das células editáveis, tirados de `valores`."""
    return {celula: valores[celula] for celula in _editaveis_ordenadas(formulario)}


def _editaveis_ordenadas(formulario: Formulario) -> list[Celula]:
    return list(formulario.editaveis)


def acrescentar_soma(formulario: Formulario, valores: Valores) -> Valores:
    """Acrescenta a linha "Soma" (F4a-T12): a soma das macro rubricas, coluna a coluna, se o formulário a tem e tem
    macro rubricas. Não há elemento correspondente no ficheiro."""
    if not any(linha.tipo == "soma" for linha in formulario.linhas):
        return dict(valores)
    saida = dict(valores)
    macros = {codigo for bloco, codigo, _ in valores if bloco == MACROS}
    if not macros:
        return saida
    for coluna in formulario.colunas:
        saida[(SOMA, CODIGO_SOMA, coluna.id)] = sum(
            (valores[(MACROS, codigo, coluna.id)] for codigo in macros), Decimal("0")
        )
    return saida


def recalcular(
    formulario: Formulario, perfil: Perfil, editaveis_: Mapping[Celula, Decimal],
    base: Mapping[Celula, Decimal] | None = None,
) -> Valores:
    """Todos os valores do formulário a partir das células editáveis (F4a-T15).

    (1) Nos registos, as células editáveis tomam o valor dado, as só de leitura o de `base` e as calculadas, pela ordem
    das colunas, a fórmula da coluna; (2) cada agregadora e macro rubrica calculada, em cada coluna, pela fórmula da
    tabela (as só de leitura ficam com o valor de `base`); (3) a "Soma". `editaveis_` tem de ter todas as células
    editáveis e só essas (F4a-T2); `base` (os valores da versão de partida) é obrigatória se há células só de leitura.
    """
    esperadas = set(_editaveis_ordenadas(formulario))
    if set(editaveis_) != esperadas:
        raise ValueError("Os valores dados não são exatamente os das células editáveis do formulário.")
    leitura = frozenset(formulario.so_leitura)
    if leitura and base is None:
        raise ValueError("O formulário tem células só de leitura: é preciso a base com os valores da versão de partida.")
    calculadas = frozenset(formulario.calculadas)
    tabela = tabela_rubricas(perfil, formulario.tabela)
    registos: Valores = {}
    for linha in formulario.linhas:
        if linha.rubrica is None or linha.tipo == "rubrica_repetida":
            continue
        for coluna in formulario.colunas:
            celula = (REGISTOS, linha.rubrica, coluna.id)
            if celula in esperadas:
                registos[celula] = editaveis_[celula]
            elif celula in leitura:
                registos[celula] = base[celula]
        for coluna in formulario.colunas:
            celula = (REGISTOS, linha.rubrica, coluna.id)
            if celula in calculadas:
                registos[celula] = sum(
                    (sinal * registos[(REGISTOS, linha.rubrica, ref)] for sinal, ref in coluna.formula), Decimal("0")
                )
    calculados: Valores = {}

    def valor(bloco: str, codigo: str, coluna: str) -> Decimal:
        chave = (bloco, codigo, coluna)
        if chave in registos:
            return registos[chave]
        if chave in esperadas:  # agregadora editável (F4a-T14)
            return editaveis_[chave]
        if chave in leitura:
            return base[chave]
        if chave not in calculados:
            agregado = (tabela.agregadoras if bloco == AGREGADORAS else tabela.macros)[codigo]
            calculados[chave] = sum(
                (e.sinal * valor(BLOCO_DO_TIPO[e.tipo], e.codigo, coluna) for e in agregado.elementos), Decimal("0")
            )
        return calculados[chave]

    ordenados = {
        (bloco, codigo, coluna.id): valor(bloco, codigo, coluna.id)
        for bloco, codigo in _ordem_do_layout(formulario)
        for coluna in formulario.colunas
    }
    return acrescentar_soma(formulario, ordenados)


def diferencas(a: Mapping[Celula, Decimal], b: Mapping[Celula, Decimal]) -> list[tuple[Celula, Decimal, Decimal]]:
    """As células com valor diferente (`antes` em `a`, `depois` em `b`), pela ordem de `a`; só as que estão nos dois.
    Comparação exata, sem tolerância (A-27)."""
    return [(celula, valor, b[celula]) for celula, valor in a.items() if celula in b and valor != b[celula]]


_ENTRADA = re.compile(r"[+-]?[0-9]+(?:[.,][0-9]{1,2})?")


def ler_entrada(texto: str) -> Decimal:
    """Interpreta o que a equipa escreveu (F4a-T8): sinal opcional, dígitos, um separador decimal `.` ou `,`, no
    máximo 2 casas, sem separador de milhares nem espaços no meio (os das pontas tiram-se)."""
    limpo = (texto or "").strip()
    if not limpo:
        raise ErroEntrada("Escreva um valor (por exemplo 1234,56).")
    if len(limpo) > MAXIMO_DE_CARATERES or _ENTRADA.fullmatch(limpo) is None:
        raise ErroEntrada(
            f"«{limpo[:MAXIMO_DE_CARATERES]}» não é um valor admitido: use dígitos, com ponto ou vírgula e no máximo "
            "2 casas decimais, sem separador de milhares nem espaços."
        )
    valor = Decimal(limpo.replace(",", ".")).quantize(DUAS_CASAS)
    return valor if valor != 0 else Decimal("0.00")  # sem zero negativo


def aplicar_entradas(
    formulario: Formulario, atuais: Mapping[Celula, Decimal], entradas: Mapping[Celula, str]
) -> tuple[dict[Celula, Decimal], dict[Celula, str]]:
    """Os valores editáveis depois de aplicar o que a equipa escreveu, e um erro por célula.

    `atuais` tem todas as células editáveis. Uma célula que não está em `entradas` fica como está; uma célula inválida
    fica com o valor atual e dá erro; uma célula que não é editável (calculada, só de leitura, agregadora, macro) dá
    erro e nunca se aceita (F4a-T2, F4a-T20).
    """
    permitidas = set(_editaveis_ordenadas(formulario))
    so_leitura = set(formulario.so_leitura)
    valores = dict(atuais)
    erros: dict[Celula, str] = {}
    for celula, texto in entradas.items():
        if celula not in permitidas:
            erros[celula] = MENSAGEM_SO_LEITURA if celula in so_leitura else MENSAGEM_CALCULADA
            continue
        try:
            valores[celula] = ler_entrada(texto)
        except ErroEntrada as erro:
            erros[celula] = str(erro)
    return valores, erros


def resolver_entradas(formulario: Formulario, entradas: Mapping[Celula, str]) -> dict[Celula, str]:
    """Resolve as chaves `<código>:<coluna>` que a página envia (F4a-T20): a célula editável com esse código e essa
    coluna, em qualquer bloco; se não houver, a célula do formulário com esse código e coluna (para a mensagem
    certa); se também não houver, fica como veio."""
    editaveis_por_par = {(c[1], c[2]): c for c in formulario.editaveis}
    outras_por_par: dict[tuple[str, str], Celula] = {}
    for celula in (*formulario.calculadas, *formulario.so_leitura):
        outras_por_par.setdefault((celula[1], celula[2]), celula)
    conhecidas = set(formulario.calculadas) | set(formulario.so_leitura)
    saida: dict[Celula, str] = {}
    for celula, texto in entradas.items():
        par = (celula[1], celula[2])
        if par in editaveis_por_par:
            destino = editaveis_por_par[par]
        elif celula in conhecidas:
            destino = celula
        else:
            destino = outras_por_par.get(par, celula)
        saida[destino] = texto
    return saida


def campo_xml(formulario: Formulario, celula: Celula) -> str:
    """O caminho do campo no ficheiro, para a auditoria: `<bloco>[<chave>=<código>]/<elemento>`."""
    bloco, codigo, coluna = celula
    definicao = dict(formulario.blocos())[bloco]
    return f"{definicao.caminho}[{definicao.chave}={codigo}]/{elemento_da_coluna(formulario, bloco, coluna)}"
