# E-023 — Plano de correção: o Mapa das 11 perguntas do §11 dá às perguntas 5 e 11 um estado que a secção não usa

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação de E-020/E-021, N-2). Gravidade: menor.
> Executa: criador. Só muda o `docs/DUVIDAS.md` (l. 850 e 856).

## 1. Confirmação

**Confirmado.** Script da secção 6 (só de leitura) e leitura das linhas citadas:

| Pergunta do §11 | Mapa ("Estado") | Título da pergunta | Tabela-resumo (coluna §11) |
|---|---|---|---|
| 5 → P-03 | l. 850: "cai na forma original; fica uma residual" | l. 643: "(§11, pergunta 5: muda)" | l. 599: "5 (muda)" |
| 11 → P-21 | l. 856: "cai na forma original; fica uma residual" | l. 769: "(§11, pergunta 11: muda)" | l. 617: "11 (muda)" |

As outras 9 linhas do Mapa (l. 846 a 849 e 851 a 855) têm o mesmo estado do título e da tabela: "mantém-se" ou "muda", às vezes com um qualificativo depois de vírgula ("afinada", "alargada", "reduzida"). "nova" é o estado da tabela-resumo para as perguntas que não vêm do §11. "cai" não aparece em mais nenhum sítio da secção.

**O que a linha tem de útil, e que se mantém:** a pergunta original do §11 já tem resposta nos ficheiros reais e fica só uma pergunta residual.

- **Pergunta 5:** "qual é o nome que o portal aceita de facto?" (MEGA_PROMPT l. 311). Tem resposta no relatório de aceitação (P-03, "Porquê", l. 646: "o relatório real responde à pergunta original"). A residual é a P-03 (l. 645): um só CPLC por ano, antes dos outros, e se alguma vez usaram a forma com mês e dia.
- **Pergunta 11:** "quando estarão na pasta […]?" (MEGA_PROMPT l. 317). Os 43 relatórios já lá estão (P-21, l. 771). A residual são os casos que faltam (l. 771). A coluna "O que mudou" das duas linhas já diz o porquê, e fica como está.

## 2. Causa

A coluna "Estado" do Mapa foi escrita na versão inicial do `DUVIDAS.md` com texto livre, que mistura o estado com a explicação. O `docs/planos/E-001_correcao.md` (l. 47) já regista "cai na forma original" para a pergunta 11. O E-020 criou a regra R4: o estado do §11 tem de ser igual no título, na tabela e no Mapa (`docs/planos/E-020_correcao.md` l. 44). Mas deixou de fora as linhas 5 e 11, por as julgar "mais detalhe, não contradiz" (mesmo plano, l. 36 e 56). O seu script mostra-as como "nota" e não como divergência (l. 304 a 307).

O erro está também nesse plano: aplicou a R4 a 9 das 11 linhas. O E-020 está "corrigido e verificado" e não se edita. Este plano fecha a exceção, e o script da secção 6 confere as 11 linhas sem exceções.

A correção põe "muda" na coluna "Estado" e passa o detalhe ("a pergunta original já tem resposta; fica só uma residual") para o início da coluna "O que mudou", sem tirar nada do que lá estava. Regra que o planeador passa a aplicar, a seguir às R4 e R5 do E-020:

- **R6.** O estado do §11 (no título da pergunta, na coluna §11 da tabela-resumo e na coluna "Estado" do Mapa) é só "mantém(-se)", "muda" ou "nova", seguido, se for preciso, de um qualificativo depois de vírgula, e é o mesmo nos três sítios. A explicação vai para a coluna "O que mudou".

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 850 (Mapa, pergunta 5) | "cai na forma original; fica uma residual" | Passo 1 |
| `DUVIDAS.md` l. 856 (Mapa, pergunta 11) | Idem | Passo 2 |
| `DUVIDAS.md` l. 846 a 849 e 851 a 855 (restantes linhas do Mapa) | Cumprem a R6 | Nenhuma |
| `DUVIDAS.md` l. 599, 617 (tabela) e l. 643, 769 (títulos) | Dizem "muda" | Nenhuma |
| `PLANO.md` | Não repete os estados do Mapa (procura por "cai na forma" e "residual": só o `DUVIDAS.md`, o `ERROS.md` e planos de correção) | Nenhuma |
| `docs/planos/E-001_correcao.md` l. 47 (verificação, ponto 3) | Diz que o Mapa marca a 11 como "cai na forma original"; depois deste plano, deixa de ser verdade à letra | Não se edita nem se volta a correr (registo de um plano já reclassificado) |
| `docs/planos/E-020_correcao.md` l. 36, 56, 304 a 307 e 336 a 337 | A exceção e as duas linhas "nota" da saída esperada | Não se edita (registo de plano verificado); depois deste plano, o script do E-020 dá a mesma saída sem as duas linhas "nota" |

## 4. Regras para o criador

- Ferramenta Edit, só no `docs/DUVIDAS.md`. Cada passo substitui o início de uma linha da tabela do Mapa: não acrescenta nem apaga linhas (o ficheiro continua com 856 linhas). O resto de cada linha (coluna "O que mudou") fica igual.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar.

## 5. Passos

### Passo 1 — Mapa, pergunta 5 (`DUVIDAS.md` l. 850)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| 5 CPLC | cai na forma original; fica uma residual | P-03 |
```

- **Texto novo exato:**

```text
| 5 CPLC | muda | P-03 | A pergunta original já tem resposta e fica só uma residual (um só CPLC por ano, antes dos outros, e a forma com mês e dia).
```

A linha fica: estado "muda", P-03, e na coluna "O que mudou" esta frase seguida do texto que já lá estava ("O S3CP aceitou …").

### Passo 2 — Mapa, pergunta 11 (`DUVIDAS.md` l. 856)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| 11 Relatórios do S3CP | cai na forma original; fica uma residual | P-21 |
```

- **Texto novo exato:**

```text
| 11 Relatórios do S3CP | muda | P-21 | A pergunta original já tem resposta e fica só uma residual.
```

A linha fica: estado "muda", P-21, e na coluna "O que mudou" esta frase seguida do texto que já lá estava ("Os 43 relatórios já estão em `Report\` …").

## 6. Verificação (validador)

Script Python, só de leitura: guardar no scratchpad do validador (nunca no projeto) como `verificar_E023.py` e correr `python -I <scratchpad>\verificar_E023.py`. Sem argumento lê `C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md`. Para cada uma das 11 linhas do Mapa, o script confere que o estado é "mantém", "muda" ou "nova" (com qualificativo opcional) e que é igual ao do título e ao da tabela-resumo. Confere também que as linhas 5 e 11 mantêm o detalhe da pergunta residual, que "cai na forma original" desapareceu e as contagens do resumo.

```python
# Verificação do E-023 (só leitura). Uso: python verificar_E023.py [DUVIDAS.md]
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
caminho = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md")
texto = caminho.read_text(encoding="utf-8")
linhas = texto.split("\n")
erros = []
ESTADOS = {"mantém", "muda", "nova"}


def estado(t):
    # "§11, pergunta 5: muda" ou "5 (muda)" ou "muda" -> ("muda", "")
    t = t.strip().replace("mantém-se", "mantém")
    t = re.sub(r"^(?:§11, pergunta )?\d+(?: \(|: )", "", t).rstrip(")")
    base, _, qual = t.partition(", ")
    return base, qual


# Estado do §11 no título de cada P-xx e na tabela-resumo
titulo, tabela = {}, {}
for l in linhas:
    m = re.match(r"^### (P-\d{2}) — .* \(([^()]*)\)\s*$", l)
    if m and m.group(2).startswith("§11"):
        titulo[m.group(1)] = estado(m.group(2))
    m = re.match(r"^\| (P-\d{2}) \|(?:[^|]*\|){3} (\d+ \([^|]*\)) \|$", l)
    if m:
        tabela[m.group(1)] = estado(m.group(2))

# Mapa: cada linha com o estado do título, e só estados da secção
im = linhas.index("### Mapa das 11 perguntas do MEGA_PROMPT §11")
n = 0
for i in range(im, len(linhas)):
    m = re.match(r"^\| (\d+) [^|]*\| ([^|]*?) \| (P-\d{2}) \| (.*) \|$", linhas[i])
    if not m:
        continue
    n += 1
    num, est, pid, mudou = int(m.group(1)), estado(m.group(2)), m.group(3), m.group(4)
    print(f"Mapa l. {i + 1}: {num} -> {pid}: '{m.group(2)}' | título {titulo.get(pid)} | tabela {tabela.get(pid)}")
    if est[0] not in ESTADOS:
        erros.append(f"Mapa l. {i + 1}: estado '{m.group(2)}' fora de {sorted(ESTADOS)}")
    if est != titulo.get(pid) or est != tabela.get(pid):
        erros.append(f"Mapa l. {i + 1}: '{m.group(2)}' difere do título {titulo.get(pid)} ou da tabela {tabela.get(pid)}")
    if num in (5, 11) and "fica só uma residual" not in mudou:
        erros.append(f"Mapa l. {i + 1}: perdeu o detalhe da pergunta residual")
if n != 11:
    erros.append(f"Mapa com {n} linhas (esperado 11)")
if "cai na forma original" in texto:
    erros.append("texto antigo 'cai na forma original' ainda presente")

cont = {
    "D-xx": len(re.findall(r"(?m)^### D-\d{2} ", texto)),
    "P-xx": len(re.findall(r"(?m)^### P-\d{2} ", texto)),
    "A-xx": len(re.findall(r"(?m)^\| A-\d{2} \|", texto)),
    "abertas": len(re.findall(r"(?m)^- \*\*Estado:\*\* aberta", texto)),
    "assumidas": len(re.findall(r"(?m)^- \*\*Estado:\*\* assumida", texto)),
    "linhas": len(texto.splitlines()),
}
print("Contagens:", cont)
if cont != {"D-xx": 53, "P-xx": 27, "A-xx": 17, "abertas": 35, "assumidas": 18, "linhas": 856}:
    erros.append(f"contagens {cont}")

print(f"{len(erros)} divergência(s)")
for e in erros:
    print(" -", e)
sys.exit(1 if erros else 0)
```

Resultado esperado depois dos passos 1 e 2 (código de saída 0):

```text
Mapa l. 846: 1 -> P-07: 'mantém-se, afinada' | título ('mantém', 'afinada') | tabela ('mantém', 'afinada')
Mapa l. 847: 2 -> P-08: 'mantém-se, afinada' | título ('mantém', 'afinada') | tabela ('mantém', 'afinada')
Mapa l. 848: 3 -> P-10: 'mantém-se, alargada' | título ('mantém', 'alargada') | tabela ('mantém', 'alargada')
Mapa l. 849: 4 -> P-11: 'muda, reduzida' | título ('muda', 'reduzida') | tabela ('muda', 'reduzida')
Mapa l. 850: 5 -> P-03: 'muda' | título ('muda', '') | tabela ('muda', '')
Mapa l. 851: 6 -> P-12: 'muda' | título ('muda', '') | tabela ('muda', '')
Mapa l. 852: 7 -> P-20: 'muda, reduzida' | título ('muda', 'reduzida') | tabela ('muda', 'reduzida')
Mapa l. 853: 8 -> P-01: 'mantém-se' | título ('mantém', '') | tabela ('mantém', '')
Mapa l. 854: 9 -> P-02: 'mantém-se' | título ('mantém', '') | tabela ('mantém', '')
Mapa l. 855: 10 -> P-22: 'mantém-se' | título ('mantém', '') | tabela ('mantém', '')
Mapa l. 856: 11 -> P-21: 'muda' | título ('muda', '') | tabela ('muda', '')
Contagens: {'D-xx': 53, 'P-xx': 27, 'A-xx': 17, 'abertas': 35, 'assumidas': 18, 'linhas': 856}
0 divergência(s)
```

Antes dos passos, o mesmo script dá 7 divergências (código 1), três por cada uma das l. 850 e 856 (estado fora da lista, diferente do título e da tabela, sem a frase "fica só uma residual") e o texto antigo presente.

**Verificações dos planos anteriores, a correr também:**

- `verificar_E020.py` (secção 6 do `docs/planos/E-020_correcao.md`): 0 divergências (código 0), com a saída esperada desse plano menos as duas linhas "nota: Mapa l. 850 …" e "nota: Mapa l. 856 …".
- `verificar_E021.py` (secção 6 do `docs/planos/E-021_correcao.md`): não lê estas linhas; 0 divergências.

O planeador correu os scripts sobre o ficheiro atual (E-023: 7; E-020: 0, com as duas notas) e sobre cópias, no seu scratchpad, com estes passos, sozinhos e com os do E-022, nas duas ordens: E-023, E-020 e E-021 dão 0. Na cópia, cada texto atual aparecia uma só vez e nenhum texto novo existia antes.

## 7. Ordem

Independente do E-022, que muda o `DUVIDAS.md` nas l. 813, 814 e 816 e o `PLANO.md` nas l. 480 e 519. Este plano muda só as l. 850 e 856 do `DUVIDAS.md`.
