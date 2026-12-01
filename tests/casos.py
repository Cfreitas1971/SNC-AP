"""Apoio aos casos "passa" e "falha" de cada regra (PLANO 6.6)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from lxml import etree

from app.normas.catalogo import carregar_catalogo
from app.normas.perfis import PERFIS
from app.rececao.nomes import identificar
from app.validacao.niveis import RelatorioValidacao, validar
from app.validacao.ocorrencias import Ocorrencia
from construtores import nome_do_ficheiro

# As regras implementadas por lote (as do lote 1 e as da prioridade 2 do lote 2a); conferem com o catálogo.
LOTE_1 = (
    "DTAS-001", "DTAS-002", "DTAS-005", "DDORC-003", "DDORC-004", "DDORC-005", "DDORC-006", "DDORC-007",
    "DDORC-008", "DDORC-009", "DDORC-010", "DDORC-012", "BLC-060", "DR-027", "DAPL-002", "DFC-004",
    "BA-020", "DOREC-023", "DODES-036",
)
LOTE_2A = (
    "VG-002",
    "BA-001", "BA-003", "BA-008", "BA-010", "BA-011", "BA-012", "BA-013", "BA-014", "BA-017", "BA-021", "BA-022",
    "BA-023",
    "DOREC-001", "DOREC-002", "DOREC-003", "DOREC-004", "DOREC-005",
    "DODES-001", "DODES-002", "DODES-003", "DODES-004", "DODES-005", "DODES-006", "DODES-007", "DODES-008",
    "DODES-037",
    "BLC-001", "BLC-028", "BLC-044", "DR-001", "DR-025", "EC-003",
    "DPPI-001", "DPPI-002", "DPPI-003", "DPPI-006", "DPPI-007", "DPPI-008",
)

LOTE_2B = (
    "AI-002", "AI-003", "AI-005", "AFT-002", "AFT-003", "AFT-005", "PI-002", "PI-003", "PI-005",
    "CPLC-001", "CPLC-006", "CPLC-008", "CPLC-009", "CPLC-011",
)

XS = "{http://www.w3.org/2001/XMLSchema}"
NT2017 = PERFIS["NT2017"]


def filhos_xsd(tipo: str, nome: str) -> list[str]:
    """Os nomes dos filhos diretos do elemento `nome` no XSD de trabalho do NT2017 do tipo."""
    arvore = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo[tipo]))
    elementos = [e for e in arvore.getroot().iter(XS + "element") if e.get("name") == nome]
    assert elementos, (tipo, nome)
    return [f.get("name") for f in elementos[0].findall(f"{XS}complexType/{XS}sequence/{XS}element")]


def filhos_xsd_no_caminho(tipo: str, caminho: str) -> list[str]:
    """Os nomes dos filhos diretos do elemento que está em `caminho` (nomes de elementos separados por `/`, a partir da
    raiz do tipo) no XSD de trabalho do NT2017. Falha se algum nome do caminho não existir."""
    arvore = etree.parse(str(NT2017.pasta_xsd / NT2017.xsd_por_tipo[tipo]))
    atual = next(e for e in arvore.getroot().findall(f"{XS}element") if e.get("name") == tipo)
    for nome in [n for n in caminho.split("/") if n]:
        filhos = atual.findall(f"{XS}complexType/{XS}sequence/{XS}element")
        escolhido = [f for f in filhos if f.get("name") == nome]
        assert escolhido, f"{tipo}: o elemento {nome} não existe em {caminho}"
        atual = escolhido[0]
    return [f.get("name") for f in atual.findall(f"{XS}complexType/{XS}sequence/{XS}element")]


# O XSD verifica a VG-021 e a VG-022, mas o S3CP reporta os seus erros como VG-000 (DT-06).
CODIGO_DAS_OCORRENCIAS = {"VG-021": "VG-000", "VG-022": "VG-000"}


@dataclass(frozen=True)
class Caso:
    codigo: str
    esperado: str  # "passa" | "falha"
    # devolve o resultado da regra (ou None quando não há perfil) e as ocorrências de todos os níveis
    executar: Callable[[], tuple[str | None, list[Ocorrencia]]]
    descricao: str


def relatorio(dados: bytes, tipo: str, periodo: str = "001", periodicidade: str = "M", ano: int = 2026) -> RelatorioValidacao:
    return validar(dados, identificar(nome_do_ficheiro(tipo, periodo, periodicidade, ano)))


def resultado_de(r: RelatorioValidacao, codigo: str) -> str | None:
    if r.resultados_regras is None:
        return None
    return next((x.resultado for x in r.resultados_regras if x.codigo == codigo), None)


def correr(dados: bytes, tipo: str, codigo: str, periodo: str = "001", periodicidade: str = "M", ano: int = 2026):
    """Valida `dados` pelo `validar` completo e devolve (resultado da regra `codigo`, ocorrências)."""
    r = relatorio(dados, tipo, periodo, periodicidade, ano)
    return resultado_de(r, codigo), r.ocorrencias


def caso(codigo: str, esperado: str, dados: Callable[[], bytes] | bytes, tipo: str, descricao: str, **kw) -> Caso:
    """Atalho: um `Caso` que valida os bytes (ou a função que os produz) e lê o resultado de `codigo`."""

    def executar():
        conteudo = dados() if callable(dados) else dados
        return correr(conteudo, tipo, codigo, **kw)

    return Caso(codigo, esperado, executar, descricao)


def verificar_caso(c: Caso) -> None:
    resultado, ocorrencias = c.executar()
    codigo_ocorrencia = CODIGO_DAS_OCORRENCIAS.get(c.codigo, c.codigo)
    das_regra = [o for o in ocorrencias if o.codigo == codigo_ocorrencia]
    if c.esperado == "falha":
        assert das_regra, f"{c.codigo} ({c.descricao}): sem ocorrência"
        if resultado is not None:  # sem perfil (Ano ilegível) não há resultado de regras
            assert resultado in ("erro", "aviso"), f"{c.codigo} ({c.descricao}): resultado {resultado}"
    else:
        # uma regra com `parte_nao_verificada` que passa fica `passou_parcial` (a parte restante diz-se no relatório)
        regra = carregar_catalogo(NT2017).por_codigo[c.codigo]
        aceites = ("passou", "passou_parcial") if regra.parte_nao_verificada else ("passou",)
        assert resultado in aceites, f"{c.codigo} ({c.descricao}): resultado {resultado}"
        assert not das_regra, f"{c.codigo} ({c.descricao}): ocorrência inesperada {das_regra[0].mensagem}"


def direto(codigo: str, dados: bytes, tipo: str, periodo: str = "011", ano: int = 2026):
    """Corre só o verificador de `codigo` sobre `dados`, sem passar pelos níveis 1 e 2 (para os casos que o XSD
    não deixa chegar ao nível 3). Devolve (`erro`/`aviso`/`passou`, ocorrências de nível 3)."""
    from app.validacao.ocorrencias import Ocorrencia
    from app.validacao.regras import REGISTOS, VERIFICACOES_APP
    from app.validacao.regras.motor import Contexto

    arvore = etree.ElementTree(etree.fromstring(dados))
    ctx = Contexto(arvore, NT2017, ano, periodo, tipo)
    if codigo in REGISTOS["NT2017"]:
        regra = carregar_catalogo(NT2017).por_codigo[codigo]
        from app.normas.catalogo import tipo_mensagem

        tipo_msg = tipo_mensagem(regra, ano, periodo)
        verificador = REGISTOS["NT2017"][codigo]
    else:
        tipo_msg, verificador, _ = VERIFICACOES_APP["NT2017"][codigo]
    falhas = verificador(ctx)
    ocorrencias = [Ocorrencia(3, codigo, tipo_msg, f.mensagem, f.caminho, f.linha, f.id_registo) for f in falhas]
    return (tipo_msg if falhas else "passou"), ocorrencias


def caso_direto(codigo: str, esperado: str, dados, tipo: str, descricao: str, **kw) -> Caso:
    """Atalho: um `Caso` que corre só o verificador (ver `direto`)."""

    def executar():
        conteudo = dados() if callable(dados) else dados
        return direto(codigo, conteudo, tipo, **kw)

    return Caso(codigo, esperado, executar, descricao)
