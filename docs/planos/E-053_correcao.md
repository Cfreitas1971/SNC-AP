# E-053 — Plano de correção: estados e contagens desatualizados (resíduo do E-042 e do E-044)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, N-3). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado** nos pontos apontados e em mais dois da mesma classe:

| Onde | Texto | Desatualizado porque |
|---|---|---|
| `F1_plano.md` l. 4 (Fontes) | "respostas às P-01, P-02, P-03 e P-27"; "DT-01 a DT-12"; "A-01 a A-04, A-14" | a P-18 foi respondida depois (o plano usa-a na T1.5); a DT-13 existe (E-027); os A-19 e A-20 são pressupostos desta fase |
| `PLANO.md` 5.1, ponto de partida 1 (l. 476) | "Hoje é domingo, 29/11/2026; a Fase 1 está a meio (lote A em execução)" | os lotes A e B foram entregues; a fase está na correção dos erros do validador e para no fim à espera de aprovação |
| `PLANO.md` l. 4 (duas vezes) | "A-01 a A-18"; "perguntas P-01 a P-34" | já havia o A-19 (E-046); com o E-052 há a P-35 e o A-20 |
| `PLANO.md` §8, "Atualização" (l. 682) | "entraram as perguntas P-29 a P-34 e o A-18" | idem |
| **Mais:** `PLANO.md` 1.3 ("Falta a T1.8") e riscos da Fase 1 ("falta a confirmação pelo validador completo (T1.8, testes 1 e 6)") | escritos no ponto de entrega A | a T1.8 foi entregue no lote B (`tests/test_validacao_xsd.py`: `test_criterio_99_reportes_recebidos_sem_erros`, `test_teste_4_2_pelo_validador_completo`). O E-042 deu-os como "corretos até ao fecho do lote B" |
| **Mais:** `PLANO.md` Fase 1, "Pressupostos"; `F1_plano.md` 3.1 | sem o A-19 | o A-19 (E-046) é pressuposto da T1.6 e não tinha sido propagado às linhas da fase |

## 2. Causa

A do E-025, E-029 e E-042: textos no presente, sem data, e contagens fechadas ("A-01 a A-18") que ficam falsos quando o estado muda ou entra um item novo. As correções anteriores atualizaram os sítios apontados e procuraram só os padrões desse momento; ao criar o A-19 (E-046) não se procuraram as contagens.

**Procura feita desta vez** (Grep em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`):

| Padrão | Resultado |
|---|---|
| `A-01 a A-\d\d`, `P-01 a P-\d\d`, `P-29 a P-3\d`, `DT-01 a DT-1\d` | `PLANO.md` l. 4 e §8 "Atualização": corrigidos; §8 ponto 1 e "Fecho" (A-01 a A-17, P-01 a P-27, DT-01 a DT-12): histórico da Fase 0, ficam; `DUVIDAS.md` l. 5, l. 19, introdução das perguntas, título da lista: corrigidos para P-35 e A-20; `F1_plano.md` l. 4: corrigido |
| `[Hh]oje`, `está a meio`, `em execução`, `Falta a`, `falta a`, `ainda não` | `PLANO.md` 5.1 ponto 1, 1.3 e riscos da Fase 1: corrigidos. Os restantes descrevem a prática da equipa ("Hoje a equipa submete os ficheiros no portal"; "o SAP gera hoje"), coisas que faltam a um documento-fonte (§3, C-06, C-12) ou o futuro ("ainda não estará pronta", "ainda não foi revisto"): ficam. `F1_plano.md` l. 40 ("ainda não tinham sido validados") está no passado e datado (E-029): fica |
| linhas "Pressupostos" das fases contra os A-xx | só faltava o A-19 na Fase 1 (e o A-20, novo) |

Fora do âmbito do planeador: o `CLAUDE.md`, secção "Estado", diz "a Fase 0 está preparada e à espera de aprovação" e "Não há código nem git". É do gestor (o planeador não escreve no `CLAUDE.md`); fica relatado.

## 3. Correção (aplicada)

- `PLANO.md` l. 4: "perguntas P-01 a P-35"; "A-01 a A-20" (duas vezes). Cabeça (l. 3): nota de atualização das correções E-051 a E-055.
- `PLANO.md` 5.1, ponto 1: "Quando esta proposta foi escrita (domingo, 29/11/2026), a Fase 1 ia a meio (lote A em execução). Estado em 2026-11-29, mais tarde (E-053): os lotes A e B foram entregues; a Fase 1 está na correção dos erros encontrados pelo validador e para no fim à espera da aprovação da pessoa (E1)."
- `PLANO.md` 1.3: "Falta a T1.8 (estado no ponto de entrega A)" + atualização datada: a T1.8 foi entregue no lote B; o planeador não a executou; conta a verificação do validador no fecho da fase. Riscos da Fase 1: o mesmo, sem "falta".
- `PLANO.md` Fase 1, "Pressupostos": D-01 (A-19) e autor = conta Windows (A-20).
- `PLANO.md` §8, "Atualização": acrescenta A-19, P-35 e A-20 e o que fica assumido até resposta (perguntas não respondidas até à P-35, A-01 a A-20, DT-01 a DT-13).
- `F1_plano.md` l. 4: DT-01 a DT-12 "quando este plano foi escrito" (a DT-13 é da Fase 5); respostas às P-01, P-02, P-03, P-27 "e, depois, à P-18"; "A-01 a A-04, A-14 e, depois, A-19 e A-20". l. 5: nota E-052, E-053. 3.1: linha do A-19.

## 4. Verificação

1. Grep `A-01 a A-18`, `A-01 a A-19`, `P-01 a P-34`, `P-29 a P-34` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`: só em notas de histórico datadas (cabeças de atualização e §8 "Atualização (… E-042)", que diz o que entrou nessa data).
2. Grep `está a meio`, `em execução` em `docs/PLANO.md`: só na frase do ponto 1, no passado e com a data.
3. A linha "Pressupostos" da Fase 1 tem o A-19 e o A-20; o `F1_plano.md` 3.1 tem os dois.
