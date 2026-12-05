"""Gera os XSD de trabalho e copia as tabelas fonte dos dois perfis (T1.4).

Uso: python scripts\\gerar_xsd_trabalho.py

Lê `dados\\NT2017` e `dados\\NT2026` (só leitura) e escreve em `app\\normas`:
  nt2017\\xsd_trabalho, nt2017\\tabelas, nt2026\\xsd_trabalho, nt2026\\tabelas e CORRECOES.md.

Os XSD originais foram escritos para o motor de regex do .NET e não carregam num
validador standard. As cópias de trabalho aplicam as correções P1 a P7 por substituição
de texto exato, com contagem obrigatória. Nunca editar as cópias à mão: voltar a gerar.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.normas.perfis import PERFIS, TIPOS, Perfil  # noqa: E402

BOM = b"\xef\xbb\xbf"
NOME_SCRIPT = "scripts/gerar_xsd_trabalho.py"

# E-190: novas tentativas quando o Windows recusa mudar o nome (antivírus, indexação).
TENTATIVAS = 10
PAUSA_S = 0.2

# Impressões digitais (16 primeiros hex do SHA-256) dos XSD originais (L5 2.1): são as das
# normas publicadas, não dados da EDIA. (NT2017, NT2026) por tipo e para os dois TiposDados.
IMPRESSOES_L5: dict[str, tuple[str, str]] = {
    "AFT": ("b12c427a784e4014", "2eeb6e0bc699d738"),
    "AI": ("17b2709d0cba32a9", "28b421263ef6d47a"),
    "BA": ("da49eb3ae00af289", "674d1f2a9b06bc43"),
    "BLC": ("3096e6bb1f86f67e", "8789eac4a065d868"),
    "CPLC": ("61f75e0f862b8e8b", "c0e1e72fb1e7e2cf"),
    "DAPL": ("3f8cf9ecf02eaa41", "eea66d97e114623a"),
    "DDORC": ("9bc4a00c46f531b1", "16d31c8fbfa4e370"),
    "DFC": ("7358a6faf56d1c20", "dbf20df7613e851c"),
    "DODES": ("a322c0ab35c5b0e1", "65271f354326f207"),
    "DOREC": ("2cbd012ad7cf5005", "2e06312b41d9826a"),
    "DPPI": ("336f2cde6cde78bd", "510ed30d39fef2c3"),
    "DR": ("a37ecdbee984b894", "19e1847f99949c47"),
    "DTAS": ("e477755b2594c503", "4922cb39f02f51ad"),
    "EC": ("52e90c4257a37103", "327c7bf67e980804"),
    "PI": ("a8a6785eb5f398e9", "934ec5f038194769"),
    "TiposDadosRubricas": ("6c863c67ddbe1d81", "35d9908defcaaa43"),
    "TiposDadosS3CP": ("a731bd071613035d", "095dcc9ef97cbf1b"),
}

# Tabela P1 a P7 (texto para o CORRECOES.md).
TABELA_CORRECOES = [
    ("P1", "NT2017", "O espaço de nomes do XML Schema usa `https://`; o correto é `http://`.",
     "MEGA_PROMPT 4.1; L5 2.1 e 3 (P1)"),
    ("P2", "NT2017", "Os `xs:include` apontam para `TiposDadosS3CP` e `TiposDadosRubricas` sem o prefixo "
     "`NT2017n1_01_` (duas grafias de extensão); passam a apontar para os ficheiros que existem.",
     "MEGA_PROMPT 4.1; E-004; L5 2.1 e 4.1"),
    ("P3", "NT2017 e NT2026", "`StringNaoVazia` usa lookahead negativo, que o libxml2 não suporta; "
     "passa a `[\\s\\S]*\\S[\\s\\S]*`.", "MEGA_PROMPT 4.1; L5 2.4 n.º 1"),
    ("P4", "NT2017 e NT2026", "Quatro padrões (`InteiroMaiorQueZero`, `StringNIF`, `Data`, `DataHora`) "
     "trazem `^` e `$`, que em XSD são carateres literais; retiram-se (o XSD ancora sempre).",
     "MEGA_PROMPT 4.1; L5 2.4 n.º 1"),
    ("P5", "NT2026", "O tipo `StringAlfaNum9`, usado por BA, DODES e DOREC, não existe; define-se com o "
     "padrão `([A-Z0-9]{9})?` (hipótese, D-06, a confirmar na P-07).",
     "MEGA_PROMPT 4.1 (hipótese); D-06; L5 2.4 n.º 2"),
    ("P6", "NT2026", "`DFC42` e `DFC43` têm o atributo `minOccurs` num `xs:enumeration`, que o esquema "
     "não admite; retira-se.", "MEGA_PROMPT 4.1; L5 2.4 n.º 4; D-07"),
    ("P7", "NT2017", "Replica no esquema de 2017 os tipos de 2026: `Medida` e `FonteFinanciamento` de BA e "
     "DODES e `Programa`, `Medida` e `FonteFinanciamento` de DOREC passam a `StringAlfaNum3` (7 elementos); "
     "`totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`.",
     "E-003; A-04; D-08 (assumida)"),
]


class ErroGeracao(Exception):
    """Uma verificação do gerador falhou: não se deixa nada gerado."""


@dataclass
class EntradaXsd:
    perfil: str
    nome: str
    sha_original: str
    sha_copia: str
    correcoes: dict[str, int]


@dataclass
class EntradaTabela:
    perfil: str
    nome: str
    sha256: str


@dataclass
class Relatorio:
    xsd: list[EntradaXsd] = field(default_factory=list)
    tabelas: list[EntradaTabela] = field(default_factory=list)
    correcoes_md: str = ""


def _sha256(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


# --- Correções ---------------------------------------------------------------------------

def _substituir(texto: str, pares: list[tuple[str, str]], esperado: int, nome: str, codigo: str) -> tuple[str, int]:
    """Substitui cada par e exige que o total de substituições seja o esperado."""
    total = 0
    for antigo, novo in pares:
        total += texto.count(antigo)
        texto = texto.replace(antigo, novo)
    if total != esperado:
        raise ErroGeracao(f"{nome}: a correção {codigo} fez {total} substituições; esperava {esperado}.")
    return texto, total


def _p1(texto: str, nome: str) -> tuple[str, int]:
    return _substituir(
        texto, [("https://www.w3.org/2001/XMLSchema", "http://www.w3.org/2001/XMLSchema")], 2, nome, "P1"
    )


def _p2(prefixo: str):
    def aplicar(texto: str, nome: str) -> tuple[str, int]:
        pares = []
        for base in ("TiposDadosS3CP", "TiposDadosRubricas"):
            for extensao in ("XSD", "xsd"):
                pares.append((f'schemaLocation="{base}.{extensao}"', f'schemaLocation="{prefixo}{base}.xsd"'))
        return _substituir(texto, pares, 2, nome, "P2")
    return aplicar


def _p3(texto: str, nome: str) -> tuple[str, int]:
    return _substituir(texto, [(r'value="^(?!\s*$).+"', r'value="[\s\S]*\S[\s\S]*"')], 1, nome, "P3")


def _p4(texto: str, nome: str) -> tuple[str, int]:
    pares = [
        (r'value="^[1-9][0-9]*$"', r'value="[1-9][0-9]*"'),
        (r'value="^(\d{9})$"', r'value="(\d{9})"'),
        (r'value="^(19[5-9]|20[0-9])\d{1}-([0|1])\d-([0-3])\d$"', r'value="(19[5-9]|20[0-9])\d{1}-([0|1])\d-([0-3])\d"'),
        (
            r'value="^(20[1-9]\d{1}-(0[1-9]|1[012])-(0[1-9]|[12][0-9]|3[01])T\d{2}:\d{2}:\d{2})$"',
            r'value="(20[1-9]\d{1}-(0[1-9]|1[012])-(0[1-9]|[12][0-9]|3[01])T\d{2}:\d{2}:\d{2})"',
        ),
    ]
    total = 0
    for antigo, novo in pares:
        n = texto.count(antigo)
        if n != 1:
            raise ErroGeracao(f"{nome}: a correção P4 encontrou {n} vezes {antigo}; esperava 1.")
        texto = texto.replace(antigo, novo)
        total += n
    return texto, total


def _p5(texto: str, nome: str) -> tuple[str, int]:
    eol = "\r\n" if "\r\n" in texto else "\n"
    ancora = '\t<xs:simpleType name="StringAlfaNum10">'
    n = texto.count(ancora)
    if n != 1:
        raise ErroGeracao(f"{nome}: a correção P5 encontrou {n} vezes a âncora StringAlfaNum10; esperava 1.")
    bloco = eol.join([
        "\t<!-- Correção P5 (hipótese, D-06): o tipo não existe no original mas é usado por BA, DODES e DOREC. -->",
        '\t<xs:simpleType name="StringAlfaNum9">',
        "\t\t<!-- String alfanumérica (admite maiusculas) com 9 caracteres, facultativa -->",
        '\t\t<xs:restriction base="xs:string">',
        '\t\t\t<xs:pattern value="([A-Z0-9]{9})?" />',
        "\t\t</xs:restriction>",
        "\t</xs:simpleType>",
        "",
        "",
    ])
    return texto.replace(ancora, bloco + ancora), 1


def _p6(texto: str, nome: str) -> tuple[str, int]:
    pares = [
        ('<xs:enumeration value="DFC42" minOccurs="0"/>', '<xs:enumeration value="DFC42"/>'),
        ('<xs:enumeration value="DFC43" minOccurs="0"/>', '<xs:enumeration value="DFC43"/>'),
    ]
    return _substituir(texto, pares, 2, nome, "P6")


def _p7_elementos(elementos: list[tuple[str, str]], esperado: int):
    """`elementos`: (nome do elemento, espaços entre o nome e `type`, como no original)."""
    def aplicar(texto: str, nome: str) -> tuple[str, int]:
        pares = [
            (f'<xs:element name="{elem}"{espacos}type="StringNum3" />',
             f'<xs:element name="{elem}"{espacos}type="StringAlfaNum3" />')
            for elem, espacos in elementos
        ]
        return _substituir(texto, pares, esperado, nome, "P7")
    return aplicar


def _p7_total_digits(texto: str, nome: str) -> tuple[str, int]:
    total = 0
    for tipo in ("DecimalS3CP", "DecimalS3CPPositivo"):
        inicio = texto.find(f'<xs:simpleType name="{tipo}">')
        if inicio < 0:
            raise ErroGeracao(f"{nome}: não encontrei o tipo {tipo} (correção P7).")
        fim = texto.find("</xs:simpleType>", inicio)
        bloco = texto[inicio:fim]
        antigo = '<xs:totalDigits value="14" />'
        if bloco.count(antigo) != 1:
            raise ErroGeracao(f"{nome}: o tipo {tipo} tem {bloco.count(antigo)} totalDigits 14; esperava 1.")
        texto = texto[:inicio] + bloco.replace(antigo, '<xs:totalDigits value="18" />') + texto[fim:]
        total += 1
    return texto, total


def _correcoes_do_ficheiro(perfil: Perfil, nome: str) -> list[tuple[str, object]]:
    """Lista ordenada (código, função) das correções que se aplicam a este XSD."""
    ops: list[tuple[str, object]] = []
    e_tipos_s3cp = nome == perfil.xsd_tipos_dados[0]
    e_tipos_rubricas = nome == perfil.xsd_tipos_dados[1]
    if perfil.codigo == "NT2017":
        ops.append(("P1", _p1))
        if not (e_tipos_s3cp or e_tipos_rubricas):
            ops.append(("P2", _p2("NT2017n1_01_")))
    if e_tipos_s3cp:
        ops.append(("P3", _p3))
        ops.append(("P4", _p4))
    if perfil.codigo == "NT2026" and e_tipos_s3cp:
        ops.append(("P5", _p5))
    if perfil.codigo == "NT2026" and e_tipos_rubricas:
        ops.append(("P6", _p6))
    if perfil.codigo == "NT2017":
        if nome == perfil.xsd_por_tipo["BA"] or nome == perfil.xsd_por_tipo["DODES"]:
            ops.append(("P7", _p7_elementos([("Medida", "  "), ("FonteFinanciamento", " ")], 2)))
        elif nome == perfil.xsd_por_tipo["DOREC"]:
            ops.append(("P7", _p7_elementos([("Programa", " "), ("Medida", "  "), ("FonteFinanciamento", " ")], 3)))
        elif e_tipos_s3cp:
            ops.append(("P7", _p7_total_digits))
    return ops


def _gerar_xsd(perfil: Perfil, nome: str, dados: bytes) -> tuple[bytes, dict[str, int]]:
    tem_bom = dados.startswith(BOM)
    corpo = dados[len(BOM):] if tem_bom else dados
    texto = corpo.decode("utf-8")

    contagens: dict[str, int] = {}
    for codigo, funcao in _correcoes_do_ficheiro(perfil, nome):
        texto, n = funcao(texto, nome)
        # P7 pode aparecer uma vez por ficheiro; acumula por segurança
        contagens[codigo] = contagens.get(codigo, 0) + n

    eol = "\r\n" if "\r\n" in texto else "\n"
    sha_original = _sha256(dados)
    lista = ", ".join(f"{c} ×{n}" for c, n in sorted(contagens.items())) or "nenhuma"
    comentario = (
        f"<!-- Cópia de trabalho gerada por {NOME_SCRIPT} a partir de "
        f"{perfil.pasta_origem}/{nome} (SHA-256 {sha_original}). Correções: {lista}. Não editar à mão. -->"
    )
    primeira = texto.find(eol)
    if primeira < 0 or not texto.startswith("<?xml"):
        raise ErroGeracao(f"{nome}: não encontrei a declaração XML na primeira linha.")
    texto = texto[: primeira + len(eol)] + comentario + eol + texto[primeira + len(eol):]

    saida = texto.encode("utf-8")
    if tem_bom:
        saida = BOM + saida
    return saida, contagens


# --- CORRECOES.md ------------------------------------------------------------------------

def _escrever_correcoes_md(relatorio: Relatorio) -> str:
    linhas = [
        "# Correções aos XSD de trabalho e tabelas fonte",
        "",
        "Ficheiro gerado por `scripts/gerar_xsd_trabalho.py`. Não editar à mão. Não tem data nem hora, para duas",
        "execuções darem bytes iguais. Os originais em `dados/` não se alteram.",
        "",
        "## Correções P1 a P7",
        "",
        "| # | Perfil | O que se corrige | Fonte |",
        "|---|---|---|---|",
    ]
    for codigo, perfil, texto, fonte in TABELA_CORRECOES:
        linhas.append(f"| {codigo} | {perfil} | {texto} | {fonte} |")
    for perfil in PERFIS.values():
        linhas += ["", f"## Perfil {perfil.codigo}", "", f"### XSD ({perfil.pasta_origem})", "",
                   "| Original | SHA-256 do original | SHA-256 da cópia | Correções |", "|---|---|---|---|"]
        for e in (x for x in relatorio.xsd if x.perfil == perfil.codigo):
            lista = ", ".join(f"{c} ×{n}" for c, n in sorted(e.correcoes.items())) or "nenhuma"
            linhas.append(f"| `{e.nome}` | `{e.sha_original}` | `{e.sha_copia}` | {lista} |")
        linhas += ["", f"### Tabelas fonte ({perfil.pasta_origem}), copiadas byte a byte", "",
                   "| Ficheiro | SHA-256 |", "|---|---|"]
        for t in (x for x in relatorio.tabelas if x.perfil == perfil.codigo):
            linhas.append(f"| `{t.nome}` | `{t.sha256}` |")
    return "\n".join(linhas) + "\n"


# --- Geração -----------------------------------------------------------------------------

def _nomes_xsd(perfil: Perfil) -> list[tuple[str, str]]:
    """(chave da impressão L5, nome do ficheiro) pela ordem de TIPOS e depois os TiposDados."""
    nomes = [(tipo, perfil.xsd_por_tipo[tipo]) for tipo in sorted(TIPOS)]
    nomes.append(("TiposDadosS3CP", perfil.xsd_tipos_dados[0]))
    nomes.append(("TiposDadosRubricas", perfil.xsd_tipos_dados[1]))
    return nomes


def _mover(origem: Path, destino: Path) -> None:
    """`os.replace` com novas tentativas, durante pouco tempo, quando o Windows o recusa por outro processo ter o
    ficheiro ou a pasta aberta (antivírus, indexação): E-190. Outro erro sai à primeira."""
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            os.replace(origem, destino)
            return
        except PermissionError:
            if tentativa == TENTATIVAS:
                raise
            time.sleep(PAUSA_S)


def _trocar_pasta(nova: Path, alvo: Path, reserva: Path) -> None:
    """Põe `nova` no lugar de `alvo` sem nunca deixar `alvo` em falta (E-190): o antigo passa primeiro a `reserva` e
    volta ao lugar se a troca falhar. Só depois da troca feita se apaga a reserva."""
    if alvo.exists():
        reserva.parent.mkdir(parents=True, exist_ok=True)
        try:
            _mover(alvo, reserva)
        except OSError as exc:
            raise ErroGeracao(f"Não foi possível substituir {alvo} ({exc}): ficou como estava. Volte a correr o script.") from exc
    try:
        _mover(nova, alvo)
    except OSError as exc:
        if not reserva.exists():
            raise ErroGeracao(f"Não foi possível criar {alvo} ({exc}). Volte a correr o script.") from exc
        try:
            _mover(reserva, alvo)
        except OSError:
            raise ErroGeracao(
                f"Não foi possível substituir {alvo} ({exc}) nem repor a pasta antiga, que ficou em {reserva}. "
                "Volte a correr o script, que gera tudo de novo a partir de dados\\."
            ) from exc
        raise ErroGeracao(
            f"Não foi possível substituir {alvo} ({exc}): a pasta antiga foi reposta. Volte a correr o script."
        ) from exc
    shutil.rmtree(reserva, ignore_errors=True)


def gerar(pasta_dados: Path, destino: Path) -> Relatorio:
    """Gera as cópias de trabalho e as tabelas em `destino` (faz de `app/normas`)."""
    pasta_dados = Path(pasta_dados)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    temporaria = destino.parent / (destino.name + ".gerar_tmp")
    antiga = destino.parent / (destino.name + ".gerar_antigo")  # reservas da troca (E-190)
    for pasta in (temporaria, antiga):
        if pasta.exists():
            shutil.rmtree(pasta)
    temporaria.mkdir(parents=True)

    relatorio = Relatorio()
    lidos: dict[Path, str] = {}  # caminho original -> SHA-256 lido (para detetar alterações)
    try:
        for perfil in PERFIS.values():
            origem = pasta_dados / Path(perfil.pasta_origem).name
            indice = 0 if perfil.codigo == "NT2017" else 1
            pasta_xsd = temporaria / perfil.pasta.name / "xsd_trabalho"
            pasta_tab = temporaria / perfil.pasta.name / "tabelas"
            pasta_xsd.mkdir(parents=True)
            pasta_tab.mkdir(parents=True)

            for chave, nome in _nomes_xsd(perfil):
                caminho = origem / nome
                if not caminho.is_file():
                    raise ErroGeracao(f"Falta o XSD original: {caminho}")
                dados = caminho.read_bytes()
                sha = _sha256(dados)
                esperado = IMPRESSOES_L5[chave][indice]
                if not sha.startswith(esperado):
                    raise ErroGeracao(
                        f"O SHA-256 de {nome} ({sha[:16]}) não coincide com o da leitura L5 ({esperado}): "
                        "o original mudou. Não se gera nada."
                    )
                lidos[caminho] = sha
                saida, contagens = _gerar_xsd(perfil, nome, dados)
                (pasta_xsd / nome).write_bytes(saida)
                relatorio.xsd.append(EntradaXsd(perfil.codigo, nome, sha, _sha256(saida), contagens))

            for nome in perfil.tabelas:
                caminho = origem / nome
                if not caminho.is_file():
                    raise ErroGeracao(f"Falta a tabela fonte original: {caminho}")
                dados = caminho.read_bytes()
                sha = _sha256(dados)
                lidos[caminho] = sha
                copia = pasta_tab / nome
                copia.write_bytes(dados)
                if _sha256(copia.read_bytes()) != sha:
                    raise ErroGeracao(f"A cópia de {nome} não confere com o original.")
                relatorio.tabelas.append(EntradaTabela(perfil.codigo, nome, sha))

        # Os originais não podem ter mudado durante a execução.
        for caminho, sha in lidos.items():
            if _sha256(caminho.read_bytes()) != sha:
                raise ErroGeracao(f"O original mudou durante a execução: {caminho}")

        relatorio.correcoes_md = _escrever_correcoes_md(relatorio)
        (temporaria / "CORRECOES.md").write_bytes(relatorio.correcoes_md.encode("utf-8"))

        # Só no fim se substitui o que estava (xsd_trabalho/ e tabelas/ de cada perfil e CORRECOES.md); cada pasta
        # antiga passa a uma reserva e volta se a troca falhar (E-190).
        for perfil in PERFIS.values():
            pasta_perfil = destino / perfil.pasta.name
            pasta_perfil.mkdir(parents=True, exist_ok=True)
            for sub in ("xsd_trabalho", "tabelas"):
                alvo = pasta_perfil / sub
                _trocar_pasta(temporaria / perfil.pasta.name / sub, alvo, antiga / perfil.pasta.name / sub)
        _mover(temporaria / "CORRECOES.md", destino / "CORRECOES.md")
    finally:
        shutil.rmtree(temporaria, ignore_errors=True)
        if antiga.exists() and not any(p.is_file() for p in antiga.rglob("*")):
            shutil.rmtree(antiga, ignore_errors=True)
    return relatorio


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        relatorio = gerar(RAIZ / "dados", RAIZ / "app" / "normas")
    except ErroGeracao as erro:
        print(f"Erro: {erro}")
        return 1
    print(f"{len(relatorio.xsd)} XSD e {len(relatorio.tabelas)} tabelas")
    for e in relatorio.xsd:
        lista = ", ".join(f"{c} ×{n}" for c, n in sorted(e.correcoes.items())) or "nenhuma"
        print(f"  {e.perfil} {e.nome}: {lista}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
