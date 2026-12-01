# E-041 — Plano de correção: CPLC do ano N-1 decidido sem resposta (D-26)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-6). Gravidade indicada: menor.
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador.
> Matéria de interpretação da norma: não se escolhe; marca-se como pressuposto e pergunta-se.

## 1. Confirmação

**Confirmado.** A CPLC-005 diz "O CPLC é dependente de tempo devendo contemplar, em ficheiros separados, a correspondência entre contas locais e centrais do Ano N e do Ano N-1" (regras 2026 p. 6, L2 secção 3 n.º 30; regras 2017 p. 6, L4 D18). A resposta à P-03 (`docs/DUVIDAS.md`, P-03) fala só do CPLC do próprio ano: nome, primeiro da fila, reenvio com o mesmo nome. Mesmo assim:

- D-26 dizia "Decisão (resposta à P-03): interpretação (b) … a aplicação não o prevê", com estado `respondida`;
- `PLANO.md`, Fase 5, "Respostas da pessoa": "um CPLC por ano";
- `F1_plano.md`, F1-D4: "um só CPLC por ano", como se viesse da P-03.

## 2. Causa

Ao registar a resposta à P-03, o planeador estendeu-a à parte que ela não cobria. O "Estado" da D-26 passou a `respondida` por inteiro.

Outros sítios: Grep `CPLC por ano` e `N-1` em `docs/`. Além dos três acima: o pressuposto histórico da D-26 e o mapa do §11 (pergunta 5), que fala de "um só CPLC por ano" como pergunta residual (está certo: era a pergunta). A F1-D4 não depende da questão: um CPLC do ano N-1 teria outro `Ano` e seria outro `Ficheiro`.

## 3. Correção (aplicada)

- `docs/DUVIDAS.md`, D-26: estado `aberta → P-34`, só quanto ao ano N-1; separa o que a P-03 cobre do que não cobre; PRESSUPOSTO (→ P-34) = interpretação (b). Resumo: D-26 passa de `respondida` a `aberta` (35 abertas, 2 respondidas). P-03: "Resolve a D-01 e a D-26, salvo o CPLC do ano N-1 … P-34". Mapa do §11, pergunta 5: remete o ano N-1 para a P-34. P-34 nova (tabela e secção).
- `docs/PLANO.md`, Fase 5: a resposta à P-03 descrita sem a parte do ano N-1, que fica PRESSUPOSTO (D-26, P-34); "Pressupostos" com D-26 (P-34); "Perguntas" com a P-34.
- `docs/planos/F1_plano.md`, F1-D4, "Porquê": um CPLC por ano, o do próprio ano; o ano N-1 é PRESSUPOSTO (D-26, P-34); a regra de identidade não muda.

## 4. Verificação

1. Grep `a aplicação não o prevê` em `docs/DUVIDAS.md`: 0.
2. D-26 tem estado `aberta → P-34` e PRESSUPOSTO; a P-34 existe na tabela e tem secção própria.
3. O resumo das dúvidas conta 35 abertas, 18 assumidas e 2 respondidas (total 55).
4. A Fase 5 do PLANO e a F1-D4 citam a P-34 quando falam do ano N-1.
