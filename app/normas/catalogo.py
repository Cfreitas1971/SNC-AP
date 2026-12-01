"""Catálogo das regras de validação de um perfil (T2.3, T2.4; F2-T2).

O catálogo diz o quê: código, texto, estado, tipo de mensagem, nível e implementação. Os parâmetros
técnicos de cada regra (caminhos, campos, tabela) ficam em Python, no registo de verificadores do perfil
(`app/validacao/regras/`). O carregador valida cada registo; um erro diz o código da regra.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Mapping

import yaml

from app.normas.perfis import TIPOS, Perfil

ESTADOS = ("ativa", "inativada", "eliminada", "desativada", "em_branco", "NA")
NIVEIS = ("XSD", "D", "X-BA", "X-ficheiro", "P", "EXT", "INF", "PROC")
IMPLEMENTACOES = ("nao", "nivel_1", "nivel_2", "nivel_3")
ESQUEMAS = ("fixo", "trimestral", "dois_primeiros_meses", "datado", "em_branco", "NA", "por_definir")
VALORES_TIPO = ("erro", "aviso")
LOTES = (1, 2, "E7", "fase7")

# Períodos do esquema "erro nos trimestrais, aviso nos outros meses" (notas 5, 7 e 10 do documento de 2026)
# e meses do esquema "aviso nos dois primeiros meses do ano" (nota 1; A-05).
PERIODOS_TRIMESTRAIS = frozenset({"003", "006", "009", "012", "014"})
PRIMEIROS_DOIS_MESES = frozenset({"001", "002"})

_OBRIGATORIAS = ("codigo", "ficheiro", "pagina", "resumo", "estado", "tipo_mensagem", "nivel", "implementacao")
_OPCIONAIS = (
    "codigo_original", "descricao", "descricao_transcrita", "estado_literal", "vigencia", "desativada_desde",
    "periodos", "nivel_secundario", "cruza_com", "tabela_fonte", "aplicabilidade", "lote",
    "parte_nao_verificada", "motivo", "notas", "asterisco", "nova_ou_alterada", "fonte_alteracao",
)

Data = tuple[int, str]  # (ano, período de 3 dígitos)


@dataclass(frozen=True)
class TipoMensagem:
    esquema: str
    valor: str | None  # só em "fixo"
    datas: tuple[tuple[Data, str], ...]  # só em "datado": ((desde, valor), ...)
    origem: str


@dataclass(frozen=True)
class Regra:
    codigo: str
    ficheiro: str  # tipo de ficheiro; "todos" nas VG
    pagina: int
    resumo: str
    descricao: str
    descricao_transcrita: bool
    estado: str
    estado_literal: str
    tipo_mensagem: TipoMensagem
    nivel: str
    implementacao: str
    codigo_original: str | None = None
    vigencia_desde: Data | None = None
    vigencia_origem: str | None = None
    desativada_desde: Data | None = None
    periodos: frozenset[str] | None = None  # None = todos
    nivel_secundario: str | None = None
    cruza_com: str | None = None
    tabela_fonte: tuple[str, ...] = ()
    aplicabilidade: str = "todas"
    lote: int | str | None = None
    parte_nao_verificada: str | None = None
    motivo: str | None = None
    notas: str = ""


@dataclass(frozen=True)
class Catalogo:
    perfil: str
    regras: tuple[Regra, ...]
    por_codigo: Mapping[str, Regra]
    sha256: str  # dos bytes do ficheiro carregado

    def do_ficheiro(self, tipo: str) -> list[Regra]:
        """As regras do tipo de ficheiro e as VG ("todos"), pela ordem do catálogo."""
        return [r for r in self.regras if r.ficheiro in (tipo, "todos")]


# --- carregamento -----------------------------------------------------------------------------


def _erro(codigo: str, texto: str) -> ValueError:
    return ValueError(f"Catálogo, regra {codigo}: {texto}")


def _data(codigo: str, valor: Any, campo: str) -> Data:
    if not isinstance(valor, dict) or set(valor) != {"ano", "periodo"}:
        raise _erro(codigo, f"{campo} tem de ser {{ano, periodo}}.")
    ano, periodo = valor["ano"], valor["periodo"]
    if not isinstance(ano, int) or isinstance(ano, bool):
        raise _erro(codigo, f"{campo}: o ano tem de ser um inteiro.")
    if not isinstance(periodo, str) or len(periodo) != 3 or not (periodo.isascii() and periodo.isdigit()):
        raise _erro(codigo, f"{campo}: o período tem de ser um texto de 3 dígitos (entre aspas no YAML).")
    return (ano, periodo)


def _tipo_mensagem(codigo: str, bruto: Any) -> TipoMensagem:
    if not isinstance(bruto, dict):
        raise _erro(codigo, "tipo_mensagem tem de ser um mapa.")
    desconhecidas = set(bruto) - {"esquema", "valor", "datas", "origem"}
    if desconhecidas:
        raise _erro(codigo, f"chave desconhecida em tipo_mensagem: {sorted(desconhecidas)}.")
    esquema = bruto.get("esquema")
    if esquema not in ESQUEMAS:
        raise _erro(codigo, f"esquema de tipo de mensagem inválido: {esquema!r}.")
    origem = bruto.get("origem")
    if not isinstance(origem, str) or not origem.strip():
        raise _erro(codigo, "tipo_mensagem sem origem.")
    valor = bruto.get("valor")
    datas: list[tuple[Data, str]] = []
    if esquema == "fixo":
        if valor not in VALORES_TIPO:
            raise _erro(codigo, "esquema `fixo` sem `valor` (erro ou aviso).")
    elif valor is not None:
        raise _erro(codigo, f"`valor` só se usa no esquema `fixo` (esquema: {esquema}).")
    if esquema == "datado":
        for item in bruto.get("datas") or []:
            if not isinstance(item, dict) or item.get("valor") not in VALORES_TIPO:
                raise _erro(codigo, "`datas` inválidas (cada item: {desde, valor}).")
            datas.append((_data(codigo, item.get("desde"), "datas.desde"), item["valor"]))
        if not datas:
            raise _erro(codigo, "esquema `datado` sem `datas`.")
        datas.sort(key=lambda d: d[0])
    elif bruto.get("datas"):
        raise _erro(codigo, "`datas` só se usa no esquema `datado`.")
    return TipoMensagem(esquema=esquema, valor=valor, datas=tuple(datas), origem=origem)


def _regra(bruto: Any, perfil: Perfil) -> Regra:
    if not isinstance(bruto, dict):
        raise ValueError("Catálogo: cada regra tem de ser um mapa.")
    codigo = bruto.get("codigo")
    if not isinstance(codigo, str) or not codigo:
        raise ValueError(f"Catálogo: regra sem código ({bruto!r}).")
    desconhecidas = set(bruto) - set(_OBRIGATORIAS) - set(_OPCIONAIS)
    if desconhecidas:
        raise _erro(codigo, f"chave desconhecida: {sorted(desconhecidas)}.")
    em_falta = [c for c in _OBRIGATORIAS if c not in bruto]
    if em_falta:
        raise _erro(codigo, f"faltam as chaves obrigatórias: {em_falta}.")
    if bruto["ficheiro"] not in TIPOS + ("todos",):
        raise _erro(codigo, f"ficheiro inválido: {bruto['ficheiro']!r}.")
    if not isinstance(bruto["pagina"], int) or isinstance(bruto["pagina"], bool):
        raise _erro(codigo, "pagina tem de ser um inteiro.")
    if bruto["estado"] not in ESTADOS:
        raise _erro(codigo, f"estado inválido: {bruto['estado']!r}.")
    if bruto["nivel"] not in NIVEIS:
        raise _erro(codigo, f"nível inválido: {bruto['nivel']!r}.")
    if bruto.get("nivel_secundario") is not None and bruto["nivel_secundario"] not in NIVEIS:
        raise _erro(codigo, f"nível secundário inválido: {bruto['nivel_secundario']!r}.")
    if bruto["implementacao"] not in IMPLEMENTACOES:
        raise _erro(codigo, f"implementação inválida: {bruto['implementacao']!r}.")
    lote = bruto.get("lote")
    if lote is not None and lote not in LOTES:
        raise _erro(codigo, f"lote inválido: {lote!r}.")
    tabela_bruta = bruto.get("tabela_fonte")
    if tabela_bruta is None:
        tabelas: tuple[str, ...] = ()
    elif isinstance(tabela_bruta, str):
        tabelas = (tabela_bruta,)
    elif isinstance(tabela_bruta, list) and tabela_bruta and all(isinstance(t, str) for t in tabela_bruta):
        tabelas = tuple(tabela_bruta)
        if len(set(tabelas)) != len(tabelas):
            raise _erro(codigo, f"tabela_fonte com nomes repetidos: {tabela_bruta!r}.")
    else:
        raise _erro(codigo, f"tabela_fonte tem de ser um nome ou uma lista não vazia de nomes: {tabela_bruta!r}.")
    for tabela in tabelas:
        if tabela not in perfil.tabelas:
            raise _erro(codigo, f"tabela_fonte {tabela!r} não está na lista de tabelas do perfil {perfil.codigo}.")

    periodos = bruto.get("periodos", "todos")
    if periodos == "todos":
        periodos_fs = None
    elif isinstance(periodos, list) and periodos and all(
        isinstance(p, str) and len(p) == 3 and p.isascii() and p.isdigit() for p in periodos
    ):
        periodos_fs = frozenset(periodos)
    else:
        raise _erro(codigo, "periodos tem de ser `todos` ou uma lista de períodos de 3 dígitos (entre aspas).")

    vigencia = bruto.get("vigencia")
    vigencia_desde = vigencia_origem = None
    if vigencia is not None:
        if not isinstance(vigencia, dict) or set(vigencia) - {"desde", "origem"} or "desde" not in vigencia:
            raise _erro(codigo, "vigencia tem de ser {desde, origem}.")
        vigencia_desde = _data(codigo, vigencia["desde"], "vigencia.desde")
        vigencia_origem = vigencia.get("origem")
    desativada = bruto.get("desativada_desde")
    desativada_desde = _data(codigo, desativada, "desativada_desde") if desativada is not None else None
    if bruto["estado"] == "desativada" and desativada_desde is None:
        raise _erro(codigo, "estado `desativada` sem `desativada_desde`.")

    regra = Regra(
        codigo=codigo,
        ficheiro=bruto["ficheiro"],
        pagina=bruto["pagina"],
        resumo=str(bruto["resumo"]),
        descricao=str(bruto.get("descricao") or ""),
        descricao_transcrita=bool(bruto.get("descricao_transcrita", False)),
        estado=bruto["estado"],
        estado_literal=str(bruto.get("estado_literal") or ""),
        tipo_mensagem=_tipo_mensagem(codigo, bruto["tipo_mensagem"]),
        nivel=bruto["nivel"],
        implementacao=bruto["implementacao"],
        codigo_original=bruto.get("codigo_original"),
        vigencia_desde=vigencia_desde,
        vigencia_origem=vigencia_origem,
        desativada_desde=desativada_desde,
        periodos=periodos_fs,
        nivel_secundario=bruto.get("nivel_secundario"),
        cruza_com=bruto.get("cruza_com"),
        tabela_fonte=tabelas,
        aplicabilidade=str(bruto.get("aplicabilidade") or "todas"),
        lote=lote,
        parte_nao_verificada=bruto.get("parte_nao_verificada"),
        motivo=bruto.get("motivo"),
        notas=str(bruto.get("notas") or ""),
    )
    if regra.implementacao == "nao" and motivo_nao_verificada(regra) is None:
        raise _erro(
            codigo, "`implementacao: nao` sem `motivo` e sem motivo por omissão (nível D sem `lote`, ou nível XSD)."
        )
    return regra


def carregar_catalogo_de_bytes(perfil: Perfil, dados: bytes) -> Catalogo:
    """Valida e constrói o catálogo a partir dos bytes de um YAML (usado também pelos testes)."""
    bruto = yaml.safe_load(dados)
    if not isinstance(bruto, dict) or set(bruto) != {"regras"} or not isinstance(bruto["regras"], list):
        raise ValueError("Catálogo: o ficheiro tem de ter uma só chave, `regras`, com uma lista.")
    regras = tuple(_regra(item, perfil) for item in bruto["regras"])
    por_codigo: dict[str, Regra] = {}
    for r in regras:
        if r.codigo in por_codigo:
            raise _erro(r.codigo, "código repetido.")
        por_codigo[r.codigo] = r
    return Catalogo(perfil=perfil.codigo, regras=regras, por_codigo=por_codigo, sha256=hashlib.sha256(dados).hexdigest())


_CACHE: dict[str, Catalogo] = {}


def carregar_catalogo(perfil: Perfil) -> Catalogo | None:
    """O catálogo do perfil, em cache; `None` se o perfil não tiver catálogo (NT2026 até E4)."""
    if perfil.catalogo is None:
        return None
    if perfil.codigo not in _CACHE:
        _CACHE[perfil.codigo] = carregar_catalogo_de_bytes(perfil, (perfil.pasta / perfil.catalogo).read_bytes())
    return _CACHE[perfil.codigo]


# --- consultas --------------------------------------------------------------------------------


def motivo_nao_verificada(regra: Regra) -> str | None:
    """O motivo de uma regra não implementada: o do registo ou o por omissão do nível (PLANO 5.4, linha 6)."""
    if regra.motivo:
        return regra.motivo
    if regra.nivel in ("X-BA", "X-ficheiro"):
        return "Regra cruzada com outro ficheiro: Fase 7"
    if regra.nivel == "P":
        return "Regra entre períodos: Fase 7"
    if regra.nivel == "EXT":
        return "Depende de dados que só o S3CP tem"
    if regra.nivel in ("PROC", "INF"):
        return "Regra processual ou informativa: não se verifica no conteúdo do ficheiro"
    if regra.nivel == "D" and regra.lote == 2:
        return "Ainda não implementada (prevista no lote 2)"
    if regra.nivel == "D" and regra.lote == "E7":
        return "Só nos períodos 13 e 14: fica para a etapa E7"
    return None


def aplica(regra: Regra, ano: int, periodo: str) -> tuple[bool, str | None]:
    """Se a regra se aplica aos dados de (ano, período) e, se não, porquê (PLANO 5.4, linhas 1 a 4)."""
    if regra.estado == "inativada":
        return False, "Regra inativada na norma"
    if regra.estado == "eliminada":
        return False, "Regra eliminada"
    atual = (ano, periodo)
    if regra.desativada_desde is not None and regra.desativada_desde <= atual:
        desde = regra.desativada_desde
        return False, f"Desativada a partir de {desde[0]}/{desde[1]}"
    if regra.vigencia_desde is not None and regra.vigencia_desde > atual:
        desde = regra.vigencia_desde
        origem = f" ({regra.vigencia_origem})" if regra.vigencia_origem else ""
        return False, f"Só se aplica a partir de {desde[0]}/{desde[1]}{origem}"
    if regra.periodos is not None and periodo not in regra.periodos:
        return False, f"Não se aplica ao período {periodo}"
    return True, None


def tipo_mensagem(regra: Regra, ano: int, periodo: str) -> str | None:
    """`erro` ou `aviso` para os dados de (ano, período); `None` se o tipo não está fixado (em branco, NA, por definir)."""
    tm = regra.tipo_mensagem
    if tm.esquema == "fixo":
        return tm.valor
    if tm.esquema == "trimestral":
        return "erro" if periodo in PERIODOS_TRIMESTRAIS else "aviso"
    if tm.esquema == "dois_primeiros_meses":
        return "aviso" if periodo in PRIMEIROS_DOIS_MESES else "erro"
    if tm.esquema == "datado":
        valor = None
        for desde, v in tm.datas:
            if desde <= (ano, periodo):
                valor = v
        return valor
    return None
