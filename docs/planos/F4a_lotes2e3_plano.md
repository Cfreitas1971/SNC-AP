# Plano de tarefa — Fase 4, parte NT2017 (E6a): lotes 2 (DDORC) e 3 (DFC), e o aviso do DTAS

> Planeador, 2026-11-30. Executa: `criador`. Verifica: `validador`. Substitui a secção 8 do `docs/planos/F4a_plano.md`; tudo o resto desse plano (regras da secção 0, F4a-T1 a F4a-T13, isolamento da secção 9, verificações da secção 10) continua a valer, com as mudanças daqui.
> Origem: a resposta da pessoa de 2026-11-30 na paragem do fim do lote 1 (secção 1.1, citada à letra).
> Fontes (lidas pelo planeador nesta data): `docs/leituras/L3_requisitos_2017.md` 2.5 (layout 2 do DDORC, requisitos 2017 p. 17–19; layout 9 do DFC, p. 30–31; a ferramenta de PDF não funciona neste PC, `docs/DECISOES.md` I-36: os layouts leem-se pela transcrição da L3, sem conferência visual); `dados\NT2017\NT2017n1_01_DDORC.XSD` (`Resumo/RubricasAgregadoras` l. 35–47; `Registos/Registo` l. 57–70; não há resumo de macro rubricas); `dados\NT2017\NT2017n1_01_DFC.XSD` (`Resumo/ResumoRubricaAgregadora` l. 35–42; `Registos/Registo` l. 52–60; `RegistosConciliacao/Conciliacao` l. 70–78); as tabelas `app/normas/nt2017/tabelas/NT2017n1_RubricasDDORC_2019.xml` (2 macros, 21 agregadoras, 76 rubricas) e `NT2017n1_RubricasDFC_2019.xml` (12 agregadoras, 5 delas sem fórmula: `DFCX06`, `DFCX08`, `DFCX09`, `DFCX11`, `DFCX12`, l. 379–382, 421–431, 469–479; 43 rubricas); `app/normas/nt2017/regras.yaml` (DDORC-001 a 012, DFC-001 a 004); `docs/leituras/L6_ficheiros_reais_design.md` 2.5.1 (o par `_ant`/final de outubro); o código de `app/correcao/`, `app/web/correcao.py`, `app/web/templates/formulario.html` e `tests/` em 2026-11-30.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**. Os nomes de campos e as contagens das secções 2 e 9 vêm de dois protótipos só de leitura do planeador (scripts no scratchpad, fora do projeto, sobre `tests/fixtures_reais/2026_plana/`) e não são valores no sentido da P-27.
> Números: as dúvidas, perguntas e pressupostos novos têm número definitivo (D-71, D-72, P-49, A-42 a A-44) e estão no `docs/DUVIDAS.md`. As decisões técnicas continuam a numeração do plano da E6a (`F4a-T14` a `F4a-T20`); o criador regista-as em `docs/DECISOES.md`, na secção das F4a-T, e as de implementação a partir da I-74.
> **Revisto pelo planeador em 2026-12-01 (terça), antes de o criador começar, com as respostas da pessoa dessa data (secção 1.1b):** execução dos lotes 2 e 3 confirmada; **DDORC pela leitura (c) da D-71** (a coluna n-1 das 76 rubricas; o A-42 deixa de ser pressuposto); **DFC pela leitura (a)** (o A-43 fica confirmado); P-49 respondida com a (c). Mudam: secções 0, 1 (1.1b nova; 1.2; 1.4), 2.1, 2.2, 3, 4, 5.1, 6.1, 6.2 (DDORC), 8 (testes 40, 46, 48 a 53, 55 a 57), 9 (marcas), 10, 12, 13 e 15. As marcas `a42` e `a43` deixam de existir (as leituras já não são pressupostos) e os testes do DDORC deixam de ter a marca `p40` (a P-40, ponto 1, fica sem objeto com a leitura (c)). Os factos sobre o final de outubro e os DDORC reais da secção 2.1 e dos testes 55 e 56 vêm de um terceiro protótipo só de leitura do planeador (script no scratchpad, fora do projeto, sobre `tests/fixtures_reais/2026_plana/`; só nomes de campos e contagens). Pressuposto novo: A-45 (alcance da resposta à P-49). Nada do que o lote 1 garante muda (secção 5.3).
> **Corrigido pelo planeador em 2026-12-01, depois da verificação dos lotes (plano `docs/planos/E-149_correcao.md`, E-149 a E-155):** 2.1 (consequência 5), 5.2 (F4a-T20 (1), alinhada com o `docs/DECISOES.md`), 8.5 (testes 56 e 57), 9 (testes 60, 61, 63 e 66; um teste por linha), 12.2, 12.5, 12.6 e 12.9.
> **Corrigido pelo planeador em 2026-12-01, com a correção da pessoa ao DFC (E-158):** "O DFC não está correto o saldo que se pretende alterar é o n-1 (saldo de gerencia anterior) OU SEJA O n1". `DFCX08` e `DFCX09` editam-se **na coluna N-1** (`id: N1`; `TotalAnoAnterior`), não na N: é a leitura (b) da secção 2.2, e o A-43 fica corrigido. Origem: a pergunta do coordenador de 2026-12-01 dizia "na coluna N", e o "Sim, só X08 e X09" confirmava as rubricas, não a coluna. Mudam: secção 0 (regra 3), 1.1b, 1.2, 1.4, 2.1 (consequências 2 e 3), 2.2, 5.1, 6.2 (DFC), 6.4, 9 (testes 58, 60, 62, 63, 64 e 66), 12.9 e 16. O mecanismo não muda: muda o `formularios.yaml` e as expectativas dos testes do DFC (o criador; e as decisões no `docs/DECISOES.md`).

## 0. Regras desta etapa (para o criador)

As 13 regras da secção 0 do `docs/planos/F4a_plano.md` valem aqui, com estas mudanças:

1. **Regra 13 (âmbito):** a pessoa mandou avançar para o DDORC e o DFC (secção 1.1) e confirmou a execução em 2026-12-01 ("Sim, executar", secção 1.1b): executam-se a tarefa 0, o lote 2 e o lote 3 deste plano. Continuam fora: as regras entre ficheiros (a pessoa quer-nas antes do envio, mas **não arrancam sem nova indicação**: secção 1.2, ponto 5), o envio (E3), tudo do NT2026 (E4, E5, E6b).
2. **O formulário DTAS está em uso pela pessoa** (aprovado para 011, prazo 21/12/2026). O que estes lotes mudam no mecanismo comum não pode mudar o comportamento do DTAS: todos os testes do lote 1 continuam a passar sem mudanças, menos os da secção 10. O servidor da pessoa só assume o código novo quando ela o reiniciar; o criador não o pára, não o reinicia e não lhe faz pedidos (regra 3 do F4a_plano).
3. **Não decidir leituras da norma nem da resposta da pessoa:** os campos editáveis são os da secção 2, que a pessoa escolheu em 2026-12-01 (DDORC: leitura (c) da D-71, a coluna n-1 das 76 rubricas; DFC: `DFCX08` e `DFCX09` na coluna N-1, leitura (b), pela correção da pessoa de 2026-12-01, E-158), escritos no `formularios.yaml`; nada no código os fixa. O que a resposta não diz (o que se calcula a partir dessas células) segue as fórmulas da tabela (F4a-T15; P-26, ponto 1), sem pressuposto novo (secção 2.1).

## 1. A resposta da pessoa, o que se tira dela e o critério

### 1.1 Palavras da pessoa (2026-11-30, citadas à letra)

"O dtas está validado e funcionado conforme, avança para para o formulário do DDORC e do DFC tendo em conta o seguinte: no DDORC apenas interesa mudar o ano anterior, no próprio ano tem de vir correto de SAP, e no DFC apenas alterar os saldos do ano anterior (saldo orçamental e de operações de tesouraria), de forma a simplificar, as regras entre ficheiros no caso da NT2017 são importantes e deve ser implementada antes do envio por webservice, toda a implementação na NT2026 pode ficar para depois."

### 1.1b Respostas da pessoa (2026-12-01), por escolha numa pergunta do coordenador

Citam-se a pergunta e a opção escolhida, como o coordenador as transmitiu; não são palavras escritas pela pessoa.

| # | Pergunta | Opção escolhida | Efeito neste plano |
|---|---|---|---|
| 1 | "O controlo de permissões do Claude Code recusou ao gestor o arranque dos formulários DDORC e DFC… Confirmas aqui que o gestor deve executar os lotes 2 (DDORC) e 3 (DFC)?" | "Sim, executar" | Os lotes 2 e 3 executam-se (secção 0, regra 1) |
| 2 | DDORC: "o que é 'o ano anterior' que se pode editar?" | "(c) Coluna n-1", descrita como "a coluna do ano anterior em todas as 76 rubricas (inclui R6 e ROT1)" | Leitura (c) da D-71: editáveis as 76 rubricas na coluna n-1 (`TotalAnoAnterior`), incluindo `RI01` a `RI04`, que só se editam nessa coluna. A pessoa não escolheu a (d): as colunas do ano n ficam só de leitura em todas as linhas, e o `Total` não se edita. **O A-42 deixa de ser pressuposto** |
| 3 | Pergunta sobre o DFC (o texto da pergunta não foi transmitido ao planeador; tema: os campos do A-43; segundo o coordenador, dizia "DFCX08 e DFCX09 na coluna N") | "Sim, só X08 e X09" | ~~O A-43 fica confirmado: só `DFCX08` e `DFCX09`, na coluna N~~ Confirmava as rubricas, não a coluna: ver n.º 5 |
| 5 | (Correção da pessoa, 2026-12-01, por palavras dela, depois dos lotes 2 e 3) | "O DFC não está correto o saldo que se pretende alterar é o n-1 (saldo de gerencia anterior) OU SEJA O n1" | **O A-43 fica corrigido:** só `DFCX08` e `DFCX09`, **na coluna N-1** (`id: N1`; `TotalAnoAnterior`), a leitura (b) da secção 2.2. Erro do coordenador na pergunta (E-158) |
| 4 | P-49 (o NT2026 depois da Fase 5) | "(c) Adiantar em paralelo", descrita como "adiantar em paralelo o que não colide (ex.: catálogo NT2026), mantendo a prioridade NT2017" | Fora deste plano: a E4 adianta-se em paralelo sem colidir com os ficheiros desta etapa (alcance: A-45). As datas da secção 3 não mudam por isso: o NT2017 tem prioridade |

A P-40 não foi respondida por palavras: o ponto 2 continua "pressuposto aceite tacitamente, por confirmar"; o ponto 1 fica sem objeto no formulário do NT2017 com a leitura (c) (secção 2.1).

### 1.2 O que se tira (o que ela disse e o que é interpretação)

| # | Dito pela pessoa | Interpretação do planeador (marcada; à confirmação) |
|---|---|---|
| 1 | "O dtas está validado e funcionado conforme" | O formulário DTAS fica **aprovado à parte para 011** (P-38, ponto 2; P-39, (4.2)(b)). O aviso fixo P-38 sai do formulário DTAS (tarefa 0). **Não responde por palavras à P-40, ponto 2:** "funcionado conforme" sobre a versão com [E] e [H] calculados lê-se como **aceitação tácita do pressuposto, por confirmar**; a P-40 não passa a respondida |
| 2 | "avança para para o formulário do DDORC e do DFC" | É a nova indicação que a secção 8 do F4a_plano pedia: os lotes 2 e 3 executam-se |
| 3 | "no DDORC apenas interesa mudar o ano anterior, no próprio ano tem de vir correto de SAP" | Só se editam campos "do ano anterior"; tudo o que é do próprio ano fica só de leitura. **Que campos são "do ano anterior" tinha mais de uma leitura** (secção 2.1; D-71); até 2026-11-30, PRESSUPOSTO A-42, o mais restrito. **Respondido em 2026-12-01 (secção 1.1b, n.º 2): leitura (c), a coluna n-1 das 76 rubricas** |
| 4 | "no DFC apenas alterar os saldos do ano anterior (saldo orçamental e de operações de tesouraria), de forma a simplificar" | Idem (secção 2.2; D-71): PRESSUPOSTO A-43, o mais restrito. ~~Confirmado em 2026-12-01 (secção 1.1b, n.º 3)~~ **Corrigido pela pessoa em 2026-12-01: coluna N-1, leitura (b) (secção 1.1b, n.º 5; E-158)** |
| 5 | "as regras entre ficheiros no caso da NT2017 são importantes e deve ser implementada antes do envio por webservice" | Responde à P-33: implementam-se antes da Fase 5. **Alcance (interpretação):** "as regras entre ficheiros" = todas as regras cruzadas do catálogo NT2017 (níveis `X-BA`, `X-ficheiro` e `P`: 130 + 9 + 8 = 147 registos, contagem do planeador no `regras.yaml`), e não só as quatro da P-33 (DTAS-003, AFT-004, DFC-001, DFC-002); a leitura mais estreita (só as quatro, ou só as `X-ficheiro`) fica registada na P-33. Etapa nova E7a no `docs/PLANO.md` 5.1; **não arranca sem nova indicação**, e o seu plano não é deste ficheiro |
| 6 | "toda a implementação na NT2026 pode ficar para depois" | Ordem: E6a → E7a → E3 (Fase 5) → E4, E5, E6b. Consequência para 15/02/2027 (risco, não decisão): `docs/PLANO.md` 5.1, "O que isto implica", ponto 7; P-49 |

### 1.3 Âmbito

- **Tarefa 0:** o aviso P-38 deixa de aparecer no formulário DTAS e continua nos que não estão aprovados (DDORC, DFC). É o plano de correção que o F4a_plano 5.7 previa ("o gestor tira-o por plano de correção quando a pessoa aprovar"), feito por dados (F4a-T19).
- **Lote 2 — T4.3 no NT2017 (DDORC):** o mecanismo comum ganha células editáveis definidas por dados, células só de leitura e recálculo por dependência (F4a-T14, F4a-T15), bloco de macros facultativo (F4a-T16) e regras cruzadas de outro ficheiro (F4a-T18); os dados do DDORC no `formularios.yaml`; a interface; o teste "outubro" (o que dele sobra); os reais.
- **Lote 3 — T4.4 no NT2017 (DFC):** células editáveis num bloco de agregadoras sem fórmula; o bloco espelho `RegistosConciliacao` e a linha repetida (F4a-T17); os dados do DFC; a interface; os reais.
- **Paragem obrigatória no fim do lote 3 = paragem de E6a** (secção 4).

### 1.4 Critério (paragem de E6a)

A parte NT2017 do critério da Fase 4 (MEGA_PROMPT §9; `docs/PLANO.md`, Fase 4, "Paragens"), com a resposta de 2026-11-30:

1. DDORC e DFC reproduzem os layouts 2 e 9 de 2017 (linhas pela ordem do layout, designações da tabela, colunas do XSD); só são editáveis as células do `formularios.yaml` (respostas de 2026-12-01: DDORC, a coluna n-1 das 76 rubricas; DFC, `DFCX08` e `DFCX09` na coluna N-1, com a correção da pessoa, E-158); as calculadas recalculam-se pelas fórmulas da tabela; as outras ficam como vieram do SAP, byte a byte.
2. Tudo o que o lote 1 garante continua: valor do SAP e corrigido lado a lado, diferenças, reversão por célula; justificação obrigatória; versão `CORRECAO` byte a byte igual à de partida fora dos campos alterados (F4a-T4); uma linha de alteração por campo; revalidação (F4a-T7); original do SAP intocado; pedidos de outros sítios recusados (F4a-T13).
3. Regras em tempo real: DDORC-003 a 010 e 012; DFC-004. Cruzadas mostradas como "não verificada pela aplicação", com o motivo do catálogo: DDORC-001, 002, 011, DFC-001, 002 no DDORC; DFC-001, 002, 003 no DFC.
4. "Outubro": a partir do `_ant` de 010, o formulário reproduz as alterações do final que caem em células editáveis, não muda nenhuma célula só de leitura e produz a lista campo a campo das diferenças face ao final, cada uma com a sua causa (PRESSUPOSTO P-14; secção 8, teste 56). Com a leitura (c), reproduz 2 das 3 alterações de registo do final (`R6` e `ROT1` na coluna n-1; não a de `RI01`/`ReceitasGerais`, que é do ano n) e 8 dos 23 campos do final (secção 2.1).
5. "Tudo auditado"; ponta a ponta com um DDORC e um DFC reais de 2026, sem valores reais em ficheiros versionáveis.

## 2. Campos editáveis (fontes, leituras e pressuposto)

Regra do coordenador para esta etapa: se a lista de campos editáveis tiver ambiguidade que a norma não resolve, assume-se a leitura com **menos campos editáveis**, regista-se o pressuposto e o plano continua. Todas as leituras abaixo mudam-se só no `formularios.yaml` (chave `editaveis`, F4a-T14), sem mudar código, menos as do DFC que tornam editáveis rubricas da conciliação (secção 2.2, (f) e (g)).

**Respostas de 2026-12-01 (secção 1.1b):** DDORC, leitura **(c)**; DFC, leitura **(b)**, `DFCX08` e `DFCX09` na coluna N-1 (a pessoa respondeu primeiro de forma que se leu como a (a), coluna N, e corrigiu a coluna no mesmo dia: 1.1b, n.º 5; E-158, E-160). As tabelas de leituras abaixo ficam como registo do que se perguntou; o que vale é a linha marcada "resposta".

### 2.1 DDORC

**O que as fontes dizem de "ano anterior":**

- Layout 2 de 2017 (L3 2.5, p. 17): as colunas de valor são as do grupo "FONTES DE FINANCIAMENTO (n)" (RP, RG, UE, EMPR, FUNDOS ALHEIOS, TOTAL) e a coluna "n-1", fora do grupo. Na metade dos recebimentos, a primeira linha é "Saldo de gerência anterior", com "Operações orçamentais [1]", "Devolução do saldo oper. orçamentais", "Recebimento do saldo devolvido por terceiras entidades" e "Operações de tesouraria [A]".
- Tabela do perfil: `RA01` "Saldo de gerência anterior" `= RI01 + RI02 + RI03 - RI04`; `RI01` "Operações Orçamentais [1]", `RI02` "Devolução do saldo oper. orçamentais", `RI03` "Operações de tesouraria [A]", `RI04` "Recebimento do saldo devolvido por terceiras entidades".
- DDORC-001 (RV p. 9; `regras.yaml`): o saldo da gerência anterior de operações orçamentais (`RI01 + RI02 - RI04`) é "o saldo que transitou do ano anterior". DDORC-002: o mesmo para as operações de tesouraria.
- XSD (`NT2017n1_01_DDORC.XSD`, original): `Registo` com `ReceitasProprias` … `FundosAlheios`, `Total`, `TotalAnoAnterior` (l. 64–70); `RubricasAgregadoras` com `TotalReceitasProprias` … `TotalGeral`, `TotalGeralAnoAnterior` (l. 41–47).

A norma usa "ano anterior" nos dois sentidos (a coluna n-1; o saldo que transitou do ano anterior, nas colunas do ano n), por isso não resolve a instrução.

**O caso de outubro** (L6 2.5.1 n.º 4; confirmado pelo protótipo do planeador): o final aceite mudou 3 campos de registo face ao `_ant`: `RI01`/`ReceitasGerais` (coluna RG, ano n, saldo da gerência anterior), `R6`/`TotalAnoAnterior` e `ROT1`/`TotalAnoAnterior` (coluna n-1); e 20 campos de resumo à mão. A alteração de `RI01`/`ReceitasGerais` **está numa coluna do próprio ano**, mas é o saldo que transitou do ano anterior: é "do ano anterior" pela leitura (a) e "do próprio ano" pela leitura (c).

| Leitura | Células editáveis | Calculadas (por dependência) | Alterações de registo de outubro que cabem | Campos do final (23) reproduzidos |
|---|---|---|---|---|
| (a) PRESSUPOSTO A-42 até 2026-11-30 — os dois saldos que transitaram do ano anterior, como a pessoa os nomeia no DFC ("saldo orçamental e de operações de tesouraria"): `RI01` e `RI03`, colunas RP, RG, UE, EMPR, FUNDOS ALHEIOS | 10 | 30 (`RA01`, `RA06`, `DA06`, `DA07`, `DA08`, `DA14` nas mesmas 5 colunas) | 1 (`RI01`/RG) | 2 |
| (b) as quatro linhas do "Saldo de gerência anterior" (`RI01` a `RI04`), as mesmas colunas | 20 | 30 | 1 | 2 |
| **(c) resposta da pessoa (2026-12-01)** — a coluna n-1 (`TotalAnoAnterior`) das 76 rubricas | **76** | **21** (todas as agregadoras, na coluna n-1: `TotalGeralAnoAnterior`) | 2 (`R6`, `ROT1`) | 8 |
| (d) (b) e (c) juntas | 96 | 51 | 3 | 10 |

**O que se calcula com a (c) (fontes conferidas pelo planeador em 2026-12-01).** A resposta diz o que se edita; o que se calcula decide-o o mecanismo deste plano (F4a-T15, assumida, à espera de aprovação: uma célula com fórmula em que pelo menos um termo é editável ou calculado), sem pressuposto novo:

- **Agregadoras na coluna n-1: as 21 calculadas pelas fórmulas da tabela.** Fontes: (1) no XSD só há um elemento de ano anterior por agregadora, `Resumo/RubricasAgregadoras/TotalGeralAnoAnterior` (`NT2017n1_01_DDORC.XSD`, original, l. 47), e um por registo, `Registos/Registo/TotalAnoAnterior` (l. 70); as agregadoras não existem em `Registos`, por isso não há um "`TotalAnoAnterior` das agregadoras" à parte; (2) as fórmulas da tabela (`ResumoDaFuncao` e `Funcao/Elemento` de `NT2017n1_RubricasDDORC_2019.xml`) são por código, sem coluna, e cada uma das 21 chega a pelo menos uma rubrica (as 76 são editáveis na n-1), por isso as 21 são calculadas nessa coluna; (3) a aplicação já verifica as DDORC-003 a 010 também na coluna n-1 (`app/validacao/regras/nt2017.py`, `COLUNAS_DDORC`, l. 113–121, par `TotalGeralAnoAnterior`/`TotalAnoAnterior`; A-28, "nas 7 colunas do resumo"); (4) nos 7 DDORC da assinatura A (os 6 de 2026 com essa assinatura e o `_ant` de 010) as 21 agregadoras da coluna n-1 fecham pela tabela (protótipo de 2026-12-01). As que nenhuma regra numerada confere (`RA01`, `RA06`, `DA05` a `DA15`) calculam-se pela tabela pelo pressuposto já existente da P-26, ponto 1 (D-17), como as do A-42 se calculavam nas cinco fontes. **Não há ambiguidade nova** que obrigue a um pressuposto: a alternativa (deixar como vêm do SAP as agregadoras que nenhuma regra confere) deixaria `RA06`, `DA06`, `DA07`, `DA08` … da coluna n-1 desatualizadas depois de uma edição, e é o que a P-26, ponto 1, já pergunta à pessoa.
- **Macro rubricas (`P`, `R`):** sem elemento no XSD do DDORC (só `RubricasAgregadoras`, l. 35–47): não aparecem nem se calculam (F4a-T16), como antes.
- **Colunas do ano n (RP, RG, UE, EMPR, FUNDOS ALHEIOS, TOTAL), em registos e agregadoras:** todas só de leitura (nenhum termo editável nessas colunas). Inclui `RI01` a `RI04` no ano n, o "saldo que transitou do ano anterior" da DDORC-001.
- **Contagem:** 76 editáveis + 21 calculadas + 582 só de leitura (76 × 6 + 21 × 6) = 679 células (97 linhas com valores × 7 colunas).
- **Rubrica-mãe (P-15):** as mães e as filhas são todas editáveis na n-1 (a resposta diz "todas as 76 rubricas"); a mãe não se deriva das filhas (pressuposto da P-15, que a resposta torna coerente: derivá-la tirava-a das editáveis). Se a equipa mudar uma filha e não a mãe, a mãe deixa de ser a soma das filhas, e nenhuma regra do NT2017 dentro do ficheiro o confere (as fórmulas da tabela só usam as rubricas de 1.º nível; D-40). Facto (protótipo de 2026-12-01): nos 10 DDORC da pasta, cada mãe vale a soma das filhas diretas também na coluna n-1. A P-15 volta a ter objeto, para a paragem de E6a (não bloqueia a construção).

**`Total` (P-40, ponto 1):** em nenhuma leitura o `Total` (coluna TOTAL) é editável: é do próprio ano. Com a (c), nenhuma fonte do ano n muda, por isso a pergunta (deriva-se ou fica o do SAP) **fica sem objeto no formulário do NT2017**: o `Total` fica o do ficheiro. Mesmo uma fórmula na coluna TOTAL não teria efeito com a (c) (nenhum termo editável: teste 48).

**O caso de outubro com a (c)** (protótipo de 2026-12-01; só nomes e contagens): aplicam-se as 2 alterações de registo do final que caem em células editáveis (`R6`/`TotalAnoAnterior`, `ROT1`/`TotalAnoAnterior`); ficam iguais ao final **8 dos 23 campos** (essas 2 e `RA02`, `RA04`, `RA06`, `DA07`, `DA11`, `DA14` em `TotalGeralAnoAnterior`); ficam **16 campos diferentes do final**: **11 células só de leitura que o final mudou à mão** (`RI01`/`ReceitasGerais`; `RA01`/`TotalReceitasGerais`; `TotalEmprestimos` em `DA06`, `DA07`, `DA09`, `DA11`, `DA12`, `DA13`; `DA12` em `TotalReceitasProprias`, `TotalFinanciamentoUniaoEuropeia` e `TotalGeral`) e **5 células calculadas na coluna n-1** (`DA06`, `DA09`, `DA12`, `DA13`, que o final mudou com valores que não seguem a fórmula, e `DA08`, que a fórmula muda com `ROT1` e o final não mudou: L6 2.5.1 n.º 6); nenhuma célula só de leitura muda. A alteração de `RI01`/`ReceitasGerais` (ano n) **não cabe no formulário**: a pessoa não escolheu a (d).

**Consequências a dizer à pessoa na paragem (leitura (c) com o A-43):**

1. Corrigir uma rubrica na coluna n-1 muda, pelas fórmulas da tabela, as agregadoras da coluna n-1, incluindo o saldo para a gerência seguinte dessa coluna (`DA06`, `DA07` "Operações orçamentais [8]", `DA08` "Operações de tesouraria [D]"). Nada do ano n muda: nem `RI01` a `RI04` (o saldo da gerência anterior do ano n), nem o saldo para a gerência seguinte do ano n.
2. No DFC edita-se o saldo da gerência anterior na coluna N-1 (`DFCX08`, `DFCX09`; correção da pessoa de 2026-12-01, E-158); no DDORC, as linhas do saldo da gerência anterior (`RI01` a `RI04`) editam-se só na coluna n-1, como as outras rubricas. Os dois formulários editam assim a coluna do ano anterior. Nenhuma regra do NT2017 compara o saldo da gerência anterior do DFC com o do DDORC, em nenhuma coluna (a DFC-001 e a DFC-002 comparam o saldo para a gerência seguinte): a aplicação não confere se as duas correções coincidem. Se devem coincidir é matéria contabilística, que este plano não decide. (Até à correção dizia "na coluna N" e que no DDORC o saldo do ano n não se edita, o que continua verdade.)
3. Regras entre ficheiros e entre períodos (mostradas no formulário como "não verificada pela aplicação"; a E7a vai verificá-las): a DDORC-001 e a DDORC-002 comparam o saldo da gerência anterior (`RI01 + RI02 - RI04`, e o de tesouraria) com o saldo para a gerência seguinte do período precedente; a DFC-001 e a DFC-002 comparam o saldo para a gerência seguinte do DFC com o do DDORC. **Nenhuma das quatro diz em que colunas se compara** (RV p. 9 e 16; `regras.yaml`). Se só se comparam as colunas do ano n, as edições da coluna n-1 não as tocam. Se se comparam também as do ano anterior (DFC N-1 com o DDORC n-1), uma edição na coluna n-1 do DDORC muda `DA07` e `DA08` nessa coluna e pode fazer falhar a DFC-001 ou a DFC-002 (erro; rejeitaram o DFC real de 008, L6 2.7.4), porque no DFC o saldo para a gerência seguinte (`DFCX11`, `DFCX12`) não se edita em nenhuma coluna. Com a correção da pessoa (E-158), o DFC edita a N-1, mas só o saldo da gerência anterior (`DFCX08`, `DFCX09`), que não entra nas DFC-001 e 002: o risco mantém-se e as edições do DFC não o tocam. Pergunta-se no plano da E7a (D-52, efeito de 2026-12-01 e efeito revisto); não muda nada nestes lotes.
4. Rubrica-mãe: P-15 (acima).
5. Os DDORC editados à mão (assinatura B: 001, 002, 010) não fecham pela tabela na coluna n-1 em algumas agregadoras (protótipo de 2026-12-01: 001 em `DA07`, `DA08`, `DA12`; 002 em `DA07`, `DA08`, `DA09`, `DA11`, `DA12`, `DA13`; 010 em `DA06`, `DA08`, `DA09`, `DA12`, `DA13`). Ao abrir um destes no formulário, essas células calculadas aparecem com diferenças, e gravar qualquer correção grava-as pela fórmula, registadas como `calculado` (I-58): desfaz as edições à mão dessas agregadoras na coluna n-1. Nas colunas do ano n nada muda (só de leitura). Duas consequências práticas (confirmadas pelo validador na verificação dos lotes 2 e 3; registadas pelo E-149): (a) ao abrir um destes três, o formulário fica logo com alterações por gravar (`data-sujo="1"`, `formulario.html` l. 35: `por_gravar` são essas 3, 6 ou 5 células), e sair da página pede confirmação (`beforeunload`) mesmo sem nenhuma edição; (b) repor nas editáveis os valores do SAP não volta ao original: as agregadoras ficam pela fórmula, por isso nem todos os valores ficam iguais aos do SAP e o caminho da F4a-T5 (os bytes do original) não se usa; grava-se XML gerado.

### 2.2 DFC

**Fontes:** layout 9 de 2017 (L3 2.5, p. 30–31): colunas "Períodos: N | N-1"; na conciliação, "= Saldo da gerência anterior", "De execução orçamental", "De operações de tesouraria" e "= Saldo para a gerência seguinte", "De execução orçamental", "De operações de tesouraria". Tabela: `DFCX07` "Saldo da gerência anterior (SGA)" `= DFC31 + DFC32 + DFC33 + DFC42` (l. 388); `DFCX08` "SGA De execução orçamental" e `DFCX09` "SGA De operações de tesouraria", **sem fórmula** (l. 421–431); `DFCX10` "Saldo para a gerência seguinte (SGS)" `= DFC34 + DFC35 + DFC36 + DFC43` (l. 436); `DFCX11` e `DFCX12` (SGS), sem fórmula (l. 469–479); nenhuma fórmula usa `DFCX08`, `DFCX09`, `DFCX11` ou `DFCX12`. XSD: `TotalAnoCorrente` e `TotalAnoAnterior` no resumo; `ValorAnoCorrente` e `ValorAnoAnterior` nos registos e na conciliação.

| Leitura | Células editáveis | Calculadas |
|---|---|---|
| (a) PRESSUPOSTO A-43 até 2026-12-01 — o saldo da gerência anterior, nas suas duas partes, na coluna N: `DFCX08` e `DFCX09`, `TotalAnoCorrente` | 2 | 0 |
| **(b) resposta da pessoa (2026-12-01, com a correção dela: "O DFC não está correto o saldo que se pretende alterar é o n-1 (saldo de gerencia anterior) OU SEJA O n1"; A-43 corrigido; E-158)** — as mesmas na coluna N-1: `DFCX08` e `DFCX09`, `TotalAnoAnterior` | **2** | 0 |
| (c) SGA e SGS (`DFCX08`, `DFCX09`, `DFCX11`, `DFCX12`) na coluna N | 4 | 0 |
| (d) as quatro na coluna N-1 | 4 | 0 |
| (e) as quatro nas duas colunas | 8 | 0 |
| (f) "caixa no início do período" (`DFC31`, `DFC32`, `DFC33`, `DFC42`, nas duas posições do A-35), com `DFCX07` calculada | 4 a 8 | `DFCX07` |
| (g) a coluna N-1 inteira | 43 rubricas mais as agregadoras sem fórmula | as agregadoras com fórmula, em N-1 |

(Até 2026-12-01; histórico, a pessoa escolheu a (b): 1.1b, n.º 5:) (a) e (b) empatam em número; o pressuposto escolhia a (a) por coerência com o A-42 (o saldo que transitou do ano anterior, como a DDORC-001 o descreve) e porque o "Saldo da gerência anterior" da coluna N é o saldo do fim do ano anterior, enquanto o da coluna N-1 é o do ano antes desse. As leituras (f) e (g) tornariam editáveis rubricas que existem nos dois blocos (`Registos` e `RegistosConciliacao`); este plano não implementa a escrita nos dois blocos (F4a-T17): com uma dessas respostas, é um plano de correção (estimativa do planeador, sem medição: cerca de um dia de semana).

**Consequências a dizer à pessoa:** (desde 2026-12-01 a (b) é escolha da pessoa, não do pressuposto; até à correção dela dizia "a (a)", E-158.) Com o A-43 corrigido, mudar `DFCX08` ou `DFCX09` na N-1 não muda `DFCX07` na N-1 (a tabela não liga o total às partes; nos 9 DFC reais, `DFCX07` = `DFCX08` + `DFCX09` nas duas colunas, protótipo do planeador) nem nada mais; nenhuma regra do NT2017 dentro do ficheiro o confere. O A-35 (posições de `DFC31` e `DFC34`) fica só quanto à apresentação: com o A-43, nenhuma das duas é editável. A P-11 (sinais da conciliação) deixa de bloquear este lote: nenhuma célula da conciliação se edita nem se calcula.

## 3. Datas

**Revistas em 2026-12-01 (terça), a contar de hoje:** o criador começa hoje, com a confirmação da pessoa ("Sim, executar"). As datas abaixo já contavam a partir de terça 01/12 e mantêm-se: a leitura (c) muda dados e expectativas de testes, não o mecanismo (as 76 células editáveis e as 21 calculadas cabem na F4a-T14 e na F4a-T15 sem código novo), e o trabalho em paralelo da E4 (P-49 (c)) não lhes tira prioridade (A-45). Se o criador for o mesmo nas duas etapas e a E4 lhe ocupar dias, o gestor di-lo e as datas abaixo empurram-se nesses dias; a E6a vem primeiro.

Dias de semana, sem feriados (D-57, P-37); os dias que a equipa, o criador e o validador não trabalhem empurram as datas e indicam-se à parte. Estimativas do planeador, sem medição: o lote 1 levou muito menos do que os 8 dias de semana estimados, mas estes lotes mudam o mecanismo que a pessoa está a usar e trazem dois formulários; as datas abaixo ficam perto das durações do `PLANO.md` 5.1 (DDORC 9 dias de semana; DFC e paragem 3; a contar de terça 01/12 dariam DDORC sexta 11/12 e paragem quarta 16/12), que ficam como limite.

| Passo | Quem | Data-alvo |
|---|---|---|
| Tarefa 0 e lote 2a (mecanismo, dados do DDORC, testes sem interface) | criador | entrega quarta 02/12 |
| Verificação do lote 2a | validador | quinta 03/12 |
| Lote 2b (interface do DDORC, reais, "outubro") | criador | entrega sexta 04/12 |
| Verificação do lote 2 e correções | validador, criador | segunda 07/12 a terça 08/12 |
| Lote 3 (DFC) | criador | entrega quinta 10/12 |
| Verificação do lote 3 e correções | validador, criador | sexta 11/12 a segunda 14/12 |
| **Paragem de E6a** | gestor | **terça 15/12** |
| A pessoa experimenta e decide (secção 4, paragem) | pessoa | antes de sexta 08/01 para o uso em 012 (prazo quarta 20/01/2027) |

Não há paragem entre o lote 2 e o 3. O uso do DDORC ou do DFC em 011 (21/12) não está pedido; se a pessoa o quiser, é aprovação à parte (P-38, ponto 2), com os mesmos riscos da (4.2)(b) da P-39.

## 4. Lotes, ordem e pontos de entrega

**Tarefa 0 e lote 2a — núcleo** (secções 6 e 7; testes 39 a 50). Ponto de entrega 2a: saída do `pytest` completo; a lista dos testes existentes que mudaram (só os da secção 10); a comparação do HTML do formulário DTAS sintético antes e depois (secção 12, ponto 2); `git status --porcelain --untracked-files=all`; F4a-T14 a F4a-T20 registadas.

**Lote 2b — interface e reais do DDORC** (testes 51 a 57). Ponto de entrega 2b: como o 2a, mais a lista dos testes com reais que correram (nenhum saltado com a pasta presente), a saída do teste "outubro" com `-s` (só nomes de campos e contagens, sem valores), duas capturas de texto do HTML do formulário DDORC sintético (`GET` e "Recalcular").

**Lote 3 — DFC** (testes 58 a 67). Ponto de entrega 3: como o 2b, para o DFC.

**Paragem obrigatória (fim do lote 3 = paragem de E6a).** O gestor mostra à pessoa o que os formulários DDORC e DFC fazem e o que não fazem (secção 12, ponto 9), com as consequências da secção 2.1 (leitura (c) com o A-43), e pede: (a) a P-14 (critério de outubro: a lista do teste 56) e a P-15 (rubrica-mãe, que volta a ter objeto com a leitura (c)), ou a aceitação dos seus pressupostos; (b) a confirmação, por palavras, da P-40, ponto 2 (aceite tacitamente); o ponto 1 fica sem objeto com a (c) e diz-se à pessoa; (c) a aprovação dos formulários DDORC e DFC para uso em entregas oficiais (012), ou não; (d) se arranca a E7a (regras entre ficheiros do NT2017), com a pergunta das colunas das DDORC-001, 002 e DFC-001, 002 (D-52, efeito de 2026-12-01). Os campos editáveis (D-71) e a P-49 já foram respondidos (2026-12-01) e não se voltam a perguntar. Nada mais se executa nesta etapa até à resposta.

## 5. Pressupostos e decisões técnicas

### 5.1 Pressupostos que este plano usa

| Pressuposto | Origem |
|---|---|
| ~~Campos editáveis do DDORC: `RI01` e `RI03` nas cinco fontes~~ **Respondido (2026-12-01): a coluna n-1 das 76 rubricas** (leitura (c)); deixa de ser pressuposto | D-71, A-42 (respondido) |
| Campos editáveis do DFC: `DFCX08` e `DFCX09` na coluna N-1; **resposta da pessoa, corrigida por ela em 2026-12-01** (até então "na coluna N"; E-158) | D-71, A-43 (corrigido) |
| DDORC: linhas pela ordem do layout (`R11` depois de `R10`, na "Receita de capital"), valores pela tabela (`R11` entra em `RA04`, não em `RA03`) | D-72, **A-44** |
| `Total` do DDORC não se deriva nem se edita no NT2017: fica o do ficheiro (sem objeto com a leitura (c): nenhuma fonte do ano n muda) | P-40, ponto 1 |
| [E] e [H] do DTAS calculados | P-40, ponto 2: aceite tacitamente, por confirmar |
| Agregadoras pelas fórmulas da tabela (com a (c): as 21 na coluna n-1) | D-17, P-26 (ponto 1) |
| Teste "outubro": comparar campo a campo e listar as diferenças | D-39, P-14 |
| Rubrica-mãe não derivada (com a (c): mães e filhas editáveis na coluna n-1) | D-40, P-15 (volta a ter objeto com a (c)) |
| `DFC31` e `DFC34` nas duas posições do layout | A-35 (só a apresentação: com o A-43 não são editáveis) |
| A E4 em paralelo não tira prioridade à E6a | A-45 (novo, 2026-12-01; alcance da resposta à P-49) |
| Todos os do `docs/planos/F4a_plano.md` 4.1 (A-24, A-27, A-39, A-40, …) | idem |

### 5.2 Decisões técnicas (o criador regista-as em `docs/DECISOES.md`, "assumida, à espera de aprovação")

| # | Decisão | Porquê |
|---|---|---|
| F4a-T14 | **Células editáveis por dados.** Chave nova e facultativa `editaveis` em cada formulário: lista de `{bloco, linhas, colunas}`, com `bloco` em `registos` ou `agregadoras`, `linhas` uma lista de códigos e `colunas` uma lista de ids. Sem a chave, as editáveis são as de hoje (cada registo × cada coluna sem `formula`): o DTAS não muda. O carregador recusa: bloco desconhecido; código que não existe nesse bloco da tabela; coluna inexistente; nos registos, coluna com `formula`; nas agregadoras, agregadora com fórmula na tabela (é calculada); célula repetida; rubrica do bloco espelho (F4a-T17) | "se o mecanismo comum precisar de suportar 'editável só numa coluna', isso é dado do perfil" (coordenador); as leituras da D-71 mudam-se no YAML (5.8) |
| F4a-T15 | **Recálculo por dependência; células só de leitura.** Uma célula é **calculada** se tem fórmula (de coluna, num registo; da tabela, numa agregadora ou macro) e pelo menos um termo dela é editável ou calculado; as outras células não editáveis são **só de leitura** e ficam com o valor da versão de partida (o `gerar` não lhes toca, porque não mudam). O conjunto de cada tipo calcula-se uma vez, ao carregar, e fica no `Formulario`. `recalcular(formulario, perfil, editaveis_, base=None)`: `base` dá os valores das células só de leitura (obrigatório quando as há: `ValueError` sem ela) | "no próprio ano tem de vir correto de SAP": nada que não dependa de uma célula editável se reescreve. No DTAS todas as células não editáveis dependem das editáveis: o resultado é o de hoje (I-58), e a assinatura de `recalcular` continua compatível com os testes do lote 1. As agregadoras sem fórmula do DFC deixam de dar `0.00` |
| F4a-T16 | **Bloco `macros` facultativo.** Sem ele, as linhas não têm macro rubricas e as macros da tabela não se leem nem se calculam (o DDORC tem `P` e `R` na tabela e o XSD não tem resumo de macros); uma linha de macro sem o bloco, ou o bloco sem macros na tabela, é recusada, com "macros" na mensagem. Substitui, nesta parte, a I-60 ("o bloco `macros` existe se, e só se, a tabela tiver macro rubricas") | XSD do DDORC (original l. 32–53: só `RubricasAgregadoras`) |
| F4a-T17 | **Bloco espelho e linha repetida (DFC).** Chave nova `espelho` em `blocos`: `{caminho, chave, rubricas: [...]}`. Ao abrir: cada rubrica da lista aparece uma vez no espelho e nenhuma outra; em cada coluna, o valor no espelho é igual ao do bloco `registos` (senão `EstruturaIncompativel`, 409, com a lista: rubrica, coluna). O espelho só se lê; uma rubrica do espelho não pode ser editável (F4a-T14), por isso o `gerar` nunca lhe toca. Forma de linha nova `{rubrica: X, repete: true}`: a mesma célula mostrada noutra posição, sempre como texto, nunca com campo; só se admite se `X` aparecer numa linha sem `repete`, e não conta para "cada rubrica uma vez" | A-35; nos 9 DFC reais as 8 rubricas da conciliação estão nos dois blocos com os mesmos valores (protótipo); com o A-43 nenhuma é editável, por isso a escrita nos dois blocos não se faz agora (o mínimo; secção 2.2) |
| F4a-T18 | **Regras cruzadas de outro ficheiro.** `regras_cruzadas` aceita também uma regra de outro ficheiro cujo `cruza_com` seja o tipo do formulário (DFC-001 e DFC-002, do DFC, com `cruza_com: DDORC`) | `PLANO.md` 2.10: são cruzadas que uma correção ao DDORC pode quebrar (secção 2.1, consequência) |
| F4a-T19 | **Aviso de aprovação por dados.** Chave nova e facultativa `aprovacao` (texto não vazio) em cada formulário; a página mostra o aviso fixo P-38 só se a chave faltar. O DTAS ganha `aprovacao: "Aprovado pela pessoa em 2026-11-30 para entregas oficiais (011): «O dtas está validado e funcionado conforme» (P-38, ponto 2; P-39, (4.2)(b))."`; o DDORC e o DFC não a têm até à aprovação deles | F4a_plano 5.7 ("o gestor tira-o por plano de correção quando a pessoa aprovar"); sem `if` sobre o tipo |
| F4a-T20 | **Pedidos e apresentação.** (1) `v:<código>:<coluna>` (formulário) e `"<código>:<coluna>"` (JSON de `…/calcular`) resolvem-se para a célula editável com esse código e essa coluna, em qualquer bloco; sem célula editável, para a célula do formulário com esse código e essa coluna, em qualquer bloco, com a mensagem atual se for calculada ("Esta célula é calculada e não aceita valores.") e uma nova se for só de leitura ("Esta célula não é editável neste formulário: o valor vem do ficheiro do SAP."); sem nenhuma, fica como veio, `(registos, código, coluna)`, com a mensagem de calculada. (Corrigido pelo E-152: até 2026-12-01 dizia "sem célula editável, como hoje: `(registos, código, coluna)`", o que dava a mensagem de calculada a uma agregadora só de leitura, como `DFCX11:N`; o `docs/DECISOES.md` e a I-77 já têm a forma certa. Efeito no DTAS: 12.2.) (2) Cada célula leva a classe `editavel`, `calculada` ou `leitura`; uma linha por baixo do título diz o que cada uma é. (3) A coluna "Classificação económica" só aparece se alguma linha tiver `classificacao`. (4) No DDORC, as duas metades do layout (recebimentos e pagamentos) aparecem uma a seguir à outra, cada uma com uma linha de título | (1) I-65 dá as chaves só de registos; as editáveis do DFC são de agregadoras. (2) a pessoa tem de ver o que vem do SAP. (3), (4) uma só grelha, sem coluna vazia |

### 5.3 O que não muda (garantido pelo lote 1)

F4a-T1 a F4a-T13 e I-55 a I-73, em particular: a versão `CORRECAO` gera-se dos bytes da versão de partida e só muda o texto das células que mudam (F4a-T4, E-129); justificação obrigatória (F4a-T5); uma `Alteracao` por campo, com o tipo (F4a-T6, F4a-T10); `CORRIGIDO` e revalidação no mesmo bloqueio (F4a-T7); estrutura incompatível → não abre (F4a-T9); o original do SAP intocado; pedidos de outros sítios (F4a-T13: as rotas são as mesmas, nenhuma rota nova).

## 6. Desenho

### 6.1 Ficheiros no fim do lote 3

```
app\normas\nt2017\formularios.yaml   (+ aprovacao no DTAS; + DDORC; + DFC)
app\correcao\definicao.py            (editaveis, calculadas, só de leitura; macros facultativo; espelho; repete;
                                      aprovacao; regras cruzadas por cruza_com)
app\correcao\grelha.py               (recalcular com base; espelho em ler; mensagens por tipo de célula)
app\correcao\xml.py                  (sem mudanças previstas)
app\correcao\gravacao.py             (passa a base ao recalcular; Vista com o tipo de cada célula)
app\web\correcao.py                  (resolução de v:<código>:<coluna>; linhas repetidas)
app\web\templates\formulario.html    (aviso por aprovacao; classes; legenda; coluna de classificação condicional)
app\web\static\style.css             (td.leitura, com os tokens que já existem)
tests\construtores.py                (dfc: argumento novo conciliacao_em_registos=False)
tests\test_correcao_definicao.py, test_correcao_grelha.py, test_correcao_xml.py, test_correcao_gravacao.py,
tests\test_web_formulario.py, test_correcao_reais.py   (testes novos; os que mudam, só os da secção 10)
```

### 6.2 `formularios.yaml`: o DTAS ganha uma chave; DDORC e DFC

**DTAS:** só a chave `aprovacao` da F4a-T19. Nada mais muda.

**DDORC** (lote 2):

```yaml
  DDORC:
    tabela: NT2017n1_RubricasDDORC_2019.xml
    layout: "Layout 2, requisitos NT 1/2017 (v1.6), p. 17–19"
    blocos:
      registos:    {caminho: Registos/Registo, chave: Rubrica}
      agregadoras: {caminho: Resumo/RubricasAgregadoras, chave: RubricaAgregadora}
      # sem macros: o XSD do DDORC não tem resumo de macro rubricas (F4a-T16)
    colunas:
      - {id: RP,    grupo: "Fontes de financiamento (n)", titulo: "RP", registo: ReceitasProprias, resumo: TotalReceitasProprias}
      - {id: RG,    grupo: "Fontes de financiamento (n)", titulo: "RG", registo: ReceitasGerais, resumo: TotalReceitasGerais}
      - {id: UE,    grupo: "Fontes de financiamento (n)", titulo: "UE", registo: FinanciamentoUniaoEuropeia, resumo: TotalFinanciamentoUniaoEuropeia}
      - {id: EMPR,  grupo: "Fontes de financiamento (n)", titulo: "EMPR", registo: Emprestimos, resumo: TotalEmprestimos}
      - {id: FA,    grupo: "Fontes de financiamento (n)", titulo: "Fundos alheios", registo: FundosAlheios, resumo: TotalFundosAlheios}
      # P-40, ponto 1: o TOTAL não se deriva no NT2017 (sem `formula`) nem se edita (é do próprio ano).
      # Sem objeto com a leitura (c) da D-71: nenhuma fonte do ano n é editável.
      - {id: TOTAL, grupo: "Fontes de financiamento (n)", titulo: "Total", registo: Total, resumo: TotalGeral}
      - {id: N1,    titulo: "n-1", registo: TotalAnoAnterior, resumo: TotalGeralAnoAnterior}
    # Resposta da pessoa de 2026-11-30: «no DDORC apenas interesa mudar o ano anterior, no próprio ano tem de vir
    # correto de SAP». Que campos são (D-71) respondeu-o a pessoa em 2026-12-01, por escolha numa pergunta do
    # coordenador: «(c) Coluna n-1» — «a coluna do ano anterior em todas as 76 rubricas (inclui R6 e ROT1)».
    # As agregadoras da coluna n-1 calculam-se pela tabela (F4a-T15); as colunas do ano n ficam como vêm do SAP.
    # docs/planos/F4a_lotes2e3_plano.md, secção 2.1.
    editaveis:
      - {bloco: registos, colunas: [N1],
         linhas: [RI01, RI02, RI04, RI03, R1, …, ROT1, D1, …, DOT1]}   # as 76 rubricas, por extenso, pela ordem das linhas abaixo
    linhas:
      - {titulo: "Recebimentos"}
      - {agregadora: RA01}
      - {rubrica: RI01}
      - {rubrica: RI02}
      - {rubrica: RI04}
      - {rubrica: RI03}
      - {agregadora: RA02}
      # R1, R1.1, R1.2, R2, R3, R4, R5, R5.1, R5.1.1, R5.1.1.1, R5.1.1.2, R5.1.1.3, R5.1.1.4, R5.1.1.5, R5.1.2, R5.1.3, R5.2, R6, R7
      - {rubrica: R1}        # … uma linha {rubrica: …} por código, pela ordem da linha anterior
      - {agregadora: RA03}
      # R8, R9, R9.1, R9.1.1, R9.1.1.1 a R9.1.1.5, R9.1.2, R9.1.3, R9.2, R10, R11 (R11 aqui pelo layout; A-44)
      - {agregadora: RA04}
      - {agregadora: RA05}
      # R12, R13
      - {agregadora: RA06}
      - {rubrica: ROT1}
      - {titulo: "Pagamentos"}
      - {agregadora: DA01}
      # D1, D1.1, D1.2, D1.3, D2, D3, D4, D4.1, D4.1.1, D4.1.1.1 a D4.1.1.5, D4.1.2, D4.1.3, D4.1.4, D4.2, D5
      - {agregadora: DA02}
      # D6, D7, D7.1, D7.1.1, D7.1.1.1 a D7.1.1.5, D7.1.2, D7.1.3, D7.1.4, D7.2, D8
      - {agregadora: DA03}
      - {agregadora: DA04}
      # D9, D10
      - {agregadora: DA05}
      - {rubrica: DOT1}
      - {agregadora: DA06}
      - {agregadora: DA07}
      - {agregadora: DA08}
      - {agregadora: DA09}
      - {agregadora: DA10}
      - {agregadora: DA11}
      - {agregadora: DA12}
      - {agregadora: DA13}
      - {agregadora: DA14}
      - {agregadora: DA15}
    regras_tempo_real: [DDORC-003, DDORC-004, DDORC-005, DDORC-006, DDORC-007, DDORC-008, DDORC-009, DDORC-010, DDORC-012]
    regras_cruzadas: [DDORC-001, DDORC-002, DDORC-011, DFC-001, DFC-002]
```

No ficheiro, cada código das linhas comentadas é uma linha `{rubrica: …}`, pela ordem escrita, e a lista `linhas` de `editaveis` tem os 76 códigos por extenso, pela mesma ordem (sem sintaxe nova de "todas": o carregador confere cada código, F4a-T14, e o teste 40 confere que são as 76 da tabela). Composição: 2 títulos, 21 agregadoras, 76 rubricas = **99 linhas**; nenhuma linha de macro. Células: 76 editáveis (cada rubrica × `N1`), 21 calculadas (cada agregadora × `N1`), 582 só de leitura (secção 2.1). Fontes (o validador confere): ordem e títulos do layout pela L3 2.5 ("Linhas da metade RUBRICA RECEBIMENTOS" e "… PAGAMENTOS"; "Saldo de gerência anterior" por `RI01`, `RI02`, `RI04`, `RI03`, a ordem da L3 e dos ficheiros reais, L6 2.5.1 n.º 3); códigos e designações da tabela; a correspondência linha ↔ código é pela designação (o layout só mostra os códigos R e D). Elementos: `NT2017n1_01_DDORC.XSD` (original l. 41–47 e 64–70; o XSD de trabalho tem uma linha a mais no início, E-101).

**DFC** (lote 3):

```yaml
  DFC:
    tabela: NT2017n1_RubricasDFC_2019.xml
    layout: "Layout 9, requisitos NT 1/2017 (v1.6), p. 30–31"
    blocos:
      registos:    {caminho: Registos/Registo, chave: Rubrica}
      agregadoras: {caminho: Resumo/ResumoRubricaAgregadora, chave: RubricaAgregadora}
      # F4a-T17: as rubricas da conciliação, também em Registos com os mesmos valores (forma do SAP; A-35)
      espelho:     {caminho: RegistosConciliacao/Conciliacao, chave: Rubrica,
                    rubricas: [DFC31, DFC32, DFC42, DFC33, DFC34, DFC35, DFC43, DFC36]}
    colunas:
      - {id: N,  grupo: "Períodos", titulo: "N",   registo: ValorAnoCorrente, resumo: TotalAnoCorrente}
      - {id: N1, grupo: "Períodos", titulo: "N-1", registo: ValorAnoAnterior, resumo: TotalAnoAnterior}
    # Resposta da pessoa de 2026-11-30: «no DFC apenas alterar os saldos do ano anterior (saldo orçamental e de
    # operações de tesouraria)». D-71; A-43: «Sim, só X08 e X09» (2026-12-01) e, no mesmo dia, a correção da coluna:
    # «O DFC não está correto o saldo que se pretende alterar é o n-1 (saldo de gerencia anterior) OU SEJA O n1» (E-158).
    # Outras leituras: F4a_lotes2e3_plano.md, secção 2.2.
    editaveis:
      - {bloco: agregadoras, linhas: [DFCX08, DFCX09], colunas: [N1]}
    linhas:
      - {titulo: "Fluxos de caixa das atividades operacionais"}
      # DFC01, DFC02, DFC37, DFC03, DFC04, DFC05, DFC38, DFC39, DFC40
      - {agregadora: DFCX01}
      # DFC41, DFC06
      - {agregadora: DFCX02}
      - {titulo: "Fluxos de caixa das atividades de investimento"}
      # DFC07 a DFC20, por ordem
      - {agregadora: DFCX03}
      - {titulo: "Fluxos de caixa das atividades de financiamento"}
      # DFC21 a DFC30, por ordem
      - {agregadora: DFCX04}
      - {agregadora: DFCX05}
      - {agregadora: DFCX06}
      - {rubrica: DFC31, repete: true}
      - {rubrica: DFC34, repete: true}
      - {titulo: "Conciliação entre caixa e seus equivalentes e saldo de gerência"}
      # DFC31, DFC32, DFC42, DFC33
      - {agregadora: DFCX07}
      - {agregadora: DFCX08}
      - {agregadora: DFCX09}
      # DFC34, DFC35, DFC43, DFC36
      - {agregadora: DFCX10}
      - {agregadora: DFCX11}
      - {agregadora: DFCX12}
    regras_tempo_real: [DFC-004]
    regras_cruzadas: [DFC-001, DFC-002, DFC-003]
```

Composição: 4 títulos, 12 agregadoras, 43 rubricas, 2 linhas repetidas = **61 linhas**; 45 posições de rubrica, como no `PLANO.md` 2.10 e no A-35. Fontes: ordem e sinais do layout pela L3 2.5 (as linhas pela designação da tabela: por exemplo "Recebimentos de transferências e subsídios correntes" é `DFC37`, terceira do quadro); fórmulas da tabela (as de `DFCX01` e `DFCX02` conferem com as linhas que ficam antes de cada uma).

### 6.3 Definição e carregador (`app/correcao/definicao.py`)

- `Bloco` ganha `rubricas: tuple[str, ...] | None` (só no espelho). `Linha` ganha a forma `rubrica_repetida`. `Formulario` ganha `espelho: Bloco | None`, `aprovacao: str | None` e os três conjuntos de células (editáveis, calculadas, só de leitura), pela ordem do layout.
- Validações novas (com `ValueError` que diz o formulário e o elemento): as da F4a-T14, F4a-T16, F4a-T17, F4a-T18 e F4a-T19. As existentes continuam todas (a mensagem da falta do bloco `macros` mantém "macros").
- Nenhuma destas funções conhece um tipo de ficheiro, um perfil ou um ano (regra 8 do F4a_plano).

### 6.4 Grelha (`app/correcao/grelha.py`)

- `ler`: lê também o espelho (F4a-T17) e junta à `EstruturaIncompativel` o que lá faltar, sobrar, se repetir ou não coincidir com os registos. Os valores devolvidos não têm células do espelho.
- `editaveis(formulario)` devolve o conjunto do `Formulario`; `recalcular` como na F4a-T15; `aplicar_entradas` dá a mensagem certa por tipo de célula (F4a-T20).
- `campo_xml` não muda (as editáveis do DFC são de agregadoras: `Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX08]/TotalAnoAnterior`; até à correção da pessoa, E-158, `TotalAnoCorrente`).

### 6.5 XML, gravação e interface

- `gerar` não muda: escreve só as células cujo valor muda, em qualquer bloco; as só de leitura nunca mudam.
- `gravacao._aplicar` passa `base=ctx.valores_ultima` a `recalcular`; a `Vista` diz, por célula, se é editável, calculada ou só de leitura.
- `app/web/correcao.py` e `formulario.html` como na F4a-T19 e na F4a-T20. A linha repetida mostra a célula como texto. CSS: `td.leitura` sem fundo, com os tokens existentes (nenhuma cor nova).

## 7. Tarefa 0 — o aviso sai do formulário DTAS

1. `formularios.yaml`: a chave `aprovacao` no DTAS (F4a-T19); o carregador aceita-a (texto não vazio).
2. `formulario.html`: o aviso P-38 só se `formulario.aprovacao` faltar.
3. **Teste 39** (`tests/test_web_formulario.py`): o `GET` do formulário de um DTAS sintético não tem "Um formulário só se usa numa entrega oficial depois de aprovado pela pessoa (P-38)"; no lote 2, o de um DDORC sintético tem-no (e no lote 3, o de um DFC). O carregador recusa `aprovacao` vazia ou só com espaços (caso novo na parametrização do teste 4 do lote 1).
4. **Teste existente que muda:** `tests/test_web_formulario.py` l. 163 (`assert "Um formulário só se usa … (P-38)" in pagina`) passa a `not in`.

## 8. Lote 2 — DDORC

Comandos na raiz do projeto. Os testes sintéticos usam `tests/construtores.py::ddorc(...)` (todos os campos a `0.00` por omissão) e valores inventados; **os valores esperados escrevem-se à mão**, nunca com o código em teste. Marcas: nenhuma nova. Os campos editáveis são resposta da pessoa (2026-12-01), não pressuposto, e a P-40, ponto 1, fica sem objeto com a leitura (c): os testes do DDORC não levam `a42` nem `p40` (até 2026-12-01 este plano previa as marcas `a42` e `a43`, que já não se criam; o `pytest.ini` não muda). Os testes 48, 49 e 67 continuam a provar, com definições injetadas, que outra leitura se muda só por dados.

### 8.1 Definição (`tests/test_correcao_definicao.py`)

40. O `formularios.yaml` carrega `DTAS` e `DDORC` (lote 3: e `DFC`). DDORC: colunas `RP, RG, UE, EMPR, FA, TOTAL, N1`, nenhuma com fórmula; 99 linhas com a composição 2/21/76 e os códigos pela ordem da 6.2 (escritos no teste); nenhuma macro; editáveis = as 76 células `(registos, <rubrica>, N1)`, uma por rubrica das linhas escritas no teste, e são exatamente as 76 rubricas da tabela do perfil; calculadas = as 21 células `(agregadoras, <agregadora>, N1)` (escritas no teste); só de leitura = as outras 582, entre elas todas as das colunas `RP` a `TOTAL` (incluindo `RI01` a `RI04`) e nenhuma da coluna `N1`. Sem marcas.
41. DTAS sem mudanças: as editáveis são as 140 de antes e **não há células só de leitura**. Marca `p40` (como o teste 1).
42. Elementos: cada `registo`/`resumo` das colunas do DDORC e cada `caminho`/`chave` existe no XSD de trabalho do DDORC, no tipo certo, e cada filho decimal de `Registo` e de `RubricasAgregadoras` está numa coluna (como o teste 2).
43. Regras: as da 6.2 cumprem a 5.3 do F4a_plano, com a F4a-T18 (DFC-001 e DFC-002 aceites no DDORC pelo `cruza_com`).
44. O carregador recusa (parametrizado, com definições injetadas por `carregar_formularios_de_bytes`): `editaveis` com bloco desconhecido; com código que não existe nesse bloco; com coluna inexistente; com coluna com `formula` nos registos; com agregadora com fórmula na tabela (`RA01`); célula repetida; linha de macro sem bloco `macros` (DDORC com `{macro: R}`; mensagem com "macros"); bloco `macros` num formulário cuja tabela não tem macros; DFC-003 nas cruzadas do DDORC (outro ficheiro, sem `cruza_com: DDORC`); `aprovacao` vazia.

### 8.2 Grelha (`tests/test_correcao_grelha.py`)

45. DDORC sintético a zeros: `ler` e `recalcular` (com `base`) sem edições → nenhuma diferença.
46. Propagação e sinais na coluna n-1, com uma base inventada: na coluna `N1`, `RI04` = `3.00`, `DOT1` = `2.00`, `D1` = `4.00` (rubricas: editáveis, partem do valor da base); nas colunas do ano n (só de leitura), `RI01`/RG = `7.00`, `RA01`/RG = `1.00` e `DA07`/RG = `5.00` (o ficheiro não fecha no ano n, de propósito); o resto a zeros. Editar `R6`/N1 = `10.00` e `RI03`/N1 = `5.00` → na coluna `N1`: `RA01` = `2.00` (`RI01` + `RI02` + `RI03` − `RI04`), `RA02` = `10.00`, `RA03` = `0.00`, `RA04` = `10.00`, `RA05` = `0.00`, `RA06` = `10.00` (`RA04` + `RA05` + `RI01`: o `RI03` não entra), `DA01` = `4.00`, `DA02` = `0.00`, `DA03` = `4.00`, `DA04` = `0.00`, `DA05` = `4.00`, `DA07` = `6.00` (`RA06` − `DA05`), `DA08` = `3.00` (`RI03` + `ROT1` − `DOT1`), `DA06` = `9.00` (`DA07` + `DA08`), `DA09` = `6.00` (`RA04` − `DA03`), `DA10` = `4.00` (`DA03` − `D3`), `DA11` = `6.00` (`RA02` − `DA01`), `DA12` = `0.00`, `DA13` = `6.00` (`D3` + `RA04` − `DA03`), `DA14` = `10.00`, `DA15` = `4.00`; nas colunas do ano n, `RI01`/RG = `7.00`, `RA01`/RG = `1.00` e `DA07`/RG = `5.00` (só de leitura: não se "acertam"), e `R6` e `RI03` iguais à base em todas as colunas menos `N1`. Valores à mão.
47. **Só de leitura nunca muda:** com as edições do teste 46, toda a célula fora das editáveis e das calculadas (as 582 das colunas do ano n) tem o valor da base.
48. **P-40, ponto 1, por dados** (sem marca): (i) com o perfil (leitura (c)) e `formula: "[RP] + [RG] + [UE] + [EMPR] + [FA]"` injetada na coluna TOTAL, o conjunto das calculadas é o mesmo de sem fórmula (nenhum termo é editável) e o TOTAL fica o da base; (ii) com a leitura (a) injetada (`RI01` e `RI03` × `RP, RG, UE, EMPR, FA`) e a mesma fórmula → `RI01`/TOTAL e `RI03`/TOTAL passam a calculadas e valem a soma das cinco; `RA01`/TOTAL, `RA06`/TOTAL … passam a calculadas pela tabela; as linhas sem editáveis continuam só de leitura no TOTAL (valores à mão).
49. **D-71 por dados** (sem marca): definições injetadas com as leituras (a), (b) e (d) da secção 2.1 → editáveis e calculadas com as contagens da tabela da 2.1 (10/30, 20/30, 96/51); na (a), com a base do teste 46 nas colunas do ano n e `DA05`/RG = `4.00`, editar `RI01`/RG = `10.00` → `RA01`/RG = `10.00` (`RI01` − `RI04`, com `RI04`/RG = `0.00`), `RA06`/RG = `10.00`, `DA07`/RG = `6.00` (com o `DA05` da base, só de leitura nessa leitura), `DA14`/RG = `10.00`, à mão.
50. Entradas e recusas: `aplicar_entradas` com `RI01`/RG (só de leitura: ano n) → erro "não é editável … vem do ficheiro do SAP"; com `R6`/TOTAL → o mesmo erro; com `RA01`/N1 → "calculada e não aceita valores"; nenhum valor muda. `recalcular` sem `base` num formulário com células só de leitura → `ValueError`.

### 8.3 XML e gravação (`tests/test_correcao_xml.py`, `tests/test_correcao_gravacao.py`)

- (no teste 50a, `test_correcao_xml.py`) Com a edição do teste 46 sobre um DDORC sintético nas formas A1, A2 e B (`construtores.forma_b`): o XML gerado difere da partida só nos elementos das células editadas e calculadas que mudaram (todos `TotalAnoAnterior` ou `TotalGeralAnoAnterior`); `gerar` sem mudanças devolve os bytes de partida; passa no XSD de trabalho do NT2017.
- (no teste 50b, `test_correcao_gravacao.py`) Gravar `R6`/N1 = `10.00` num DDORC sintético a zeros: versão 2 `CORRECAO`; 10 linhas `alteracao` (1 `editado`; 9 `calculado`, na coluna `N1`: `RA02`, `RA04`, `RA06`, `DA06`, `DA07`, `DA09`, `DA11`, `DA13`, `DA14`, todas a `10.00`, à mão); estado `VALIDO`; original intacto; `entrada` igual. Valor para `RI01`/RG → 422, nada muda.

**Verificação do lote 2a:** `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_definicao.py tests\test_correcao_grelha.py tests\test_correcao_xml.py tests\test_correcao_gravacao.py tests\test_web_formulario.py` e o `pytest` completo.

### 8.4 Interface (`tests/test_web_formulario.py`)

51. `GET` do formulário de um DDORC sintético do NT2017: 200; as 99 linhas pela ordem da 6.2 (códigos procurados no HTML pela ordem); designações da tabela; **exatamente 76 campos**, `v:<rubrica>:N1`, um por rubrica, e nenhum outro `name="v:`; células com as classes `editavel` (76), `calculada` (21) e `leitura` (582); nenhuma coluna "Classificação económica"; o aviso P-38 (DDORC não aprovado); "Envio: simulado"; as regras DDORC-003 a 010 e 012; DDORC-001, 002, 011, DFC-001 e DFC-002 "não verificada pela aplicação", com o motivo do catálogo.
52. `POST …/formulario/calcular` com `{"R6:N1": "10.00"}`: as 9 calculadas do teste 50b a `"10.00"` com `difere` e SAP `"0.00"`; nenhuma célula `leitura` com `difere`; com `{"RI01:RG": "1.00"}` → erro nessa célula, com a mensagem de só de leitura.
53. `POST …/formulario` com `acao=gravar`, `v:R6:N1` = `10.00` e justificação → 303; o relatório mostra a versão 2 `CORRECAO` e as 10 alterações.
54. "Corrigir no formulário" aparece no relatório de um DDORC do NT2017 `VALIDO`.

### 8.5 Com os DDORC reais (`tests/test_correcao_reais.py`; saltado sem `tests/fixtures_reais/`)

55. **Fidelidade (T4.1):** para cada DDORC de `tests/fixtures_reais/2026_plana/` (os 9 de 2026 e o `_ant` de 010), só com as funções de `app/correcao/` sobre os bytes: `ler` não levanta; `gerar` sem mudanças devolve os bytes; `recalcular` (com `base` = o próprio ficheiro) dá diferenças **só** em células calculadas; e, nos ficheiros sem a declaração `standalone="yes"` da assinatura B (L6 2.1.3; o teste decide pelos bytes, não por uma lista escrita), nenhuma diferença. (Protótipo do planeador: os 7 da assinatura A fecham pela tabela nas 21 agregadoras e nas 7 colunas; os 3 da assinatura B, 001, 002 e 010, não fecham em algumas das agregadoras, como diz a D-39. Com a leitura (c) só a coluna `N1` das agregadoras é calculada, e as diferenças ao recalcular ficam aí: 3 em 001, 6 em 002, 5 em 010; secção 2.1, consequência 5.)
56. **"Outubro" (o que sobra; P-14):** o `_ant` de 010 copiado para uma `entrada` temporária com o nome oficial (`5034501892026010MDDORC.xml`) → `ler_entrada` → o teste calcula, com `ler`, as células diferentes entre o `_ant` e o final (sem escrever nenhum valor) → aplica pelo formulário (`gravacao.gravar`), com justificação, o valor do final nas que são editáveis → na versão `CORRECAO`: (1) há pelo menos uma alteração do final numa célula editável e todas ficam iguais ao final; com a leitura (c), são exatamente 2 (`R6`/`TotalAnoAnterior` e `ROT1`/`TotalAnoAnterior`); (2) nenhuma célula só de leitura mudou face ao `_ant`; (3) cada célula diferente do final é ou uma célula não editável que o final mudou, ou uma calculada; com a (c), 16 ao todo: 11 só de leitura que o final mudou (entre elas `RI01`/`ReceitasGerais`) e 5 calculadas na coluna `N1` (`DA06`, `DA08`, `DA09`, `DA12`, `DA13`); 8 dos 23 campos alterados pelo final ficam iguais ao final; (4) DDORC-003 a 010 e 012 `passou`; XSD do NT2017 sem erros; (5) a cópia na `entrada` temporária, o ficheiro da versão 1 no arquivo (os bytes do `_ant`, com o seu SHA-256) e os dois ficheiros em `tests/fixtures_reais/` iguais a antes (E-154). Os nomes dos grupos e as contagens 2, 8, 11 e 5 escrevem-se no teste (vêm do protótipo do planeador de 2026-12-01; são nomes e contagens, não valores); se o teste der outras, é a condição S12. O teste escreve, com `print`, só os nomes dos campos e as contagens de cada grupo (a lista para a pessoa, sem valores). Sem marca. **O que o teste afirma e o que não afirma (P-14):** afirma que o formulário reproduz as 2 alterações de registo que a resposta (c) deixa fazer, sem tocar no que é só de leitura, e lista as outras 16 diferenças com a causa; **não** afirma que o formulário reproduz o final (a alteração de `RI01`/`ReceitasGerais` é do ano n e não se edita; as 20 edições à mão no resumo não se fazem; as calculadas seguem a tabela). Não se força nenhuma diferença.
57. **Ponta a ponta:** um DDORC real de 2026 da assinatura A copiado para uma `entrada` temporária → `GET` do formulário → `R6`/N1 = valor do ficheiro + `1.00` (calculado no teste) → `calcular`: as 9 calculadas do teste 50b sobem `1.00` na coluna `N1` → `gravar` → versão `CORRECAO` válida no XSD do NT2017, com as regras da 6.2 `passou`, 10 alterações, os mesmos bytes antes da etiqueta da raiz, o mesmo número de CRLF e de LF que o ficheiro (a assinatura A tem um LF depois da declaração e nenhum CRLF; «nenhum LF sozinho», copiado do teste 22a do DTAS, só vale para a assinatura B. Erro do plano, que o criador tratou na I-82 e que este texto já reflete; conferido pelo planeador nos 10 DDORC e nos 9 DFC de `tests/fixtures_reais/2026_plana/` em 2026-12-01: plano do E-149, §8), e `gerar` de volta aos valores do ficheiro devolve os bytes do ficheiro (E-129); o original arquivado com o SHA-256 do real; a cópia temporária e o ficheiro em `tests/fixtures_reais/` iguais a antes.

**Verificação do lote 2:** `pytest` completo, 0 saltados com os reais presentes; `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_reais.py -v -s` mostra os testes do DDORC a correr e a lista do teste 56.

## 9. Lote 3 — DFC

Os testes sintéticos usam `construtores.dfc(..., conciliacao_em_registos=True)` (argumento novo: as 8 rubricas da conciliação também em `Registos`, com os mesmos valores, como o SAP; por omissão `False`, e as chamadas existentes não mudam). Sem marcas (o A-43 foi respondido pela pessoa em 2026-12-01; até então os testes 58, 60, 62, 63, 64 e 66 levavam a marca `a43`). **Coluna corrigida (E-158):** as editáveis são `DFCX08` e `DFCX09` na coluna `N1` (`TotalAnoAnterior`); até à correção da pessoa estes testes usavam a coluna `N` (`TotalAnoCorrente`). Os valores de cada teste continuam escritos à mão.

58. **Definição:** DFC carrega; colunas `N`, `N1`; 61 linhas com a composição 4/12/43/2 e os códigos pela ordem da 6.2 (escritos no teste), com `DFC31` e `DFC34` duas vezes; editáveis = `(agregadoras, DFCX08, N1)` e `(agregadoras, DFCX09, N1)`; nenhuma calculada; espelho com as 8 rubricas; regras; elementos no XSD de trabalho do DFC (os três blocos).
59. **O carregador recusa:** espelho com rubrica fora da tabela ou repetida; `repete` numa rubrica que não aparece sem `repete`, numa linha que não é de rubrica, ou duas vezes; `editaveis` com uma rubrica do espelho (`DFC31`; mensagem diz que a escrita nos dois blocos não está implementada); `editaveis` com `DFCX07` (fórmula na tabela).
60. **Grelha:** DFC sintético com valores diferentes de zero, na base, em todas as agregadoras sem fórmula que não são editáveis (`DFCX06`, `DFCX11` e `DFCX12` nas colunas N e N-1; `DFCX08` e `DFCX09` na N), escritos à mão e diferentes entre si; `DFCX08`/N1 = `10.00` → só essa célula muda; `DFCX07`, `DFCX10`, as agregadoras sem fórmula só de leitura (com os seus valores da base) e o resto iguais à base. (E-151: com essas células a zero, dar `0.00` às agregadoras sem fórmula não se via sem os reais.)
61. **Estrutura (F4a-T9, F4a-T17):** com o construtor por omissão (as 8 só na conciliação) → `EstruturaIncompativel` que nomeia as 8 em falta em `Registos`; com `DFC32`/N1 diferente nos dois blocos → nomeia a rubrica e a coluna; sem `DFC43` na conciliação → nomeia-a; com uma rubrica da tabela que não é do espelho (`DFC01`) também em `RegistosConciliacao` → nomeia-a como rubrica que não devia estar no espelho (E-150: "e nenhuma outra" da F4a-T17).
62. **XML:** com a edição do teste 60, nas formas A1, A2 e B, só muda `Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX08]/TotalAnoAnterior`; `RegistosConciliacao` byte a byte igual; `gerar` sem mudanças devolve a partida.
63. **Gravação:** 1 alteração `editado` (campo `Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX08]/TotalAnoAnterior`); estado `VALIDO`; o arquivo da versão 1 e a `entrada` iguais a antes (E-154); repor o SAP e gravar → versão com os bytes e o SHA-256 do original (F4a-T5); o mesmo **com um valor de partida que não está na forma canónica** (`DFCX08`/N1, isto é `TotalAnoAnterior`, escrito `" 5.00"`, com espaço à esquerda, que o XSD aceita): gravar `10.00` e repor `5.00` devolve os bytes do original, com o espaço, e não XML gerado (E-149: com valores canónicos o XML gerado sai igual ao original e o teste não distingue os dois caminhos); valor para `DFCX11`/N ou para `DFCX08`/N (só de leitura desde a correção, E-158) → 422, nada muda.
64. **Interface:** `GET` → 200; as 61 linhas pela ordem, com `DFC31` e `DFC34` nas duas posições e as duas posições sem campo; exatamente 2 campos (`v:DFCX08:N1`, `v:DFCX09:N1`); o aviso P-38; DFC-004; DFC-001, 002, 003 "não verificada pela aplicação"; sem coluna de classificação. `calcular` com `{"DFCX08:N1": "10.00"}` → só essa célula difere.
65. **Fidelidade (reais):** para cada um dos 9 DFC de 2026: `ler` não levanta (espelho igual nos dois blocos); `recalcular` sem edições não dá diferenças; `gerar` sem mudanças devolve os bytes.
66. **Ponta a ponta (real):** um DFC real de 2026 → `DFCX08`/N1 = valor do ficheiro + `1.00` → `gravar` → versão `CORRECAO` válida no XSD, DFC-004 `passou`, 1 alteração, forma byte a byte (como o teste 57); o original arquivado com o SHA-256 do real; a cópia temporária e o ficheiro em `tests/fixtures_reais/` iguais a antes (como o teste 57; o teste já o fazia, e esta frase só o põe por extenso: E-154, E-157).
67. **D-71 por dados (DFC; sem marca):** definição injetada com a leitura (c) da 2.2 → 4 editáveis, 0 calculadas, e uma edição de `DFCX11`/N grava-se; com a (g) (coluna N1 inteira) → o carregador recusa, porque inclui rubricas do espelho.

**Verificação do lote 3:** `pytest` completo, 0 saltados com os reais presentes.

## 10. Testes existentes que mudam (e só estes)

| Teste | Muda para |
|---|---|
| `tests/test_web_formulario.py` l. 163 (aviso P-38 no DTAS) | `not in` (tarefa 0) |
| `tests/test_correcao_definicao.py` l. 32 (`list(formularios) == ["DTAS"]`) | `["DTAS", "DDORC"]` no lote 2; `["DTAS", "DDORC", "DFC"]` no lote 3 |
| `tests/test_correcao_definicao.py::test_o_carregador_recusa` | ganha os casos novos dos testes 39, 44 e 59 (os casos antigos não mudam; o de `_mut_macros_em_falta_no_bloco` continua a esperar "macros") |
| `tests/construtores.py::dfc` (auxiliar) | argumento novo `conciliacao_em_registos=False` |

(Até 2026-12-01 esta tabela tinha também o `pytest.ini`, com as marcas `a42` e `a43`; com as respostas de 2026-12-01 as marcas não se criam e o `pytest.ini` não muda.)

Qualquer outro teste existente que falhe é condição de paragem S1. O teste de percurso das rotas `GET` (E-130) e o das rotas `POST` (E-131) não mudam: não há rotas novas.

## 11. Testes: isolamento

As regras da secção 9 do F4a_plano, sem mudanças: `config_temporaria`, `nova_base`, `criar_app(config_temporaria(...))`; nunca `LOCALAPPDATA` nem as pastas de trabalho do projeto; os reais copiam-se para `tmp_path` antes de entrarem numa `entrada` (o `_ant` de 010 copia-se com o nome oficial, só na pasta temporária); nenhum pedido ao servidor da pessoa.

## 12. O que o validador verifica

1. Todos os testes listados existem e passam; com `tests/fixtures_reais/` presente, 0 saltados. Só mudaram os testes da secção 10 (comparação com o estado anterior). **Marcas:** nenhuma nova (`pytest.ini` sem mudanças); nenhum teste do DDORC ou do DFC leva `p40`; os testes `p40` do lote 1 (DTAS) não mudam. (Até 2026-12-01 este ponto pedia a verificação das marcas `a42` e `a43` numa cópia com outras leituras; sem objeto com as respostas.) Em vez disso: os testes 48, 49 e 67 (outras leituras por definições injetadas) passam.
2. **O DTAS não mudou:** o HTML do `GET` do formulário de um DTAS sintético e o JSON de um `calcular`, antes e depois dos lotes, diferem só no aviso P-38 (saiu), na legenda e nas classes das células (HTML), na chave `tipo` de cada célula (JSON) e, num pedido com a chave `<código>:<coluna>` de uma célula que não é editável e não é de registo (agregadora ou macro, como `DTAS11:A` ou `DTAS1:A`; a página nunca as envia), no sítio do erro: ia para a célula fictícia `registos:<código>:<coluna>` e vai para a célula real (`agregadoras:…` ou `macros:…`), com a mesma mensagem e sem nada gravado (F4a-T20 (1), I-77; admitido pelo E-152) (o validador mostra o diff); os testes do lote 1 passam sem mudanças (menos o da secção 10).
3. **Dados do perfil:** o `formularios.yaml` confere com a 6.2 e com as fontes (tabelas, XSD de trabalho, L3 2.5); as palavras da pessoa e as remissões para a D-71 estão nos comentários.
4. **Mecanismo:** `app/correcao/` sem `NT2017`, `NT2026`, `2026`, `2027` e sem `if` sobre o perfil, o ano ou o tipo (leitura); sem `float`; as células só de leitura não se recalculam (leitura e testes 46, 47, 56). O `formularios.yaml` do DDORC tem as 76 rubricas, e só elas, em `editaveis`, com `colunas: [N1]` (confere com a tabela do perfil).
5. **Mutações** (numa cópia fora do repositório, uma de cada vez; cada uma faz falhar pelo menos um teste): recalcular todas as agregadoras pela tabela, em todas as colunas, em vez de só as calculadas (testes 46, 47, 56: com a (c), as agregadoras das colunas do ano n mudariam); tirar uma rubrica de `editaveis` no DDORC, ou pôr lá uma coluna do ano n (40, 51); ignorar a chave `editaveis` (40, 51); aceitar um valor numa célula só de leitura (50, 52); aceitar uma agregadora com fórmula como editável (44, 59); exigir o bloco `macros` sempre (40); tirar a comparação do espelho (61); deixar de apontar uma rubrica a mais no espelho (61; E-150); aceitar uma rubrica do espelho como editável (59); pôr campo na linha repetida (64); mostrar o aviso P-38 sempre, ou nunca (39); recusar a DFC-001 nas cruzadas do DDORC (43); dar `0.00` às agregadoras sem fórmula (60, sem os reais; 65 e 66 com eles; E-151); gravar sempre XML gerado, sem o caminho da F4a-T5 (63, sem os reais; E-149); trocar o sinal de `RI04` em `RA01` ou de `DOT1` em `DA08` (46). As mutações que um teste sintético tem de apanhar apanham-se **sem** `tests/fixtures_reais/` (corre-se também numa cópia sem a pasta).
6. **Restrições:** original do SAP e `entrada` intocados (testes 50b, 56, 57, 63, 66: cada um confere a cópia na `entrada` e o ficheiro da versão 1 no arquivo e, com os reais, o ficheiro em `tests/fixtures_reais/`; E-154); `Decimal`; nenhum valor real em ficheiros versionáveis, com o alcance da regra 9 do F4a_plano (o teste 56 só imprime nomes de campos e contagens); `requirements.txt` sem mudanças.
7. **Interface:** "simulado" em todas as páginas; sem recursos externos; estilos com os tokens existentes; a proteção F4a-T13 cobre as mesmas rotas (teste 38 do lote 1 sem mudanças).
8. **Isolamento:** como a 10.2 do F4a_plano.
9. **Limites a dizer à pessoa na paragem** (o validador confirma que são verdade): só se editam as células que a pessoa escolheu em 2026-12-01 (DDORC: a coluna n-1 das 76 rubricas; DFC: `DFCX08` e `DFCX09` na coluna N-1, com a correção dela, E-158); outra escolha muda-se no `formularios.yaml` e nas expectativas dos testes do DDORC ou do DFC, sem mudar código, menos as leituras (f) e (g) do DFC; no DDORC nada do ano n se edita, nem `RI01` a `RI04` (a correção de `RI01`/`ReceitasGerais` de outubro não se faz no formulário); corrigir a coluna n-1 muda as agregadoras dessa coluna, incluindo o saldo para a gerência seguinte da coluna n-1, e não o do DFC (consequências 1 a 3 da secção 2.1; DDORC-001, 002 e DFC-001, 002 "não verificada" até à E7a); a rubrica-mãe não acompanha as filhas (P-15); mudar `DFCX08`/`DFCX09` na N-1 não muda `DFCX07` na N-1; nenhuma regra do NT2017 compara o saldo da gerência anterior do DFC com o do DDORC, por isso a aplicação não confere se as duas correções da coluna do ano anterior coincidem (secção 2.1, consequência 2); o formulário DDORC não reproduz o final de outubro (secção 2.1; a lista do teste 56: 2 alterações aplicadas, 8 campos iguais ao final, 16 diferenças com a causa); os DDORC editados à mão (001, 002, 010) mostram ao abrir diferenças em células calculadas da coluna n-1, que a gravação regista como `calculado` e que desfazem as edições à mão dessas agregadoras (I-58; secção 2.1, consequência 5); por isso, nestes três, o formulário abre já com alterações por gravar (sair da página pede confirmação sem nenhuma edição) e repor os valores do SAP não volta ao original (secção 2.1, consequência 5, (a) e (b)); o formulário DFC só abre a forma que o SAP gera (as 8 rubricas da conciliação nos dois blocos); o JavaScript não é executado pelos testes; o servidor que a pessoa tem aberto só assume o código novo depois de reiniciado (o DTAS continua igual).
10. `git status` sem nada de `tests/fixtures_reais/`; nenhum commit; F4a-T14 a F4a-T20 em `docs/DECISOES.md`.

## 13. Condições de paragem

As S1 a S9 da secção 11 do F4a_plano, com S3 e S6 também para os DDORC e os DFC reais, e mais:

| # | Quando | O que o criador faz |
|---|---|---|
| S10 | Um DDORC da assinatura A ou um DFC real dá diferenças ao recalcular sem edições, ou uma diferença numa célula só de leitura em qualquer real | Para; relata ficheiro e células (sem valores) |
| S11 | Cumprir este plano mudaria o comportamento do formulário DTAS além do da secção 12, ponto 2 | Para e relata |
| S12 | O teste 56 encontra uma diferença face ao final que não é de nenhum dos dois grupos, ou contagens diferentes de 2, 8, 11 e 5 (secção 2.1) | Para e relata os nomes dos campos |

## 14. Git, `CLAUDE.md` e `DECISOES.md`

- Sem commits; `git status --porcelain --untracked-files=all` em cada ponto de entrega.
- `CLAUDE.md`, secção "Comandos" (pelo criador, no lote 3): no "Servidor", "«Corrigir no formulário» abre o formulário de correção nos DTAS, DDORC e DFC do perfil NT2017". O "Estado" e as "Armadilhas" atualiza-os o gestor.
- `docs/DECISOES.md`: F4a-T14 a F4a-T20 na secção das F4a-T, "assumida, à espera de aprovação"; a I-60 ganha a nota "substituída na parte do bloco `macros` pela F4a-T16"; uma secção nova "Decisões de implementação que o plano deixou em aberto (Fase 4, lotes 2 e 3)" a partir da I-74.

## 15. O que se integrou no PLANO e no DUVIDAS (2026-11-30)

- **`docs/DUVIDAS.md`:** cabeça, Resumo, D-34, D-39, D-40, D-58 (efeito da resposta), secção M (D-71, D-72), notas de estado e "Urgentes", tabela de perguntas (P-49 no topo; P-11, P-14, P-15, P-26, P-33, P-38, P-39, P-40), corpos das P-11, P-14, P-15, P-26, P-33, P-38, P-39 e P-40, P-49 nova, pressupostos A-42 a A-44 e nota do A-35.
- **`docs/PLANO.md`:** cabeça; 2.10 (resposta de 2026-11-30 no bloco do NT2017); 5.1 (cabeça, ordem, tabela das etapas com a E7a nova, paragens, "Opção" da P-33, "O que isto implica", ponto 7 novo); nota da secção 6; Fase 4 (T4.3, T4.4, "Respostas", "Pressupostos", "Perguntas", plano dos lotes 2 e 3); Fase 5 e Fase 7 (posição); secção 8.
- **`docs/planos/F4a_plano.md`:** cabeça e secção 8 remetem para este plano.

**Em 2026-12-01 (respostas da secção 1.1b):**

- **`docs/DUVIDAS.md`:** cabeça (nota de atualização e parágrafo das respostas), Resumo (a D-71 passa a respondida; P-49 respondida; A-42 respondido e A-43 confirmado; A-45 novo), D-39, D-40, D-52 e D-72 (efeito), D-71 (resposta), notas de estado e "Urgentes", tabela de perguntas (a P-49 passa ao seu lugar por número; P-14, P-15, P-26, P-40), corpos das P-14, P-15, P-26, P-40 e P-49, lista de pressupostos (A-42, A-43, A-45).
- **`docs/PLANO.md`:** cabeça; 2.10 (bloco do NT2017); 5.1 (cabeça, tabela das etapas: E6a, E3, E4; "O que isto implica", ponto 7); nota da secção 6; Fase 4 (T4.3, T4.4, "Respostas", "Pressupostos", "Perguntas"); secção 8.

## 16. Divergências entre as fontes e o MEGA_PROMPT ou o PLANO

1. **Layout 2 de 2017 contra a tabela `RubricasDDORC`** (D-72): o layout põe "R11 Reposição não abatidas aos pagamentos" na "Receita de capital"; a tabela soma `R11` em `RA04` e não em `RA03`. É divergência entre duas fontes do NT 1/2017, como a D-69 no DTAS; o XML não muda (PRESSUPOSTO A-44).
2. **`PLANO.md` 2.10 e T4.4** davam `DFCX06`, `DFCX08`, `DFCX09`, `DFCX11` e `DFCX12` como editáveis e a T4.4 previa editar `DFC26` e `DFC31` e gravar nos dois blocos; com a resposta da pessoa, só `DFCX08` e `DFCX09` em N-1 (A-43, com a coluna corrigida por ela em 2026-12-01; até então "em N": E-158). Não é erro de facto: é a resposta, aplicada no PLANO (secção 15).
3. **MEGA_PROMPT §8.5** ("os totais e resumos são recalculados automaticamente"): com a resposta, só se recalcula o que depende de uma célula editável; o resto vem do SAP. É a resposta da pessoa (hierarquia: a decisão dela prevalece sobre o MEGA_PROMPT até ela o atualizar), registada no PLANO, não uma correção ao MEGA_PROMPT.
4. **Nenhum facto do MEGA_PROMPT §4 usado aqui contradiz as fontes lidas.**
