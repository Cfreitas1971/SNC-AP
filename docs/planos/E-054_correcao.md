# E-054 — Plano de correção: o A-18 não está "no topo da tabela de perguntas"

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, N-4). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`, `docs/DUVIDAS.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** O A-18 está na lista "Pressupostos para aceitação" do `DUVIDAS.md` (linha da tabela A-xx, a seguir ao A-17); no topo da tabela de perguntas estavam só as P-29 a P-33. Diziam o contrário:

- `PLANO.md` 5.1, cabeça da proposta: "as P-29, P-30, P-32 e P-33 e o A-18, no topo da tabela de perguntas";
- `DUVIDAS.md` l. 3 (nota de atualização): "perguntas novas P-29 a P-33 e A-18, no topo da tabela de perguntas";
- `DUVIDAS.md` l. 19: "As mais urgentes (P-29 a P-33, A-18) estão no topo da tabela de perguntas".

## 2. Causa

Ao criar o A-18 (E-040), o texto juntou-o às perguntas urgentes pelo que decide (a proposta 5.1) e não pelo sítio onde ficou. O parágrafo "Urgentes" a seguir à tabela também o nomeava sem dizer onde está.

**Outros sítios:** Grep `topo` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`. Os restantes são a nota histórica da P-18 (esteve no topo até à resposta), a nota sobre as P-29 a P-33 (estão no topo) e dois usos sem relação no `F1_plano.md` (topo do `CORRECOES.md` e do `style.css`).

## 3. Correção (aplicada)

Não se move o A-18: é um pressuposto (escolha de apresentação provisória), não uma pergunta, e a lista A-xx é o sítio certo. Corrige-se o texto:

- `PLANO.md` 5.1, cabeça: "as P-29, P-30, P-32, P-33 e P-35, no topo da tabela de perguntas do `docs/DUVIDAS.md`, e o A-18, na lista de pressupostos para aceitação do mesmo ficheiro" (a P-35 entra pelo E-052).
- `DUVIDAS.md` l. 3: "perguntas novas P-29 a P-33, no topo da tabela de perguntas, e A-18, na lista de pressupostos para aceitação".
- `DUVIDAS.md` l. 19: "As mais urgentes são as P-29 a P-33 e a P-35, no topo da tabela de perguntas, e o A-18, na lista de pressupostos para aceitação."
- `DUVIDAS.md`, parágrafo "Urgentes" antes da tabela: diz onde está cada uma.
- `DUVIDAS.md`, lista de pressupostos, "Estado": "O A-18 é urgente: decide-se no fecho da Fase 1, com a proposta 5.1".

## 4. Verificação

Grep `A-18` em `docs/PLANO.md` e `docs/DUVIDAS.md`: nenhuma ocorrência o põe "no topo da tabela de perguntas"; as que o localizam dizem "lista de pressupostos para aceitação".
