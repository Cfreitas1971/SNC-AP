# E-037 — Plano de correção: datas da prioridade 3 (PLANO 5.1)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-2). Gravidade indicada: corrigir antes de fechar.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** No `PLANO.md` 5.1, a linha E2 dizia "prioridades 2 e 3 até sexta 08/01". A prioridade 3 está em E7, "depois de 15/02" (linha E7 da mesma tabela, e "Prioridade 3 (E7)" na lista de regras).

## 2. Causa

A linha E2 foi escrita antes de a prioridade 3 passar para E7 e não foi revista depois. A coluna "Tarefas" de E2 ("T2.6 só no NT2017, pelas prioridades abaixo") também abrangia as três.

Outros sítios (todas as datas da 5.1 conferidas):

| Onde | Texto | Coerente? |
|---|---|---|
| "Se o tempo não chegar" | "Entre 14/12 e 08/01 cabem a prioridade 2 de E2 e toda a E3" | Sim |
| Tabela "Por prazo", 012 (a) | "E2 completa (prioridades 1 e 2 …)" | Sim, depois da correção (E2 = prioridades 1 e 2) |
| Linha E7 e "Prioridade 3 (E7)" | depois de 15/02 | Sim |
| Secção 6, nota da ordem | "regras do NT2017 dos períodos 13 e 14, Fase 6 e Fase 7" no fim | Sim |

## 3. Correção (aplicada)

`docs/PLANO.md` 5.1, linha E2: "pelas prioridades abaixo" → "pelas prioridades 1 e 2 abaixo"; "prioridades 2 e 3 até sexta 08/01" → "prioridade 2 até sexta 08/01 (a prioridade 3 fica em E7, E-037)".

## 4. Verificação

Grep `prioridades 2 e 3` em `docs/PLANO.md` e `docs/DUVIDAS.md`: 0. Na 5.1, a prioridade 3 só aparece associada a E7.
