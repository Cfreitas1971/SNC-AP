# E-020 — Plano de correção: a tabela-resumo "Perguntas para a pessoa" não bate com o corpo das perguntas

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação de E-015 a E-019, N-1). Gravidade: menor.
> Executa: criador. Só muda o `docs/DUVIDAS.md`.

## 1. Confirmação

**Confirmado**, com uma divergência a mais do que as cinco do registo. Conferi as 27 linhas da tabela (`DUVIDAS.md` l. 597–623), coluna a coluna, com a secção de cada pergunta (título e campo "Bloqueia", l. 629–816), pelo script da secção 6, só de leitura. Regras de comparação:

| Coluna | Comparada com | Regra |
|---|---|---|
| Tema | Título da pergunta (`### P-xx — título (…)`) | As palavras do tema, sem artigos, preposições e conjunções, estão todas no título (o tema pode abreviar) |
| Bloqueia | Campo "Bloqueia" | O mesmo conjunto de fases; "—" na tabela se e só se o corpo diz "nenhuma fase" |
| 15/02 | Campo "Bloqueia" (o corpo não tem campo próprio) | "risco" na tabela se e só se o corpo diz "risco para 15/02"; "Não bloqueia janeiro" no corpo obriga a "—" na tabela |
| §11 | Parêntese do título | O mesmo número e o mesmo estado ("mantém" = "mantém-se") |

Divergências (antes da correção):

| Pergunta | Coluna | Tabela | Corpo |
|---|---|---|---|
| P-11 | Bloqueia | l. 607: Fases 3 e 4 | l. 703: Fases 2, 3 e 4 |
| P-11 | §11 | l. 607: 4 (muda) | l. 699: pergunta 4: muda, reduzida |
| P-12 | Bloqueia | l. 608: Fase 3 | l. 710: Fases 3, 5 e 6 |
| P-19 | Bloqueia | l. 615: Fase 5 | l. 759: Fases 5 e 6 |
| P-21 | Bloqueia | l. 617: Fase 5 | l. 773: Fases 1, 2 e 5 |
| P-23 | Bloqueia | l. 619: Fase 6 | l. 787: Fases 5 e 6 |

As cinco do registo confirmam-se com as linhas que ele dá. A do §11 da P-11 é nova.

Sem divergência: a coluna Tema nas 27 linhas (a P-04, a P-11, a P-14, a P-18 e a P-20 abreviam o título, com as mesmas palavras); a coluna 15/02 onde o corpo fala do assunto (P-11 "Não bloqueia janeiro" ↔ "— (abril)"; P-16 e P-24 "risco para 15/02/2027" ↔ "risco"; P-12 "sim, se houver EC" ↔ "Porquê", l. 709, "o EC de janeiro, se houver contratos, falha no XSD de 2026"); as outras 22 linhas da coluna Bloqueia e as outras 26 da coluna §11.

**O corpo está certo e não muda.** Conferi o "Bloqueia" de cada P-xx com o das D-xx `abertas` que dela dependem (regra R3 do `docs/planos/E-018_correcao.md`): em todas as 27, as fases do corpo são exatamente as dessas dúvidas, ou as da própria pergunta quando nenhuma dúvida depende dela (P-01, P-02, P-22, P-27). As cinco linhas da tabela é que ficaram atrás.

**Ordenação.** A l. 593 diz "Ordenadas pelo que bloqueiam mais cedo." Já antes do erro não se cumpria por inteiro: além das exceções explicadas nas notas da l. 625 (P-13) e da l. 627 (P-25 a P-27), a P-16 e a P-24 não bloqueiam nenhuma fase e nenhuma nota as nomeia. Com a tabela corrigida saem também da ordem a P-11 (Fase 2, depois da P-10, Fase 3), a P-21 (Fase 1, depois da P-20, Fase 5) e a P-23 (Fase 5, depois da P-22, Fase 6). Não se renumera (o PLANO e as dúvidas citam as perguntas pelo número): corrigem-se a frase e a nota da l. 625 (passos 1 e 7) para dizerem o que a tabela faz.

**Mapa das 11 perguntas do MEGA_PROMPT §11** (l. 842–856, na mesma secção). A linha da pergunta 4 (l. 849) diz "muda", como a tabela; o título da P-11 diz "muda, reduzida". Se só a tabela mudasse, as duas tabelas da secção passariam a divergir entre si; por isso o passo 8 corrige também essa linha. As linhas 5 (l. 850, P-03) e 11 (l. 856, P-21) dizem "cai na forma original; fica uma residual" onde o título diz "muda": descrevem a mudança com mais detalhe, não a contradizem, e ficam fora deste erro (o script mostra-as como "nota").

## 2. Causa

A tabela repete o campo "Bloqueia" e o estado do §11 de cada pergunta, sem regra escrita que obrigue a mudá-los juntos e sem verificação que os compare. Os planos que mudaram o "Bloqueia" das perguntas não tocaram na tabela: o E-018 (passos 11 a 13) acrescentou fases à P-11, à P-12 e à P-19, e a sua verificação (secção 6) listou só os campos "Bloqueia", não a tabela. A P-21 e a P-23 já tinham, antes do E-018, fases no corpo que a tabela não tem (registo do E-020). A frase da ordenação é da versão inicial da secção (já é texto atual no `docs/planos/E-007_correcao.md`, l. 434) e não foi revista quando as fases mudaram. Não encontrei o plano que deixou "muda" na tabela e no Mapa para a P-11.

Regras que este plano aplica, e que o planeador passa a aplicar em qualquer plano que mude uma pergunta (continuam a numeração R1 a R3 do E-018):

- **R4.** Cada linha da tabela-resumo tem, da secção da pergunta: o tema (pode abreviar o título), todas as fases do "Bloqueia" e o número e o estado do §11 do título. Um passo que mude o "Bloqueia" ou o título de uma pergunta muda, no mesmo plano, a linha da tabela e, se mudar o estado do §11, a linha do Mapa.
- **R5.** A frase da ordenação diz o que a tabela faz: ordem pela primeira fase que cada pergunta bloqueia, e cada pergunta fora dessa ordem (incluindo as que não bloqueiam nenhuma fase) é nomeada numa nota a seguir à tabela.

O script da secção 6 verifica R4 e R5 e serve para qualquer plano futuro que toque nesta secção.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 607, 608, 615, 617, 619 (tabela) | Coluna Bloqueia; e §11 da P-11 | Passos 2 a 6 |
| `DUVIDAS.md` l. 593 (frase) e l. 625 (nota) | A ordenação declarada não se cumpre | Passos 1 e 7 |
| `DUVIDAS.md` l. 849 (Mapa, pergunta 4) | "muda"; o título diz "muda, reduzida" | Passo 8 |
| `DUVIDAS.md` l. 850 e 856 (Mapa, perguntas 5 e 11) | "cai na forma original; fica uma residual"; o título diz "muda" | Nenhuma: mais detalhe, não contradiz; fora do âmbito, relatado ao gestor |
| `DUVIDAS.md` l. 627 (nota da P-25 à P-27) | Certa: as três bloqueiam as Fases 1, 2 e 4 | Nenhuma |
| `PLANO.md` l. 492, 510, 559 e 572 (linhas "Perguntas") | Já têm a P-21 nas Fases 1 e 2, a P-11 na Fase 2, a P-12, a P-21 e a P-23 na Fase 5, e a P-12 e a P-19 na Fase 6 (E-018, passos 2, 4, 9 e 10) | Nenhuma |
| `docs/planos/E-007_correcao.md`, `E-018_correcao.md` | Registo de planos já verificados | Não se editam |

## 4. Regras para o criador

- Ferramenta Edit, só no `docs/DUVIDAS.md`. Cada passo substitui um texto dentro de uma linha; nenhum acrescenta nem apaga linhas (o ficheiro continua com 856 linhas).
- Copiar os textos dos blocos tal como estão, incluindo os travessões (—), os espaços à volta das barras e as crases.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Os passos são independentes entre si.

## 5. Passos

### Passo 1 — Frase da ordenação (l. 593)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
Ordenadas pelo que bloqueiam mais cedo.
```

- **Texto novo exato:**

```text
Ordenadas pela primeira fase que bloqueiam, com as exceções indicadas nas notas a seguir à tabela; a numeração não muda, porque o PLANO e as dúvidas citam as perguntas pelo número.
```

### Passo 2 — Tabela, P-11 (l. 607): Bloqueia e §11

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-11 | DFC42, DFC43 e sinais | Fases 3 e 4 | — (abril) | 4 (muda) |
```

- **Texto novo exato:**

```text
| P-11 | DFC42, DFC43 e sinais | Fases 2, 3 e 4 | — (abril) | 4 (muda, reduzida) |
```

### Passo 3 — Tabela, P-12 (l. 608): Bloqueia

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-12 | EC e DPPI | Fase 3 | sim, se houver EC | 6 (muda) |
```

- **Texto novo exato:**

```text
| P-12 | EC e DPPI | Fases 3, 5 e 6 | sim, se houver EC | 6 (muda) |
```

### Passo 4 — Tabela, P-19 (l. 615): Bloqueia

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-19 | Envio fora de prazo | Fase 5 | — | nova |
```

- **Texto novo exato:**

```text
| P-19 | Envio fora de prazo | Fases 5 e 6 | — | nova |
```

### Passo 5 — Tabela, P-21 (l. 617): Bloqueia

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-21 | Relatórios do S3CP que faltam | Fase 5 | — | 11 (muda) |
```

- **Texto novo exato:**

```text
| P-21 | Relatórios do S3CP que faltam | Fases 1 e 2 (rótulo das fixtures AFT), Fase 5 | — | 11 (muda) |
```

### Passo 6 — Tabela, P-23 (l. 619): Bloqueia

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-23 | BLC, DR, DAPL e DFC mensais em 2027 | Fase 6 | — | nova |
```

- **Texto novo exato:**

```text
| P-23 | BLC, DR, DAPL e DFC mensais em 2027 | Fases 5 e 6 | — | nova |
```

### Passo 7 — Nota das exceções à ordem (l. 625)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(P-13 bloqueia a Fase 2, mas fica junto das perguntas de dados da Fase 3 porque a resposta vem da mesma pessoa e do mesmo tema.)
```

- **Texto novo exato:**

```text
(Exceções à ordem das fases: a P-13 bloqueia a Fase 2, mas fica junto das perguntas de dados da Fase 3 porque a resposta vem da mesma pessoa e do mesmo tema; a P-11 bloqueia já a Fase 2, a P-21 já a Fase 1 e a P-23 já a Fase 5, mais cedo do que a pergunta que as precede; a P-16 e a P-24 não bloqueiam nenhuma fase: são risco para 15/02/2027.)
```

### Passo 8 — Mapa das 11 perguntas, pergunta 4 (l. 849)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| 4 DFC42 e DFC43 | muda | P-11 |
```

- **Texto novo exato:**

```text
| 4 DFC42 e DFC43 | muda, reduzida | P-11 |
```

## 6. Verificação (validador)

Script Python, só de leitura: guardar no scratchpad do validador (nunca no projeto) como `verificar_E020.py` e correr `python <scratchpad>\verificar_E020.py`. Sem argumento lê `C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md`. Compara cada linha da tabela com a secção da pergunta (regras da secção 1), confere a ordenação contra as notas (R5), o Mapa contra os títulos e as contagens do resumo.

```python
# Verificação do E-020 (só leitura). Uso: python verificar_E020.py [caminho do DUVIDAS.md]
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
caminho = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md")
texto = caminho.read_text(encoding="utf-8")
linhas = texto.split("\n")
erros = []

PARAGEM = {"a", "o", "as", "os", "ao", "aos", "de", "do", "da", "dos", "das",
           "e", "em", "no", "na", "nos", "nas", "para", "que"}


def palavras(t):
    return {w.lower() for w in re.findall(r"\w+", t)} - PARAGEM


def fases(t):
    r = set()
    for m in re.finditer(r"Fases? (\d+(?:(?:, | e )\d+)*)", t):
        r |= {int(x) for x in re.findall(r"\d+", m.group(1))}
    return r


def estado_11(t):
    t = t.strip().replace("mantém-se", "mantém")
    m = re.match(r"(?:§11, pergunta )?(\d+)(?: \(|: )(.*?)\)?$", t)
    return (int(m.group(1)), m.group(2)) if m else (None, t)


# Corpo: título, parêntese e "Bloqueia" de cada P-xx
corpo = {}
for i, l in enumerate(linhas):
    m = re.match(r"^### (P-\d{2}) — (.*) \(([^()]*)\)\s*$", l)
    if not m:
        continue
    bloq = None
    j = i + 1
    while j < len(linhas) and not linhas[j].startswith("### "):
        mb = re.match(r"^- \*\*Bloqueia:\*\* (.*)$", linhas[j])
        if mb:
            bloq = (mb.group(1), j + 1)
        j += 1
    corpo[m.group(1)] = {"titulo": m.group(2), "paren": m.group(3), "bloq": bloq, "linha": i + 1}

# Tabela-resumo, frase da ordenação e notas
ini = linhas.index("## Perguntas para a pessoa")
fim = next(i for i in range(ini, len(linhas)) if linhas[i].startswith("### P-01 "))
tabela = [(i + 1, l) for i, l in enumerate(linhas[ini:fim], start=ini) if re.match(r"^\| P-\d{2} \|", l)]
frase = next(l for l in linhas[ini:fim] if l.startswith("Ordenadas"))
notas = " ".join(l for l in linhas[ini:fim] if l.startswith("("))

if [l.split("|")[1].strip() for _, l in tabela] != [f"P-{n:02d}" for n in range(1, 28)]:
    erros.append("tabela: as linhas não são P-01 a P-27 por ordem")
if sorted(corpo) != [f"P-{n:02d}" for n in range(1, 28)]:
    erros.append("corpo: os títulos não são P-01 a P-27")

maximo, fora = 0, []
for n, l in tabela:
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    pid, tema, bloq_t, d1502, s11 = c
    b = corpo[pid]
    bloq_c, lb = b["bloq"]
    # Tema
    if not palavras(tema) <= palavras(b["titulo"]):
        erros.append(f"{pid} Tema: tabela l. {n} '{tema}' / corpo l. {b['linha']} '{b['titulo']}'")
    # Bloqueia
    ft, fc = fases(bloq_t), fases(bloq_c)
    if ft != fc:
        erros.append(f"{pid} Bloqueia: tabela l. {n} {sorted(ft)} '{bloq_t}' / corpo l. {lb} {sorted(fc)} '{bloq_c}'")
    if (not ft) != ("nenhuma fase" in bloq_c):
        erros.append(f"{pid} Bloqueia: 'nenhuma fase' não coincide (tabela l. {n}, corpo l. {lb})")
    # 15/02 (o corpo só fala disto em "Bloqueia" de algumas perguntas)
    if ("risco" in d1502) != ("risco para 15/02" in bloq_c):
        erros.append(f"{pid} 15/02: tabela l. {n} '{d1502}' / corpo l. {lb} '{bloq_c}'")
    if "Não bloqueia janeiro" in bloq_c and not d1502.startswith("—"):
        erros.append(f"{pid} 15/02: corpo diz 'Não bloqueia janeiro', tabela l. {n} '{d1502}'")
    # §11
    if estado_11(s11) != estado_11(b["paren"]):
        erros.append(f"{pid} §11: tabela l. {n} '{s11}' / corpo l. {b['linha']} '{b['paren']}'")
    # Ordenação: primeira fase que bloqueia
    if not ft or min(ft) < maximo:
        fora.append(pid)
    else:
        maximo = max(maximo, min(ft))

# Exceções declaradas nas notas ("das P-01 a P-24" nomeia a numeração, não exceções)
n2 = notas.replace("das P-01 a P-24", "")
declaradas = set(re.findall(r"P-\d{2}", n2))
for a, z in re.findall(r"\(P-(\d{2}) a P-(\d{2})", n2):
    declaradas |= {f"P-{k:02d}" for k in range(int(a), int(z) + 1)}
if set(fora) != declaradas:
    erros.append(f"ordenação: fora da ordem {sorted(fora)}; declaradas nas notas {sorted(declaradas)}")
if "mais cedo" in frase or "pela primeira fase que bloqueiam" not in frase:
    erros.append(f"ordenação: frase '{frase[:80]}…'")

# Mapa das 11 perguntas: número e estado iguais aos do título da pergunta
im = linhas.index("### Mapa das 11 perguntas do MEGA_PROMPT §11")
notas_mapa = []
for i in range(im, len(linhas)):
    m = re.match(r"^\| (\d+) [^|]*\| ([^|]*?) \| (P-\d{2}) \|", linhas[i])
    if not m:
        continue
    num, est, pid = int(m.group(1)), m.group(2), m.group(3)
    hn, he = estado_11(corpo[pid]["paren"])
    if hn != num:
        erros.append(f"Mapa l. {i + 1}: §11 {num} -> {pid}, mas o título diz pergunta {hn}")
    elif estado_11(f"{num}: {est}")[1] != he:
        if num in (5, 11):
            notas_mapa.append(f"Mapa l. {i + 1}: {pid} '{est}' / título '{corpo[pid]['paren']}' (fora do âmbito do E-020)")
        else:
            erros.append(f"Mapa l. {i + 1}: {pid} estado '{est}' / título '{corpo[pid]['paren']}'")

# Contagens do resumo
cont = {
    "D-xx": len(re.findall(r"(?m)^### D-\d{2} ", texto)),
    "P-xx": len(re.findall(r"(?m)^### P-\d{2} ", texto)),
    "A-xx": len(re.findall(r"(?m)^\| A-\d{2} \|", texto)),
    "abertas": len(re.findall(r"(?m)^- \*\*Estado:\*\* aberta", texto)),
    "assumidas": len(re.findall(r"(?m)^- \*\*Estado:\*\* assumida", texto)),
    "linhas": len(texto.splitlines()),
}
esperado = {"D-xx": 53, "P-xx": 27, "A-xx": 17, "abertas": 35, "assumidas": 18, "linhas": 856}
if cont != esperado:
    erros.append(f"contagens {cont} / esperado {esperado}")

print("Fora da ordem das fases:", ", ".join(fora))
for x in notas_mapa:
    print("nota:", x)
print("Contagens:", cont)
print(f"{len(erros)} divergência(s)")
for e in erros:
    print(" -", e)
sys.exit(1 if erros else 0)
```

Resultado esperado depois dos passos 1 a 8 (código de saída 0):

```text
Fora da ordem das fases: P-11, P-13, P-16, P-21, P-23, P-24, P-25, P-26, P-27
nota: Mapa l. 850: P-03 'cai na forma original; fica uma residual' / título '§11, pergunta 5: muda' (fora do âmbito do E-020)
nota: Mapa l. 856: P-21 'cai na forma original; fica uma residual' / título '§11, pergunta 11: muda' (fora do âmbito do E-020)
Contagens: {'D-xx': 53, 'P-xx': 27, 'A-xx': 17, 'abertas': 35, 'assumidas': 18, 'linhas': 856}
0 divergência(s)
```

Antes dos passos, o mesmo script dá 9 divergências (código 1): as seis da secção 1, a ordenação (P-16 e P-24 fora da ordem sem nota; a frase "mais cedo") e a linha 4 do Mapa. O planeador correu-o sobre o ficheiro atual (9) e sobre uma cópia, no seu scratchpad, com os passos 1 a 8 aplicados (0, com a saída acima); na cópia, cada texto atual aparecia uma só vez e nenhum texto novo existia antes.

O que o script não verifica: a coluna 15/02 nas perguntas cujo corpo não fala da entrega (é um juízo da tabela, sem campo correspondente no corpo) e o sentido do tema para lá das palavras.

## 7. Ordem

Independente do E-021, que só muda o `PLANO.md` (l. 480). No `DUVIDAS.md` este plano muda as l. 593, 607, 608, 615, 617, 619, 625 e 849, e nenhuma outra.
