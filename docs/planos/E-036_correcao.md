# E-036 — Plano de correção: regras cruzadas das rejeições reais (PLANO 5.1)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-1). Gravidade indicada: corrigir antes de fechar.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** Procura de `Erro` nos 43 `*_RELATORIO.XML` de `tests/fixtures_reais/2026_plana/` (Grep, só leitura, 2026-11-29). Só 4 relatórios têm `Tipo` `Erro`:

| Relatório | `NumeroDaRegra` com `Erro` |
|---|---|
| `5034501892026002TAFT_RELATORIO.XML` | AFT-004 |
| `5034501892026003TAFT_RELATORIO.XML` | AFT-004 |
| `5034501892026005MDTAS_RELATORIO.XML` | DTAS-001, DTAS-003 |
| `5034501892026008MDFC_RELATORIO (1).XML` | DFC-001, DFC-002 |

A DTAS-004 não aparece em nenhum relatório, com nenhum tipo (Grep `DTAS-00[0-9]` nos 43). São quatro regras cruzadas: AFT-004 (com o BLC), DTAS-003 (com o BA), DFC-001 e DFC-002 (com o DDORC). A DTAS-001 é dentro do ficheiro.

O `PLANO.md` estava certo noutros sítios (2.7, l. 245; R-01): "AFT-004, DTAS-003, DFC-001, DFC-002".

## 2. Causa

Ao escrever a "Opção" da 5.1, o planeador juntou a DTAS-004 por ser gémea da DTAS-003 (mesmo emparelhamento com o BA, contas fixas, D-14) e contou-a entre as regras das rejeições. Não conferiu a lista com os relatórios.

Outros sítios: Grep `DTAS-004` em `docs/PLANO.md` e `docs/DUVIDAS.md`. Aparece em 1.3 (confirmação visual), 2.10 (cruzadas que uma correção pode quebrar, l. 320), D-14 e A-07: nenhum a associa às rejeições. Sem outra ocorrência a corrigir.

## 3. Correção (aplicada)

`docs/PLANO.md` 5.1, "Opção, fora da proposta base": "cinco regras" passa a "quatro regras"; a lista passa a DTAS-003, DFC-001, DFC-002 e AFT-004; diz quais são os únicos `Erro` dos 43 relatórios; diz que a DTAS-001 é dentro do ficheiro (prioridade 1) e que a DTAS-004 não entra; "estas cinco" passa a "estas quatro regras cruzadas". Liga a opção à P-33 (E-040).

## 4. Verificação

1. Grep `cinco regras` em `docs/PLANO.md`: só a T4.2 ("com as cinco regras a passar", as cinco regras do formulário DTAS, que não têm a ver com este erro); nenhuma na 5.1.
2. A opção da 5.1 lista exatamente AFT-004, DTAS-003, DFC-001 e DFC-002, e só cita a DTAS-004 para a excluir.
3. Repetir o Grep `<Tipo>Erro</Tipo>` (com 2 linhas a seguir) nos `*_RELATORIO*` da pasta plana: 6 ocorrências em 4 ficheiros, com os códigos da tabela acima.
