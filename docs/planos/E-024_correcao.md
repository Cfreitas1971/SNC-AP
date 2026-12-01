# E-024 — Plano de correção: "`totalDigits` 18" sem dizer em que tipos

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo planeador (plano da Fase 1). Gravidade: menor.
> Executa: **planeador** (o erro está em documentos do planeador: `docs/PLANO.md` e `docs/DUVIDAS.md`). Verifica: validador. O `docs/planos/F1_plano.md` não muda (já está preciso, T1.4 tabela P7 e teste g).

## 1. Confirmação

**Confirmado.** O `docs/PLANO.md`, T1.4 (l. 483), diz duas vezes "`totalDigits` 18" sem nomear os tipos:

- coluna "O que criar": "P7 (só no perfil NT2017: os 7 elementos e `totalDigits` 18, E-003, D-08)";
- verificação (g): "… o `Programa` de BA e DODES não muda, `totalDigits` = 18".

Lida à letra, a verificação (g) pede que **todos** os `totalDigits` da cópia de 2017 valham 18. Os originais têm três (Grep `totalDigits|simpleType name` nos `TiposDadosS3CP`, 2026-11-29):

| Ficheiro | Tipo | Linha | Valor |
|---|---|---|---|
| `dados\NT2017\NT2017n1_01_TiposDadosS3CP.xsd` | `InteiroMaiorQueZero` (l. 13) | 16 | 14 |
| idem | `DecimalS3CP` (l. 23) | 26 | 14 |
| idem | `DecimalS3CPPositivo` (l. 32) | 35 | 14 |
| `dados\NT2026\NT2026n1_01_TiposDadosS3CP.XSD` | `InteiroMaiorQueZero` (l. 14) | 17 | **14** |
| idem | `DecimalS3CP` (l. 24) | 27 | 18 |
| idem | `DecimalS3CPPositivo` (l. 33) | 36 | 18 |

A P7 replica os tipos do XSD de 2026 (A-04, D-08): só a l. 26 e a l. 35 do original de 2017 passam a 18; o `InteiroMaiorQueZero` fica com 14, como em 2026. Um teste escrito a partir do PLANO falharia, ou levaria a mudar também o `InteiroMaiorQueZero`, o que seria uma correção que nenhuma fonte pede.

## 2. Causa

Abreviação. O texto preciso existe no próprio PLANO (2.3, linha "Todos": "`DecimalS3CP` e `DecimalS3CPPositivo`: `totalDigits` 14 → 18"; 3.3: "`totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`"). Ao resumir a P7 numa célula da T1.4, perdeu-se o nome dos tipos. A mesma abreviação está no `DUVIDAS.md`.

Outros sítios (Grep `totalDigits|18 dígitos|14 dígitos` em todos os `.md` do projeto):

| Onde | Texto | Ação |
|---|---|---|
| `PLANO.md` l. 483, T1.4, coluna "O que criar" | "os 7 elementos e `totalDigits` 18" | Passo 1 |
| `PLANO.md` l. 483, T1.4, verificação (g) | "`totalDigits` = 18" | Passo 2 |
| `DUVIDAS.md` l. 103, D-08, "Interpretações" (a) | "(7 elementos e `totalDigits` 18)" | Passo 3 |
| `DUVIDAS.md` l. 873, A-04 | "`StringAlfaNum3` nos 7 elementos e `totalDigits` 18" | Passo 4 |
| `PLANO.md` l. 104 (2.3) e l. 388 (3.3) | Já nomeiam os dois tipos | Nenhuma |
| `PLANO.md` l. 73 e 385; `MEGA_PROMPT.md` l. 62 | Citação do MEGA_PROMPT ("decimais até 14 dígitos"); o MEGA_PROMPT não se edita | Nenhuma |
| `DUVIDAS.md` l. 101 (D-08, "Lado A") | "`DecimalS3CP` com `totalDigits` 14": nomeia o tipo | Nenhuma |
| `docs/planos/F1_plano.md` l. 64, 334, 344, 579 | Preciso (inclui "= 14 em `InteiroMaiorQueZero`") | Nenhuma (e não se mexe: o criador está a executá-lo) |
| `docs/planos/E-003_correcao.md` l. 32 | Cita o texto da T1.4 tal como foi escrito | Registo de plano já reclassificado: não se edita; a l. 38 do mesmo plano já é precisa |
| `docs/planos/E-007_correcao.md` l. 513 | Cópia antiga da linha A-04 | Registo de plano verificado: não se edita |

## 3. Passos (Edit, planeador)

Cada texto atual tem de aparecer exatamente uma vez; se não, parar.

**Passo 1** — `docs/PLANO.md`, T1.4, coluna "O que criar":
- atual: `P6 e P7 (só no perfil NT2017: os 7 elementos e `totalDigits` 18, E-003, D-08)`
- novo: `P6 e P7 (só no perfil NT2017: os 7 elementos e `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`, que no original de 2017 têm 14 (l. 26 e 35); o `totalDigits` 14 de `InteiroMaiorQueZero` (l. 16) não muda, como no XSD de 2026 (l. 17); E-003, D-08, E-024)`

**Passo 2** — `docs/PLANO.md`, T1.4, verificação (g):
- atual: `o `Programa` de BA e DODES não muda, `totalDigits` = 18;`
- novo: `o `Programa` de BA e DODES não muda, `totalDigits` = 18 em `DecimalS3CP` e `DecimalS3CPPositivo` e = 14 em `InteiroMaiorQueZero` (E-024);`

**Passo 3** — `docs/DUVIDAS.md`, D-08, "Interpretações":
- atual: `(7 elementos e `totalDigits` 18)`
- novo: `(7 elementos e `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`; o `InteiroMaiorQueZero` mantém 14, como no XSD de 2026)`

**Passo 4** — `docs/DUVIDAS.md`, A-04:
- atual: ``StringAlfaNum3` nos 7 elementos e `totalDigits` 18 |`
- novo: ``StringAlfaNum3` nos 7 elementos e `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo` (o `InteiroMaiorQueZero` mantém 14) |`

Nenhum passo acrescenta nem retira linhas.

## 4. Verificação (validador)

1. `Grep 'totalDigits'` em `docs/PLANO.md` e `docs/DUVIDAS.md`: cada ocorrência nomeia o tipo a que se refere (`DecimalS3CP`, `DecimalS3CPPositivo` ou `InteiroMaiorQueZero`) na mesma frase. Esperado: no PLANO, 2.3 (linha "Todos"), 3.3 e duas na T1.4; no DUVIDAS, D-08 ("Lado A" e "Interpretações") e A-04. (Os números de linha deste plano são os de antes da correção; a proposta 5.1, escrita na mesma sessão, desloca as linhas do PLANO a partir da secção 5.)
2. A verificação (g) do PLANO e a do `F1_plano.md` (l. 344) dizem o mesmo sobre `totalDigits` (18 nos dois `Decimal…`, 14 no `InteiroMaiorQueZero`).
3. Na fonte: `Grep 'totalDigits'` nos dois `TiposDadosS3CP` dá as seis linhas da tabela da secção 1.
4. Quando o lote A terminar: na cópia de trabalho `app/normas/nt2017/xsd_trabalho/NT2017n1_01_TiposDadosS3CP.xsd`, `InteiroMaiorQueZero` tem `totalDigits` 14 e os dois `Decimal…` têm 18 (é o teste g do `F1_plano.md`; o planeador não o pode correr antes de o criador gerar as cópias).
5. Os passos não criam nem apagam linhas: cada um substitui texto dentro de uma linha. (A contagem total de linhas do `PLANO.md` e do `DUVIDAS.md` muda nesta sessão, mas pela proposta 5.1 e pela urgência da P-18, não por este plano.)
