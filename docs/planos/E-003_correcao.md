# E-003 — Plano de correção: P7, `Programa` só é numérico no DOREC

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (Fase 0, leituras L3 C1 e L5 4.2).

## 1. Confirmação

**Confirmado** por pesquisa nos originais (síntese, só leitura: `Grep 'name="(Programa|Medida|FonteFinanciamento)"'` em `dados\NT2017`):

| Ficheiro | `Programa` | `Medida` | `FonteFinanciamento` |
|---|---|---|---|
| `NT2017n1_01_BA.xsd` | l. 64 `StringAlfaNum3` | l. 65 `StringNum3` | l. 66 `StringNum3` |
| `NT2017n1_01_DODES.XSD` | l. 82 `StringAlfaNum3` | l. 83 `StringNum3` | l. 84 `StringNum3` |
| `NT2017n1_01_DOREC.XSD` | l. 74 `StringNum3` | l. 75 `StringNum3` | l. 76 `StringNum3` |

O MEGA_PROMPT §4.1 (P7) diz "O XSD de 2017 exige `Medida`, `FonteFinanciamento` e `Programa` numéricos": é exato para `Medida` e `FonteFinanciamento` nos três e para `Programa` só no DOREC. Os requisitos de 2017 (p. 62, Tabela 22) registam a passagem de `Programa` a alfanumérico em BA e DODES (L3 2.8, C1); a NT 2026 (Tabela 6, 6.9) só refere `Programa` para o DOREC (L1 2.9, X8).

## 2. Causa

O §4.1 resume num enunciado único situações que diferem ficheiro a ficheiro, e o resumo esconde a exceção. É a mesma causa do E-004 (grafias dos `xs:include`): factos do §4.1 escritos sem a lista por ficheiro.

## 3. Outros sítios afetados pela mesma causa

| Onde | Efeito |
|---|---|
| MEGA_PROMPT §4.1, P7 | Redação da correção (que elementos se alargam) |
| MEGA_PROMPT §4.1, "Resultado" | "11 registos do BA com `FonteFinanciamento` = `31E`" vale para o BA de 009; o BA de 010 tem 17 com `31E` e 7 com `31F` (L6 2.9 n.º 1) |
| Script dos XSD de trabalho (Fase 1) | Se seguisse o texto do MEGA_PROMPT, "alargaria" um `Programa` que já é alfanumérico, ou trataria os três ficheiros por igual |
| CLAUDE.md | Só remete para P1 a P7, sem detalhe: não está errado, mas a armadilha não está visível |

## 4. Correção

**No `PLANO.md` (feito pelo planeador):** 2.1, linha P7 (CORRIGE + ACRESCENTA); 3.3 (texto atual, facto, evidência, proposta); Fase 1, T1.4: "P7 (só no perfil NT2017: os 7 elementos e `totalDigits` 18, E-003, D-08)" e verificação (g): "no NT2017, `Medida` e `FonteFinanciamento` de BA, DODES, DOREC e `Programa` do DOREC são `StringAlfaNum3`, o `Programa` de BA e DODES não muda, `totalDigits` = 18". `DUVIDAS.md`: D-08 (alcance da P7, assumida).

**No `CLAUDE.md` (criador):** `docs/planos/F0_revisao_CLAUDE.md`, passo 10, ponto "XSD de trabalho (Fase 0)".

**No MEGA_PROMPT (proposta à pessoa):** o texto de `docs/PLANO.md`, secção 3.3, para a linha P7 e para a frase do resultado.

**Instrução para a Fase 1 (criador, quando chegar lá):** a P7 aplica-se por lista explícita de (ficheiro, elemento): (BA, `Medida`), (BA, `FonteFinanciamento`), (DODES, `Medida`), (DODES, `FonteFinanciamento`), (DOREC, `Programa`), (DOREC, `Medida`), (DOREC, `FonteFinanciamento`), mais `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo` do `TiposDadosS3CP` de 2017; o `CORRECOES.md` gerado lista os 7 pares.

## 5. Verificação (validador)

1. Repetir o `Grep` da secção 1 e conferir as 9 linhas.
2. `docs/PLANO.md`: a linha P7 da tabela 2.1 diz "`Programa` numérico **só no DOREC**"; T1.4 (g) tem os 7 elementos e o caso "o `Programa` de BA e DODES não muda".
3. Depois do F0: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -SimpleMatch -Pattern 'só é numérico no DOREC'` devolve 1 linha.
4. Na Fase 1: o teste T1.4 (g) passa, e o `CORRECOES.md` gerado lista exatamente os 7 pares.
