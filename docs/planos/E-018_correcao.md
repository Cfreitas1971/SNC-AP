# E-018 — Plano de correção: as linhas "Pressupostos" e "Perguntas" das fases não cobrem o que o `DUVIDAS.md` diz bloquear

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação, N-4). Gravidade: menor.
> Executa: criador.

## 1. Confirmação

**Confirmado**, em todos os pontos do registo. Listagem só de leitura (scripts da secção 6) das linhas `- **Pressupostos:**`, `- **Perguntas:**` e `- **Dúvidas:**` do `PLANO.md` (l. 491, 492, 509, 510, 526, 527, 541, 542, 558, 559, 572, 579) e do campo "Bloqueia" de cada D-xx e P-xx do `DUVIDAS.md`. Faltas, fase a fase:

| Fase | O que o `DUVIDAS.md` diz bloquear a fase (linha) | Falta em "Pressupostos" | Falta em "Perguntas" |
|---|---|---|---|
| 1 | D-48 "Fase 1 e Fase 2 (como se rotulam estas fixtures)" (l. 507); P-21 "rótulo das fixtures AFT (Fases 1 e 2)" (l. 773); D-53, se recusada a linha L4 D20 ou L5 5.1 e 4.3 (l. 557) | D-48, D-53 | P-21 |
| 2 | D-07 "Fase 2 (validação contra a tabela)" (l. 91); D-48 (l. 507); P-21 (l. 773); D-53, linhas D-L2-10, D-L2-20, D-L2-21, D-L2-23, L3 D14 e L4 N7, L4 D16, L4 D21, L5 5.13 e N8 (l. 557) | D-07, D-48, D-53 | P-11 (a D-07 é `aberta → P-11`), P-21 |
| 3 | D-07 "Fase 3 (conversão do DFC)" (l. 91); D-53, linhas D-L2-10, L4 N6 (l. 557) | D-07, D-53 | — ("P-07 a P-13" já inclui a P-11) |
| 4 | D-15 "Fase 4 (DFC-005 no formulário DFC, T4.4)" (l. 179); P-25 "o ponto 1 também a Fase 4" (l. 801); D-31 "Fase 4 (formulário DTAS)" (l. 335); D-32 "Fase 4" (l. 345); D-53, linhas L4 N6, L3 D13 (l. 557) | D-15, D-31, D-32, D-53 | P-25 |
| 5 | D-01 "Fase 5 (fila: o CPLC é o primeiro ficheiro do ano)" (l. 29); D-05 "Fase 5 (fila)" (l. 69); D-26 "Fase 5 (fila do arranque de 2027)" (l. 284); D-36 "Fase 5 (fila)" (l. 387); P-03 "Fase 5 (fila de arranque de 2027)" (l. 647); P-23 "fila da Fase 5" (l. 787); D-53, linhas L4 D3, D-L1-05 (l. 557) | D-01, D-05, D-26, D-36, D-53 | P-03, P-12 (a D-36 é `aberta → P-12`), P-23 |
| 6 | D-36 "Fase 6 (painel)" (l. 387); D-53, linhas L5 5.1 e 4.3, D-L1-05 (l. 557) | D-36, D-53 | P-12 |

Mais: a D-26 não é citada em parte nenhuma do `PLANO.md` (nenhuma ocorrência de `D-26`), e a D-53/A-17 não está em nenhuma fase. A P-12 nas Fases 5 e 6 não está na lista do validador; segue da mesma regra que ele aplicou à D-07 e à P-11 (a pergunta de que depende uma dúvida aberta da fase).

Verificado também, sem falta: a D-07 diz "A Fase 1 só remove o atributo" (l. 91), por isso não entra na Fase 1; a D-14 "nenhuma fase" já está na Fase 2 (fixa o que a T2.2 guarda); a D-49 e a P-24 ("nenhuma fase") estão na linha da Fase 7.

**Caso a caso, com a fonte — acrescentar ao PLANO ou corrigir o "Bloqueia":**

- D-15 e P-25 na Fase 4: a T4.4 verifica a DFC-005 "no NT2026" (`PLANO.md` l. 538); a vigência da DFC-005 é o ponto 1 da P-25. O "Bloqueia" está certo: acrescenta-se ao PLANO.
- D-01, D-26 e P-03 na Fase 5: a T5.4 ordena a fila "com CPLC primeiro" (l. 553); um ou dois CPLC por ano (CPLC-005, RV p. 6) muda a fila de arranque. Certo: acrescenta-se.
- D-05 e P-23 na Fase 5: a T5.4 dá avisos de dependência (A-06); BLC, DR, DAPL e DFC mensais ou só trimestrais mudam o que entra na fila (requisitos 2026 p. 9). Certo: acrescenta-se.
- D-07 e P-11 nas Fases 2 e 3: a T2.5 confere rubricas contra a tabela do perfil (l. 504) e a T3.4 remove DFC42/DFC43 (l. 522). Certo: acrescenta-se.
- D-48 e P-21 nas Fases 1 e 2: as fixtures reais criam-se na Fase 1 (T1.6, T1.8) e o risco R-02 (l. 588) manda guardar o desfecho de cada uma; a Fase 2 compara com os relatórios reais (T2.6). O efeito na Fase 1 é só o rótulo das fixtures, não o critério XSD. Certo: acrescenta-se.
- D-36 nas Fases 5 e 6: o envio do DPPI (facultativo, requisitos 2026 Tabela 1) e dos EC muda a fila (T5.4) e o painel (T6.1). Certo: acrescenta-se, com a P-12.
- D-31 e D-32 na Fase 4: o formulário DTAS (T4.2) preenche `Passivo` e os intervalos novos. Certo: acrescenta-se.
- D-53/A-17: como as outras dúvidas `assumida → A-xx`, entra na linha "Pressupostos" de cada fase que o seu "Bloqueia" nomeia para as linhas da tabela, se recusadas. Certo: acrescenta-se às Fases 1 a 6.
- O "Bloqueia" de três perguntas é mais estreito do que o das dúvidas abertas que delas dependem: P-11 (l. 703, sem a Fase 2 da D-07), P-12 (l. 710, sem as Fases 5 e 6 da D-36) e P-19 (l. 759, sem a Fase 6 da D-10, que já está na linha da Fase 6). É a mesma falta de cruzamento entre os dois ficheiros, vista do lado do `DUVIDAS.md`: corrige-se o "Bloqueia" dessas três perguntas (passos 11 a 13). O texto das perguntas não muda.

## 2. Causa

As linhas de fase do `PLANO.md` e os campos "Bloqueia" do `DUVIDAS.md` foram mantidos em separado, sem regra escrita nem cruzamento. As correções E-006 e E-007 acrescentaram fases a campos "Bloqueia" (por exemplo a Fase 4 da D-15 e da P-25, "DFC-005 no formulário DFC") sem atualizar as linhas das fases; outras faltas (D-01, D-05, D-07, D-26, D-36, D-48, D-53) já vinham de antes.

Regra que este plano aplica e que o validador pode conferir:

- **R1.** A linha "Pressupostos" de cada fase tem todas as D-xx cujo "Bloqueia" nomeia essa fase (a D-53 pelas fases que o seu "Bloqueia" nomeia para as linhas da tabela).
- **R2.** A linha "Perguntas" de cada fase tem todas as P-xx cujo "Bloqueia" nomeia essa fase e todas as P-xx de que depende uma D-xx `aberta` da linha "Pressupostos". (A D-06 e a D-44 estão `assumida → P-xx`, "confirma-se com a resposta": a P-07 não entra na Fase 1, como a P-20 não entraria na Fase 5 só pela D-44.)
- **R3.** O "Bloqueia" de cada P-xx nomeia as fases das D-xx `abertas` que dela dependem.

Referências a mais, que não são falta e ficam como estão: D-34 na Fase 3, P-13 na Fase 3 (intervalo "P-07 a P-13"), P-16 na Fase 4.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 491, 492, 509, 510, 526, 541, 542, 558, 559, 572 | Faltas da secção 1 | Passos 1 a 10 |
| `PLANO.md` l. 527 (Fase 3, "Perguntas") e l. 579 (Fase 7) | Completas | Nenhuma |
| `DUVIDAS.md` l. 703 (P-11), 710 (P-12), 759 (P-19) | "Bloqueia" mais estreito do que o das dúvidas abertas ligadas | Passos 11 a 13 |
| `PLANO.md` l. 4 e 6 (cabeçalho e convenção) | A convenção ("cada dúvida D-xx leva entre parênteses a P-xx ou A-xx") mantém-se; a D-53 leva "A-17:" e as linhas da tabela | Nenhuma |
| `DUVIDAS.md` l. 13–17 (resumo) | Nenhum estado muda | Nenhuma |

## 4. Regras para o criador

- Ferramenta Edit. Cada passo substitui uma linha inteira por outra; nenhum acrescenta nem apaga linhas.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes entre si.

## 5. Passos

### Passo 1 — Fase 1, "Pressupostos"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** P-01 (instalação), P-02 (pastas), P-27 (git), D-01 (P-03), D-02 (A-01), D-03 (A-02), D-06 (P-07), D-08 (A-04), D-50 (A-14), leitura do critério (A-03), DT-04, DT-07, DT-09.
```

- **Texto novo exato:**

```text
- **Pressupostos:** P-01 (instalação), P-02 (pastas), P-27 (git), D-01 (P-03), D-02 (A-01), D-03 (A-02), D-06 (P-07), D-08 (A-04), D-48 (P-21), D-50 (A-14), D-53 (A-17: linhas L4 D20, L5 5.1 e 4.3), leitura do critério (A-03), DT-04, DT-07, DT-09.
```

### Passo 2 — Fase 1, "Perguntas"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-01, P-02, P-03, P-27.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-01, P-02, P-03, P-21, P-27.
```

### Passo 3 — Fase 2, "Pressupostos"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-04 (P-05), D-11 (P-04), D-12 (A-05), D-14 (A-07), D-15 (P-25), D-16 (P-25), D-17 (P-26), D-18 (P-26), D-19 (P-06), D-20 (P-06), D-21 (P-25), D-22 (A-08), D-23 (P-25), D-24 (A-09), D-25 (P-13), D-51 (A-15), DT-02, DT-05.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-04 (P-05), D-07 (P-11), D-11 (P-04), D-12 (A-05), D-14 (A-07), D-15 (P-25), D-16 (P-25), D-17 (P-26), D-18 (P-26), D-19 (P-06), D-20 (P-06), D-21 (P-25), D-22 (A-08), D-23 (P-25), D-24 (A-09), D-25 (P-13), D-48 (P-21), D-51 (A-15), D-53 (A-17: linhas D-L2-10, D-L2-20, D-L2-21, D-L2-23, L3 D14 e L4 N7, L4 D16, L4 D21, L5 5.13 e N8), DT-02, DT-05.
```

### Passo 4 — Fase 2, "Perguntas"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-04, P-05, P-06, P-13, P-25, P-26.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-04, P-05, P-06, P-11, P-13, P-21, P-25, P-26.
```

### Passo 5 — Fase 3, "Pressupostos"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-27 (P-07), D-28 (P-08), D-29 (P-09), D-30 (A-10), D-31 (P-10), D-32 (P-10), D-33 (P-11), D-34 (P-11), D-35 (P-12), D-36 (P-12), D-37 (A-11), D-38 (A-12).
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-07 (P-11), D-27 (P-07), D-28 (P-08), D-29 (P-09), D-30 (A-10), D-31 (P-10), D-32 (P-10), D-33 (P-11), D-34 (P-11), D-35 (P-12), D-36 (P-12), D-37 (A-11), D-38 (A-12), D-53 (A-17: linhas D-L2-10, L4 N6).
```

### Passo 6 — Fase 4, "Pressupostos"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-17 (P-26), D-18 (P-26), D-34 (P-11), D-39 (P-14), D-40 (P-15), D-42 (P-17).
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-15 (P-25), D-17 (P-26), D-18 (P-26), D-31 (P-10), D-32 (P-10), D-34 (P-11), D-39 (P-14), D-40 (P-15), D-42 (P-17), D-53 (A-17: linhas L4 N6, L3 D13).
```

### Passo 7 — Fase 4, "Perguntas"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-10, P-11, P-14, P-15, P-16, P-17, P-26.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-10, P-11, P-14, P-15, P-16, P-17, P-25, P-26.
```

### Passo 8 — Fase 5, "Pressupostos"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-09 (P-18), D-10 (P-19), D-13 (A-06), D-43 (P-20), D-44 (P-20), D-45 (P-20), D-46 (P-20, P-21), D-47 (A-13), DT-01, DT-08, DT-10, DT-11.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-01 (P-03), D-05 (P-23), D-09 (P-18), D-10 (P-19), D-13 (A-06), D-26 (P-03), D-36 (P-12), D-43 (P-20), D-44 (P-20), D-45 (P-20), D-46 (P-20, P-21), D-47 (A-13), D-53 (A-17: linhas L4 D3, D-L1-05), DT-01, DT-08, DT-10, DT-11.
```

### Passo 9 — Fase 5, "Perguntas"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-18, P-19, P-20, P-21.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-03, P-12, P-18, P-19, P-20, P-21, P-23.
```

### Passo 10 — Fase 6, "Pressupostos" e "Perguntas" (uma só linha)

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-05 (P-23), D-09 (P-18), D-10 (P-19). **Perguntas:** P-18, P-19, P-22, P-23.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-05 (P-23), D-09 (P-18), D-10 (P-19), D-36 (P-12), D-53 (A-17: linhas L5 5.1 e 4.3, D-L1-05). **Perguntas:** P-12, P-18, P-19, P-22, P-23.
```

### Passo 11 — P-11, "Bloqueia"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3 (DFC) e Fase 4 (formulário DFC). Não bloqueia janeiro.
```

- **Texto novo exato:**

```text
- **Bloqueia:** Fase 2 (DFC42 e DFC43 contra a tabela do perfil NT2026, D-07), Fase 3 (DFC) e Fase 4 (formulário DFC). Não bloqueia janeiro.
```

### Passo 12 — P-12, "Bloqueia"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3 (EC e DPPI).
```

- **Texto novo exato:**

```text
- **Bloqueia:** Fase 3 (EC e DPPI); Fase 5 (fila) e Fase 6 (painel), pelo envio do EC e do DPPI (D-36).
```

### Passo 13 — P-19, "Bloqueia"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 5 (texto do aviso).
```

- **Texto novo exato:**

```text
- **Bloqueia:** Fase 5 (texto do aviso); Fase 6 (D-10).
```

## 6. Verificação (validador)

Scripts só de leitura (PowerShell 5.1). O primeiro lista as referências de cada linha de fase do `PLANO.md`; o segundo, o "Bloqueia" de cada D-xx e P-xx do `DUVIDAS.md`.

```powershell
$p = Get-Content -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md' -Encoding UTF8
$fase = $null
for ($i = 0; $i -lt $p.Count; $i++) { if ($p[$i] -match '^### Fase (\d)') { $fase = $Matches[1] } elseif ($p[$i] -match '^- \*\*(Pressupostos|Perguntas|D\S+vidas):\*\*') { "Fase $fase, l. $($i+1): " + (([regex]::Matches($p[$i], '\b[DPA]-\d{2}\b') | ForEach-Object { $_.Value } | Sort-Object -Unique) -join ' ') } }
```

Resultado esperado depois dos passos 1 a 10 (as linhas não mudam de número; "P-07 a P-13" lista só os extremos):

```text
Fase 1, l. 491: A-01 A-02 A-03 A-04 A-14 A-17 D-01 D-02 D-03 D-06 D-08 D-48 D-50 D-53 P-01 P-02 P-03 P-07 P-21 P-27
Fase 1, l. 492: P-01 P-02 P-03 P-21 P-27
Fase 2, l. 509: A-05 A-07 A-08 A-09 A-15 A-17 D-04 D-07 D-11 D-12 D-14 D-15 D-16 D-17 D-18 D-19 D-20 D-21 D-22 D-23 D-24 D-25 D-48 D-51 D-53 P-04 P-05 P-06 P-11 P-13 P-21 P-25 P-26
Fase 2, l. 510: P-04 P-05 P-06 P-11 P-13 P-21 P-25 P-26
Fase 3, l. 526: A-10 A-11 A-12 A-17 D-07 D-27 D-28 D-29 D-30 D-31 D-32 D-33 D-34 D-35 D-36 D-37 D-38 D-53 P-07 P-08 P-09 P-10 P-11 P-12
Fase 3, l. 527: P-07 P-13
Fase 4, l. 541: A-17 D-15 D-17 D-18 D-31 D-32 D-34 D-39 D-40 D-42 D-53 P-10 P-11 P-14 P-15 P-17 P-25 P-26
Fase 4, l. 542: P-10 P-11 P-14 P-15 P-16 P-17 P-25 P-26
Fase 5, l. 558: A-06 A-13 A-17 D-01 D-05 D-09 D-10 D-13 D-26 D-36 D-43 D-44 D-45 D-46 D-47 D-53 P-03 P-12 P-18 P-19 P-20 P-21 P-23
Fase 5, l. 559: P-03 P-12 P-18 P-19 P-20 P-21 P-23
Fase 6, l. 572: A-17 D-05 D-09 D-10 D-36 D-53 P-12 P-18 P-19 P-22 P-23
Fase 7, l. 579: A-16 D-49 D-52 P-24
```

```powershell
$d = Get-Content -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md' -Encoding UTF8
$id = $null
foreach ($l in $d) { if ($l -match '^### ([DP]-\d{2}) ') { $id = $Matches[1] } elseif ($id -and $l -match '^- \*\*Bloqueia:\*\* (.*)$') { "$id | $($Matches[1])"; $id = $null } }
```

Com as duas listagens, conferir R1, R2 e R3 da secção 2 para as Fases 1 a 6: cada D-xx que nomeia a fase está na linha "Pressupostos" dela; cada P-xx que nomeia a fase, ou de que depende uma D-xx `aberta` da linha, está na linha "Perguntas"; o "Bloqueia" de P-11, P-12 e P-19 nomeia as fases das dúvidas ligadas (D-07, D-36, D-10). As únicas referências a mais são as da secção 2 (D-34 na Fase 3, P-13 na Fase 3, P-16 na Fase 4).

Contagens e existência (devem dar 53, 27, 17, 35, 18, 856 e 610, como antes):

```powershell
$d = 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md'
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^### D-\d{2} ').Count
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^### P-\d{2} ').Count
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^\| A-\d{2} \|').Count
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^- \*\*Estado:\*\* aberta').Count
(Select-String -LiteralPath $d -Encoding UTF8 -Pattern '^- \*\*Estado:\*\* assumida').Count
(Get-Content -LiteralPath $d -Encoding UTF8).Count
(Get-Content -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md' -Encoding UTF8).Count
(Select-String -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md' -Encoding UTF8 -SimpleMatch -Pattern 'D-26 (P-03)').Count   # 1 (l. 558)
```

## 7. Ordem

Independente dos outros quatro planos. No `PLANO.md` só muda as l. 491, 492, 509, 510, 526, 541, 542, 558, 559 e 572; o E-017 muda a l. 480 (T1.1). No `DUVIDAS.md` só muda as l. 703, 710 e 759; o E-015 muda as l. 195 e 806, o E-016 a l. 800, o E-017 a l. 813 e o E-019 as l. 146, 149 e 828. Os passos 1 a 13 são independentes entre si.
