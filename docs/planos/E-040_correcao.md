# E-040 — Plano de correção: escolhas e pressupostos da proposta 5.1 sem pergunta

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-5). Gravidade indicada: menor.
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** A convenção do `PLANO.md` (l. 6) diz que cada PRESSUPOSTO indica a pergunta P-xx ou o item A-xx. Na 5.1:

| Sítio | Texto | P-xx ou A-xx antes |
|---|---|---|
| "Origem" | leitura do gestor "ainda por confirmar pela pessoa" | nenhum |
| Ponto de partida 4 | "PRESSUPOSTO desta proposta: … utilizável a partir de 14/12 … e de 11/01" | nenhum |
| Prioridades, último ponto | "PRESSUPOSTO desta proposta: se a transcrição literal …" | nenhum |
| Cabeçalho da 5.1 | "Proposta, a aprovar pela pessoa no fim da Fase 1" | nenhuma pergunta |
| Tabela "Por prazo", 012 (b) | "fazer nesta entrega o primeiro envio real é decisão da pessoa" | nenhuma pergunta |
| "Opção, fora da proposta base (decide a pessoa)" | antecipar regras cruzadas | nenhuma pergunta |

## 2. Causa

A mesma do E-007: escolhas e pressupostos escritos no PLANO sem a entrada correspondente na lista que a pessoa lê. A 5.1 foi acrescentada durante a Fase 1, depois da correção do E-007, e não passou pela mesma verificação.

Outros sítios: os restantes "PRESSUPOSTO" do PLANO fora da 5.1 (Grep `PRESSUPOSTO`) têm todos D-xx com P-xx ou A-xx, ou indicam a pergunta. O ponto de partida 2 cita "PRESSUPOSTO, D-09" (sem prorrogação ao fim de semana), já ligado à P-18 respondida na D-09 e nas linhas das Fases 5 e 6. Nenhum outro caso.

## 3. Natureza de cada item (para escolher P ou A)

| Item | Natureza | Fica como |
|---|---|---|
| Leitura "dezembro e janeiro" | O que a pessoa quis dizer: só ela confirma | P-29 |
| Datas 14/12 e 11/01 | Calendário de trabalho da equipa, deduzido de indícios | P-30 |
| Aprovação da ordem 5.1 (e "se o tempo não chegar, cede E3") | Decisão da pessoa | P-31 |
| (a) ou (b) para 012 | Decisão da pessoa, com risco declarado | P-32 |
| Antecipar as regras cruzadas | Decisão da pessoa (opção fora da proposta base) | P-33 |
| Transcrição literal em atraso | Escolha de apresentação, provisória, da aplicação | A-18 |

## 4. Correção (aplicada)

`docs/DUVIDAS.md`:

- Perguntas novas P-29 a P-33, com pergunta, porquê, o que bloqueiam e PRESSUPOSTO; na tabela de perguntas ficam **no topo**, antes da P-01, com uma linha "Urgentes" a explicar porquê; nota final com a origem.
- A-18 na lista de pressupostos para aceitação.
- Contagens do cabeçalho, do resumo e das introduções (34 perguntas, 18 pressupostos).

`docs/PLANO.md` 5.1: cada sítio da tabela da secção 1 passa a citar a sua P-xx ou A-xx; o ponto 2 de "O que isto implica" diz quando cada pergunta é precisa (com o E-043); a linha "Perguntas" da Fase 1 diz que as P-29 a P-33 e o A-18 se respondem no fecho da Fase 1; cabeçalho com as contagens novas.

## 5. Verificação

1. Na 5.1, cada "PRESSUPOSTO desta proposta", a leitura do gestor, a aprovação, a escolha (a)/(b) e a opção das regras cruzadas citam uma P-xx ou A-xx que existe no `DUVIDAS.md`.
2. A tabela de perguntas do `DUVIDAS.md` começa pelas P-29 a P-33; cada uma tem secção própria com os quatro campos.
3. As contagens (34 perguntas, 18 pressupostos) batem com as linhas das tabelas.
4. Nenhum texto novo contém valores dos ficheiros reais (P-27).
