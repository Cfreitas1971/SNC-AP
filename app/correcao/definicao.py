"""Definição dos formulários de correção de um perfil (F4a-T1).

Os dados vivem em `app/normas/<perfil>/<Perfil.formularios>`, mantidos à mão: a ordem das linhas do layout, as colunas
e as fórmulas, a classificação económica e as regras em tempo real. O carregador valida tudo ao carregar, com
`ValueError` que diz o formulário e o elemento. Nada aqui conhece um perfil, um ano ou um tipo de ficheiro em
concreto: o que muda entre perfis vem do ficheiro de dados.

Cada formulário classifica as suas células em três conjuntos (F4a-T14, F4a-T15): editáveis (têm campo), calculadas
(têm fórmula e pelo menos um termo editável ou calculado) e só de leitura (o valor fica o do ficheiro de partida).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import yaml

from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import TIPOS, Perfil
from app.normas.tabelas import TabelaRubricas, tabela_rubricas


REGISTOS = "registos"
AGREGADORAS = "agregadoras"
MACROS = "macros"

# o bloco onde está o termo de uma fórmula da tabela
BLOCO_DO_TIPO = {"Rubrica": REGISTOS, "RubricaAgregadora": AGREGADORAS, "MacroRubrica": MACROS}

Celula = tuple[str, str, str]  # (bloco, código, id da coluna)


@dataclass(frozen=True)
class Coluna:
    id: str  # "A", "1", … (a letra do layout, sem parênteses)
    titulo: str
    grupo: str | None
    registo: str  # elemento no bloco dos registos
    resumo: str  # elemento nos blocos dos resumos
    formula: tuple[tuple[int, str], ...] | None  # ((+1, "A"), (+1, "1"), …); None = editável

    @property
    def editavel(self) -> bool:
        return self.formula is None


@dataclass(frozen=True)
class Linha:
    tipo: str  # "macro" | "agregadora" | "rubrica" | "agregadora_rubrica" | "rubrica_repetida" | "titulo" | "soma"
    macro: str | None = None
    agregadora: str | None = None
    rubrica: str | None = None
    texto: str | None = None  # só no título
    classificacao: str | None = None


@dataclass(frozen=True)
class Bloco:
    caminho: str  # relativo à raiz do ficheiro; o último segmento é o elemento repetido
    chave: str  # elemento que traz o código da linha
    rubricas: tuple[str, ...] | None = None  # só no espelho (F4a-T17): as rubricas que o bloco repete


@dataclass(frozen=True)
class Formulario:
    tipo: str
    tabela: str
    layout: str
    registos: Bloco
    agregadoras: Bloco
    macros: Bloco | None
    colunas: tuple[Coluna, ...]
    linhas: tuple[Linha, ...]
    regras_tempo_real: tuple[str, ...]
    regras_cruzadas: tuple[str, ...]
    editaveis: tuple[Celula, ...]  # pela ordem do layout (F4a-T14)
    calculadas: tuple[Celula, ...]  # F4a-T15
    so_leitura: tuple[Celula, ...]  # F4a-T15
    espelho: Bloco | None = None  # F4a-T17
    aprovacao: str | None = None  # F4a-T19

    def coluna(self, id_: str) -> Coluna:
        return next(c for c in self.colunas if c.id == id_)

    def blocos(self) -> list[tuple[str, Bloco]]:
        """Os blocos de linhas do ficheiro, por nome (`registos`, `agregadoras` e, se houver, `macros`)."""
        saida = [("registos", self.registos), ("agregadoras", self.agregadoras)]
        if self.macros is not None:
            saida.append(("macros", self.macros))
        return saida


_CHAVES_FORMULARIO = {
    "tabela", "layout", "blocos", "colunas", "linhas", "regras_tempo_real", "regras_cruzadas", "editaveis", "aprovacao",
}
_OBRIGATORIAS_FORMULARIO = {"tabela", "layout", "blocos", "colunas", "linhas"}
_CHAVES_BLOCOS = {"registos", "agregadoras", "macros", "espelho"}
_CHAVES_EDITAVEIS = {"bloco", "linhas", "colunas"}
_BLOCOS_EDITAVEIS = (REGISTOS, AGREGADORAS)
_CHAVES_COLUNA = {"id", "titulo", "grupo", "registo", "resumo", "formula"}
_OBRIGATORIAS_COLUNA = {"id", "titulo", "registo", "resumo"}
_CHAVES_LINHA = {"macro", "agregadora", "rubrica", "titulo", "soma", "classificacao", "repete"}
# Conjunto das chaves de identidade da linha -> tipo
_FORMAS_LINHA = {
    frozenset({"macro"}): "macro",
    frozenset({"agregadora"}): "agregadora",
    frozenset({"rubrica"}): "rubrica",
    frozenset({"rubrica", "repete"}): "rubrica_repetida",
    frozenset({"agregadora", "rubrica"}): "agregadora_rubrica",
    frozenset({"titulo"}): "titulo",
    frozenset({"soma"}): "soma",
}
_TERMO = re.compile(r"\[([^\[\]\s]+)\]")
_FORMULA = re.compile(r"\[[^\[\]\s]+\](?:\s*[+-]\s*\[[^\[\]\s]+\])*")


def _erro(tipo: str, texto: str) -> ValueError:
    return ValueError(f"Formulário {tipo}: {texto}")


def _chaves(onde: str, bruto: Any, permitidas: set[str], obrigatorias: set[str]) -> dict:
    if not isinstance(bruto, dict):
        raise ValueError(f"{onde}: tem de ser um mapa.")
    desconhecidas = set(bruto) - permitidas
    if desconhecidas:
        raise ValueError(f"{onde}: chaves desconhecidas {sorted(map(str, desconhecidas))}.")
    em_falta = obrigatorias - set(bruto)
    if em_falta:
        raise ValueError(f"{onde}: faltam as chaves {sorted(em_falta)}.")
    return bruto


def _texto(onde: str, valor: Any) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{onde}: tem de ser um texto não vazio.")
    return valor


def _bloco(tipo: str, nome: str, bruto: Any) -> Bloco:
    dados = _chaves(f"Formulário {tipo}, bloco {nome}", bruto, {"caminho", "chave"}, {"caminho", "chave"})
    return Bloco(
        caminho=_texto(f"Formulário {tipo}, bloco {nome}, caminho", dados["caminho"]),
        chave=_texto(f"Formulário {tipo}, bloco {nome}, chave", dados["chave"]),
    )


def _espelho(tipo: str, bruto: Any, tabela: TabelaRubricas) -> Bloco:
    """O bloco espelho (F4a-T17): rubricas que o ficheiro repete noutro bloco, só de leitura."""
    onde = f"Formulário {tipo}, bloco espelho"
    dados = _chaves(onde, bruto, {"caminho", "chave", "rubricas"}, {"caminho", "chave", "rubricas"})
    rubricas = dados["rubricas"]
    if not isinstance(rubricas, list) or not rubricas or not all(isinstance(r, str) and r.strip() for r in rubricas):
        raise _erro(tipo, "espelho: `rubricas` tem de ser uma lista não vazia de códigos.")
    for codigo in rubricas:
        if codigo not in tabela.rubricas:
            raise _erro(tipo, f"espelho: a rubrica {codigo} não existe na tabela {tabela.nome}.")
        if rubricas.count(codigo) > 1:
            raise _erro(tipo, f"espelho: a rubrica {codigo} aparece mais de uma vez.")
    return Bloco(
        caminho=_texto(f"{onde}, caminho", dados["caminho"]),
        chave=_texto(f"{onde}, chave", dados["chave"]),
        rubricas=tuple(rubricas),
    )


def _formula(tipo: str, coluna: str, texto: Any) -> tuple[tuple[int, str], ...]:
    if not isinstance(texto, str) or _FORMULA.fullmatch(texto.strip()) is None:
        raise _erro(tipo, f"coluna {coluna}: fórmula mal escrita ({texto!r}); a forma é «[X] + [Y] - [Z]».")
    termos = []
    sinal = 1
    for pedaco in re.split(r"(\[[^\[\]\s]+\])", texto.strip()):
        pedaco = pedaco.strip()
        if not pedaco:
            continue
        if pedaco in ("+", "-"):
            sinal = 1 if pedaco == "+" else -1
            continue
        termos.append((sinal, _TERMO.fullmatch(pedaco).group(1)))
        sinal = 1
    return tuple(termos)


def _colunas(tipo: str, bruto: Any) -> tuple[Coluna, ...]:
    if not isinstance(bruto, list) or not bruto:
        raise _erro(tipo, "`colunas` tem de ser uma lista não vazia.")
    colunas: list[Coluna] = []
    ids: set[str] = set()
    for item in bruto:
        dados = _chaves(f"Formulário {tipo}, coluna", item, _CHAVES_COLUNA, _OBRIGATORIAS_COLUNA)
        id_ = str(dados["id"])
        if id_ in ids:
            raise _erro(tipo, f"coluna {id_} repetida.")
        ids.add(id_)
        formula = _formula(tipo, id_, dados["formula"]) if "formula" in dados else None
        colunas.append(
            Coluna(
                id=id_,
                titulo=_texto(f"Formulário {tipo}, coluna {id_}, titulo", dados["titulo"]),
                grupo=_texto(f"Formulário {tipo}, coluna {id_}, grupo", dados["grupo"]) if "grupo" in dados else None,
                registo=_texto(f"Formulário {tipo}, coluna {id_}, registo", dados["registo"]),
                resumo=_texto(f"Formulário {tipo}, coluna {id_}, resumo", dados["resumo"]),
                formula=formula,
            )
        )
    # cada termo de uma fórmula: coluna existente e, se calculada, anterior na lista
    posicao = {c.id: i for i, c in enumerate(colunas)}
    for i, c in enumerate(colunas):
        for _, ref in c.formula or ():
            if ref not in posicao:
                raise _erro(tipo, f"coluna {c.id}: a fórmula usa [{ref}], que não existe.")
            if colunas[posicao[ref]].formula is not None and posicao[ref] >= i:
                raise _erro(
                    tipo, f"coluna {c.id}: a fórmula usa [{ref}], uma coluna calculada que não vem antes na lista."
                )
    return tuple(colunas)


def _linha(tipo: str, bruto: Any) -> Linha:
    dados = _chaves(f"Formulário {tipo}, linha", bruto, _CHAVES_LINHA, set())
    identidade = frozenset(dados) - {"classificacao"}
    forma = _FORMAS_LINHA.get(identidade)
    if forma is None:
        raise _erro(tipo, f"linha {dict(dados)}: não tem uma das formas admitidas.")
    if forma == "soma":
        if dados["soma"] is not True or "classificacao" in dados:
            raise _erro(tipo, "a linha da soma é só `{soma: true}`.")
    if forma == "rubrica_repetida" and dados["repete"] is not True:
        raise _erro(tipo, f"a linha repetida da rubrica {dados['rubrica']} é só `{{rubrica: X, repete: true}}`.")
    for chave in ("macro", "agregadora", "rubrica", "titulo", "classificacao"):
        if chave in dados:
            _texto(f"Formulário {tipo}, linha {dict(dados)}, {chave}", dados[chave])
    return Linha(
        tipo=forma,
        macro=dados.get("macro"),
        agregadora=dados.get("agregadora"),
        rubrica=dados.get("rubrica"),
        texto=dados.get("titulo"),
        classificacao=dados.get("classificacao"),
    )


def _verificar_linhas_com_tabela(
    tipo: str, linhas: tuple[Linha, ...], perfil: Perfil, nome_tabela: str, com_macros: bool
) -> None:
    tabela = tabela_rubricas(perfil, nome_tabela)
    # F4a-T16: sem o bloco `macros`, as macro rubricas da tabela não se leem nem se calculam
    if com_macros and not tabela.macros:
        raise _erro(tipo, f"o bloco `macros` existe, mas a tabela {nome_tabela} não tem macro rubricas.")
    if not com_macros and any(linha.tipo == "macro" for linha in linhas):
        raise _erro(tipo, "há linhas de macro rubrica, mas o formulário não tem o bloco `macros`.")
    esperadas = {
        "rubrica": list(tabela.rubricas),
        "agregadora": list(tabela.agregadoras),
        "macro": list(tabela.macros) if com_macros else [],
    }
    nas_linhas: dict[str, list[str]] = {"rubrica": [], "agregadora": [], "macro": []}
    for linha in linhas:
        if linha.tipo == "rubrica_repetida":
            continue
        for chave in ("rubrica", "agregadora", "macro"):
            codigo = getattr(linha, chave)
            if codigo is not None:
                nas_linhas[chave].append(codigo)
    for chave, rotulo in (("rubrica", "rubrica"), ("agregadora", "agregadora"), ("macro", "macro rubrica")):
        for codigo in nas_linhas[chave]:
            if codigo not in esperadas[chave]:
                raise _erro(tipo, f"a {rotulo} {codigo} das linhas não existe na tabela {nome_tabela}.")
            if nas_linhas[chave].count(codigo) > 1:
                raise _erro(tipo, f"a {rotulo} {codigo} aparece mais de uma vez nas linhas.")
        faltam = [c for c in esperadas[chave] if c not in nas_linhas[chave]]
        if faltam:
            raise _erro(tipo, f"faltam nas linhas as {rotulo}s da tabela {nome_tabela}: {', '.join(faltam)}.")
    repetidas = [linha.rubrica for linha in linhas if linha.tipo == "rubrica_repetida"]
    for codigo in repetidas:
        if codigo not in nas_linhas["rubrica"]:
            raise _erro(tipo, f"a linha repetida da rubrica {codigo} não tem a linha da própria rubrica, sem `repete`.")
        if repetidas.count(codigo) > 1:
            raise _erro(tipo, f"a rubrica {codigo} está repetida duas vezes (`repete`).")
    for linha in linhas:
        if linha.tipo == "agregadora_rubrica":
            elementos = tabela.agregadoras[linha.agregadora].elementos
            if not (len(elementos) == 1 and elementos[0].tipo == "Rubrica" and elementos[0].sinal == 1
                    and elementos[0].codigo == linha.rubrica):
                raise _erro(
                    tipo,
                    f"a linha {linha.agregadora} + {linha.rubrica} só se admite se a fórmula da agregadora na tabela "
                    f"for exatamente «+ {linha.rubrica}».",
                )


def _regras(
    tipo: str, perfil: Perfil, bruto: Any, quais: str, implementacao: str, cruzadas: bool = False
) -> tuple[str, ...]:
    if bruto is None:
        return ()
    if not isinstance(bruto, list) or not all(isinstance(c, str) for c in bruto):
        raise _erro(tipo, f"`{quais}` tem de ser uma lista de códigos.")
    if not bruto:
        return ()
    catalogo = carregar_catalogo(perfil)
    if catalogo is None:
        raise _erro(tipo, f"`{quais}` pede regras, mas o perfil {perfil.codigo} não tem catálogo.")
    for codigo in bruto:
        regra = catalogo.por_codigo.get(codigo)
        if regra is None:
            raise _erro(tipo, f"`{quais}`: a regra {codigo} não existe no catálogo do perfil {perfil.codigo}.")
        # F4a-T18: uma cruzada de outro ficheiro serve se esse ficheiro a declara cruzada com este
        if regra.ficheiro != tipo and not (cruzadas and regra.cruza_com == tipo):
            raise _erro(tipo, f"`{quais}`: a regra {codigo} é do ficheiro {regra.ficheiro}.")
        if regra.implementacao != implementacao:
            raise _erro(
                tipo,
                f"`{quais}`: a regra {codigo} tem implementação {regra.implementacao!r}; esperava-se {implementacao!r}.",
            )
    if len(set(bruto)) != len(bruto):
        raise _erro(tipo, f"`{quais}` tem códigos repetidos.")
    return tuple(bruto)


def ordem_do_layout(linhas: Sequence[Linha]) -> list[tuple[str, str]]:
    """Os (bloco, código) pela ordem das linhas do layout. Uma linha repetida (F4a-T17) não conta: a rubrica já
    aparece na linha própria."""
    ordem: list[tuple[str, str]] = []
    for linha in linhas:
        if linha.tipo == "rubrica_repetida":
            continue
        for bloco, codigo in ((REGISTOS, linha.rubrica), (AGREGADORAS, linha.agregadora), (MACROS, linha.macro)):
            if codigo is not None:
                ordem.append((bloco, codigo))
    return ordem


def _lista_de_textos(tipo: str, onde: str, valor: Any) -> list[str]:
    if not isinstance(valor, list) or not valor or not all(isinstance(v, str) and v.strip() for v in valor):
        raise _erro(tipo, f"editaveis: `{onde}` tem de ser uma lista não vazia de textos.")
    return valor


def _editaveis_declaradas(
    tipo: str, bruto: Any, colunas: tuple[Coluna, ...], tabela: TabelaRubricas, espelho: Bloco | None
) -> frozenset[Celula]:
    """As células editáveis escritas no ficheiro de dados (F4a-T14)."""
    if not isinstance(bruto, list) or not bruto:
        raise _erro(tipo, "`editaveis` tem de ser uma lista não vazia.")
    por_id = {c.id: c for c in colunas}
    celulas: set[Celula] = set()
    for item in bruto:
        dados = _chaves(f"Formulário {tipo}, editaveis", item, _CHAVES_EDITAVEIS, _CHAVES_EDITAVEIS)
        bloco = dados["bloco"]
        if bloco not in _BLOCOS_EDITAVEIS:
            raise _erro(tipo, f"editaveis: o bloco {bloco!r} é desconhecido (use {' ou '.join(_BLOCOS_EDITAVEIS)}).")
        codigos = _lista_de_textos(tipo, "linhas", dados["linhas"])
        ids = _lista_de_textos(tipo, "colunas", dados["colunas"])
        for id_ in ids:
            coluna = por_id.get(id_)
            if coluna is None:
                raise _erro(tipo, f"editaveis: a coluna {id_} não existe.")
            if coluna.formula is not None:
                raise _erro(tipo, f"editaveis: a coluna {id_} tem fórmula (é calculada), não pode ter células editáveis.")
        for codigo in codigos:
            if bloco == REGISTOS:
                if codigo not in tabela.rubricas:
                    raise _erro(tipo, f"editaveis: a rubrica {codigo} não existe na tabela {tabela.nome}.")
                if espelho is not None and codigo in (espelho.rubricas or ()):
                    raise _erro(
                        tipo,
                        f"editaveis: a rubrica {codigo} está também no bloco espelho; a escrita nos dois blocos não "
                        "está implementada.",
                    )
            else:
                agregadora = tabela.agregadoras.get(codigo)
                if agregadora is None:
                    raise _erro(tipo, f"editaveis: a agregadora {codigo} não existe na tabela {tabela.nome}.")
                if agregadora.elementos:
                    raise _erro(
                        tipo, f"editaveis: a agregadora {codigo} tem fórmula na tabela (é calculada), não é editável."
                    )
            for id_ in ids:
                celula = (bloco, codigo, id_)
                if celula in celulas:
                    raise _erro(tipo, f"editaveis: a célula {bloco}/{codigo}/{id_} está repetida.")
                celulas.add(celula)
    return frozenset(celulas)


def _classificar(
    tipo: str, colunas: tuple[Coluna, ...], linhas: tuple[Linha, ...], tabela: TabelaRubricas, com_macros: bool,
    declaradas: frozenset[Celula] | None,
) -> tuple[tuple[Celula, ...], tuple[Celula, ...], tuple[Celula, ...]]:
    """Editáveis, calculadas e só de leitura, pela ordem do layout (F4a-T15). Uma célula é calculada se tem fórmula
    (de coluna, num registo; da tabela, numa agregadora ou macro) e pelo menos um termo dela é editável ou calculado;
    as outras células não editáveis são só de leitura. Sem `declaradas`, as editáveis são as dos registos nas colunas
    sem fórmula."""
    por_id = {c.id: c for c in colunas}
    estados: dict[Celula, str] = {}

    def estado(celula: Celula) -> str:  # "E" editável | "C" calculada | "L" só de leitura
        if celula not in estados:
            bloco, codigo, id_ = celula
            coluna = por_id[id_]
            if declaradas is not None:
                editavel = celula in declaradas
            else:
                editavel = bloco == REGISTOS and coluna.formula is None
            if editavel:
                resultado = "E"
            else:
                if bloco == REGISTOS:
                    termos = [(REGISTOS, codigo, ref) for _, ref in coluna.formula or ()]
                else:
                    agregado = (tabela.agregadoras if bloco == AGREGADORAS else tabela.macros)[codigo]
                    termos = [(BLOCO_DO_TIPO[e.tipo], e.codigo, id_) for e in agregado.elementos]
                    if not com_macros and any(t[0] == MACROS for t in termos):
                        raise _erro(tipo, f"a fórmula de {codigo} usa uma macro rubrica, mas não há bloco `macros`.")
                resultado = "C" if any(estado(t) != "L" for t in termos) else "L"
            estados[celula] = resultado
        return estados[celula]

    grupos: dict[str, list[Celula]] = {"E": [], "C": [], "L": []}
    for bloco, codigo in ordem_do_layout(linhas):
        for coluna in colunas:
            celula = (bloco, codigo, coluna.id)
            grupos[estado(celula)].append(celula)
    return tuple(grupos["E"]), tuple(grupos["C"]), tuple(grupos["L"])


def _formulario(tipo: str, bruto: Any, perfil: Perfil) -> Formulario:
    if tipo not in TIPOS:
        raise ValueError(f"Formulário {tipo}: não é um tipo de ficheiro conhecido.")
    dados = _chaves(f"Formulário {tipo}", bruto, _CHAVES_FORMULARIO, _OBRIGATORIAS_FORMULARIO)
    nome_tabela = _texto(f"Formulário {tipo}, tabela", dados["tabela"])
    if nome_tabela not in perfil.tabelas:
        raise _erro(tipo, f"a tabela {nome_tabela} não está na lista de tabelas do perfil {perfil.codigo}.")
    blocos = _chaves(f"Formulário {tipo}, blocos", dados["blocos"], _CHAVES_BLOCOS, {"registos", "agregadoras"})
    colunas = _colunas(tipo, dados["colunas"])
    if not isinstance(dados["linhas"], list) or not dados["linhas"]:
        raise _erro(tipo, "`linhas` tem de ser uma lista não vazia.")
    linhas = tuple(_linha(tipo, item) for item in dados["linhas"])
    com_macros = blocos.get("macros") is not None
    _verificar_linhas_com_tabela(tipo, linhas, perfil, nome_tabela, com_macros)
    tabela = tabela_rubricas(perfil, nome_tabela)
    espelho = _espelho(tipo, blocos["espelho"], tabela) if blocos.get("espelho") is not None else None
    declaradas = (
        _editaveis_declaradas(tipo, dados["editaveis"], colunas, tabela, espelho) if "editaveis" in dados else None
    )
    editaveis, calculadas, so_leitura = _classificar(tipo, colunas, linhas, tabela, com_macros, declaradas)
    return Formulario(
        tipo=tipo,
        tabela=nome_tabela,
        layout=_texto(f"Formulário {tipo}, layout", dados["layout"]),
        registos=_bloco(tipo, "registos", blocos["registos"]),
        agregadoras=_bloco(tipo, "agregadoras", blocos["agregadoras"]),
        macros=_bloco(tipo, "macros", blocos["macros"]) if com_macros else None,
        colunas=colunas,
        linhas=linhas,
        regras_tempo_real=_regras(tipo, perfil, dados.get("regras_tempo_real"), "regras_tempo_real", "nivel_3"),
        regras_cruzadas=_regras(tipo, perfil, dados.get("regras_cruzadas"), "regras_cruzadas", "nao", cruzadas=True),
        editaveis=editaveis,
        calculadas=calculadas,
        so_leitura=so_leitura,
        espelho=espelho,
        aprovacao=_texto(f"Formulário {tipo}, aprovacao", dados["aprovacao"]) if "aprovacao" in dados else None,
    )


def carregar_formularios_de_bytes(perfil: Perfil, dados: bytes) -> Mapping[str, Formulario]:
    """Valida e constrói os formulários a partir dos bytes de um YAML (usado também pelos testes)."""
    bruto = yaml.safe_load(dados)
    if not isinstance(bruto, dict) or set(bruto) != {"formularios"} or not isinstance(bruto["formularios"], dict):
        raise ValueError("Formulários: o ficheiro tem de ter uma só chave, `formularios`, com um mapa por tipo.")
    return {tipo: _formulario(str(tipo), item, perfil) for tipo, item in bruto["formularios"].items()}


_CACHE: dict[str, Mapping[str, Formulario]] = {}


def carregar_formularios(perfil: Perfil) -> Mapping[str, Formulario] | None:
    """Os formulários do perfil, em cache; `None` se o perfil não tiver ficheiro de formulários."""
    if perfil.formularios is None:
        return None
    if perfil.codigo not in _CACHE:
        _CACHE[perfil.codigo] = carregar_formularios_de_bytes(perfil, (perfil.pasta / perfil.formularios).read_bytes())
    return _CACHE[perfil.codigo]
