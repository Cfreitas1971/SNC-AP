# E-060 — Plano de correção: linhas "Pressupostos" das Fases 1, 3 e 6 sem todas as DT que as tarefas usam

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, reverificação final, N-5). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado**, conferindo cada DT citada nas tabelas de tarefas da secção 6 do `PLANO.md` com a linha "Pressupostos" da mesma fase:

| Fase | DT nas tarefas | DT na linha "Pressupostos" (antes) | Falta |
|---|---|---|---|
| 1 | T1.1 DT-09; T1.4 DT-12; T1.6 DT-07; T1.8 DT-06; T1.9 DT-04 | DT-04, DT-07, DT-09 | DT-06, DT-12 |
| 2 | T2.2 DT-02 (o catálogo com os códigos eliminados e inativados é a DT-05) | DT-02, DT-05 | — |
| 3 | T3.1 DT-03 | nenhuma | DT-03 |
| 4 | nenhuma | nenhuma | — |
| 5 | T5.2 DT-01, DT-08, DT-11; T5.5 DT-10; T5.7 DT-13 | DT-01, DT-08, DT-10, DT-11, DT-13 | — |
| 6 | T6.4 DT-03 | nenhuma | DT-03 |
| 7 | nenhuma | — (linha "Dúvidas") | — |

O `F1_plano.md` 3.1 e o `DECISOES.md` (l. 9–13) já têm, para a Fase 1, DT-04, DT-06, DT-07, DT-09 e DT-12.

## 2. Causa

Da Fase 0: as linhas "Pressupostos" foram conferidas (E-007, E-018, E-053) contra as D-xx, P-xx e A-xx, nunca contra as DT citadas nas tarefas.

**Outros sítios:** a tabela acima cobre todas as fases.

## 3. Correção (aplicada)

`docs/PLANO.md`: Fase 1, "Pressupostos": "…, DT-04, DT-06, DT-07, DT-09, DT-12"; Fase 3: acrescenta "DT-03"; Fase 6: acrescenta "DT-03". Cabeça (l. 3): nota de atualização.

## 4. Verificação

Para cada fase, o conjunto das `DT-xx` nas linhas da tabela de tarefas está contido no da linha "Pressupostos" (o validador pode repetir a contagem com `Select-String -Pattern 'DT-\d\d'` por intervalo de linhas da secção 6).
