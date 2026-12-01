# E-008 — Plano de correção: datas de validação de 2026 ("dias 16 e 23")

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador.

## 1. Confirmação

**Confirmado.** Leitura de `<DataDeValidacao>` nos 43 ficheiros de `C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026\Report\` (PowerShell, só leitura):

| Período | Ficheiros | `DataDeValidacao` | Dia do mês seguinte |
|---|---|---|---|
| CPLC (anual, `000A`) | 1 | 2026-02-20 | — (anual) |
| T001 (AI, AFT) | 3 | 2026-04-20 | 20 |
| T001 (PI) | 1 | **2026-10-12** | exceção: seis meses depois |
| T002 (AI, AFT, PI) | 4 | 2026-07-18 | 18 |
| T003 (AI, AFT, PI) | 4 | 2026-10-20 | 20 |
| 005 (DTAS) | 1 | 2026-06-22 | **22** |
| 008 | 10 | 2026-09-16, 17 e 18 | 16 a 18 |
| 009 | 9 | 2026-10-20 | 20 |
| 010 | 10 | 2026-11-20 | 20 |

Dias observados: 16 a 22, todos depois do dia 15; nenhum 23. O único depois do dia 20 é o DTAS de 005 (22/06/2026), cujo relatório é de rejeição: `Erro` DTAS-001 e `Erro` DTAS-003 (leitura de `Report\5034501892026005MDTAS_RELATORIO.XML`). O PI de T001 foi validado a 2026-10-12. Coincide com o validador.

## 2. Causa

O PLANO e o DUVIDAS copiaram a frase da L6 2.9 n.º 7 ("todas as gerações e validações observadas são entre os dias 16 e 23 do mês seguinte") e tiraram-lhe "gerações". O dia 23 vem de datas de geração (`Cabecalho/Data` do DTAS de 005, 2026-06-23T09:42:17, e do DFC de 009, 2026-11-23T15:44:32), não de validações; e a frase ignora a exceção do PI de T001, que a própria L6 2.7.6 regista.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 247 (2.7, ACRESCENTA) | "Todas as validações de 2026 entre os dias 16 e 23" | Passo 1 |
| `DUVIDAS.md` l. 112 (D-09, "Prática observada") | Idem | Passo 2 |
| `DUVIDAS.md` l. 694 (P-18, "Porquê") | "foram todas entre os dias 16 e 23" | Passo 3 |
| `docs/leituras/L6_ficheiros_reais_design.md`, 2.9 n.º 7 | Também inexata para as gerações: o dia de `Cabecalho/Data` vai de 9 (DPPI de 008, 2026-09-09) a 23 (DTAS de 005, 2026-06-23), e o DFC de 009 foi gerado a 2026-11-23, dois meses depois do período (síntese: leitura do `Cabecalho/Data` dos reportes da pasta real) | Não se edita (as notas são do planeador e ficam como registo da leitura); o PLANO e o DUVIDAS deixam de depender dela para este facto e passam a citar a verificação direta. A L6 2.7.6 (lista de datas por período, "Todas depois do dia 15") está certa |
| `CLAUDE.md` | Não tem a frase | Nenhuma |

## 4. Regras para o criador

- Ferramenta Edit; `old_string` = "Texto atual exato", `new_string` = "Texto novo exato". O passo 3 é um fragmento de linha: substituir só esse fragmento.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — PLANO 2.7

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- Todas as validações de 2026 entre os dias 16 e 23 do mês seguinte (L6 2.7.6; D-09).
```

- **Texto novo exato:**

```text
- As validações de 2026 (`DataDeValidacao` dos relatórios) caem entre os dias 16 e 22 do mês seguinte ao período, ou ao fim do trimestre, sempre depois do dia 15; só o DTAS de 005 passa do dia 20 (22/06/2026, rejeitado com DTAS-001 e DTAS-003). Exceções: o PI de T001, validado a 12/10/2026 (D-10), e o CPLC, anual, a 20/02/2026 (síntese: `DataDeValidacao` dos 43 ficheiros de `Report\`; L6 2.7.6; D-09).
```

### Passo 2 — D-09, prática observada

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Prática observada:** todas as validações de 2026 entre os dias 16 e 23 do mês seguinte (L6 2.7.6).
```

- **Texto novo exato:**

```text
- **Prática observada:** as validações de 2026 (`DataDeValidacao` dos relatórios) caem entre os dias 16 e 22 do mês seguinte ao período, ou ao fim do trimestre, sempre depois do dia 15; só o DTAS de 005 passa do dia 20 (22/06/2026, rejeitado com DTAS-001 e DTAS-003). Exceções: o PI de T001, validado a 12/10/2026 (D-10), e o CPLC, anual, a 20/02/2026 (síntese: `DataDeValidacao` dos 43 ficheiros de `Report\`; L6 2.7.6).
```

### Passo 3 — P-18, porquê

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
as validações de 2026 foram todas entre os dias 16 e 23 (D-09).
```

- **Texto novo exato:**

```text
as validações de 2026 foram entre os dias 16 e 22 do mês seguinte, sempre depois do dia 15 (D-09).
```

## 6. Verificação (validador)

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md, C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md -SimpleMatch -Pattern '16 e 23'` não devolve nada.
2. `Select-String` com `-Pattern 'entre os dias 16 e 22'` devolve 3 linhas: PLANO 2.7, D-09 e P-18.
3. Repetir a leitura das datas (só leitura) e conferir com a tabela da secção 1:

```powershell
$d = 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026\Report'
Get-ChildItem -LiteralPath $d -File | ForEach-Object { $x = [System.IO.File]::ReadAllText($_.FullName); "{0}`t{1}" -f $_.Name, [regex]::Match($x, '<DataDeValidacao>([^<]+)</DataDeValidacao>').Groups[1].Value }
```

## 7. Ordem

Independente dos outros planos (não há texto em comum com o E-006 nem com o E-007: a D-09 já tem "Interpretações" e "Bloqueia", e a P-18 não muda noutro plano).
