"""Famílias de verificadores das regras de conteúdo (T2.6; PLANO 5.5).

Cada família é uma função que recebe os parâmetros e devolve um `Verificador`. Regras comuns:

- Caminhos relativos ao elemento raiz. Um campo obrigatório no XSD que falte é um erro da aplicação (levanta
  exceção, nunca se lê como zero); um campo `minOccurs="0"` que falte conta `0.00`.
- Uma linha (rubrica, agregadora) ausente do ficheiro conta `0.00` na conta e a mensagem diz quais faltavam.
- Valores em `Decimal`, lidos do texto com `.strip()`; comparações exatas (F2-A5); nas mensagens, ponto e 2 casas.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Callable, Iterable

from lxml import etree

from app.normas.tabelas import TabelaRubricas, plano_contas_central, tabela_rubricas, valores_tabela_pequena
from app.validacao.regras.motor import Contexto, Falha, Verificador

ZERO = Decimal("0.00")
_LIMITE_ID = 60  # largura da coluna `id_registo`
_MAX_IDS_NA_MENSAGEM = 20


def _fmt(valor: Decimal) -> str:
    return f"{valor:.2f}"


def _dec(texto: str | None, onde: str) -> Decimal:
    if texto is None or not texto.strip():
        raise ValueError(f"Valor em falta em {onde}")
    return Decimal(texto.strip())


def _valor(elemento: etree._Element, campo: str, opcional: bool = False) -> Decimal:
    """O `Decimal` do filho `campo`. Ausente: erro da aplicação, ou `0.00` se o campo é facultativo no XSD."""
    filho = elemento.find(campo)
    if filho is None:
        if opcional:
            return ZERO
        raise ValueError(f"O elemento {elemento.tag} não tem o campo obrigatório {campo}")
    return _dec(filho.text, f"{elemento.tag}/{campo}")


def _texto(elemento: etree._Element, campo: str) -> str:
    """O texto (com `strip`) do filho `campo`; um filho vazio dá `""`, um filho em falta é erro da aplicação."""
    filho = elemento.find(campo)
    if filho is None:
        raise ValueError(f"O elemento {elemento.tag} não tem o campo obrigatório {campo}")
    return (filho.text or "").strip()


def _id_do_elemento(elemento: etree._Element) -> str | None:
    """`ID_Registo=3` do `Registo` mais próximo (começa no próprio elemento); senão, o 1.º filho `ID_…`."""
    no = elemento
    while no is not None:
        if no.tag == "Registo":
            filho = no.find("ID_Registo")
            if filho is not None:
                return f"{filho.tag}={(filho.text or '').strip()}"
            break
        no = no.getparent()
    for filho in elemento:
        if isinstance(filho.tag, str) and filho.tag.startswith("ID_"):
            return f"{filho.tag}={(filho.text or '').strip()}"
    return None


def _ids(elementos: list[etree._Element]) -> str | None:
    """Os IDs separados por vírgulas, até 60 carateres (com «…» se cortados)."""
    textos = [i for i in (_id_do_elemento(e) for e in elementos) if i]
    if not textos:
        return None
    junto = ", ".join(textos)
    return junto if len(junto) <= _LIMITE_ID else junto[: _LIMITE_ID - 1] + "…"


def _falha(ctx: Contexto, elemento: etree._Element, mensagem: str, id_registo: str | None = None) -> Falha:
    return Falha(
        mensagem=mensagem,
        caminho=ctx.arvore.getpath(elemento),
        linha=elemento.sourceline,
        id_registo=id_registo if id_registo is not None else _id_do_elemento(elemento),
    )


def _lista_de_ids(elementos: list[etree._Element]) -> str:
    textos = [i for i in (_id_do_elemento(e) for e in elementos) if i]
    if len(textos) <= _MAX_IDS_NA_MENSAGEM:
        return ", ".join(textos)
    return ", ".join(textos[:_MAX_IDS_NA_MENSAGEM]) + f" … (e mais {len(textos) - _MAX_IDS_NA_MENSAGEM})"


# --- todas_as_rubricas ------------------------------------------------------------------------


def todas_as_rubricas(tabela: str, blocos: tuple[str, ...]) -> Verificador:
    """Cada código de `Rubricas/Rubrica` da tabela aparece em pelo menos um elemento dos `blocos` (filho `Rubrica`)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        t = tabela_rubricas(ctx.perfil, tabela)
        raiz = ctx.arvore.getroot()
        presentes: set[str] = set()
        for bloco in blocos:
            for el in raiz.findall(bloco):
                presentes.add(_texto(el, "Rubrica"))
        pai = raiz.find(blocos[0].rsplit("/", 1)[0])
        local = pai if pai is not None else raiz
        falhas = []
        for codigo, (designacao, _obrigatorio) in t.rubricas.items():
            if codigo not in presentes:
                falhas.append(
                    Falha(
                        mensagem=(
                            f"Falta a rubrica {codigo} ({designacao}) da tabela {tabela}: "
                            "todas as rubricas têm de constar, mesmo com valor 0.00."
                        ),
                        caminho=ctx.arvore.getpath(local),
                        linha=local.sourceline,
                    )
                )
        return falhas

    return verificar


# --- soma_em_linha ----------------------------------------------------------------------------

LinhaSoma = tuple[str, tuple[tuple[str, int], ...], str, tuple[str, str]]


def _descricao_do_codigo(elemento: etree._Element) -> str:
    for campo, rotulo in (("Rubrica", "rubrica"), ("RubricaAgregadora", "agregadora"), ("MacroRubrica", "macro")):
        filho = elemento.find(campo)
        if filho is not None:
            return f"{rotulo} {(filho.text or '').strip()}"
    return ""


def soma_em_linha(linhas: tuple[LinhaSoma, ...]) -> Verificador:
    """Em cada elemento de cada caminho: Σ sinal × parcela = total.

    Cada linha: (caminho, parcelas (campo, sinal), campo do total, (rótulo da soma, rótulo do total)).
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        falhas = []
        for caminho, parcelas, total_campo, (rotulo_soma, rotulo_total) in linhas:
            for el in raiz.findall(caminho):
                soma = sum((sinal * _valor(el, campo) for campo, sinal in parcelas), ZERO)
                total = _valor(el, total_campo)
                if soma != total:
                    onde = f"{el.tag} {_id_do_elemento(el) or ''}".strip()
                    descricao = _descricao_do_codigo(el)
                    descricao = f" ({descricao})" if descricao else ""
                    falhas.append(
                        _falha(
                            ctx,
                            el,
                            f"{onde}{descricao}: {rotulo_soma} = {_fmt(soma)}; {rotulo_total} = {_fmt(total)}; "
                            f"diferença {_fmt(abs(soma - total))}.",
                        )
                    )
        return falhas

    return verificar


# --- resumo_igual_registos --------------------------------------------------------------------


def resumo_igual_registos(
    resumo: str,
    chave_resumo: str,
    registos: str,
    chave_registo: str,
    pares: tuple[tuple[str, str], ...],
    normalizar_chave: Callable[[str], object] = lambda texto: texto,
    opcionais: frozenset[str] = frozenset(),
) -> Verificador:
    """Para cada chave presente no resumo ou nos registos: cada campo do resumo = soma do campo correspondente
    nos registos com a mesma chave.

    Resumo sem registos: soma `0.00`. Registos sem linha de resumo: o resumo conta `0.00` e há uma falha por campo
    que não bate. Chave repetida no resumo: falha "linha de resumo repetida". `opcionais` são os campos
    (do resumo ou do registo) facultativos no XSD, que ausentes contam `0.00`.
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        linhas_resumo: dict[object, etree._Element] = {}
        falhas: list[Falha] = []
        for el in raiz.findall(resumo):
            chave = normalizar_chave(_texto(el, chave_resumo))
            if chave in linhas_resumo:
                falhas.append(
                    _falha(ctx, el, f"Linha de resumo repetida para {chave_resumo} = {chave}.")
                )
                continue
            linhas_resumo[chave] = el
        por_chave: dict[object, list[etree._Element]] = {}
        for el in raiz.findall(registos):
            por_chave.setdefault(normalizar_chave(_texto(el, chave_registo)), []).append(el)

        chaves = list(linhas_resumo) + [c for c in por_chave if c not in linhas_resumo]
        pai_registos = raiz.find(registos.rsplit("/", 1)[0]) if "/" in registos else raiz
        for chave in chaves:
            linha = linhas_resumo.get(chave)
            lista = por_chave.get(chave, [])
            for campo_resumo, campo_registo in pares:
                valor_resumo = (
                    _valor(linha, campo_resumo, campo_resumo in opcionais) if linha is not None else ZERO
                )
                soma = sum((_valor(r, campo_registo, campo_registo in opcionais) for r in lista), ZERO)
                if valor_resumo == soma:
                    continue
                if linha is not None:
                    mensagem = (
                        f"Resumo {chave_resumo} = {chave}: {campo_resumo} = {_fmt(valor_resumo)}; "
                        f"soma de {campo_registo} nos {len(lista)} registos = {_fmt(soma)}; "
                        f"diferença {_fmt(abs(valor_resumo - soma))}."
                    )
                    falhas.append(_falha(ctx, linha, mensagem))
                else:
                    mensagem = (
                        f"Não há linha de resumo para {chave_resumo} = {chave}: {campo_resumo} (resumo) = {_fmt(ZERO)}; "
                        f"soma de {campo_registo} nos {len(lista)} registos = {_fmt(soma)}; "
                        f"diferença {_fmt(abs(soma))}. Registos: {_lista_de_ids(lista)}."
                    )
                    local = lista[0] if lista else pai_registos
                    falhas.append(
                        Falha(
                            mensagem=mensagem,
                            caminho=ctx.arvore.getpath(local),
                            linha=local.sourceline,
                            id_registo=_ids(lista),
                        )
                    )
        return falhas

    return verificar


# --- agregado_pela_formula --------------------------------------------------------------------


def _soma_por_chave(elementos: list[etree._Element], campo_chave: str, campo: str) -> dict[str, Decimal]:
    saida: dict[str, Decimal] = {}
    for el in elementos:
        chave = _texto(el, campo_chave)
        saida[chave] = saida.get(chave, ZERO) + _valor(el, campo)
    return saida


def agregado_pela_formula(
    tabela: str,
    codigos: tuple[str, ...],
    colunas: tuple[tuple[str, str], ...],
    resumo_agregadoras: str,
    resumo_macros: str | None,
    registos: str,
) -> Verificador:
    """Para cada código (agregadora ou macro da tabela) e cada par (coluna do resumo, coluna do registo):
    valor no resumo = Σ sinal × valor do elemento.

    Um elemento `Rubrica` vale a soma dos registos com essa `Rubrica` (coluna do registo); um elemento
    `RubricaAgregadora` ou `MacroRubrica` vale a linha do resumo com esse código (coluna do resumo).
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        t: TabelaRubricas = tabela_rubricas(ctx.perfil, tabela)
        raiz = ctx.arvore.getroot()
        linhas_agregadoras = {_texto(el, "RubricaAgregadora"): el for el in raiz.findall(resumo_agregadoras)}
        linhas_macros = (
            {_texto(el, "MacroRubrica"): el for el in raiz.findall(resumo_macros)} if resumo_macros else {}
        )
        elementos_registo = raiz.findall(registos)
        pai_resumo = raiz.find(resumo_agregadoras.rsplit("/", 1)[0]) if "/" in resumo_agregadoras else raiz
        local_resumo = pai_resumo if pai_resumo is not None else raiz

        falhas: list[Falha] = []
        for codigo in codigos:
            agregado = t.agregadoras.get(codigo) or t.macros.get(codigo)
            if agregado is None:
                raise ValueError(f"O código {codigo} não está na tabela {tabela}")
            e_macro = codigo in t.macros and codigo not in t.agregadoras
            linhas = linhas_macros if e_macro else linhas_agregadoras
            linha = linhas.get(codigo)
            if linha is None:
                falhas.append(
                    Falha(
                        mensagem=f"Falta no resumo a linha de {codigo} ({agregado.designacao}).",
                        caminho=ctx.arvore.getpath(local_resumo),
                        linha=local_resumo.sourceline,
                    )
                )
                continue
            for coluna_resumo, coluna_registo in colunas:
                no_resumo = _valor(linha, coluna_resumo)
                por_rubrica = _soma_por_chave(elementos_registo, "Rubrica", coluna_registo)
                calculado = ZERO
                em_falta: list[str] = []
                for elem in agregado.elementos:
                    if elem.tipo == "Rubrica":
                        valor = por_rubrica.get(elem.codigo)
                    elif elem.tipo == "RubricaAgregadora":
                        origem = linhas_agregadoras.get(elem.codigo)
                        valor = _valor(origem, coluna_resumo) if origem is not None else None
                    else:  # MacroRubrica
                        if resumo_macros is None:
                            raise ValueError(f"A fórmula de {codigo} usa a macro {elem.codigo} mas não há resumo de macros")
                        origem = linhas_macros.get(elem.codigo)
                        valor = _valor(origem, coluna_resumo) if origem is not None else None
                    if valor is None:
                        em_falta.append(elem.codigo)
                        valor = ZERO
                    calculado += elem.sinal * valor
                if calculado == no_resumo:
                    continue
                nota = (
                    f" Em falta no ficheiro (contadas como 0.00): {', '.join(em_falta)}." if em_falta else ""
                )
                falhas.append(
                    _falha(
                        ctx,
                        linha,
                        f"{codigo} ({agregado.designacao}), coluna {coluna_resumo}: no resumo {_fmt(no_resumo)}; "
                        f"pela fórmula da tabela ({agregado.resumo_da_funcao}) {_fmt(calculado)}; "
                        f"diferença {_fmt(abs(no_resumo - calculado))}.{nota}",
                    )
                )
        return falhas

    return verificar


# =================================================================================================================
# Famílias do lote 2a (PLANO 7.1)
# =================================================================================================================


def todos(*verificadores: Verificador) -> Verificador:
    """Junta vários verificadores numa só regra: as falhas de todos, pela ordem dada."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas: list[Falha] = []
        for v in verificadores:
            falhas.extend(v(ctx))
        return falhas

    return verificar


def _com_id(prefixo: str, el: etree._Element, resto: str) -> str:
    """`<prefixo> ID_Registo=3<resto>` sem espaços a mais quando o elemento não tem ID."""
    return f"{prefixo} {_id_do_elemento(el) or ''}".rstrip() + resto


def _agrupar(registos: list[etree._Element], chave: tuple[str, ...] | None) -> dict[tuple, list[etree._Element]]:
    """Agrupa os registos pelos valores (com `strip`) dos campos de `chave`; `None`: cada registo por si."""
    grupos: dict[tuple, list[etree._Element]] = {}
    for i, el in enumerate(registos):
        k = tuple(_texto(el, campo) for campo in chave) if chave is not None else (i,)
        grupos.setdefault(k, []).append(el)
    return grupos


def _descricao_da_chave(chave: tuple[str, ...], valores: tuple) -> str:
    return ", ".join(f"{campo}={valor}" for campo, valor in zip(chave, valores))


# --- menor_ou_igual_por_chave -------------------------------------------------------------------------------


def menor_ou_igual_por_chave(registos: str, chave: tuple[str, ...] | None, a: str, b: str) -> Verificador:
    """Soma `a` e `b` por chave (os campos de `chave` dos registos) e falha quando Σa > Σb.

    `chave` `None`: cada registo por si. A mensagem lista a chave, as duas somas e os `ID_Registo`.
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        elementos = ctx.arvore.getroot().findall(registos)
        falhas: list[Falha] = []
        for valores, lista in _agrupar(elementos, chave).items():
            soma_a = sum((_valor(r, a) for r in lista), ZERO)
            soma_b = sum((_valor(r, b) for r in lista), ZERO)
            if soma_a <= soma_b:
                continue
            if chave is None:
                mensagem = _com_id(
                    lista[0].tag,
                    lista[0],
                    f": {a} = {_fmt(soma_a)} é maior do que {b} = {_fmt(soma_b)}; diferença {_fmt(soma_a - soma_b)}.",
                )
            else:
                mensagem = (
                    f"Soma de {a} = {_fmt(soma_a)} é maior do que a soma de {b} = {_fmt(soma_b)} por "
                    f"({_descricao_da_chave(chave, valores)}); diferença {_fmt(soma_a - soma_b)}. "
                    f"Registos ({len(lista)}): {_lista_de_ids(lista)}."
                )
            falhas.append(
                Falha(
                    mensagem=mensagem,
                    caminho=ctx.arvore.getpath(lista[0]),
                    linha=lista[0].sourceline,
                    id_registo=_ids(lista),
                )
            )
        return falhas

    return verificar


# --- valor_nulo -----------------------------------------------------------------------------------------------


def valor_nulo(registos: str, campos: tuple[str, ...], filtro: tuple[str, str] | None = None) -> Verificador:
    """Cada registo (ou só os que têm `filtro` = (campo, valor)) tem os `campos` a `0.00`."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas: list[Falha] = []
        for el in ctx.arvore.getroot().findall(registos):
            if filtro is not None and _texto(el, filtro[0]) != filtro[1]:
                continue
            nao_nulos = [(c, _valor(el, c)) for c in campos]
            nao_nulos = [(c, v) for c, v in nao_nulos if v != ZERO]
            if nao_nulos:
                onde = f" ({filtro[0]} {filtro[1]})" if filtro is not None else ""
                detalhe = "; ".join(f"{c} = {_fmt(v)}" for c, v in nao_nulos)
                falhas.append(_falha(ctx, el, _com_id(el.tag, el, f"{onde}: {detalhe}; devia ser 0.00.")))
        return falhas

    return verificar


# --- total_igual_total ------------------------------------------------------------------------------------------

LinhaTotal = tuple[str, str, str]  # (caminho dos elementos, campo da chave, valor da chave)


def total_igual_total(linha_a: LinhaTotal, linha_b: LinhaTotal, colunas: tuple[str, ...]) -> Verificador:
    """As duas linhas do resumo (escolhidas pela chave) têm o mesmo valor em cada uma das `colunas`."""

    def procurar(ctx: Contexto, linha: LinhaTotal) -> etree._Element | None:
        caminho, campo, valor = linha
        return next((e for e in ctx.arvore.getroot().findall(caminho) if _texto(e, campo) == valor), None)

    def verificar(ctx: Contexto) -> list[Falha]:
        la, lb = procurar(ctx, linha_a), procurar(ctx, linha_b)
        falhas: list[Falha] = []
        for linha, el in ((linha_a, la), (linha_b, lb)):
            if el is None:
                pai = ctx.arvore.getroot().find(linha[0].rsplit("/", 1)[0])
                local = pai if pai is not None else ctx.arvore.getroot()
                falhas.append(
                    Falha(
                        mensagem=f"Falta no resumo a linha de {linha[2]} ({linha[1]}).",
                        caminho=ctx.arvore.getpath(local),
                        linha=local.sourceline,
                    )
                )
        if la is None or lb is None:
            return falhas
        for coluna in colunas:
            va, vb = _valor(la, coluna), _valor(lb, coluna)
            if va != vb:
                falhas.append(
                    _falha(
                        ctx,
                        la,
                        f"{linha_a[2]} e {linha_b[2]}, coluna {coluna}: {linha_a[2]} = {_fmt(va)}; "
                        f"{linha_b[2]} = {_fmt(vb)}; diferença {_fmt(abs(va - vb))}.",
                    )
                )
        return falhas

    return verificar


# --- igualdade_de_somas -------------------------------------------------------------------------------------------


def igualdade_de_somas(
    caminho: str,
    esquerda: tuple[str, ...],
    direita: tuple[str, ...],
    rotulos: tuple[str, str],
    chave: tuple[str, ...] | None = None,
) -> Verificador:
    """Em cada elemento do `caminho`: Σ dos campos da `esquerda` = Σ dos campos da `direita`.

    Com `chave` (campos dos elementos), os elementos com os mesmos valores nesses campos somam-se e comparam-se as
    somas do grupo, não cada elemento (DPPI-001 e DPPI-002, "por Projeto e, dentro deste, por rubrica orçamental";
    leitura literal, pressuposto A-36). Com `chave` `None`, cada elemento por si.
    """

    def por_chave(ctx: Contexto) -> list[Falha]:
        falhas: list[Falha] = []
        elementos = ctx.arvore.getroot().findall(caminho)
        for valores, lista in _agrupar(elementos, chave).items():
            soma_e = sum((_valor(r, c) for r in lista for c in esquerda), ZERO)
            soma_d = sum((_valor(r, c) for r in lista for c in direita), ZERO)
            if soma_e == soma_d:
                continue
            falhas.append(
                Falha(
                    mensagem=(
                        f"Soma de {rotulos[0]} = {_fmt(soma_e)}; soma de {rotulos[1]} = {_fmt(soma_d)} por "
                        f"({_descricao_da_chave(chave, valores)}); diferença {_fmt(abs(soma_e - soma_d))}. "
                        f"Registos ({len(lista)}): {_lista_de_ids(lista)}."
                    ),
                    caminho=ctx.arvore.getpath(lista[0]),
                    linha=lista[0].sourceline,
                    id_registo=_ids(lista),
                )
            )
        return falhas

    def verificar(ctx: Contexto) -> list[Falha]:
        if chave is not None:
            return por_chave(ctx)
        falhas: list[Falha] = []
        for el in ctx.arvore.getroot().findall(caminho):
            soma_e = sum((_valor(el, c) for c in esquerda), ZERO)
            soma_d = sum((_valor(el, c) for c in direita), ZERO)
            if soma_e != soma_d:
                falhas.append(
                    _falha(
                        ctx,
                        el,
                        _com_id(
                            el.tag,
                            el,
                            f": {rotulos[0]} = {_fmt(soma_e)}; {rotulos[1]} = {_fmt(soma_d)}; "
                            f"diferença {_fmt(abs(soma_e - soma_d))}.",
                        ),
                    )
                )
        return falhas

    return verificar


# --- pertence_a_tabela ---------------------------------------------------------------------------------------------


def falhas_de_valores_fora(
    ctx: Contexto, achados: Iterable[tuple[str, str, etree._Element]], onde: str
) -> list[Falha]:
    """Uma falha por (campo, valor) fora da tabela, com o número de ocorrências e os IDs (até 60 carateres)."""
    grupos: dict[tuple[str, str], list[etree._Element]] = {}
    for campo, valor, el in achados:
        grupos.setdefault((campo, valor), []).append(el)
    falhas = []
    for (campo, valor), lista in grupos.items():
        ocorrencias = f" ({len(lista)} ocorrências)" if len(lista) > 1 else ""
        falhas.append(
            Falha(
                mensagem=f"{campo} «{valor}» não consta da tabela {onde}{ocorrencias}.",
                caminho=ctx.arvore.getpath(lista[0]),
                linha=lista[0].sourceline,
                id_registo=_ids(lista),
            )
        )
    return falhas


def pertence_a_tabela(tabela: str, caminho: str, campo: str, nivel: str = "rubricas") -> Verificador:
    """O `campo` de cada elemento do `caminho` consta da tabela fonte.

    `nivel`: `rubricas`, `agregadoras` ou `macros` (tabelas de rubricas), `pequena` (PlanosContas, TipoReceitaDespesa
    ou TiposContasCPLC) ou `plano` (os códigos do plano de contas central).
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        if nivel == "pequena":
            validos = valores_tabela_pequena(ctx.perfil, tabela)
        elif nivel == "plano":
            validos = set(plano_contas_central(ctx.perfil, tabela))
        else:
            t = tabela_rubricas(ctx.perfil, tabela)
            validos = set({"rubricas": t.rubricas, "agregadoras": t.agregadoras, "macros": t.macros}[nivel])
        achados = []
        for el in ctx.arvore.getroot().findall(caminho):
            valor = _texto(el, campo)
            if valor not in validos:
                achados.append((campo, valor, el))
        return falhas_de_valores_fora(ctx, achados, tabela)

    return verificar


# --- BA ------------------------------------------------------------------------------------------------------------

_SALDOS_BA = ("BA01", "BA02", "BA03", "BA04")
_REGISTOS_BA = "Registos/Registo"


def converter_conta(conta: str) -> str:
    """Notação das regras (`0154`, `818`, `2431`) -> notação do plano (`01.5.4`, `81.8`, `24.3.1`): os dois primeiros
    dígitos e depois um dígito por nível (A-29). Uma conta já com pontos mantém-se."""
    if "." in conta:
        return conta
    return ".".join([conta[:2], *conta[2:]]) if len(conta) > 2 else conta


def _e_conta(conta_local: str, conta: str) -> bool:
    """A conta é a própria `conta` ou uma subconta dela (`conta` + "." + …)."""
    return conta_local == conta or conta_local.startswith(conta + ".")


def _de_alguma_conta(conta_local: str, contas: tuple[str, ...]) -> bool:
    return any(_e_conta(conta_local, c) for c in contas)


def _detalhe(registo: etree._Element) -> dict[str, tuple[Decimal, Decimal]]:
    """`DetalheResumo` do registo: saldo (BA01..BA04) -> (débito, crédito)."""
    saida = {}
    for d in registo.findall("DetalheResumo"):
        saida[_texto(d, "SaldosEMovimentos")] = (_valor(d, "Debito"), _valor(d, "Credito"))
    faltam = [s for s in _SALDOS_BA if s not in saida]
    if faltam:
        raise ValueError(f"O registo do BA não tem os saldos {faltam}")
    return saida


def _saldo(registo: etree._Element, saldo: str) -> Decimal:
    """Débito − crédito do `saldo` (BA01..BA04) do registo."""
    debito, credito = _detalhe(registo)[saldo]
    return debito - credito


def ba_equilibrio_classe_0() -> Verificador:
    """BA-001: nos registos da classe 0, para cada saldo (BA01 a BA04), Σ débito = Σ crédito (A-30)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        registos = [r for r in raiz.findall(_REGISTOS_BA) if _texto(r, "ContaLocal").startswith("0")]
        detalhes = [_detalhe(r) for r in registos]
        local = raiz.find("Registos")
        falhas = []
        for saldo in _SALDOS_BA:
            debito = sum((d[saldo][0] for d in detalhes), ZERO)
            credito = sum((d[saldo][1] for d in detalhes), ZERO)
            if debito != credito:
                falhas.append(
                    Falha(
                        mensagem=(
                            f"Contas da classe 0, {saldo}: soma do débito = {_fmt(debito)}; soma do crédito = "
                            f"{_fmt(credito)}; diferença {_fmt(abs(debito - credito))} ({len(registos)} registos)."
                        ),
                        caminho=ctx.arvore.getpath(local) if local is not None else None,
                        linha=local.sourceline if local is not None else None,
                    )
                )
        return falhas

    return verificar


def ba_saldo_nulo(contas: tuple[str, ...], saldo: str = "BA04") -> Verificador:
    """BA-003, 008 e 023: Σ (débito − crédito) do `saldo` das `contas` (e subcontas) é 0.00 (A-29)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        registos = [
            r for r in ctx.arvore.getroot().findall(_REGISTOS_BA) if _de_alguma_conta(_texto(r, "ContaLocal"), contas)
        ]
        total = sum((_saldo(r, saldo) for r in registos), ZERO)
        if total == ZERO:
            return []
        return [
            Falha(
                mensagem=(
                    f"Conta {', '.join(contas)}, {saldo}: soma (débito − crédito) = {_fmt(total)}; "
                    f"devia ser 0.00 ({len(registos)} registos)."
                ),
                caminho=ctx.arvore.getpath(registos[0]),
                linha=registos[0].sourceline,
                id_registo=_ids(registos),
            )
        ]

    return verificar


def ba_tipo_economica(contas_e_tipos: tuple[tuple[str, str], ...]) -> Verificador:
    """BA-011, 013 e 014: os registos das contas (e subcontas) têm o `TipoEconomica` indicado (A-32)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas = []
        for r in ctx.arvore.getroot().findall(_REGISTOS_BA):
            conta = _texto(r, "ContaLocal")
            for c, tipo in contas_e_tipos:
                if _e_conta(conta, c):
                    atual = _texto(r, "TipoEconomica")
                    if atual != tipo:
                        falhas.append(
                            _falha(
                                ctx,
                                r,
                                _com_id(
                                    "Registo",
                                    r,
                                    f" (conta {conta}): TipoEconomica = «{atual}»; as contas {c} só admitem «{tipo}».",
                                ),
                            )
                        )
                    break
        return falhas

    return verificar


def _preenchido(texto: str) -> bool:
    """Código preenchido = não vazio e não só zeros."""
    t = texto.strip()
    return bool(t) and set(t) != {"0"}


def ba_campos_preenchidos_classe_0(campos: tuple[str, ...]) -> Verificador:
    """BA-010 (parte local): nos registos da classe 0, os `campos` não estão vazios (A-31)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas = []
        for r in ctx.arvore.getroot().findall(_REGISTOS_BA):
            conta = _texto(r, "ContaLocal")
            if not conta.startswith("0"):
                continue
            vazios = [c for c in campos if not _texto(r, c)]
            if vazios:
                falhas.append(
                    _falha(
                        ctx,
                        r,
                        _com_id(
                            "Registo",
                            r,
                            f" (conta {conta}): campos por preencher: {', '.join(vazios)} "
                            "(quando não aplicável, preenchem-se com zeros).",
                        ),
                    )
                )
        return falhas

    return verificar


def ba_pelo_menos_um_registo() -> Verificador:
    """BA-012: o ficheiro tem pelo menos um `Registo` (o XSD já o exige)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        if raiz.findall(_REGISTOS_BA):
            return []
        local = raiz.find("Registos")
        local = local if local is not None else raiz
        return [
            Falha(
                mensagem="O ficheiro BA não tem nenhum registo.",
                caminho=ctx.arvore.getpath(local),
                linha=local.sourceline,
            )
        ]

    return verificar


def ba_saldo_final_coerente() -> Verificador:
    """BA-021: por `ContaLocal` (registos somados), Σ (débito − crédito) do saldo final (BA04) = o dos movimentos
    acumulados (BA03) (A-33)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        por_conta: dict[str, list[etree._Element]] = {}
        for r in ctx.arvore.getroot().findall(_REGISTOS_BA):
            por_conta.setdefault(_texto(r, "ContaLocal"), []).append(r)
        falhas = []
        for conta, lista in por_conta.items():
            final = sum((_saldo(r, "BA04") for r in lista), ZERO)
            acumulado = sum((_saldo(r, "BA03") for r in lista), ZERO)
            if final != acumulado:
                falhas.append(
                    Falha(
                        mensagem=(
                            f"Conta local {conta}: saldo final (BA04, débito − crédito) = {_fmt(final)}; "
                            f"movimentos acumulados (BA03, débito − crédito) = {_fmt(acumulado)}; "
                            f"diferença {_fmt(abs(final - acumulado))}. Registos ({len(lista)}): {_lista_de_ids(lista)}."
                        ),
                        caminho=ctx.arvore.getpath(lista[0]),
                        linha=lista[0].sourceline,
                        id_registo=_ids(lista),
                    )
                )
        return falhas

    return verificar


# --- Projeto e Atividade (BA-017, BA-022, DODES-037) ---------------------------------------------------------------


def projeto_e_atividade_nao_ambos(registos: str, so_classe_0: bool = False) -> Verificador:
    """`Projeto` e `Atividade` não estão ambos preenchidos (não vazios e não só zeros)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas = []
        for r in ctx.arvore.getroot().findall(registos):
            if so_classe_0 and not _texto(r, "ContaLocal").startswith("0"):
                continue
            if _preenchido(_texto(r, "Projeto")) and _preenchido(_texto(r, "Atividade")):
                falhas.append(
                    _falha(
                        ctx,
                        r,
                        _com_id(
                            "Registo",
                            r,
                            f": Projeto «{_texto(r, 'Projeto')}» e Atividade «{_texto(r, 'Atividade')}» estão "
                            "preenchidos em simultâneo (um deles deve ficar a zeros).",
                        ),
                    )
                )
        return falhas

    return verificar


def projeto_ou_atividade_pelo_tipo_de_orcamento(
    registos: str,
    conta: str | None = None,
    futuros: tuple[str, ...] = (),
    outros: tuple[str, ...] = (),
) -> Verificador:
    """`TipoOrcamento` `E` -> `Atividade` preenchida; `I` -> `Projeto` preenchido (`NA` não se verifica).

    `conta`: só os registos dessa conta (e subcontas). `futuros` e `outros`: se dados, não se verificam os registos
    cujos valores diferentes de zero estão só nos campos `futuros` (nenhum nos `outros`, e algum nos `futuros`).
    """

    def so_nos_futuros(r: etree._Element) -> bool:
        if not futuros:
            return False
        if any(_valor(r, c) != ZERO for c in outros):
            return False
        return any(_valor(r, c) != ZERO for c in futuros)

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas = []
        for r in ctx.arvore.getroot().findall(registos):
            if conta is not None and not _e_conta(_texto(r, "ContaLocal"), conta):
                continue
            tipo = _texto(r, "TipoOrcamento")
            if tipo not in ("E", "I") or so_nos_futuros(r):
                continue
            campo = "Atividade" if tipo == "E" else "Projeto"
            if not _preenchido(_texto(r, campo)):
                falhas.append(
                    _falha(
                        ctx,
                        r,
                        _com_id(
                            "Registo",
                            r,
                            f": TipoOrcamento {tipo} exige o campo {campo} preenchido (está «{_texto(r, campo)}»).",
                        ),
                    )
                )
        return falhas

    return verificar


# =================================================================================================================
# Famílias do lote 2b (AI, AFT, PI e CPLC; F2_plano 7.2)
# =================================================================================================================

# (rótulo do quadro, caminho dos elementos do quadro de origem, caminho dos elementos do quadro principal,
#  campo da chave, coluna de origem, coluna do quadro principal)
ParDeColunas = tuple[str, str, str, str, str, str]


def coluna_igual_coluna(pares: tuple[ParDeColunas, ...]) -> Verificador:
    """Em cada linha (a chave), a coluna do quadro de origem = a coluna do quadro principal (AI-002/003, AFT-002/003,
    PI-002/003: a coluna do total dos quadros de adições e de diminuições = `Adicoes`/`Diminuicoes` do principal).

    Para cada par: os elementos dos dois caminhos agrupam-se pelo valor do campo da chave (com `strip`; as linhas
    repetidas somam-se) e compara-se a soma da coluna de cada lado. Uma linha que só existe de um lado conta `0.00`
    no outro e a mensagem di-lo, como em `resumo_igual_registos`.
    """

    def somar(
        elementos: list[etree._Element], chave: str, coluna: str
    ) -> dict[str, tuple[Decimal, list[etree._Element]]]:
        saida: dict[str, tuple[Decimal, list[etree._Element]]] = {}
        for el in elementos:
            k = _texto(el, chave)
            soma, lista = saida.get(k, (ZERO, []))
            saida[k] = (soma + _valor(el, coluna), [*lista, el])
        return saida

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        falhas: list[Falha] = []
        for rotulo, caminho_origem, caminho_principal, chave, col_origem, col_principal in pares:
            origem = somar(raiz.findall(caminho_origem), chave, col_origem)
            principal = somar(raiz.findall(caminho_principal), chave, col_principal)
            for k in [*origem, *(k for k in principal if k not in origem)]:
                valor_o, lista_o = origem.get(k, (ZERO, []))
                valor_p, lista_p = principal.get(k, (ZERO, []))
                if valor_o == valor_p:
                    continue
                em_falta = ""
                if not lista_o:
                    em_falta = f" Não há linha no quadro de origem (conta 0.00); linha do quadro principal: {_lista_de_ids(lista_p)}."
                elif not lista_p:
                    em_falta = f" Não há linha no quadro principal (conta 0.00); linha do quadro de origem: {_lista_de_ids(lista_o)}."
                local = (lista_o or lista_p)[0]
                falhas.append(
                    Falha(
                        mensagem=(
                            f"{rotulo}, {chave} = {k}: {col_origem} = {_fmt(valor_o)}; {col_principal} do quadro "
                            f"principal = {_fmt(valor_p)}; diferença {_fmt(abs(valor_o - valor_p))}.{em_falta}"
                        ),
                        caminho=ctx.arvore.getpath(local),
                        linha=local.sourceline,
                        id_registo=_ids(lista_o + lista_p),
                    )
                )
        return falhas

    return verificar


def pelo_menos_um_elemento(caminho: str, descricao: str) -> Verificador:
    """Há pelo menos um elemento no `caminho` (CPLC-001; o XSD já o exige, por isso o nível 3 só falha se for chamado
    diretamente sobre uma árvore que não passou o nível 2)."""

    def verificar(ctx: Contexto) -> list[Falha]:
        raiz = ctx.arvore.getroot()
        if raiz.findall(caminho):
            return []
        return [
            Falha(
                mensagem=f"O ficheiro não tem nenhum elemento {descricao}.",
                caminho=ctx.arvore.getpath(raiz),
                linha=raiz.sourceline,
            )
        ]

    return verificar


def comprimento_do_texto(caminho: str, campo: str, maximo: int) -> Verificador:
    """O texto do filho `campo` de cada elemento do `caminho` tem no máximo `maximo` carateres (CPLC-006).

    Conta os carateres do valor como está no ficheiro: o campo é `xs:string`, que conserva os espaços (XML Schema 1.0,
    parte 2, 3.2.1 e 4.3.6). Só o máximo: o texto da CPLC-006 não fixa mínimo (A-37; E-105).
    """

    def verificar(ctx: Contexto) -> list[Falha]:
        falhas = []
        for el in ctx.arvore.getroot().findall(caminho):
            filho = el.find(campo)
            if filho is None:
                raise ValueError(f"O elemento {el.tag} não tem o campo obrigatório {campo}")
            n = len(filho.text or "")
            if n > maximo:
                falhas.append(
                    _falha(ctx, el, _com_id(el.tag, el, f": {campo} com {n} carateres; o máximo é {maximo}."))
                )
        return falhas

    return verificar


def valores_unicos(caminho: str, campo: str) -> Verificador:
    """O `campo` de cada elemento do `caminho` não se repete em todo o ficheiro (CPLC-011). Uma falha por valor
    repetido, com o número de ocorrências e os IDs."""

    def verificar(ctx: Contexto) -> list[Falha]:
        grupos: dict[str, list[etree._Element]] = {}
        for el in ctx.arvore.getroot().findall(caminho):
            grupos.setdefault(_texto(el, campo), []).append(el)
        return [
            Falha(
                mensagem=(
                    f"{campo} «{valor}» definida {len(lista)} vezes (só pode estar definida uma vez). "
                    f"Registos: {_lista_de_ids(lista)}."
                ),
                caminho=ctx.arvore.getpath(lista[0]),
                linha=lista[0].sourceline,
                id_registo=_ids(lista),
            )
            for valor, lista in grupos.items()
            if len(lista) > 1
        ]

    return verificar


def cplc_conta_local_sob_a_central(tabela_tipos: str, tabela_plano: str, tipo_movimento: str = "M") -> Verificador:
    """CPLC-008: (1) cada `ContaLocal` é igual à `ContaCentral` do elemento pai ou começa por ela seguida de «.»;
    (2) uma conta local de movimento (`TipoConta` = `tipo_movimento`) só está debaixo de uma conta central de
    movimento (`M`) no plano de contas central `tabela_plano`. `tabela_tipos`: `TiposContasCPLC` (tem de conter
    `tipo_movimento`, senão é erro da aplicação). Uma conta local de movimento debaixo de uma conta central que não
    consta do plano também falha aqui: não é conta central de movimento (PRESSUPOSTO A-38, D-68; E-107). A falta da
    conta central no plano é, além disso, a CPLC-009."""

    def verificar(ctx: Contexto) -> list[Falha]:
        if tipo_movimento not in valores_tabela_pequena(ctx.perfil, tabela_tipos):
            raise ValueError(f"O tipo de conta {tipo_movimento} não está na tabela {tabela_tipos}")
        plano = plano_contas_central(ctx.perfil, tabela_plano)
        falhas: list[Falha] = []
        for central in ctx.arvore.getroot().findall("ContasCentrais/ContaCentral"):
            conta_central = _texto(central, "ContaCentral")
            for local in central.findall("ContasLocais/ContaLocal"):
                conta_local = _texto(local, "ContaLocal")
                if not _e_conta(conta_local, conta_central):
                    falhas.append(
                        _falha(
                            ctx,
                            local,
                            _com_id(
                                "ContaLocal",
                                local,
                                f": a conta local «{conta_local}» não é a conta central «{conta_central}» do seu pai "
                                f"nem começa por «{conta_central}.».",
                            ),
                        )
                    )
                tipo_central = plano.get(conta_central)
                if _texto(local, "TipoConta") == tipo_movimento and tipo_central != "M":
                    if tipo_central is None:
                        # PRESSUPOSTO A-38 (D-68; E-107): uma conta que não consta do plano não é conta central de movimento
                        texto = (
                            f": a conta local «{conta_local}» é de movimento ({tipo_movimento}) mas a conta central "
                            f"«{conta_central}» não consta do plano de contas central ({tabela_plano}), por isso não é "
                            "uma conta central de movimento; as contas locais de movimento só correspondem a contas "
                            "centrais de movimento."
                        )
                    else:
                        texto = (
                            f": a conta local «{conta_local}» é de movimento ({tipo_movimento}) mas a conta central "
                            f"«{conta_central}» é agregadora ({tipo_central}) no plano de contas central; "
                            "as contas locais de movimento só correspondem a contas centrais de movimento."
                        )
                    falhas.append(_falha(ctx, local, _com_id("ContaLocal", local, texto)))
        return falhas

    return verificar
