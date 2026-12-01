# E-052 — Plano de correção: pressupostos que sobram das P-18 e P-01 sem pergunta nem A-xx

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, N-2). Gravidade indicada: menor (o prazo é interpretação da norma).
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador.
> Matéria de interpretação da norma: não se escolhe; pergunta-se. Nenhuma das duas partes recebe resposta neste plano.

## 1. Confirmação

**Confirmado**, nas duas partes:

| Parte | Onde estava | O que dizia |
|---|---|---|
| Prorrogação ao fim de semana (resto da P-18) | `DUVIDAS.md` D-09 ("Decisão (resposta à P-18)"), tabela de perguntas (P-18, "Estado"), corpo da P-18 ("Estado"); `PLANO.md` 5.1 ponto de partida 2, linhas "Pressupostos" das Fases 5 e 6 | "fica como pressuposto" / "mantém-se como pressuposto", sem P-xx aberta nem A-xx; a D-09 estava `respondida` por inteiro |
| Autor = conta Windows (resto da P-01) | `DUVIDAS.md` tabela (P-01, "Estado") e corpo da P-01; `PLANO.md` T1.3 e "Respostas da pessoa" da Fase 1; `F1_plano.md` 3.1 e T1.3 | "fica como pressuposto" / "não contrariado" |
| P-29 | `DUVIDAS.md`, corpo da P-29 | "011, prazo 20/12/2026" como facto, quando 20/12/2026 é domingo e a falta de prorrogação é pressuposto |

A convenção do `PLANO.md` (l. 6: cada PRESSUPOSTO indica a P-xx ou o A-xx) e a lista do que fica assumido (`DUVIDAS.md` l. 5) não os cobriam. Fontes conferidas: a NT 1/2017 diz só "até ao dia 20" (NT p. 4, pontos 16.2 e 16.3; L4 2.8, tabela, l. 209–210 da nota); os requisitos de 2017 e de 2026 só falam de dias úteis nos prazos semanais (L3 2.3; L1 2.3, linha "Fins de semana e feriados": "Nada para os prazos mensais e trimestrais"). Dias da semana (PowerShell, `[datetime]`): 20/12/2026 domingo, 18/12/2026 sexta, 21/12/2026 segunda, 20/01/2027 quarta.

## 2. Causa

A mesma do E-041 (D-26): ao registar uma resposta, o planeador marcou como "fica como pressuposto" a parte que ela não cobria, em vez de a pôr numa pergunta ou num item de aceitação. Na D-26 foi o CPLC do ano N-1 (P-34); aqui, a prorrogação (P-18) e a identificação do autor (P-01). O E-041 corrigiu só a D-26, sem procurar as outras respostas com a mesma forma.

**Outros sítios (procura feita):** Grep `fica como pressuposto`, `mantém-se como pressuposto`, `não contrariado`, `não contrariou` em `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/planos/F1_plano.md`. Além das duas partes acima, nenhuma outra. Nas outras respostas: P-02 (o resto do pressuposto "mantém-se", mas é o que a própria resposta descreve: pastas configuráveis; não é parte sem resposta), P-03 (resto já na P-34, E-041), P-27 (igual ao pressuposto, sem resto).

## 3. Escolha da forma (decisão do planeador, como o gestor pediu)

- **Prorrogação → pergunta P-35 e D-09 de novo aberta, só nessa parte** (a forma da D-26 no E-041). É interpretação da norma (o prazo legal), que o `CLAUDE.md` manda perguntar; os A-xx são para escolhas técnicas, aplicação expressa de uma fonte ou leitura de critério (`DUVIDAS.md`, introdução da lista). A P-35 fica **no topo da tabela, com as urgentes**, porque o prazo de 011 (20/12/2026) é um domingo e decide o último dia de envio na proposta 5.1.
- **Autor = conta Windows → A-20.** É escolha técnica da aplicação (como identificar a pessoa na auditoria); a P-01 perguntava-a e a resposta não fala dela. Se for recusado, a forma de identificar passa a pergunta e bloqueia a T1.3.

## 4. Correção (aplicada)

`docs/DUVIDAS.md`:

- D-09: "Bloqueia" com a proposta 5.1 (último dia de 011); "Estado" `aberta → P-35`, só quanto ao fim de semana; a frase "fica como pressuposto" sai da "Decisão"; novos campos "O que a P-18 não cobre" (fontes e interpretações (a) e (b)) e "PRESSUPOSTO (→ P-35)" = (a).
- Resumo: D-09 passa de `respondida` a `aberta` (36 abertas, 18 assumidas, 1 respondida; 55). Perguntas 35, A-xx 20.
- Tabela: P-35 nova, a seguir à P-33; "Estado" da P-01 e da P-18 remetem para o A-20 e a P-35.
- Corpo da P-01 ("Estado": passa ao A-20), da P-18 ("PRESSUPOSTO (histórico)" e "Estado": passa à P-35) e da P-29 ("prazo 20/12/2026, um domingo: se há prorrogação é a P-35").
- Secção nova P-35. Lista de pressupostos: A-20. Mapa do §11, pergunta 8: A-20. Notas a seguir à tabela: urgentes com a P-35; origem da P-35; momento da P-35 (fecho da Fase 1).

`docs/PLANO.md`: secção 5 (frase sobre o fim de semana; linha de 011); 5.1 (cabeça, ponto de partida 2, tabela "Por prazo", ponto 2 de "O que isto implica"); T1.3 (A-20); Fase 1 ("Respostas", "Pressupostos" com A-20, "Perguntas" com a P-35); Fases 5 e 6 ("Respostas", "Pressupostos" D-09 (P-35), "Perguntas" com a P-35); T6.2.

`docs/planos/F1_plano.md`: 3.1 (A-20) e T1.3 (`autor_atual`, A-20).

Nenhum código muda: o `dia_prazo` 20 do perfil NT2017 é a resposta à P-18; o fim de semana não se usa na Fase 1.

## 5. Verificação

1. Grep `fica como pressuposto`, `mantém-se como pressuposto`, `não contrariado`, `não contrariou` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`: 0.
2. A D-09 tem `aberta → P-35` e PRESSUPOSTO; a P-35 está na tabela, no topo, e tem secção; o A-20 está na lista.
3. Resumo: 36 abertas, 18 assumidas, 1 respondida (total 55); 35 perguntas; 20 A-xx.
4. A P-29 não dá 20/12/2026 como prazo sem a ressalva; todas as menções a 20/12/2026 no `PLANO.md` (secção 5, 5.1, T6.2) citam a P-35.
5. As linhas "Perguntas" das Fases 1 (fecho), 5 e 6 têm a P-35; a linha "Pressupostos" da Fase 1 tem o A-20.
