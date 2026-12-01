# E-021 — Plano de correção: a procura de valores reais da T1.1 não cobre a lista da P-27

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação de E-015 a E-019, N-2). Gravidade: menor.
> Executa: criador. Só muda o `docs/PLANO.md`.
> Este plano não escreve nenhum valor dos ficheiros reais: os lugares indicam-se pela dúvida, pela pergunta ou pela tarefa (P-27).

## 1. Confirmação

**Confirmado.** Comparação das duas listas (script da secção 6, só de leitura):

| Onde | Lugares cujos valores dos ficheiros reais a lista nomeia |
|---|---|
| `DUVIDAS.md` l. 813 (P-27, "Pergunta") | D-18 e D-34 (DFC de outubro); T4.3 (as três diferenças da correção de outubro ao DDORC); D-39 e P-14 (a diferença em `RI01` do DDORC final de outubro); D-06, D-27 e P-07 (as orgânicas do mapa SAP) |
| `PLANO.md` l. 480 (T1.1, coluna "Verificação") | D-18, D-39, T4.3 |

Faltam na T1.1 a D-06, a D-27 e a P-07, com as duas orgânicas (`DUVIDAS.md` l. 79, 294 e 673, as linhas que o registo dá), e também a D-34 e a P-14. A D-34 (l. 364) e a P-14 (l. 722) não têm valores que não estejam já na D-18 (l. 205) e na D-39 (l. 415); entram para as duas listas ficarem iguais. A falta com efeito são as orgânicas.

Conferi também que a lista da P-27 cobre todos os números de 9 dígitos (fora o NIF da EDIA) e todos os valores com duas casas decimais (fora `0,00` e os tamanhos em MB) do `PLANO.md` e do `DUVIDAS.md`: estão só na D-06, D-18, D-27, D-34, D-39, P-07, P-14 e T4.3. Os outros valores com duas casas são tamanhos de ficheiro (`DUVIDAS.md` l. 476; `PLANO.md` l. 218 e 234).

## 2. Causa

As duas listas foram escritas em separado no mesmo plano. O `docs/planos/E-013_correcao.md` enumera os lugares com valores reais (l. 12 a 14 e 32: D-06, D-18, D-27, D-34, D-39, P-07, P-14 e T4.3), de onde saiu a lista da P-27; mas a verificação que propôs para a T1.1 (l. 117 e 172) ficou só com "D-18 e D-39". O E-017 acrescentou à T1.1 o item que o seu erro apontava (a T4.3) e conferiu a lista da P-27 (secção 3, "conferidos, corretos"), mas não comparou as duas. É a mesma causa do E-017: uma lista copiada à mão, sem referência à outra.

A correção faz a T1.1 remeter para a P-27 ("os valores reais que a P-27 enumera") e repetir a lista inteira, para que a procura da Fase 1 não dependa de abrir outro ficheiro. O script da secção 6 compara as duas listas e confirma que nenhum outro lugar do `PLANO.md` ou do `DUVIDAS.md` tem valores do mesmo tipo. Qualquer plano futuro que mude uma das duas listas corre-o.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 480 (T1.1) | Lista incompleta | Passo 1 |
| `PLANO.md` l. 440 (DT-09) | Fala de valores reais em geral, sem lista | Nenhuma |
| `PLANO.md` l. 537 (T4.3) | O teste lê os seus valores das fixtures e remete para a P-27 | Nenhuma |
| `DUVIDAS.md` l. 813 (P-27) | Lista certa (E-017 e secção 1) | Nenhuma |
| `docs/planos/E-013_correcao.md` l. 117 e 172; `docs/planos/E-017_correcao.md` l. 68 | Origem da lista curta; registo de planos já verificados | Não se editam |
| `docs/ERROS.md` l. 33 | O registo do E-021 escreve as duas orgânicas; a P-27 não nomeia o `ERROS.md` entre os documentos que citam valores reais | Fora do âmbito (o `ERROS.md` é do gestor): relatado ao gestor |
| Códigos alfanuméricos dos ficheiros reais que não são orgânicas nem valores monetários (os códigos de `FonteFinanciamento` com letras da P-13, l. 715, e da A-04, l. 827; o código económico de 10 caracteres da P-09, l. 687) | A P-27 não os nomeia; dois deles estão também no MEGA_PROMPT (l. 64 e 231). Se contam como "valores dos ficheiros reais" a manter fora dos testes é matéria da P-27, para a pessoa decidir | Nenhuma neste plano; relatado ao gestor |

Nota para a Fase 3: se a resposta à P-07 levar uma orgânica aprovada para um ficheiro versionado de `app/` (mapeamento), a procura da T1.1 passa a encontrá-la. Nessa altura decide-se, no plano da Fase 3, como a procura trata esse ficheiro. Este plano não o decide.

## 4. Regras para o criador

- Ferramenta Edit, só no `docs/PLANO.md`. O passo substitui um fragmento da l. 480; não acrescenta nem apaga linhas (o ficheiro continua com 610 linhas).
- Se o texto atual não aparecer exatamente uma vez, parar e relatar.

## 5. Passos

### Passo 1 — T1.1, coluna "Verificação" (l. 480)

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
contém os valores reais citados na D-18, na D-39 e na T4.3 (procura feita pelo validador)
```

- **Texto novo exato:**

```text
contém os valores reais que a P-27 enumera, citados na D-06, na D-18, na D-27, na D-34, na D-39, na P-07, na P-14 e na T4.3 (procura feita pelo validador)
```

## 6. Verificação (validador)

Script Python, só de leitura: guardar no scratchpad do validador (nunca no projeto) como `verificar_E021.py` e correr `python <scratchpad>\verificar_E021.py`. Sem argumentos lê `C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md` e `C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md`. Compara a lista da T1.1 com a da P-27 e confirma que cada linha do `PLANO.md` e do `DUVIDAS.md` com números de 9 dígitos ou valores com duas casas decimais está num lugar da lista. Mostra só contagens, não os valores.

```python
# Verificação do E-021 (só leitura). Uso: python verificar_E021.py [PLANO.md] [DUVIDAS.md]
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
plano = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md")
duvidas = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r"C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md")
tp = plano.read_text(encoding="utf-8")
td = duvidas.read_text(encoding="utf-8")
lp, ld = tp.split("\n"), td.split("\n")
erros = []
ID = r"\b(?:[DP]-\d{2}|T\d\.\d)\b"

# T1.1: lugares cujos valores reais a procura cobre
t11 = [(i + 1, l) for i, l in enumerate(lp) if l.startswith("| T1.1 |")]
n11, l11 = t11[0]
m = re.search(r"contém os valores reais.*?citados (.*?)\(procura feita pelo validador\)", l11)
ids_t11 = set(re.findall(ID, m.group(1))) if m else set()

# P-27, "Pergunta": lugares onde o PLANO e o DUVIDAS citam valores reais
n27, l27 = next((i + 1, l) for i, l in enumerate(ld) if l.startswith("- **Pergunta:** A restrição 9"))
m = re.search(r"citam alguns \((.*?)\); as notas", l27)
ids_p27 = set(re.findall(ID, m.group(1))) if m else set()

print(f"T1.1 (PLANO l. {n11}):", ", ".join(sorted(ids_t11)))
print(f"P-27 (DUVIDAS l. {n27}):", ", ".join(sorted(ids_p27)))
if len(t11) != 1 or not ids_p27 or ids_t11 != ids_p27:
    erros.append(f"listas diferentes: só na T1.1 {sorted(ids_t11 - ids_p27)}; só na P-27 {sorted(ids_p27 - ids_t11)}")

# Onde há números de 9 dígitos (fora o NIF da EDIA) e valores com 2 casas decimais
# (fora 0,00 e tamanhos em MB): cada lugar tem de estar na lista da T1.1
NOVE = r"\b\d{9}\b"
DECIMAL = r"\b\d{4,}\.\d{2}\b|\b\d+,\d{2}\b(?! MB)"
for nome, linhas, cab in [("DUVIDAS", ld, r"^### ([DP]-\d{2}) "), ("PLANO", lp, r"^\| (T\d\.\d) \|")]:
    sec = None
    for i, l in enumerate(linhas):
        if nome == "DUVIDAS":
            h = re.match(cab, l)
            if h:
                sec = h.group(1)
            elif l.startswith("#"):
                sec = None
        else:
            h = re.match(cab, l)
            sec = h.group(1) if h else None
        nove = [x for x in re.findall(NOVE, l) if x != "503450189"]
        dec = [x for x in re.findall(DECIMAL, l) if x != "0,00"]
        if nove or dec:
            print(f"{nome} l. {i + 1} ({sec}): {len(nove)} número(s) de 9 dígitos, {len(dec)} valor(es) decimais")
            if sec not in ids_t11:
                erros.append(f"{nome} l. {i + 1} ({sec}) tem valores e não está na lista da T1.1")

# Texto antigo e contagem de linhas
if tp.count("citados na D-18, na D-39 e na T4.3") != 0:
    erros.append("texto antigo ainda presente")
if len(tp.splitlines()) != 610:
    erros.append(f"PLANO com {len(tp.splitlines())} linhas (esperado 610)")

print(f"{len(erros)} divergência(s)")
for e in erros:
    print(" -", e)
sys.exit(1 if erros else 0)
```

Resultado esperado depois do passo 1 (código de saída 0):

```text
T1.1 (PLANO l. 480): D-06, D-18, D-27, D-34, D-39, P-07, P-14, T4.3
P-27 (DUVIDAS l. 813): D-06, D-18, D-27, D-34, D-39, P-07, P-14, T4.3
DUVIDAS l. 79 (D-06): 2 número(s) de 9 dígitos, 0 valor(es) decimais
DUVIDAS l. 205 (D-18): 0 número(s) de 9 dígitos, 6 valor(es) decimais
DUVIDAS l. 294 (D-27): 2 número(s) de 9 dígitos, 0 valor(es) decimais
DUVIDAS l. 364 (D-34): 0 número(s) de 9 dígitos, 4 valor(es) decimais
DUVIDAS l. 415 (D-39): 0 número(s) de 9 dígitos, 1 valor(es) decimais
DUVIDAS l. 673 (P-07): 2 número(s) de 9 dígitos, 0 valor(es) decimais
DUVIDAS l. 722 (P-14): 0 número(s) de 9 dígitos, 1 valor(es) decimais
PLANO l. 537 (T4.3): 0 número(s) de 9 dígitos, 3 valor(es) decimais
0 divergência(s)
```

Antes do passo, o mesmo script dá 7 divergências (código 1): as listas diferentes (faltam D-06, D-27, D-34, P-07 e P-14), uma por cada uma dessas cinco linhas do `DUVIDAS.md` e o texto antigo presente. O planeador correu-o sobre os ficheiros atuais (7) e sobre cópias, no seu scratchpad, com este passo e os do E-020 aplicados (0, com a saída acima); o texto atual aparecia uma só vez.

As contagens do resumo do `DUVIDAS.md` (53 dúvidas, 35 abertas, 18 assumidas, 27 perguntas, 17 pressupostos A) não mudam: este plano não toca no `DUVIDAS.md`.

## 7. Ordem

Independente do E-020, que só muda o `DUVIDAS.md` (l. 593, 607, 608, 615, 617, 619, 625 e 849) e não mexe na l. 813 que o script lê. No `PLANO.md` este plano muda só a l. 480.
