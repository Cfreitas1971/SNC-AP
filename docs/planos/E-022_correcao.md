# E-022 — Plano de correção: a P-27 não põe à pessoa os códigos tirados dos ficheiros reais

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação de E-020/E-021, N-1). Gravidade: menor (decide-se antes do `git init`, como a P-27).
> Executa: criador. Muda o `docs/DUVIDAS.md` (P-27: l. 813, 814 e 816) e o `docs/PLANO.md` (T1.1, l. 480; T3.1, l. 519).
> Este plano não escreve nenhum código nem valor dos ficheiros reais: os lugares indicam-se pela dúvida, pela pergunta, pelo item A, pela tarefa ou pela secção do `PLANO.md`. Os códigos ficam onde estão. O script da secção 6 encontra-os por padrão e mostra só contagens.

## 1. Confirmação

**Confirmado.** Leitura das linhas do registo e script da secção 6 (só de leitura), que procura os quatro tipos de código por padrão:

| Tipo de código | Onde está (linha, lugar) | A P-27 (l. 813) nomeia-o? | A T1.1 (l. 480) procura-o? |
|---|---|---|---|
| Os dois códigos de `FonteFinanciamento` com letra dos BA de 009 e 010 (L6 2.9 n.º 1) | `DUVIDAS.md` l. 99 (D-08, com as contagens de registos), l. 273 (D-25), l. 715 (P-13), l. 827 (A-04); `PLANO.md` l. 73 (secção 2.1, linha P7, com as contagens), l. 94 (secção 2.3, linha BA), l. 388 (secção 3.3, com as contagens) | Não | Não |
| O código económico de 10 caracteres | `DUVIDAS.md` l. 313 (D-29), l. 687 (P-09); `PLANO.md` l. 519 (T3.1, duas vezes, nos testes que a tarefa manda escrever em `tests/`, que entra no git) | Não | Não |
| Um item financeiro da exportação SAP de outubro (`…010MDOREC.HTML`, L6 2.6) | `DUVIDAS.md` l. 313 (D-29) | Não | Não |
| Os dois códigos de centro financeiro do mesmo mapa | `DUVIDAS.md` l. 294 (D-27), l. 673 (P-07) | Só nomeia D-27 e P-07 pelas "orgânicas" | Só pelas orgânicas |

- A P-27 pergunta só por "valores dos ficheiros reais" (l. 813, parêntese "citam alguns (…)", com os valores do DFC e do DDORC e as orgânicas) e o PRESSUPOSTO (l. 816) só fala de valores. Nada pergunta à pessoa se estes códigos contam como dados reais.
- **Atenuante do registo, confirmado:** um dos dois códigos de fonte de financiamento está no `MEGA_PROMPT.md` l. 64 (§4.1, "Resultado") e o código económico na l. 231 (§8.4). O `.gitignore` da T1.1 não exclui o `MEGA_PROMPT.md`, e nenhum agente o edita (`docs/ERROS.md` l. 9).
- Fora das linhas do registo, os mesmos códigos de fonte de financiamento repetem-se em `docs/planos/E-003_correcao.md` (3) e `docs/planos/E-007_correcao.md` (2), e as notas L1, L3, L5 e L6 citam vários destes códigos. Não há outros: o `CLAUDE.md` e o `docs/ERROS.md` não têm nenhum.

**As duas leituras possíveis** (a decisão é da pessoa, na P-27):

1. Contam como dados reais: saem dos ficheiros reais; os códigos de centro financeiro e o item financeiro são identificadores internos do SAP da EDIA.
2. Não contam: são códigos de classificação, não valores contabilísticos; dois deles já estão na especificação da pessoa; os de fonte de financiamento podem vir da tabela nacional por que a P-13 pergunta.

O plano escreve a primeira como PRESSUPOSTO: é a mais próxima da restrição 9 e da regra que a P-27 já aplica aos valores. O custo é pequeno: os testes da T3.1 usam um código sintético.

## 2. Causa

A lista da P-27 vem do E-013 (`docs/planos/E-013_correcao.md` l. 11 a 16), que enumerou à mão os valores monetários e as orgânicas e não definiu o que conta como "valor dos ficheiros reais". A verificação do E-021 só procura números de 9 dígitos e valores com duas casas decimais, por isso não deteta códigos alfanuméricos nem o código de 10 caracteres. O E-021 chegou a ver estes códigos (§3, última linha) mas passou-os ao gestor sem os pôr à pessoa. Por isso a P-27 nunca fez a pergunta, e a T1.1, que copia a lista da P-27, não os procura.

A correção não decide pela pessoa. A P-27 passa a nomear os códigos e os lugares onde estão e a perguntar se contam como valores dos ficheiros reais, e o PRESSUPOSTO cobre-os. A T1.1 passa a procurar os mesmos lugares e remete para esse pressuposto. Na T3.1, os testes deixam de escrever o código real, como já acontece na T4.3 com os valores do DDORC. O script da secção 6 procura os quatro tipos de código por padrão, para que um código novo do mesmo tipo, citado noutro lugar, apareça como divergência.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 813 (P-27, "Pergunta") | Não nomeia os códigos nem pergunta se contam | Passos 1 a 3 |
| `DUVIDAS.md` l. 814 (P-27, "Porquê") | Só cita o E-013 | Passo 4 |
| `DUVIDAS.md` l. 816 (P-27, "PRESSUPOSTO") | Só fala de valores | Passo 5 |
| `PLANO.md` l. 480 (T1.1, "Verificação") | A procura não cobre os códigos | Passo 6 |
| `PLANO.md` l. 519 (T3.1, "Verificação") | Os testes escreveriam o código de 10 caracteres em `tests/` | Passo 7 |
| `PLANO.md` l. 440 (DT-09) | "Os testes […] não escrevem valores dos ficheiros reais": pelo novo PRESSUPOSTO, os códigos contam como valores, e a frase continua certa | Nenhuma |
| `PLANO.md` l. 537 (T4.3) | Já lê os valores das fixtures e remete para a P-27 | Nenhuma |
| `PLANO.md` l. 491 e 492 (Fase 1, "Pressupostos" e "Perguntas") | Já têm a P-27 | Nenhuma |
| `PLANO.md` l. 526 (Fase 3, "Pressupostos") | Não cita a P-27, que a T3.1 passa a citar. Segue o precedente da T4.3, que cita o PRESSUPOSTO P-27 sem que a Fase 4 o liste: a P-27 responde-se antes do `git init` e só bloqueia a Fase 1 | Nenhuma |
| `DUVIDAS.md` l. 623 (tabela-resumo) e l. 815 (P-27, "Bloqueia") | Continua a bloquear só a Fase 1, antes do `git init` | Nenhuma (as verificações dos E-020 e E-021 continuam a passar) |
| Os lugares com códigos (D-08, D-25, D-27, D-29, P-07, P-09, P-13, A-04; `PLANO.md`, secções 2.1, 2.3 e 3.3 e T3.1) | Os códigos ficam até a pessoa responder | Nenhuma (se a resposta for (c) e os códigos contarem, o planeador escreve o plano de substituição, como a P-27 já prevê) |
| `MEGA_PROMPT.md` l. 64 e 231 | Dois dos códigos | Nenhuma: nenhum agente o edita. O passo 3 informa a pessoa |
| `docs/planos/E-003_correcao.md`, `E-007_correcao.md` | Repetem os códigos de fonte de financiamento da D-08 | Não se editam (registo de planos verificados); a P-27 já diz que "alguns planos de correção em `docs/planos/`" citam valores |
| `docs/leituras/` (L1, L3, L5, L6) | Também citam estes códigos; a P-27 descreve-as com "contagens e valores" | Nenhuma: com qualquer das opções (a) a (d), as notas entram ou saem por inteiro, e os códigos não mudam isso. Relatado ao gestor |

## 4. Regras para o criador

- Ferramenta Edit. Passos 1 a 5 no `docs/DUVIDAS.md`; passos 6 e 7 no `docs/PLANO.md`.
- Cada passo substitui um fragmento dentro de uma linha: não acrescenta nem apaga linhas. O `DUVIDAS.md` continua com 856 linhas e o `PLANO.md` com 610.
- Não retirar nem alterar nenhum código nos lugares onde está.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar.

## 5. Passos

### Passo 1 — P-27, "Pergunta": frase de abertura (`DUVIDAS.md` l. 813)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
Os documentos de trabalho citam valores dos ficheiros reais para provar o que afirmam:
```

- **Texto novo exato:**

```text
Os documentos de trabalho citam valores e códigos tirados dos ficheiros reais para provar o que afirmam:
```

### Passo 2 — P-27, "Pergunta": lista dos lugares (`DUVIDAS.md` l. 813)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
as orgânicas do mapa SAP em D-06, D-27 e P-07); as notas de leitura
```

- **Texto novo exato:**

```text
as orgânicas do mapa SAP em D-06, D-27 e P-07, e, do mesmo mapa, os códigos de centro financeiro em D-27 e P-07 e um item financeiro na D-29; os dois códigos de `FonteFinanciamento` com letra dos BA de 009 e 010 em D-08, D-25, P-13 e A-04 e, no `PLANO.md`, na linha P7 da secção 2.1, na linha BA da secção 2.3 e na secção 3.3, com as contagens de registos na D-08 e nas secções 2.1 e 3.3; o código económico de 10 caracteres em D-29 e P-09 e no teste da T3.1, que entra no git); as notas de leitura
```

### Passo 3 — P-27, "Pergunta": a pergunta sobre os códigos e o `MEGA_PROMPT.md` (`DUVIDAS.md` l. 813)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(d) `docs/` todo. E aceitam que os testes
```

- **Texto novo exato:**

```text
(d) `docs/` todo. Os códigos contam como valores dos ficheiros reais, para a opção (c) e para os testes, ou podem ficar escritos nos documentos e nos testes? Um dos dois códigos de fonte de financiamento e o código económico já estão no `MEGA_PROMPT.md` (§4.1 e §8.4), que nenhum agente edita e que o `.gitignore` da T1.1 não exclui. E aceitam que os testes
```

### Passo 4 — P-27, "Porquê" (`DUVIDAS.md` l. 814)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
nem sobre valores reais nos testes (E-013).
```

- **Texto novo exato:**

```text
nem sobre valores reais nos testes (E-013); a lista desta pergunta não nomeava os códigos tirados dos ficheiros reais (E-022).
```

### Passo 5 — P-27, "PRESSUPOSTO" (`DUVIDAS.md` l. 816)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **PRESSUPOSTO:** (b), e os testes leem os valores das fixtures.
```

- **Texto novo exato:**

```text
- **PRESSUPOSTO:** (b), e os testes leem os valores das fixtures. Os códigos enumerados contam como valores dos ficheiros reais: com (b) ficam como estão nos documentos e no `MEGA_PROMPT.md`, e nenhum teste os escreve (o da T3.1 usa um código sintético com a mesma forma).
```

A frase seguinte do PRESSUPOSTO ("Se a resposta for (c), o planeador escreve um plano para substituir os valores nesses ficheiros antes do primeiro commit.") fica como está: com os códigos a contar como valores, abrange-os.

### Passo 6 — T1.1, coluna "Verificação" (`PLANO.md` l. 480)

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
na P-07, na P-14 e na T4.3 (procura feita pelo validador)
```

- **Texto novo exato:**

```text
na P-07, na P-14 e na T4.3, nem os códigos tirados dos ficheiros reais que ela enumera e que o seu PRESSUPOSTO conta como valores reais, citados na D-08, na D-25, na D-27, na D-29, na P-07, na P-09, na P-13 e na A-04 e, neste plano, na linha P7 da secção 2.1, na linha BA da secção 2.3, na secção 3.3 e na T3.1 (procura feita pelo validador)
```

(O texto novo não escreve "P-27" depois do primeiro "citados": o script do E-021 lê como lista todos os identificadores desse troço e a P-27 não está na lista da própria P-27.)

### Passo 7 — T3.1, coluna "Verificação" (`PLANO.md` l. 519)

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
escolhe-a e marca "por prefixo";
```

- **Texto novo exato:**

```text
escolhe-a e marca "por prefixo" (pelo PRESSUPOSTO P-27, estes dois testes usam um código sintético de 10 caracteres com o mesmo prefixo de 6 dígitos e não escrevem o real);
```

## 6. Verificação (validador)

Script Python, só de leitura: guardar no scratchpad do validador (nunca no projeto) como `verificar_E022.py` e correr `python -I <scratchpad>\verificar_E022.py`. Sem argumentos lê `C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md`, `C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md` e `C:\Dev\EDIA\SNC-AP_Report\MEGA_PROMPT.md`. O script:

- compara a lista de lugares da P-27 com a da T1.1, incluindo o item A e as secções do `PLANO.md`;
- procura os quatro tipos de código por padrão e confirma que cada linha onde aparecem pertence a um lugar da lista e que a contagem por lugar não mudou (os códigos não se retiram);
- confirma que a P-27 não escreve nenhum código, faz a pergunta e indica o `MEGA_PROMPT.md`, e que o `MEGA_PROMPT.md` tem só os dois códigos que a P-27 diz;
- confere a remissão da T3.1 e as contagens do resumo.

Não imprime nenhum código.

```python
# Verificação do E-022 (só leitura). Uso: python verificar_E022.py [PLANO.md] [DUVIDAS.md] [MEGA_PROMPT.md]
# Não imprime nenhum código: só os lugares e as contagens.
import re
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(r"C:\Dev\EDIA\SNC-AP_Report")
plano = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "docs" / "PLANO.md"
duvidas = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "docs" / "DUVIDAS.md"
mega = Path(sys.argv[3]) if len(sys.argv) > 3 else BASE / "MEGA_PROMPT.md"
tp, td, tm = (p.read_text(encoding="utf-8") for p in (plano, duvidas, mega))
lp, ld, lm = tp.split("\n"), td.split("\n"), tm.split("\n")
erros = []

# Os quatro tipos de código do registo do E-022, por padrão (os códigos não se escrevem aqui)
CODIGOS = {
    "fonte": r"`\d{2}[A-Z]`",                                # FonteFinanciamento com letra
    "economico": r"`\d{10}`",                               # código económico de 10 caracteres
    "item_sap": r"`R\.\d{2}\.\d{2}\.\d{2}-\d{2}\.\d{2}`",   # item financeiro do SAP
    "centro": r"`[A-Z]{4}\d{4}`",                           # centro financeiro
}
LUGAR = r"[DPA]-\d{2}|T\d\.\d"
SECCAO = r"secç(?:ão|ões) (\d\.\d(?:(?:, | e )\d\.\d)*)"  # secções do PLANO.md -> §n.n


def lugares(texto):
    r = set(re.findall(LUGAR, texto))
    for grupo in re.findall(SECCAO, texto):
        r |= {"§" + s for s in re.findall(r"\d\.\d", grupo)}
    return r


# 1. Lista da P-27 ("Pergunta", parêntese "citam alguns (…)") e lista da T1.1 ("Verificação")
n27, l27 = next((i + 1, l) for i, l in enumerate(ld) if l.startswith("- **Pergunta:** A restrição 9"))
m = re.search(r"citam alguns \((.*?)\); as notas", l27)
p27 = lugares(m.group(1)) if m else set()
t11 = [(i + 1, l) for i, l in enumerate(lp) if l.startswith("| T1.1 |")]
n11, l11 = t11[0]
m = re.search(r"contém os valores reais.*?citados (.*?)\(procura feita pelo validador\)", l11)
lt11 = lugares(m.group(1)) if m else set()
print(f"P-27 (DUVIDAS l. {n27}):", ", ".join(sorted(p27)))
print(f"T1.1 (PLANO l. {n11}):", ", ".join(sorted(lt11)))
if len(t11) != 1 or not p27 or p27 != lt11:
    erros.append(f"listas diferentes: só na P-27 {sorted(p27 - lt11)}; só na T1.1 {sorted(lt11 - p27)}")


# 2. Onde estão os códigos: cada lugar tem de estar na lista da P-27; contagens iguais às de antes
def lugar_duvidas(linhas):
    sec, out = None, []
    for l in linhas:
        h = re.match(r"^### ([DP]-\d{2}) ", l)
        if h:
            sec = h.group(1)
        elif l.startswith("#"):
            sec = None
        a = re.match(r"^\| (A-\d{2}) \|", l)
        out.append(a.group(1) if a else sec)
    return out


def lugar_plano(linhas):
    sec, out = None, []
    for l in linhas:
        if l.startswith("#"):
            h = re.match(r"^#{2,3} (\d+\.\d+) ", l)
            sec = "§" + h.group(1) if h else None
        t = re.match(r"^\| (T\d\.\d) \|", l)
        out.append(t.group(1) if t else sec)
    return out


achados = Counter()
for nome, linhas, secs in [("DUVIDAS", ld, lugar_duvidas(ld)), ("PLANO", lp, lugar_plano(lp))]:
    for i, l in enumerate(linhas):
        for tipo, padrao in CODIGOS.items():
            n = len(re.findall(padrao, l))
            if n:
                achados[(secs[i], tipo)] += n
                print(f"{nome} l. {i + 1} ({secs[i]}): {n} código(s) do tipo {tipo}")
                if secs[i] not in p27:
                    erros.append(f"{nome} l. {i + 1} ({secs[i]}) tem códigos e não está na lista da P-27")
ESPERADO = {("D-08", "fonte"): 2, ("D-25", "fonte"): 2, ("D-27", "centro"): 2, ("D-29", "economico"): 1,
            ("D-29", "item_sap"): 1, ("P-07", "centro"): 2, ("P-09", "economico"): 1, ("P-13", "fonte"): 2,
            ("A-04", "fonte"): 2, ("§2.1", "fonte"): 2, ("§2.3", "fonte"): 2, ("§3.3", "fonte"): 3,
            ("T3.1", "economico"): 2}
if dict(achados) != ESPERADO:
    erros.append(f"códigos: contagens por lugar mudaram (os códigos não se retiram nem alteram): {sorted(set(achados.items()) ^ set(ESPERADO.items()))}")

# 3. A P-27 não escreve códigos e põe a decisão à pessoa; o MEGA_PROMPT tem os dois que a P-27 diz
i27 = next(i for i, l in enumerate(ld) if l.startswith("### P-27 "))
f27 = next(i for i in range(i27 + 1, len(ld)) if ld[i].startswith("### "))
sec27 = "\n".join(ld[i27:f27])
if any(re.search(p, sec27) for p in CODIGOS.values()):
    erros.append("a P-27 escreve um código")
for frase in ["valores e códigos tirados dos ficheiros reais", "Os códigos contam como valores dos ficheiros reais",
              "`MEGA_PROMPT.md` (§4.1 e §8.4)", "(E-022)", "Os códigos enumerados contam como valores dos ficheiros reais",
              "o da T3.1 usa um código sintético"]:
    if sec27.count(frase) != 1:
        erros.append(f"P-27: '{frase}' aparece {sec27.count(frase)} vez(es) (esperado 1)")
secs_mega = lugar_plano(lm)
no_mega = Counter()
for i, l in enumerate(lm):
    for tipo, padrao in CODIGOS.items():
        n = len(re.findall(padrao, l))
        if n:
            no_mega[(secs_mega[i], tipo)] += n
print("MEGA_PROMPT:", ", ".join(f"{s} {t} x{n}" for (s, t), n in sorted(no_mega.items())))
if dict(no_mega) != {("§4.1", "fonte"): 1, ("§8.4", "economico"): 1}:
    erros.append("MEGA_PROMPT: os códigos não são os dois que a P-27 indica")

# 4. T1.1 e T3.1
if any(re.search(p, l11) for p in CODIGOS.values()):
    erros.append("a T1.1 escreve um código")
l31 = next(l for l in lp if l.startswith("| T3.1 |"))
if l31.count("(pelo PRESSUPOSTO P-27, estes dois testes usam um código sintético") != 1:
    erros.append("T3.1 sem a remissão para o PRESSUPOSTO P-27")

# 5. Contagens e número de linhas
cont = {
    "D-xx": len(re.findall(r"(?m)^### D-\d{2} ", td)),
    "P-xx": len(re.findall(r"(?m)^### P-\d{2} ", td)),
    "A-xx": len(re.findall(r"(?m)^\| A-\d{2} \|", td)),
    "abertas": len(re.findall(r"(?m)^- \*\*Estado:\*\* aberta", td)),
    "assumidas": len(re.findall(r"(?m)^- \*\*Estado:\*\* assumida", td)),
    "linhas DUVIDAS": len(td.splitlines()),
    "linhas PLANO": len(tp.splitlines()),
}
esperado = {"D-xx": 53, "P-xx": 27, "A-xx": 17, "abertas": 35, "assumidas": 18,
            "linhas DUVIDAS": 856, "linhas PLANO": 610}
print("Contagens:", cont)
if cont != esperado:
    erros.append(f"contagens {cont} / esperado {esperado}")

print(f"{len(erros)} divergência(s)")
for e in erros:
    print(" -", e)
sys.exit(1 if erros else 0)
```

Resultado esperado depois dos passos 1 a 7 (código de saída 0):

```text
P-27 (DUVIDAS l. 813): A-04, D-06, D-08, D-18, D-25, D-27, D-29, D-34, D-39, P-07, P-09, P-13, P-14, T3.1, T4.3, §2.1, §2.3, §3.3
T1.1 (PLANO l. 480): A-04, D-06, D-08, D-18, D-25, D-27, D-29, D-34, D-39, P-07, P-09, P-13, P-14, T3.1, T4.3, §2.1, §2.3, §3.3
DUVIDAS l. 99 (D-08): 2 código(s) do tipo fonte
DUVIDAS l. 273 (D-25): 2 código(s) do tipo fonte
DUVIDAS l. 294 (D-27): 2 código(s) do tipo centro
DUVIDAS l. 313 (D-29): 1 código(s) do tipo economico
DUVIDAS l. 313 (D-29): 1 código(s) do tipo item_sap
DUVIDAS l. 673 (P-07): 2 código(s) do tipo centro
DUVIDAS l. 687 (P-09): 1 código(s) do tipo economico
DUVIDAS l. 715 (P-13): 2 código(s) do tipo fonte
DUVIDAS l. 827 (A-04): 2 código(s) do tipo fonte
PLANO l. 73 (§2.1): 2 código(s) do tipo fonte
PLANO l. 94 (§2.3): 2 código(s) do tipo fonte
PLANO l. 388 (§3.3): 3 código(s) do tipo fonte
PLANO l. 519 (T3.1): 2 código(s) do tipo economico
MEGA_PROMPT: §4.1 fonte x1, §8.4 economico x1
Contagens: {'D-xx': 53, 'P-xx': 27, 'A-xx': 17, 'abertas': 35, 'assumidas': 18, 'linhas DUVIDAS': 856, 'linhas PLANO': 610}
0 divergência(s)
```

Antes dos passos, o mesmo script dá 18 divergências (código 1): 11 de lugares com códigos fora da lista da P-27 (em 10 linhas; a l. 313 conta duas vezes, uma por tipo de código), as 6 frases da P-27 em falta e a T3.1 sem remissão. As duas listas eram iguais antes, mas só com 8 lugares.

**Verificações dos planos anteriores, a correr também** (scripts das secções 6 do `docs/planos/E-020_correcao.md` e do `docs/planos/E-021_correcao.md`):

- `verificar_E021.py`: 0 divergências (código 0). As duas listas passam a ter 14 identificadores (D-06, D-08, D-18, D-25, D-27, D-29, D-34, D-39, P-07, P-09, P-13, P-14, T3.1, T4.3; o script do E-021 não conta o item A nem as secções), e as linhas com números de 9 dígitos ou decimais são as mesmas 8 da saída esperada desse plano.
- `verificar_E020.py`: 0 divergências (código 0). Este plano não toca na tabela-resumo, nos títulos nem no "Bloqueia". Com o E-023 aplicado, a saída deixa de ter as duas linhas "nota" do Mapa.

O planeador correu os três scripts sobre os ficheiros atuais (E-022: 18; E-020 e E-021: 0) e sobre cópias, no seu scratchpad, com os passos deste plano e os do E-023 aplicados, nas duas ordens (os três dão 0, com as saídas acima). Na cópia, cada texto atual aparecia uma só vez e nenhum texto novo existia antes.

O que o script não verifica: que os quatro padrões apanham todos os códigos possíveis de cada tipo (apanham todos os que hoje estão no `PLANO.md` e no `DUVIDAS.md`, que são os do registo) e o sentido das frases para lá das palavras conferidas.

## 7. Ordem

Independente do E-023, que só muda o `DUVIDAS.md` nas l. 850 e 856. Este plano muda o `DUVIDAS.md` nas l. 813, 814 e 816 e o `PLANO.md` nas l. 480 e 519, e nenhuma outra.
