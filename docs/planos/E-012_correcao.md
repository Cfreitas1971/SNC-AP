# E-012 — Plano de correção: imprecisões de citação

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador.

O erro tem três partes. Cada uma é confirmada e corrigida em separado.

## 1. Confirmação

### (a) `RubricasDDORC_Desde 2019` "igual" à `_2019` de 2017

**Confirmado.** SHA-256 (PowerShell, só leitura):

| Ficheiro | Bytes | SHA-256 |
|---|---|---|
| `dados\NT2017\NT2017n1_RubricasDDORC_2019.xml` | 29 797 | `491FB557CCCF4B01…` |
| `dados\NT2026\NT2026n1_RubricasDDORC_Desde 2019.xml` | 29 797 | `1BE5024C83EDBB92…` |

Comparação linha a linha (994 linhas cada): a única diferença é a linha 6, `<DataExportacao>2019-01-21T16:05:10.893</DataExportacao>` → `<DataExportacao>2026-01-21T16:05:10.893</DataExportacao>`. A L5 2.6 já o dizia ("difere em 2 bytes […]: só o ano de `Cabecalho/DataExportacao`"); o PLANO l. 322 resumiu como "igual".

### (b) Posição do comentário "preencher com 00000" (D-28)

**Confirmado.** `Grep '00000|Regionalizacao|name="Projeto"'` e leitura das linhas vizinhas nos XSD de BA e DODES:

| XSD | `Atividade` / comentário "000" | `Projeto` / comentário "00000" | `Regionalizacao` |
|---|---|---|---|
| `NT2017n1_01_BA.xsd` | l. 70, sem comentário | l. 71, sem comentário | não existe |
| `NT2017n1_01_DODES.XSD` | l. 86 / l. 87 | l. 88 / l. 89 | não existe |
| `NT2026n1_01_BA.XSD` | l. 72 / l. 73 | l. 74 / l. 75 | l. 76 |
| `NT2026n1_01_DODES.XSD` | l. 88 / l. 89 | l. 90 / l. 91 | l. 92 |

No BA e no DODES de 2026 o comentário está no mesmo sítio: entre `Projeto` e `Regionalizacao`. A D-28 diz que "no DODES refere-se a `Projeto`", citando a L5 5.6 ("pela posição no DODES das duas normas, refere-se a `Projeto`"). A posição só é diferente no DODES de 2017, que não tem `Regionalizacao`.

### (c) Numeração "Tabela 6, 6.8", "7.17", "8.4", "9.7"

**Confirmado.** A L1 2.9 transcreve as Tabelas 6 a 9 do Anexo I com uma coluna "#" (6.1, 6.2, …, 9.16) e diz que "Todas as tabelas têm as colunas "Layout", "Alteração", "Novo", "Esclarecimento"" (L1 2.9, introdução): o número é da transcrição, não do PDF. O PLANO e o DUVIDAS usam estes números (por exemplo PLANO 2.3, coluna "Anexo I"; D-08 "Tabela 6 (6.1, 6.8, 6.9)"; D-09 "Tabela 9 (9.7)"; D-15 "Tabela 7 (7.17, 7.18)"; D-25 "Tabela 8, 8.4") e as linhas "Citações" dos dois cabeçalhos não explicam a convenção. O mesmo acontece com os identificadores X1 a X15 (tabela "Anexo I contra o diff dos XSD" da L1 2.9), usados no PLANO 2.3.

Não consegui renderizar o PDF para o confirmar visualmente (o leitor de PDF precisa de `pdftoppm`, que não está instalado, e esta fase não instala nada); a confirmação vem da própria L1.

## 2. Causa

Citações resumidas a partir das notas sem conferir o detalhe na fonte primária ((a) e (b)), e uso de identificadores internos das notas sem explicar a convenção ((c)). Na parte (b), a inferência da L5 5.6 foi copiada sem verificação contra o XSD.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 322 (2.10, DDORC) | "igual à `_2019`" | Passo 1 |
| `DUVIDAS.md` l. 250 (D-25) | "infere-se pelo nome e pela igualdade de bytes com as de 2026 (L5 2.8)": a `RubricasDDORC` é a exceção (difere no ano da exportação) | Passo 2 |
| `DUVIDAS.md` l. 279 (D-28) | Posição do comentário | Passo 3 |
| `PLANO.md` l. 7 e `DUVIDAS.md` l. 7 (citações) | Convenção não explicada | Passos 4 e 5 |
| `docs/leituras/L5…` 5.6 | Inferência "pela posição no DODES das duas normas" | Não se edita (nota de leitura); a D-28 passa a citar os XSD |
| `PLANO.md` §2.10 DTAS, "L5 B.1" (`RubricasDTAS` "igual" à de 2017) | A L5 2.6 diz que é byte a byte igual (mesmo SHA-256) | Nenhuma |

## 4. Regras para o criador

- Ferramenta Edit. Os passos 1, 2 e 3 substituem fragmentos únicos de uma linha; os passos 4 e 5 substituem a linha inteira.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — (a) PLANO 2.10, DDORC

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
tabela `RubricasDDORC_Desde 2019`, igual à `_2019` de 2017, L5 2.6)
```

- **Texto novo exato:**

```text
tabela `RubricasDDORC_Desde 2019`, com o conteúdo da `_2019` de 2017: só difere no ano de `Cabecalho/DataExportacao`, linha 6, `2019-01-21…` → `2026-01-21…`, L5 2.6; síntese: comparação linha a linha)
```

### Passo 2 — (a) D-25, tabelas do perfil NT2017

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
infere-se pelo nome e pela igualdade de bytes com as de 2026 (L5 2.8).
```

- **Texto novo exato:**

```text
infere-se pelo nome e pela igualdade de bytes com as de 2026, exceto a `RubricasDDORC_2019`, que só difere da de 2026 no ano de `Cabecalho/DataExportacao` (L5 2.6, 2.8).
```

### Passo 3 — (b) D-28, comentário do XSD

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
O comentário "preencher com 00000 caso não se aplique" do XSD do BA de 2026 fica antes de `Regionalizacao`, mas no DODES refere-se a `Projeto` (L5 5.6).
```

- **Texto novo exato:**

```text
Nos XSD de 2026, o comentário "preencher com 00000 caso não se aplique" está, no BA e no DODES, entre `Projeto` e `Regionalizacao` (`NT2026n1_01_BA.XSD` l. 74–76; `NT2026n1_01_DODES.XSD` l. 90–92). No DODES de 2017, que não tem `Regionalizacao`, o mesmo comentário segue-se a `Projeto` (`NT2017n1_01_DODES.XSD` l. 88–89), como o "preencher com 000 caso não se aplique" se segue a `Atividade` (BA de 2026 l. 72–73; DODES de 2017 l. 86–87; DODES de 2026 l. 88–89); o BA de 2017 não tem nenhum dos dois comentários. Em 2026 o comentário pode, por isso, referir-se a `Projeto` (posição que vem do DODES de 2017) ou a `Regionalizacao` (que se lhe segue e também tem 5 dígitos) (síntese: leitura dos quatro XSD).
```

### Passo 4 — (c) PLANO, linha "Citações"

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
> Citações: L1 a L6 são as notas em `docs/leituras/`; "L1 2.4" = secção 2.4 da nota L1; "(p. N)" = página do PDF tal como a nota a cita; "(síntese)" = verificação feita na síntese, só de leitura, com o ficheiro e o elemento indicados.
```

- **Texto novo exato:**

```text
> Citações: L1 a L6 são as notas em `docs/leituras/`; "L1 2.4" = secção 2.4 da nota L1; "(p. N)" = página do PDF tal como a nota a cita; "(síntese)" = verificação feita na síntese, só de leitura, com o ficheiro e o elemento indicados. "Tabela 6 (6.8)", ou só "6.8", "7.17", "8.4", "9.7" = 8.ª linha da Tabela 6 (17.ª da Tabela 7, …) do Anexo I dos requisitos de 2026 (Tabelas 6 a 9, p. 50–56), contada pela ordem em que aparece no PDF: o PDF não numera estas linhas (as tabelas só têm as colunas "Layout", "Alteração", "Novo" e "Esclarecimento"); o número é o da transcrição na L1 2.9 (coluna "#"). "X1" a "X15" são as linhas da tabela "Anexo I contra o diff dos XSD" da mesma secção da L1. "D-L1-nn", "C-L2-n", "N-L2-n", "L3 D1", "L4 C1" e semelhantes são os identificadores das dúvidas, contradições e notas de cada nota de leitura.
```

### Passo 5 — (c) DUVIDAS, linha "Citações"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
> Citações: "L1 2.4" = nota L1, secção 2.4; "(p. N)" = página do PDF tal como a nota a cita; "RV p. N" e "NT p. N" = regras e Norma Técnica de 2017 (nota L4); "(síntese)" = verificação feita na síntese da Fase 0, só de leitura, com o ficheiro e o elemento indicados.
```

- **Texto novo exato:**

```text
> Citações: "L1 2.4" = nota L1, secção 2.4; "(p. N)" = página do PDF tal como a nota a cita; "RV p. N" e "NT p. N" = regras e Norma Técnica de 2017 (nota L4); "(síntese)" = verificação feita na síntese da Fase 0, só de leitura, com o ficheiro e o elemento indicados. "Tabela 6 (6.8)", ou só "6.8", "7.17", "8.4", "9.7" = 8.ª linha da Tabela 6 (17.ª da Tabela 7, …) do Anexo I dos requisitos de 2026 (p. 50–56), contada pela ordem em que aparece no PDF: o PDF não numera estas linhas; o número é o da transcrição na L1 2.9 (coluna "#").
```

## 6. Verificação (validador)

1. (a) `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern 'igual à `_2019` de 2017'` não devolve nada; `-Pattern 'no ano de `Cabecalho/DataExportacao`'` devolve 1 linha no PLANO (2.10, DDORC) e 1 no DUVIDAS (D-25). Repetir (só leitura):

```powershell
$a = Get-Content -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\dados\NT2017\NT2017n1_RubricasDDORC_2019.xml' -Encoding UTF8
$b = Get-Content -LiteralPath 'C:\Dev\EDIA\SNC-AP_Report\dados\NT2026\NT2026n1_RubricasDDORC_Desde 2019.xml' -Encoding UTF8
for ($i = 0; $i -lt [Math]::Max($a.Count, $b.Count); $i++) { if ($a[$i] -ne $b[$i]) { "l. $($i+1): $($a[$i].Trim()) | $($b[$i].Trim())" } }
```

Esperado: só a linha 6.

2. (b) `-Pattern 'no DODES refere-se a `Projeto`'` não devolve nada no DUVIDAS; `-Pattern 'NT2026n1_01_DODES.XSD` l. 90–92'` devolve 1 linha (D-28). Conferir as linhas citadas com `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\dados\NT2026\NT2026n1_01_DODES.XSD -Pattern '00000|Regionalizacao|name="Projeto"'` (e o mesmo para os outros três XSD da tabela da secção 1).
3. (c) As linhas "Citações" dos dois ficheiros contêm "o PDF não numera estas linhas" (`-Pattern 'o PDF não numera estas linhas'` devolve 1 linha em cada ficheiro). Conferir na L1 2.9 que a Tabela 6 tem 13 linhas numeradas (6.1 a 6.13) e que a introdução da secção lista as quatro colunas do PDF.

## 7. Ordem

Independente. Os passos 4 e 5 mudam a linha 7 dos cabeçalhos; o E-007 muda as linhas 4 e 6 do PLANO e a linha 4 do DUVIDAS. O passo 2 muda a linha "Tabelas" da D-25 e o passo 3 a linha "Fonte" da D-28; o E-006 só acrescenta uma linha antes do "Bloqueia" da D-25 e não toca na D-28. Sem texto em comum.
