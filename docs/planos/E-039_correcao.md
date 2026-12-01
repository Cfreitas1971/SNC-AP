# E-039 — Plano de correção: "o EC se houver contratos" atribuído ao perfil NT2017 (PLANO 5.1)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-4). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.
> Matéria de interpretação da norma: não se escolhe; marca-se como pressuposto.

## 1. Confirmação

**Confirmado.** O ponto de partida 3 da 5.1 dizia "Ficheiros (2.4, perfil NT2017): … o EC se houver contratos e o DPPI (envio por esclarecer, P-12)". O 2.4, perfil NT2017, diz "EC e DPPI — Mensais, 13 períodos, sem exceção" (requisitos 2017 p. 34–35, 48; L3 D12; NT p. 3, L4 D19). A dispensa "caso não existam transações e/ou eventos" e o DPPI facultativo são da NT 2026 (requisitos 2026 p. 10 e Tabela 1; D-36), e "EC obrigatório quando há contratos" é o PRESSUPOSTO da D-36 (P-12).

## 2. Causa

O planeador aplicou aos dados de 2026 o pressuposto da D-36, escrito a pensar na redação de 2026, e atribuiu-o ao 2.4, sem o marcar como pressuposto. A D-36 é uma dúvida aberta: os EC e DPPI de 001 a 007 de 2026 não estão na pasta e não se sabe se foram enviados (interpretações a, b, c).

Outros sítios: Grep `contratos` e `EC e DPPI` em `docs/PLANO.md`: a secção 5 (l. 464) põe EC e DPPI entre os indispensáveis, sem condição; T3.4, T3.5 e R-09 falam dos negativos, não da obrigatoriedade. Nenhum outro caso.

## 3. Correção (aplicada)

`docs/PLANO.md` 5.1, ponto de partida 3: lista o EC e o DPPI sem condição, como o 2.4; acrescenta que a dispensa do EC sem contratos e o envio facultativo do DPPI são a redação de 2026 e o PRESSUPOSTO da D-36 (P-12), sem resposta para os dados de 2026.

## 4. Verificação

No ponto de partida 3, "se houver contratos" já não aparece atribuído ao 2.4; aparece como PRESSUPOSTO com D-36 e P-12.
