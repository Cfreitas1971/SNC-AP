# E-011 — Plano de correção: composição das 29 linhas do layout do DTAS

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador.

## 1. Confirmação

**Confirmado.** `PLANO.md` l. 315: "29 no layout: 20 rubricas editáveis (`DTAS111` a `DTAS251`), 14 agregadoras e 2 macro rubricas calculadas […], o título "0103 Segurança Social das quais:" e a linha "Soma"". A soma dá 20 + 14 + 2 + 1 + 1 = 38, não 29.

Fonte: L1 2.5, DTAS, "Linhas" (transcrição do layout 5, requisitos 2026 p. 21, com a correspondência aos códigos de `RubricasDTAS` feita pela L1 pela designação, porque o PDF não traz os códigos). As 29 linhas, pela ordem do layout:

| Tipo de linha | N.º | Linhas |
|---|---|---|
| Macro rubrica | 2 | `DTAS1` Despesas Correntes; `DTAS2` Despesas de Capital |
| Só agregadora (tem 2 ou 3 rubricas por baixo) | 5 | `DTAS11`, `DTAS12`, `DTAS13`, `DTAS17`, `DTAS22` |
| Rubrica (editável) | 20 | `DTAS111` a `DTAS251`; 9 delas partilham a linha com a sua agregadora, que só tem essa rubrica: `DTAS14`/`141`, `15`/`151`, `16`/`161`, `18`/`181`, `19`/`191`, `21`/`211`, `23`/`231`, `24`/`241`, `25`/`251` |
| Título | 1 | "0103 Segurança Social das quais:" (sem código) |
| Total | 1 | "Soma" (sem código) |
| **Total** | **29** | 2 + 5 + 20 + 1 + 1 |

As 14 agregadoras da tabela (L5 B.1) = 5 com linha própria + 9 partilhadas. Coincide com o validador ("20 rubricas + 2 macro + 5 linhas de grupo + título + Soma").

## 2. Causa

O planeador somou os níveis da tabela fonte (`RubricasDTAS`: 2 macro, 14 agregadoras, 20 rubricas, L5 2.6) às linhas de apresentação e manteve o total de linhas do layout (29, L1 2.5), sem ver que 9 agregadoras não têm linha própria no layout.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 315 (2.10, DTAS, "Linhas") | Decomposição errada | Passo 1 |
| `PLANO.md` l. 536 (T4.2) | "29 linhas […] (2.10)": o número está certo, mas herda a decomposição de 2.10 e a verificação não a testa | Passo 2 (verificação das linhas) |
| `DUVIDAS.md`, `CLAUDE.md` | Não decompõem as linhas do DTAS | Nenhuma |
| DDORC e DFC em 2.10 | Os números citados (76 rubricas, 21 agregadoras, 2 macro; 41/43 rubricas, 12 agregadoras) são da tabela fonte, não de linhas do layout | Nenhuma |

## 4. Regras para o criador

- Ferramenta Edit; passo 1 substitui uma linha inteira; passo 2 é um fragmento único dentro da linha da T4.2 (não mexer nas barras `|` da tabela).
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — PLANO 2.10, DTAS, linhas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Linhas:** 29 no layout: 20 rubricas editáveis (`DTAS111` a `DTAS251`), 14 agregadoras e 2 macro rubricas calculadas (somas, `RubricasDTAS`, L5 B.1), o título "0103 Segurança Social das quais:" e a linha "Soma" (apresentação, sem código) (L1 2.5).
```

- **Texto novo exato:**

```text
- **Linhas:** 29 no layout (L1 2.5, DTAS, "Linhas"): 2 de macro rubrica (`DTAS1`, `DTAS2`); 5 só de agregadora (`DTAS11`, `DTAS12`, `DTAS13`, `DTAS17`, `DTAS22`); 20 de rubrica editável (`DTAS111` a `DTAS251`), 9 das quais partilham a linha com a sua agregadora, que só tem essa rubrica (`DTAS14`, `DTAS15`, `DTAS16`, `DTAS18`, `DTAS19`, `DTAS21`, `DTAS23`, `DTAS24`, `DTAS25`); o título "0103 Segurança Social das quais:"; e a linha "Soma" (2 + 5 + 20 + 1 + 1 = 29). As 2 macro rubricas e as 14 agregadoras de `RubricasDTAS` calculam-se por soma (L5 B.1); o título e a "Soma" são linhas de apresentação, sem código. A correspondência entre as linhas do layout e os códigos é da L1, pela designação: o PDF não traz os códigos.
```

### Passo 2 — T4.2, verificação das linhas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
| Teste de ponta a ponta: DTAS de setembro convertido (2027)
```

- **Texto novo exato:**

```text
| Teste das linhas: o formulário mostra as 29 linhas pela ordem do layout, com a composição de 2.10, e só as 20 linhas de rubrica são editáveis. Teste de ponta a ponta: DTAS de setembro convertido (2027)
```

## 6. Verificação (validador)

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern '14 agregadoras e 2 macro rubricas calculadas'` não devolve nada.
2. `-Pattern '2 + 5 + 20 + 1 + 1 = 29'` devolve 1 linha (2.10).
3. Conferir com a tabela "Linhas" da L1 2.5 (DTAS): 29 linhas, das quais 2 "macro", 5 "agregadora", 11 "rubrica", 9 "agregadora e rubrica", 1 "título" e 1 "total geral" (11 + 9 = 20 rubricas; 5 + 9 = 14 agregadoras).
4. `-Pattern 'Teste das linhas: o formulário mostra as 29 linhas'` devolve 1 linha (T4.2), que continua a ter 3 células.

## 7. Ordem

Independente. O E-010 muda a linha da T4.1 e o E-013 a da T4.3; sem texto em comum.
