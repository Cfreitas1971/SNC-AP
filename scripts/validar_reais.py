"""Valida os reportes reais pelo catálogo e escreve a lista de ocorrências para análise (Fase 2; PLANO 8, F2-T10).

Uso: python scripts\\validar_reais.py [pasta] [--registo]

Por omissão a pasta é `tests\\fixtures_reais\\2026_plana`. Identifica os reportes com `app.rececao.nomes.identificar`
(o resto fica de fora e conta-se) e corre `validar(bytes, ident)` em cada um. Não usa a base de dados nem o arquivo
e não escreve na pasta de origem.

Escreve só em `tests\\fixtures_reais\\fase2_nt2017\\` (fora do git; o script recusa qualquer outro destino):
  - `ocorrencias.tsv`: ficheiro, nível, código, tipo, mensagem (com valores), caminho, linha, id_registo;
  - `resultados_regras.tsv`: ficheiro, código, resultado, motivo;
  - com `--registo`, `analise_nt2017.tsv`: uma linha por (ficheiro, código, tipo) de nível 3 e `APP-`. Se o ficheiro
    existir, só ACRESCENTA as combinações novas (com `por analisar`) e nunca altera nem apaga linhas (guardam a
    análise feita com a pessoa); as combinações que deixaram de ocorrer imprimem-se.

O resumo que imprime NÃO tem valores dos ficheiros reais: só contagens por código, tipo e ficheiro.
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from lxml import etree

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from app.rececao.nomes import IdentificacaoNome, identificar  # noqa: E402
from app.validacao.niveis import RelatorioValidacao, validar  # noqa: E402

PASTA_REAIS = RAIZ / "tests" / "fixtures_reais"
ORIGEM_POR_OMISSAO = PASTA_REAIS / "2026_plana"
DESTINO = PASTA_REAIS / "fase2_nt2017"

COLUNAS_ANALISE = ("ficheiro", "codigo", "tipo", "n_ocorrencias", "relatorio_s3cp", "estado_analise", "nota")
POR_ANALISAR = "por analisar"
DESAPARECIDA = "desaparecida"

Chave = tuple[str, str, str]  # (ficheiro, código, tipo)


@dataclass
class Validado:
    ident: IdentificacaoNome
    relatorio: RelatorioValidacao


def verificar_destino(destino: Path) -> Path:
    """O destino tem de ficar dentro de `<raiz>/tests/fixtures_reais/` (F2-T10; restrição 9)."""
    resolvido = destino.resolve()
    permitido = PASTA_REAIS.resolve()
    if resolvido != permitido and permitido not in resolvido.parents:
        raise SystemExit(f"Recusado: o destino {destino} não está dentro de {PASTA_REAIS}.")
    return resolvido


def validar_pasta(pasta: Path) -> tuple[dict[str, Validado], list[str]]:
    """Valida cada reporte da pasta. Devolve (por nome, nomes ignorados)."""
    validados: dict[str, Validado] = {}
    ignorados: list[str] = []
    for ficheiro in sorted(p for p in pasta.iterdir() if p.is_file()):
        ident = identificar(ficheiro.name)
        if not isinstance(ident, IdentificacaoNome):
            ignorados.append(ficheiro.name)
            continue
        validados[ficheiro.name] = Validado(ident, validar(ficheiro.read_bytes(), ident))
    return validados, ignorados


def resultados_do_s3cp(pasta: Path) -> dict[str, str]:
    """Para cada reporte com relatório do S3CP (`*_RELATORIO.XML`), o desfecho: `aceite`, `aceite com avisos` ou
    `rejeitado` (L6 2.7.2). Havendo vários relatórios do mesmo nome, vale o de `DataDeValidacao` mais recente."""
    por_nome: dict[str, tuple[str, str]] = {}
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    for ficheiro in sorted(pasta.iterdir()):
        if not ficheiro.is_file() or "_RELATORIO" not in ficheiro.name:
            continue
        raiz = etree.fromstring(ficheiro.read_bytes(), parser)
        nome = (raiz.findtext("NomeDoFicheiro") or "").strip()
        data = (raiz.findtext("DataDeValidacao") or "").strip()
        tipos = {(t.text or "").strip().casefold() for t in raiz.findall("Registos/Registo/Tipo")}
        if "erro" in tipos:
            desfecho = "rejeitado"
        elif "aviso" in tipos:
            desfecho = "aceite com avisos"
        else:
            desfecho = "aceite"
        chave = nome.casefold()
        if chave not in por_nome or data > por_nome[chave][0]:
            por_nome[chave] = (data, desfecho)
    return {nome: desfecho for nome, (_, desfecho) in por_nome.items()}


def combinacoes(validados: dict[str, Validado]) -> Counter[Chave]:
    """Contagem de ocorrências por (ficheiro, código, tipo), só de nível 3 e `APP-` (PLANO 8)."""
    contagem: Counter[Chave] = Counter()
    for nome, v in validados.items():
        for o in v.relatorio.ocorrencias:
            if o.nivel == 3 or o.codigo.startswith("APP-"):
                contagem[(nome, o.codigo, o.tipo)] += 1
    return contagem


def _celula(valor: object) -> str:
    return "" if valor is None else str(valor).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def _linha(valores) -> str:
    return "\t".join(_celula(v) for v in valores) + "\n"


def escrever_ocorrencias_e_resultados(validados: dict[str, Validado], destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    with open(destino / "ocorrencias.tsv", "w", encoding="utf-8", newline="") as f:
        f.write(_linha(("ficheiro", "nivel", "codigo", "tipo", "mensagem", "caminho", "linha", "id_registo")))
        for nome, v in validados.items():
            for o in v.relatorio.ocorrencias:
                f.write(_linha((nome, o.nivel, o.codigo, o.tipo, o.mensagem, o.caminho, o.linha, o.id_registo)))
    with open(destino / "resultados_regras.tsv", "w", encoding="utf-8", newline="") as f:
        f.write(_linha(("ficheiro", "codigo", "resultado", "motivo")))
        for nome, v in validados.items():
            for r in v.relatorio.resultados_regras or []:
                f.write(_linha((nome, r.codigo, r.resultado, r.motivo)))


def ler_registo(caminho: Path) -> dict[Chave, list[str]]:
    """As linhas do registo de análise, por (ficheiro, código, tipo)."""
    linhas: dict[Chave, list[str]] = {}
    if not caminho.is_file():
        return linhas
    texto = caminho.read_text(encoding="utf-8").splitlines()
    for linha in texto[1:]:
        if not linha.strip():
            continue
        campos = linha.split("\t")
        campos += [""] * (len(COLUNAS_ANALISE) - len(campos))
        linhas[(campos[0], campos[1], campos[2])] = campos
    return linhas


def atualizar_registo(
    caminho: Path, contagem: Counter[Chave], s3cp: dict[str, str]
) -> tuple[list[Chave], list[Chave]]:
    """Acrescenta ao registo as combinações novas e devolve (acrescentadas, que deixaram de ocorrer).

    Nunca altera nem apaga linhas já escritas.
    """
    existentes = ler_registo(caminho)
    novas = sorted(k for k in contagem if k not in existentes)
    desaparecidas = sorted(k for k, campos in existentes.items() if k not in contagem and campos[5] != DESAPARECIDA)
    if not caminho.is_file():
        caminho.write_text(_linha(COLUNAS_ANALISE), encoding="utf-8", newline="")
    if novas:
        conteudo = caminho.read_bytes()
        with open(caminho, "ab") as f:
            if conteudo and not conteudo.endswith(b"\n"):
                f.write(b"\n")
            for chave in novas:
                nome, codigo, tipo = chave
                desfecho = s3cp.get(nome.casefold(), "sem relatório")
                f.write(_linha((nome, codigo, tipo, contagem[chave], desfecho, POR_ANALISAR, "")).encode("utf-8"))
    return novas, desaparecidas


def imprimir_resumo(validados: dict[str, Validado], ignorados: list[str], contagem: Counter[Chave]) -> None:
    """O resumo vai para o relatório do criador: só contagens, nunca valores dos ficheiros."""
    print(f"Reportes validados: {len(validados)}; ignorados: {len(ignorados)}")
    por_codigo: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0])
    for (nome, codigo, tipo), n in contagem.items():
        por_codigo[(codigo, tipo)][0] += 1
        por_codigo[(codigo, tipo)][1] += n
    print("\nOcorrências de nível 3 e APP- (código, tipo: ficheiros, ocorrências):")
    for (codigo, tipo), (ficheiros, ocorrencias) in sorted(por_codigo.items()):
        print(f"  {codigo:<12} {tipo:<6} {ficheiros:>3} ficheiros  {ocorrencias:>6} ocorrências")
    if not por_codigo:
        print("  (nenhuma)")
    n12 = Counter(o.nivel for v in validados.values() for o in v.relatorio.ocorrencias if o.nivel in (1, 2))
    print(f"\nOcorrências de nível 1: {n12.get(1, 0)}; de nível 2: {n12.get(2, 0)}")
    print("\nEstado por ficheiro:")
    for nome, v in validados.items():
        r = v.relatorio
        nao_verificadas = sum(1 for x in r.resultados_regras or [] if x.resultado == "nao_verificada")
        erro_interno = sum(
            1 for x in r.resultados_regras or [] if x.resultado == "nao_verificada" and "erro interno" in (x.motivo or "")
        )
        extra = f"  (não verificadas: {nao_verificadas}" + (f"; ERRO INTERNO em {erro_interno}" if erro_interno else "") + ")"
        print(f"  {nome:<34} {r.estado}{extra if r.resultados_regras is not None else ''}")
    estados = Counter(v.relatorio.estado for v in validados.values())
    print("\nEstados:", ", ".join(f"{e} {n}" for e, n in sorted(estados.items())))


def main(argv: list[str] | None = None) -> int:
    argumentos = list(sys.argv[1:] if argv is None else argv)
    com_registo = "--registo" in argumentos
    posicionais = [a for a in argumentos if not a.startswith("--")]
    pasta = Path(posicionais[0]) if posicionais else ORIGEM_POR_OMISSAO
    if not pasta.is_dir():
        raise SystemExit(f"A pasta de origem não existe: {pasta}")
    destino = verificar_destino(DESTINO)

    validados, ignorados = validar_pasta(pasta)
    escrever_ocorrencias_e_resultados(validados, destino)
    contagem = combinacoes(validados)
    imprimir_resumo(validados, ignorados, contagem)
    if com_registo:
        novas, desaparecidas = atualizar_registo(destino / "analise_nt2017.tsv", contagem, resultados_do_s3cp(pasta))
        print(f"\nRegisto de análise: {len(novas)} combinações acrescentadas, {len(desaparecidas)} deixaram de ocorrer.")
        for nome, codigo, tipo in desaparecidas:
            print(f"  deixou de ocorrer: {nome} {codigo} {tipo}")
    print(f"\nEscrito em {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
