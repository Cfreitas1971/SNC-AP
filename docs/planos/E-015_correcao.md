# E-015 — Plano de correção: citação "coerente com a restante informação de detalhe" (P-26 e D-17)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação, N-1). Gravidade: menor.
> Executa: criador.

## 1. Confirmação

**Confirmado.** O `DUVIDAS.md` l. 806 (P-26, "Pergunta", ponto 1) põe entre aspas "coerente com a restante informação de detalhe" e atribui a frase a DDORC-003 a 010, DFC-005, BLC-044, DR-001 e DR-025. Nenhuma destas regras tem essa frase. Texto literal no documento de regras de 2026 (`dados\NT2026\NT2026n1_Regras de Validacao.cleaned.pdf`; "p. N" = página do PDF, convenção da L2; conferido no texto extraído pelo validador, `%TEMP%\claude\<sessão>\scratchpad\V2\rv2026.txt` (pasta temporária da sessão do validador, fora do repositório), marcas `=== PAGINA N ===`):

| Regra | Página | Texto literal |
|---|---|---|
| DDORC-003 a 010 | p. 10 | "“Receitas correntes” deve ser consistente com a restante informação de detalhe recolhida ao abrigo do ficheiro DDORC." (o mesmo para os outros sete agregados) |
| BLC-044 | p. 19 | "Os totais e subtotais do ficheiro BLC devem ser coerentes com o detalhe apresentado." |
| DR-001 | p. 20 | "O "resultado líquido do período" do ficheiro DR deve ser consistente com os respetivos valores de rendimentos e gastos." |
| DR-025 | p. 22 | "Os totais e subtotais da DR devem ser coerentes com o detalhe apresentado." |
| DFC-005* | p. 23 | "O valor apresentado em cada rubrica agregadora deve ser coerente com os valores apresentados nas correspondentes rubricas." |

No texto extraído, "restante informação de detalhe" só aparece nas 8 linhas DDORC-003 a 010 (p. 10), sempre com "consistente"; "coerente com a restante" não aparece.

## 2. Causa

Generalização da redação das DDORC-003 a 010 às outras cinco regras, sem voltar ao documento de regras. A nota L2 tem a redação certa de cada uma (D-L2-12, l. 427; tabela 2.5, l. 209 e 221). A frase entrou na P-26 com o plano `docs/planos/E-007_correcao.md` (l. 499) e já estava, na forma "a restante informação de detalhe", no campo "Fonte" da D-17.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 806 (P-26, "Pergunta") | Frase entre aspas atribuída às cinco regras | Passo 1 |
| `DUVIDAS.md` l. 195 (D-17, "Fonte") | "DDORC-003 a 010, DFC-005, BLC-044, DR-001 e DR-025 remetem para "a restante informação de detalhe"" | Passo 2 |
| `DUVIDAS.md` l. 198 (D-17, "Bloqueia") e l. 807 (P-26, "Porquê") | Só listam as regras, sem citação | Nenhuma |
| `docs/leituras/L2_regras_2026.md` l. 209, 221, 427, 508 | Redação certa | Nenhuma |
| `docs/planos/E-007_correcao.md` l. 499 | Origem do texto da P-26 | Não se edita: é registo de um plano já verificado. Fica referido aqui |
| `PLANO.md` | Não cita a frase (`restante informação` não aparece) | Nenhuma |

A correção tira as aspas da P-26 e dá a página de cada regra; na D-17 cita a redação de cada uma. Não muda o sentido da pergunta: continua a perguntar se a aplicação usa as fórmulas das tabelas fonte e só verifica as fórmulas a que uma regra numerada se refere.

## 4. Regras para o criador

- Ferramenta Edit. Os dois passos substituem um fragmento de uma linha; não acrescentam nem apagam linhas.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — P-26, "Pergunta", ponto 1

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(1) As regras que mandam um agregado ser "coerente com a restante informação de detalhe" (DDORC-003 a 010, DFC-005, BLC-044, DR-001, DR-025) não dão a fórmula.
```

- **Texto novo exato:**

```text
(1) As regras que mandam um agregado ou um total ser consistente ou coerente com o detalhe do ficheiro (DDORC-003 a 010, regras 2026 p. 10; DFC-005, p. 23; BLC-044, p. 19; DR-001, p. 20; DR-025, p. 22) não dão a fórmula.
```

### Passo 2 — D-17, "Fonte"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
DDORC-003 a 010, DFC-005, BLC-044, DR-001 e DR-025 remetem para "a restante informação de detalhe" sem dar a fórmula (L2 2.5, D-L2-12);
```

- **Texto novo exato:**

```text
DDORC-003 a 010 remetem para "a restante informação de detalhe recolhida ao abrigo do ficheiro DDORC" (regras 2026 p. 10), DFC-005 para "os valores apresentados nas correspondentes rubricas" (p. 23), BLC-044 e DR-025 para "o detalhe apresentado" (p. 19 e p. 22) e DR-001 para "os respetivos valores de rendimentos e gastos" (p. 20), sem dar a fórmula (L2 2.5, D-L2-12);
```

## 6. Verificação (validador)

Comandos só de leitura (PowerShell 5.1):

```powershell
$d = 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md'
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'coerente com a restante informação').Count            # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'remetem para "a restante informação de detalhe" sem').Count  # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'DR-001, p. 20; DR-025, p. 22) não dão a fórmula.').Count    # 1 (l. 806)
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'recolhida ao abrigo do ficheiro DDORC" (regras 2026 p. 10)').Count  # 1 (l. 195)
(Get-Content -LiteralPath $d -Encoding UTF8).Count                                                                          # 856, como antes
$t = "$env:TEMP\claude\<sessão>\scratchpad\V2\rv2026.txt"   # pasta temporária da sessão do validador; <sessão> = a da extração
(Select-String -LiteralPath $t -Encoding UTF8 -Pattern 'restante\s+informação\s+de\s+detalhe').Count                    # 8 (DDORC-003 a 010)
(Select-String -LiteralPath $t -Encoding UTF8 -Pattern 'coerente\s+com\s+a\s+restante').Count                            # 0
```

Conferir no PDF, pelas páginas da tabela da secção 1, o texto de cada uma das cinco regras. As contagens do resumo do `DUVIDAS.md` (l. 13–17: 35 abertas, 18 assumidas, 27 perguntas, 17 itens A) não mudam.

## 7. Ordem

Independente dos outros quatro planos: nenhum toca nas linhas 195 e 806 do `DUVIDAS.md`. O E-016 muda a l. 800 (P-25) e o E-017 a l. 813 (P-27); sem texto em comum.
