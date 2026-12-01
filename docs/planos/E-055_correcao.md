# E-055 — Plano de correção: coluna "15/02" da P-34 incoerente com a da P-03

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, N-5). Gravidade indicada: menor.
> Executa: **planeador** (`docs/DUVIDAS.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** Na tabela de perguntas do `DUVIDAS.md`, a P-03 (CPLC de 2027; "Bloqueia": Fase 1 (menor), Fase 5) tinha "sim" na coluna "15/02", e a P-34 (CPLC do ano N-1; "Bloqueia": Fase 5, fila do arranque do ano) tinha "—", sem explicação. A coluna "marca as que podem impedir a entrega do reporte de janeiro de 2027" (introdução da secção de perguntas).

## 2. Causa

Ao criar a P-34 (E-041), a coluna foi preenchida pelo pressuposto (b), em que nada muda na entrega, e não pela pergunta: a coluna diz se a resposta **pode** impedir a entrega, não se o pressuposto a impede. A P-03 foi marcada pelo critério certo.

**Outros sítios:** conferi a coluna "15/02" das outras perguntas que tocam a fila ou o arranque de 2027. A P-12 ("sim, se houver EC"), a P-20 ("sim"), a P-23 ("—": os meses intermédios são facultativos, a entrega de janeiro não muda) e a P-28 ("—": combinação fora da aplicação; não muda o que se entrega) estão coerentes com o mesmo critério. A P-35 (nova, E-052) tem "—": decide o prazo de 011, e 15/02/2027 é segunda-feira.

## 3. Decisão: a P-34 tem "sim" na coluna "15/02"

Porquê, pelo mesmo critério da P-03:

1. A fila do arranque de 2027, que a P-34 bloqueia, é a própria entrega de 15/02/2027 (`PLANO.md` secção 5: "CPLC de 2027 (primeiro)").
2. A resposta decide se essa entrega leva um CPLC ou dois. Se for "também o de 2026" (interpretação (a) da D-26) e chegar tarde, a entrega de 15/02 sai sem um ficheiro que a CPLC-005 pede (regras 2026 p. 6; RV p. 6), ou a fila da Fase 5 não o prevê.
3. O indício de 2026 (um só CPLC na pasta real, o de 2026, aceite em 20/02/2026; L6 2.1.2, 2.7.8) apoia o pressuposto (b), mas não prova que nenhum CPLC de 2025 foi enviado em 2026: a pasta real não tem tudo o que foi enviado (R-15). Por isso a resposta pode mudar a entrega, e a coluna marca-o.

Não é "risco": esse valor usa-se para as perguntas que não bloqueiam nenhuma fase (P-16, P-24) ou que decidem só a proposta 5.1 (P-29, P-31, P-33); a P-34 bloqueia a Fase 5.

Esta decisão é de planeamento (o que a coluna mostra à pessoa); não escolhe nenhuma interpretação da CPLC-005.

> Nota posterior (E-057, 2026-11-29): esta justificação omitia que a CPLC-005 é informativa ("NA" no estado e no tipo de mensagem, regras 2026 p. 6). A coluna continua "sim", com essa ressalva; a revisão está em `docs/planos/E-057_correcao.md`.

## 4. Correção (aplicada)

- `DUVIDAS.md`, tabela, P-34: coluna "15/02" = "sim".
- `DUVIDAS.md`, corpo da P-34, "Bloqueia": a razão acima.
- `DUVIDAS.md`, nota "Exceções à ordem das fases": a P-34 tem "sim" pela mesma razão da P-03.

## 5. Verificação

A linha da P-34 tem "sim" na coluna "15/02"; o corpo e a nota dizem porquê e remetem para a P-03.
