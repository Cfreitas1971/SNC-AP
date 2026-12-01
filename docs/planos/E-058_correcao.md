# E-058 — Plano de correção: `PLANO.md` §4 diz que as DT se registam "depois de aprovadas"

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, reverificação final, N-3). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** `docs/PLANO.md` §4 (l. 428): "Depois de aprovadas, o criador regista-as em `docs/DECISOES.md`." Mas `docs/planos/F1_plano.md` 3.2 manda registá-las já, "com a marca 'assumida, à espera de aprovação'", e o `docs/DECISOES.md` (l. 9–13) tem as DT-04, DT-06, DT-07, DT-09 e DT-12 com essa marca. Nenhuma DT foi aprovada (`DUVIDAS.md` l. 5; `PLANO.md` §8).

## 2. Causa

A do E-053: uma frase da Fase 0, escrita antes de existir o `F1_plano.md`, ficou com o estado desse momento. O E-053 corrigiu estados e contagens desatualizados, mas não procurou o momento do registo das DT.

**Outros sítios (procura feita):** Grep `DECISOES`, `epois de aprovad`, `regista-as` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`: só a l. 428 do `PLANO.md` e o `F1_plano.md` (l. 13, 48, 71, 103, 551), que estão certos. O `DUVIDAS.md` l. 5 e o `PLANO.md` §8 dizem que as DT ficam assumidas até resposta: coerentes com a correção. O `docs/DECISOES.md` (l. 3) também está coerente.

## 3. Correção (aplicada)

`docs/PLANO.md` §4, a frase passa a: "Ficam assumidas até a pessoa as aprovar ou recusar (secção 8). O criador regista em `docs/DECISOES.md` as que cada fase usa, logo nessa fase, com a marca "assumida, à espera de aprovação", e muda a marca quando a pessoa responder (na Fase 1: DT-04, DT-06, DT-07, DT-09 e DT-12; `docs/planos/F1_plano.md` 3.2; E-058)." Cabeça do `PLANO.md` (l. 3): nota de atualização.

## 4. Verificação

1. Grep `Depois de aprovadas` em `docs/PLANO.md`: 0.
2. O §4 do `PLANO.md`, o `F1_plano.md` 3.2 e o `DECISOES.md` l. 3 e l. 9–13 dizem a mesma coisa: registadas na fase em que se usam, com a marca "assumida, à espera de aprovação".
