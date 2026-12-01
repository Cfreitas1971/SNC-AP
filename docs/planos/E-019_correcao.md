# E-019 — Plano de correção: tipo de mensagem da BLC-002 no período 014 (A-05 e D-12)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação, N-5). Gravidade: menor.
> Executa: criador.

## 1. Confirmação

**Confirmado.** O `DUVIDAS.md` l. 828 (A-05) diz "BA-008 e BLC-002: aviso nos períodos 001 e 002, erro de 003 a 013", e a l. 149 (D-12, PRESSUPOSTO) "aviso nos períodos 001 e 002; erro de 003 a 013". O intervalo "003 a 013" serve à BA-008, mas não à BLC-002. Fontes ("regras 2026 p. N" = página do PDF, convenção da L2; texto conferido em `rv2026.txt` e `rq2026.txt` da pasta `%TEMP%\claude\<sessão>\scratchpad\V2\`, pasta temporária da sessão do validador, fora do repositório):

| Fonte | Texto |
|---|---|
| BA-008, regras 2026 p. 8 | Tipo "Erro/Aviso" (nota 1); "Aplicável aos períodos 1 a 13 do ano N." |
| Nota 1, regras 2026 p. 8 | "a regra BA-008 será aplicada com aviso nos primeiros dois meses do ano, passando a erro nos meses seguintes" |
| BLC-002, regras 2026 p. 17 | "O "resultado líquido do período" do ficheiro BLC deve ser coincidente com o "resultado líquido do período" do ficheiro DR." Tipo "Erro/Aviso" (nota 9); sem restrição de períodos |
| Nota 9, regras 2026 p. 17 | "a regra BLC-002 será também aplicada com aviso nos primeiros dois meses do ano (no caso de as entidades enviarem o ficheiro BLC mensalmente)" |
| Requisitos 2026 p. 10 | "O período 13 (apenas balancete) e período 14 (todos os ficheiros)"; "Em relação ao período 13, apenas é submetido o balancete analítico" |

O BLC não tem período 13 e tem o 14. A A-05 e o PRESSUPOSTO da D-12 não dizem que tipo de mensagem tem a BLC-002 no 014, e dão-lhe um 013 que não existe.

## 2. Causa

A A-05 e o PRESSUPOSTO copiaram a leitura da nota L2 (D-L2-05, l. 413: "aviso nos períodos 001 e 002, erro de 003 a 013"), que vem do ponto de vista do BA ("Aplicável aos períodos 1 a 13"), e aplicaram-na à BLC-002 sem ter em conta os períodos do BLC.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 146 (D-12, "Interpretações") | Diz só da BA-008 que não se aplica ao 014; nada sobre os períodos da BLC-002 | Passo 1 |
| `DUVIDAS.md` l. 149 (D-12, PRESSUPOSTO) | "erro de 003 a 013" para as duas regras | Passo 2 |
| `DUVIDAS.md` l. 828 (A-05) | Idem | Passo 3 |
| `DUVIDAS.md` l. 147 (D-12, "Bloqueia") | "tipo de mensagem de BA-008 e BLC-002 no catálogo NT2026, T2.2": correto | Nenhuma |
| `DUVIDAS.md` l. 175 (D-15, ponto 3) e l. 800 (P-25, "Porquê", ponto 1) | "a BLC-002 passa a aviso nos dois primeiros meses": correto | Nenhuma |
| `PLANO.md` l. 151 (2.4) e l. 501 (T2.2) | "aviso nos dois primeiros meses"; o teste da T2.2 só cobre a BA-008 em 001, 002 e 003: correto | Nenhuma |
| `docs/leituras/L2_regras_2026.md` l. 413 (D-L2-05) | Mesma frase "erro de 003 a 013" | Não se edita: nota de leitura (fora do âmbito desta ronda). Fica referido aqui |

**Não é decisão nova.** O PRESSUPOSTO atual já é a interpretação (a) da D-12 ("primeiros dois meses" = períodos 001 e 002 do `Ano`). Nessa interpretação o 014 não é um dos dois primeiros meses, e o tipo "Erro/Aviso" com a nota 9 dá erro fora deles; o passo 2 só o escreve e retira o 013 que o BLC não tem. A A-05 continua a ser um pressuposto para aceitação: se a pessoa a recusar, bloqueia a T2.2 como antes. A interpretação (b) mantém-se na D-12 sem alteração.

## 4. Regras para o criador

- Ferramenta Edit. O passo 1 substitui um fragmento de uma linha; os passos 2 e 3 substituem uma linha inteira. Nenhum acrescenta nem apaga linhas.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — D-12, "Interpretações"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
Nas duas, a BA-008 não se aplica ao período 014 ("Aplicável aos períodos 1 a 13").
```

- **Texto novo exato:**

```text
Nas duas, a BA-008 não se aplica ao período 014 ("Aplicável aos períodos 1 a 13", regras 2026 p. 8). A BLC-002 não restringe períodos (regras 2026 p. 17); o BLC não tem período 13 e tem o 14 (requisitos 2026 p. 10: "O período 13 (apenas balancete) e período 14 (todos os ficheiros)").
```

### Passo 2 — D-12, PRESSUPOSTO

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **PRESSUPOSTO:** aviso nos períodos 001 e 002; erro de 003 a 013.
```

- **Texto novo exato:**

```text
- **PRESSUPOSTO:** (a). BA-008: aviso nos períodos 001 e 002; erro de 003 a 013; não se aplica ao 014. BLC-002: aviso nos períodos 001 e 002; erro de 003 a 012 e no 014 (o BLC não tem período 13).
```

### Passo 3 — A-05

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| A-05 | D-12 | BA-008 e BLC-002: aviso nos períodos 001 e 002, erro de 003 a 013 | Leitura literal das notas 1 e 9 ("primeiros dois meses do ano") | Fase 2: T2.2 (tipo de mensagem destas duas regras) |
```

- **Texto novo exato:**

```text
| A-05 | D-12 | BA-008: aviso nos períodos 001 e 002, erro de 003 a 013, não se aplica ao 014; BLC-002: aviso nos períodos 001 e 002, erro de 003 a 012 e no 014 (o BLC não tem período 13) | Leitura literal das notas 1 e 9 ("primeiros dois meses do ano"), da BA-008 ("Aplicável aos períodos 1 a 13") e dos períodos do BLC (requisitos 2026 p. 10) | Fase 2: T2.2 (tipo de mensagem destas duas regras) |
```

## 6. Verificação (validador)

Comandos só de leitura (PowerShell 5.1):

```powershell
$d = 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md'
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'BA-008 e BLC-002: aviso nos períodos 001 e 002, erro de 003 a 013').Count   # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern '- **PRESSUPOSTO:** aviso nos períodos 001 e 002; erro de 003 a 013.').Count  # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'erro de 003 a 012 e no 014 (o BLC não tem período 13)').Count               # 2 (l. 149 e 828)
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'A BLC-002 não restringe períodos (regras 2026 p. 17)').Count                # 1 (l. 146)
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^\| A-\d{2} \|').Count                                                                   # 17
(Get-Content -LiteralPath $d -Encoding UTF8).Count                                                                                               # 856, como antes
```

Conferir no PDF: regras 2026 p. 8 (BA-008 e nota 1) e p. 17 (BLC-002 e nota 9); requisitos 2026 p. 10 (períodos 13 e 14). As contagens do resumo do `DUVIDAS.md` não mudam (a D-12 continua `assumida → A-05`).

## 7. Ordem

Independente. Só muda as l. 146, 149 e 828 do `DUVIDAS.md`, que nenhum outro plano toca (o E-018 muda as l. 703, 710 e 759; o E-015, o E-016 e o E-017 as l. 195, 800, 806 e 813).
