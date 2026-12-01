"""Tabelas fonte (T2.1; DT-12): rubricas (macros, agregadoras, fórmulas), plano de contas central, períodos e
as tabelas pequenas de valores admitidos.

Lê as cópias de `app/normas/<perfil>/tabelas/`, sem alterações. Um `Sinal`, um `Tipo` ou um valor que não seja
dos admitidos levanta `ValueError`: nunca se assume um valor. `RelacaoContasRubricas` fica para a Fase 7.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from lxml import etree

from app.normas.perfis import Perfil

_TIPOS_ELEMENTO = ("Rubrica", "RubricaAgregadora", "MacroRubrica")


@dataclass(frozen=True)
class Elemento:
    """Um termo da fórmula de um agregado (`Funcao/Elemento`)."""

    tipo: str  # "Rubrica" | "RubricaAgregadora" | "MacroRubrica"
    sinal: int  # +1 | -1 (o texto vem " + " / " - ", com espaços)
    codigo: str


@dataclass(frozen=True)
class Agregado:
    """Uma `MacroRubrica` ou uma `RubricaAgregadora` da tabela."""

    codigo: str
    designacao: str
    obrigatorio: bool
    resumo_da_funcao: str
    elementos: tuple[Elemento, ...]


@dataclass(frozen=True)
class TabelaRubricas:
    nome: str
    macros: Mapping[str, Agregado]
    agregadoras: Mapping[str, Agregado]
    rubricas: Mapping[str, tuple[str, bool]]  # código -> (designação, obrigatório), pela ordem do ficheiro


_CACHE: dict[tuple[str, str], TabelaRubricas] = {}


def _texto(no: etree._Element, filho: str) -> str:
    return (no.findtext(filho) or "").strip()


def _obrigatorio(texto: str, onde: str) -> bool:
    valor = texto.strip().lower()
    if valor not in ("true", "false"):
        raise ValueError(f"Valor de `Obrigatorio` desconhecido ({texto!r}) em {onde}.")
    return valor == "true"


def _elemento(no: etree._Element, onde: str) -> Elemento:
    tipo = _texto(no, "Tipo")
    if tipo not in _TIPOS_ELEMENTO:
        raise ValueError(f"Tipo de elemento desconhecido ({tipo!r}) em {onde}.")
    sinal_texto = _texto(no, "Sinal")
    if sinal_texto not in ("+", "-"):
        raise ValueError(f"Sinal desconhecido ({sinal_texto!r}) em {onde}.")
    return Elemento(tipo=tipo, sinal=1 if sinal_texto == "+" else -1, codigo=_texto(no, "Codigo"))


def _agregado(no: etree._Element, nome: str) -> Agregado:
    codigo = _texto(no, "Codigo")
    onde = f"{nome}, {codigo}"
    funcao = no.find("Funcao")
    elementos = tuple(_elemento(e, onde) for e in funcao.findall("Elemento")) if funcao is not None else ()
    return Agregado(
        codigo=codigo,
        designacao=_texto(no, "Designacao"),
        obrigatorio=_obrigatorio(_texto(no, "Obrigatorio"), onde),
        resumo_da_funcao=_texto(no, "ResumoDaFuncao"),
        elementos=elementos,
    )


def _ler(perfil: Perfil, nome: str) -> TabelaRubricas:
    caminho = perfil.pasta_tabelas / nome
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    raiz = etree.fromstring(caminho.read_bytes(), parser)  # o BOM, se houver, fica com o lxml
    macros = {
        a.codigo: a
        for a in (_agregado(n, nome) for n in raiz.findall("MacroRubricas/MacroRubrica"))
    }
    agregadoras = {
        a.codigo: a
        for a in (_agregado(n, nome) for n in raiz.findall("RubricasAgregadoras/RubricaAgregadora"))
    }
    rubricas: dict[str, tuple[str, bool]] = {}
    for no in raiz.findall("Rubricas/Rubrica"):
        codigo = _texto(no, "Rubrica")
        rubricas[codigo] = (_texto(no, "Designacao"), _obrigatorio(_texto(no, "Obrigatorio"), f"{nome}, {codigo}"))
    return TabelaRubricas(nome=nome, macros=macros, agregadoras=agregadoras, rubricas=rubricas)


def tabela_rubricas(perfil: Perfil, nome: str) -> TabelaRubricas:
    """A tabela de rubricas `nome` do perfil, em cache por (perfil, nome)."""
    if nome not in perfil.tabelas:
        raise ValueError(f"A tabela {nome} não está na lista de tabelas do perfil {perfil.codigo}.")
    chave = (perfil.codigo, nome)
    if chave not in _CACHE:
        _CACHE[chave] = _ler(perfil, nome)
    return _CACHE[chave]


# --- plano de contas central, períodos e tabelas pequenas (lote 2a) --------------------------------------------

_CACHE_PEQUENAS: dict[tuple[str, str], frozenset[str]] = {}
_CACHE_PLANO: dict[tuple[str, str], Mapping[str, str]] = {}
_CACHE_PERIODOS: dict[str, tuple[tuple[str, str], ...]] = {}

# nome da tabela (parte) -> caminho dos valores, relativo à raiz do ficheiro
_TABELAS_PEQUENAS = {
    "PlanosContas": "PlanoContasLocais/PlanoContasLocal",
    "TipoReceitaDespesa": "TiposReceitaDespesa/TiposReceitaDespesa",
    "TiposContasCPLC": "TiposConta/TipoConta",  # o ficheiro tem texto solto ("- ") entre elementos (L5 2.6)
}


def _raiz(perfil: Perfil, nome: str) -> etree._Element:
    if nome not in perfil.tabelas:
        raise ValueError(f"A tabela {nome} não está na lista de tabelas do perfil {perfil.codigo}.")
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    return etree.fromstring((perfil.pasta_tabelas / nome).read_bytes(), parser)  # o BOM, se houver, fica com o lxml


def valores_tabela_pequena(perfil: Perfil, nome: str) -> frozenset[str]:
    """Os valores admitidos de `PlanosContas`, `TipoReceitaDespesa` ou `TiposContasCPLC` (texto com `strip`)."""
    caminho = next((c for parte, c in _TABELAS_PEQUENAS.items() if parte in nome), None)
    if caminho is None:
        raise ValueError(f"A tabela {nome} não é uma das tabelas pequenas conhecidas ({sorted(_TABELAS_PEQUENAS)}).")
    chave = (perfil.codigo, nome)
    if chave not in _CACHE_PEQUENAS:
        valores = frozenset((e.text or "").strip() for e in _raiz(perfil, nome).findall(caminho))
        if not valores or "" in valores:
            raise ValueError(f"A tabela {nome} não tem valores utilizáveis em {caminho}.")
        _CACHE_PEQUENAS[chave] = valores
    return _CACHE_PEQUENAS[chave]


def plano_contas_central(perfil: Perfil, nome: str) -> Mapping[str, str]:
    """O plano de contas central `nome` do perfil: código da conta -> `A` (agregadora) ou `M` (movimento), pela ordem
    do ficheiro. É o único leitor desta tabela (E-103)."""
    chave = (perfil.codigo, nome)
    if chave not in _CACHE_PLANO:
        plano: dict[str, str] = {}
        for no in _raiz(perfil, nome).findall("Registo"):
            conta = _texto(no, "CodConta")
            tipo = _texto(no, "Tipo")
            if not conta or tipo not in ("A", "M"):
                raise ValueError(f"Registo inválido no plano de contas central: conta {conta!r}, tipo {tipo!r}.")
            if conta in plano:
                raise ValueError(f"Conta repetida no plano de contas central: {conta}.")
            plano[conta] = tipo
        _CACHE_PLANO[chave] = plano
    return _CACHE_PLANO[chave]


def tabela_periodos(perfil: Perfil) -> tuple[tuple[str, str], ...]:
    """A tabela de períodos do perfil: pares (período de 3 dígitos, periodicidade), pela ordem do ficheiro."""
    if perfil.codigo not in _CACHE_PERIODOS:
        pares = []
        for no in _raiz(perfil, perfil.tabela_periodo).findall("Periodos"):
            periodo, periodicidade = _texto(no, "Periodo"), _texto(no, "Periodicidade")
            if len(periodo) != 3 or not (periodo.isascii() and periodo.isdigit()) or not periodicidade:
                raise ValueError(f"Período inválido na tabela de períodos: {periodo!r}, {periodicidade!r}.")
            pares.append((periodo, periodicidade))
        _CACHE_PERIODOS[perfil.codigo] = tuple(pares)
    return _CACHE_PERIODOS[perfil.codigo]
