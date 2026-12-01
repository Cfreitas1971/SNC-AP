# E-051 — Plano de correção: "Bloqueia" da P-32 contra o corpo e o PLANO 5.1

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, N-1). Gravidade indicada: menor. Resíduo do E-043.
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado.** Antes da correção:

| Onde | Texto |
|---|---|
| `DUVIDAS.md`, tabela de perguntas, P-32, "Bloqueia" | "Proposta 5.1 (E3 antes ou depois de E4; P-20 e P-28 mais cedo)" |
| `DUVIDAS.md`, corpo da P-32, "Bloqueia" | "a ordem de E3 na proposta 5.1 e o momento em que a P-20 é precisa" |
| `PLANO.md` 5.1, tabela "Ordem proposta" | E3 (Fase 5) vem sempre antes de E4; não há variante com a E3 depois da E4 |
| `PLANO.md` 5.1, "O que isto implica", ponto 2 (E-043) | a P-28 (ponto 2) é precisa antes de E3 começar, com (a) ou com (b); a P-20, no início de janeiro, só para (b) |

A tabela e o corpo contradiziam-se entre si (a tabela juntava a P-28) e ambos falavam de uma "ordem de E3" que a P-32 não decide: o que a P-32 decide é se o primeiro envio real se faz na entrega de 012 (`PLANO.md` 5.1, "Por prazo", coluna (b): "fazer nesta entrega o primeiro envio real é decisão da pessoa (P-32)").

## 2. Causa

Ao escrever a P-32 (E-040), o "Bloqueia" foi redigido a partir da primeira versão da proposta, em que a P-20 e a P-28 vinham juntas "só para (b)". O E-043 corrigiu o `PLANO.md` 5.1 (a P-28 é precisa antes de E3 em qualquer caso) e a nota da P-18, mas não a linha da tabela nem o corpo da P-32. É a mesma causa do E-020: o resumo da tabela e o corpo das perguntas não foram conferidos um contra o outro depois de uma alteração.

**Outros sítios (procura feita):** comparei a coluna "Bloqueia" da tabela com o campo "Bloqueia" do corpo das 35 perguntas. Só a P-32 diverge. As P-29, P-30, P-31 e P-33 dizem o mesmo nos dois sítios; as P-01 a P-28 e a P-34 também (a tabela resume; o corpo dá o pormenor). No `PLANO.md`, Grep `E3 antes`, `depois de E4`, `antes ou depois`, `P-32`: só a linha 5.1 "Pôr E3 antes de E2" (outra coisa) e as duas citações da P-32, coerentes.

## 3. Correção (aplicada)

- `DUVIDAS.md`, tabela, P-32, "Bloqueia": "Proposta 5.1 (só com (b): E3 aceite até 08/01 e P-20 até cerca de 04/01; não muda a ordem das etapas nem o momento da P-28)".
- `DUVIDAS.md`, corpo da P-32, "Bloqueia": decide se o primeiro envio real se faz na entrega de 012; com (b), E3 aceite até 08/01 e P-20 até cerca de 04/01; com (a), a P-20 é precisa só antes do envio de 15/02/2027 (`PLANO.md` secção 5); a E3 vem antes da E4 nos dois casos; a P-28 é precisa antes de E3 em qualquer caso (D-55, R-17; E-043).
- `PLANO.md` 5.1, linha E3, coluna "Serve": "(b) de 012, se a P-32 for (b); com (a), a Fase 5 fica pronta com folga para 15/02/2027 (ponto 4). A E3 fica antes da E4 nos dois casos". O plano não muda: a linha diz agora o que antes só se deduzia.

## 4. Verificação

1. A linha da P-32 na tabela e o "Bloqueia" do corpo dizem o mesmo e não falam de "E3 antes ou depois de E4" (Grep `antes ou depois` em `docs/DUVIDAS.md`: 0).
2. Nenhum dos dois põe a P-28 como dependente da P-32; ambos coincidem com o `PLANO.md` 5.1, ponto 2.
3. Para cada P-xx, a coluna "Bloqueia" da tabela não contradiz o "Bloqueia" do corpo (conferência linha a linha pelo validador).
