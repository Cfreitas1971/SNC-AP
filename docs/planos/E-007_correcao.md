# E-007 — Plano de correção: pressupostos do PLANO sem pergunta nem pedido de aceitação

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador. Aplica-se em conjunto com o E-006 e antes do E-013 (ver "Ordem" no fim).

## 1. Confirmação

**Confirmado** por leitura de `docs/PLANO.md` e `docs/DUVIDAS.md`:

- `PLANO.md` l. 6: "**PRESSUPOSTO** (usado pelo plano enquanto a pessoa não responde; indica a pergunta P-xx)". Mas l. 476 ("Leitura do critério (PRESSUPOSTO, D-03, C-09)") e l. 515 ("(PRESSUPOSTO, D-38)") não indicam P-xx.
- Linhas "Pressupostos" (l. 491, 509, 526, 541, 558): citam D-02, 03, 08 (Fase 1), D-12, 14 a 18, 21 a 24 (Fase 2), D-30, 37, 38 (Fase 3), D-13, 47 (Fase 5). No `DUVIDAS.md` estas 18 dúvidas estão `- **Estado:** assumida.` (ou "assumida (proposta no PLANO…)", a D-38), sem pergunta P-xx e sem pedido de aceitação. Coincide com a lista do validador.
- Verificação por script (divisão do `DUVIDAS.md` pelos títulos `### D-xx`): 24 dúvidas sem "Estado" ligado a uma P-xx: as 23 `assumida` e a D-52 (`aberta` sem pergunta). Só a D-06 ("confirma-se com a resposta a P-07") e a D-44 ("confirmar em P-20") nomeiam uma pergunta.
- Entre as 18, são interpretação da norma ou matéria contabilística: D-15 (que documento manda no estado e na vigência das regras), D-16 (regras no período 13), D-17 (composição dos agregados), D-18 (agregadoras do DFC), D-21 (a EDIA como Administração Central), D-23 (quadros do AI, AFT e PI; modelos do PI). O `CLAUDE.md` ("Forma de trabalhar") manda perguntá-las.
- `PLANO.md` §8.1 (l. 608): "responde às perguntas P-01 a P-24 […] ou aceita os pressupostos". A secção de perguntas do `DUVIDAS.md` não apresenta nenhuma lista de pressupostos para aceitar: a aceitação ficava implícita e em bloco.

## 2. Causa

O planeador usou o estado `assumida` para dúvidas cuja resposta lhe pareceu clara e não as submeteu à pessoa: a convenção do PLANO e o cabeçalho do DUVIDAS só ligavam a uma pergunta os pressupostos das dúvidas `aberta`. Com isso, interpretações da norma ficaram como decisão da equipa, ao contrário do `CLAUDE.md` e do critério da Fase 0 ("dúvidas respondidas ou assumidas por escrito" pela pessoa).

A mesma causa afeta: a D-52 (`aberta` sem pergunta, adiada); a D-53 (tabela sem aceitação); a leitura do critério da Fase 1 (l. 476), que não tem dúvida própria; e as decisões técnicas DT-01 a DT-12, que o §8.1 só pede para aprovar "incluindo" no plano. O `CLAUDE.md` não tem pressupostos: não é afetado. A D-52 e a D-53 são corrigidas pelo E-006 (passos 31 e 32).

## 3. Correção (resumo)

1. **Duas perguntas novas**, só para o que é interpretação da norma ou matéria contabilística: **P-25** (leitura das regras no catálogo: D-15, D-16, D-21, D-23) e **P-26** (agregados: D-17, D-18). Estas seis dúvidas passam a `aberta`.
2. **Uma lista de pressupostos para aceitação, A-01 a A-17**, na secção "Perguntas para a pessoa", com o que cada um bloqueia se for recusado: os pressupostos técnicos, os que só aplicam uma fonte explícita e as leituras dos critérios das Fases 1 e 3.
3. **Estados redefinidos:** `aberta → P-xx` e `assumida → A-xx` (D-06 e D-44: `assumida → P-xx`). Todas as 53 dúvidas ficam ligadas.
4. **PLANO:** a convenção (l. 6), as duas "Leituras do critério", as linhas "Pressupostos" e "Perguntas" de cada fase (cada D-xx com a sua P-xx ou A-xx entre parênteses) e o §8.1 (aceitação item a item, incluindo as DT).
5. **Numeração:** as P-01 a P-24 não mudam (são citadas no PLANO). P-25 e P-26 entram no fim. A **P-27** (repositório git) é criada pelo E-013; este plano já a conta nos totais e na linha "Pressupostos" da Fase 1, por isso os dois aplicam-se juntos.

Contagens depois da correção: 35 `aberta`, 18 `assumida` (53); 27 perguntas; 17 pressupostos para aceitação.

| Dúvida | Estado novo | | Dúvida | Estado novo |
|---|---|---|---|---|
| D-02 | assumida → A-01 | | D-21 | aberta → P-25 (ponto 4) |
| D-03 | assumida → A-02 | | D-22 | assumida → A-08 |
| D-06 | assumida → P-07 | | D-23 | aberta → P-25 (ponto 3) |
| D-08 | assumida → A-04 | | D-24 | assumida → A-09 |
| D-12 | assumida → A-05 | | D-30 | assumida → A-10 |
| D-13 | assumida → A-06 | | D-37 | assumida → A-11 |
| D-14 | assumida → A-07 | | D-38 | assumida → A-12 |
| D-15 | aberta → P-25 (ponto 1) | | D-44 | assumida → P-20 |
| D-16 | aberta → P-25 (ponto 2) | | D-47 | assumida → A-13 |
| D-17 | aberta → P-26 (ponto 1) | | D-50 | assumida → A-14 |
| D-18 | aberta → P-26 (ponto 2) | | D-51 | assumida → A-15 |
| D-52 | assumida → A-16 (E-006) | | D-53 | assumida → A-17 (E-006) |

A-03 não tem dúvida própria: é a leitura do critério da Fase 1 (PLANO §6, Fase 1; C-09).

## 4. Regras para o criador

- Ferramenta Edit. Ficheiro indicado em cada passo (`C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md` ou `C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md`).
- `old_string` = o bloco "Texto atual exato"; `new_string` = o bloco "Texto novo exato", tal como estão (fins de linha LF). Vários blocos são só parte de uma linha (um fragmento único no ficheiro): substituir só esse fragmento.
- Se um "Texto atual exato" não aparecer exatamente uma vez, **parar** e relatar.
- Não reformular nem resumir: perguntas, pressupostos e o que bloqueia vêm escritos aqui. Não alterar as perguntas P-01 a P-24.
- Ordem: passos 1 a 30 no `DUVIDAS.md`, 31 a 44 no `PLANO.md`; dentro de cada ficheiro os passos são independentes. Os passos 28 e 30 têm de estar aplicados antes do E-013.
- Nos passos 5 a 26, o primeiro bloco é o "Texto atual exato" e o segundo, depois da seta, o "Texto novo exato".

---

## 5. Passos no `DUVIDAS.md`

### Passo 1 — Cabeçalho: campos e estados

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
> Cada entrada tem: as fontes de cada lado, as interpretações possíveis, o que bloqueia, o estado (`aberta` ou `assumida`) e, quando assumida, o **PRESSUPOSTO** que o plano usa. Uma dúvida `aberta` também tem pressuposto: é o que o plano usa enquanto a pessoa não responde, e está ligado a uma pergunta `P-xx` (secção final).
```

- **Texto novo exato:**

```text
> Cada entrada tem: as fontes (de cada lado, quando há conflito), as interpretações possíveis, o que bloqueia, o estado e o **PRESSUPOSTO** que o plano usa enquanto a pessoa não decide. Estados: `aberta → P-xx` (o pressuposto depende da resposta a uma pergunta) e `assumida → A-xx` (o pressuposto vai à aceitação da pessoa, item a item, na lista "Pressupostos para aceitação"); a D-06 e a D-44 estão `assumida → P-xx`, porque a resposta a essa pergunta as confirma. Perguntas e lista estão na secção final. Nenhum pressuposto fica decidido sem a resposta ou a aceitação da pessoa.
```

### Passo 2 — Resumo: linha `aberta`

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| aberta | 30 | D-01, D-04, D-05, D-07, D-09, D-10, D-11, D-19, D-20, D-25, D-26, D-27, D-28, D-29, D-31, D-32, D-33, D-34, D-35, D-36, D-39, D-40, D-41, D-42, D-43, D-45, D-46, D-48, D-49, D-52 |
```

- **Texto novo exato:**

```text
| aberta | 35 | D-01, D-04, D-05, D-07, D-09, D-10, D-11, D-15, D-16, D-17, D-18, D-19, D-20, D-21, D-23, D-25, D-26, D-27, D-28, D-29, D-31, D-32, D-33, D-34, D-35, D-36, D-39, D-40, D-41, D-42, D-43, D-45, D-46, D-48, D-49 |
```

### Passo 3 — Resumo: linha `assumida`

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| assumida | 23 | D-02, D-03, D-06, D-08, D-12, D-13, D-14, D-15, D-16, D-17, D-18, D-21, D-22, D-23, D-24, D-30, D-37, D-38, D-44, D-47, D-50, D-51, D-53 |
```

- **Texto novo exato:**

```text
| assumida | 18 | D-02, D-03, D-06, D-08, D-12, D-13, D-14, D-22, D-24, D-30, D-37, D-38, D-44, D-47, D-50, D-51, D-52, D-53 |
```

### Passo 4 — Resumo: número de perguntas e de pressupostos

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
Perguntas para a pessoa: 24 (P-01 a P-24), no fim deste ficheiro.
```

- **Texto novo exato:**

```text
Perguntas para a pessoa: 27 (P-01 a P-27); pressupostos para aceitação: 17 (A-01 a A-17). Estão no fim deste ficheiro.
```

### Passos 5 a 26 — Estado de cada dúvida

Em todos: **Ficheiro:** `docs/DUVIDAS.md`. Muda só a linha "Estado"; o início da linha "PRESSUPOSTO" que vem a seguir serve para tornar o texto único e fica igual.

#### Passo 5 — D-02

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** os períodos admissíveis vêm do par
```

→

```text
- **Estado:** assumida → A-01.
- **PRESSUPOSTO:** os períodos admissíveis vêm do par
```

#### Passo 6 — D-03

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** é reporte só o ficheiro
```

→

```text
- **Estado:** assumida → A-02.
- **PRESSUPOSTO:** é reporte só o ficheiro
```

#### Passo 7 — D-06

```text
- **Estado:** assumida (confirma-se com a resposta a P-07).
```

→

```text
- **Estado:** assumida → P-07 (confirma-se com a resposta).
```

#### Passo 8 — D-08

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** (a), porque o documento de 2026
```

→

```text
- **Estado:** assumida → A-04.
- **PRESSUPOSTO:** (a), porque o documento de 2026
```

#### Passo 9 — D-12

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** aviso nos períodos 001 e 002
```

→

```text
- **Estado:** assumida → A-05.
- **PRESSUPOSTO:** aviso nos períodos 001 e 002
```

#### Passo 10 — D-13

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** BLC, DR, DAPL e DFC do período mensal P
```

→

```text
- **Estado:** assumida → A-06.
- **PRESSUPOSTO:** BLC, DR, DAPL e DFC do período mensal P
```

#### Passo 11 — D-14

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** o catálogo guarda
```

→

```text
- **Estado:** assumida → A-07.
- **PRESSUPOSTO:** o catálogo guarda
```

#### Passo 12 — D-15

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** para estado, vigência e tipo
```

→

```text
- **Estado:** aberta → P-25 (ponto 1).
- **PRESSUPOSTO:** para estado, vigência e tipo
```

#### Passo 13 — D-16

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** não se aplica: o período 13
```

→

```text
- **Estado:** aberta → P-25 (ponto 2).
- **PRESSUPOSTO:** não se aplica: o período 13
```

#### Passo 14 — D-17

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** usam-se as fórmulas das tabelas fonte
```

→

```text
- **Estado:** aberta → P-26 (ponto 1).
- **PRESSUPOSTO:** usam-se as fórmulas das tabelas fonte
```

#### Passo 15 — D-18

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** (a). O DFC de 010 foi aceite
```

→

```text
- **Estado:** aberta → P-26 (ponto 2).
- **PRESSUPOSTO:** (a). O DFC de 010 foi aceite
```

#### Passo 16 — D-21

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** a EDIA é Administração Central
```

→

```text
- **Estado:** aberta → P-25 (ponto 4).
- **PRESSUPOSTO:** a EDIA é Administração Central
```

#### Passo 17 — D-22

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** o catálogo NT2017 desdobra
```

→

```text
- **Estado:** assumida → A-08.
- **PRESSUPOSTO:** o catálogo NT2017 desdobra
```

#### Passo 18 — D-23

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** AI/AFT/PI-002 e 003 são regras dentro do ficheiro
```

→

```text
- **Estado:** aberta → P-25 (ponto 3).
- **PRESSUPOSTO:** AI/AFT/PI-002 e 003 são regras dentro do ficheiro
```

#### Passo 19 — D-24

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** erro local
```

→

```text
- **Estado:** assumida → A-09.
- **PRESSUPOSTO:** erro local
```

#### Passo 20 — D-30

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** o conversor mantém o valor que vem do SAP.
```

→

```text
- **Estado:** assumida → A-10.
- **PRESSUPOSTO:** o conversor mantém o valor que vem do SAP.
```

#### Passo 21 — D-37

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** o conversor remove-os
```

→

```text
- **Estado:** assumida → A-11.
- **PRESSUPOSTO:** o conversor remove-os
```

#### Passo 22 — D-38

```text
- **Estado:** assumida (proposta no PLANO, sujeita à aprovação do plano).
```

→

```text
- **Estado:** assumida → A-12.
```

#### Passo 23 — D-44

```text
- **Estado:** assumida (confirmar em P-20).
```

→

```text
- **Estado:** assumida → P-20 (confirma-se com a resposta).
```

#### Passo 24 — D-47

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** `REJEITADO` se houver
```

→

```text
- **Estado:** assumida → A-13.
- **PRESSUPOSTO:** `REJEITADO` se houver
```

#### Passo 25 — D-50

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** componentes copiados
```

→

```text
- **Estado:** assumida → A-14.
- **PRESSUPOSTO:** componentes copiados
```

#### Passo 26 — D-51

```text
- **Estado:** assumida.
- **PRESSUPOSTO:** no perfil NT2017 a presença
```

→

```text
- **Estado:** assumida → A-15.
- **PRESSUPOSTO:** no perfil NT2017 a presença
```

### Passo 27 — Introdução da secção de perguntas

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
Ordenadas pelo que bloqueiam mais cedo. Cada pergunta diz o que bloqueia e o pressuposto que o plano usa enquanto não houver resposta. A coluna "15/02" marca as que podem impedir a entrega do reporte de janeiro de 2027.
```

- **Texto novo exato:**

```text
Ordenadas pelo que bloqueiam mais cedo. Cada pergunta diz o que bloqueia e o pressuposto que o plano usa enquanto não houver resposta. A coluna "15/02" marca as que podem impedir a entrega do reporte de janeiro de 2027. A pessoa responde a cada pergunta ou aceita o pressuposto dela. Depois das perguntas vem a lista de pressupostos para aceitação (A-01 a A-17), que a pessoa aceita ou recusa um a um.
```

### Passo 28 — Tabela das perguntas: P-25 e P-26

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
| P-24 | BA-025 em janeiro de 2027 | — (S3CP) | risco | nova |
```

- **Texto novo exato:**

```text
| P-24 | BA-025 em janeiro de 2027 | — (S3CP) | risco | nova |
| P-25 | Leitura das regras no catálogo | Fase 2 (e Fase 4) | — | nova |
| P-26 | Agregados que as regras não escrevem | Fases 2 e 4 | — | nova |
```

### Passo 29 — Nota sobre a numeração

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(P-13 bloqueia a Fase 2, mas fica junto das perguntas de dados da Fase 3 porque a resposta vem da mesma pessoa e do mesmo tema.)
```

- **Texto novo exato:**

```text
(P-13 bloqueia a Fase 2, mas fica junto das perguntas de dados da Fase 3 porque a resposta vem da mesma pessoa e do mesmo tema.)

(P-25 a P-27 bloqueiam as Fases 1, 2 e 4, mas ficam no fim para não mudar a numeração das P-01 a P-24, já citadas no PLANO. A P-25 e a P-26 vêm de dúvidas que eram pressupostos sem pergunta (E-006, E-007); a P-27 vem do E-013.)
```

### Passo 30 — P-25, P-26 e a lista de pressupostos para aceitação

- **Ficheiro:** `docs/DUVIDAS.md`
- **Onde:** antes do título do mapa das perguntas do §11 (inserção; o título mantém-se).
- **Texto atual exato:**

```text
### Mapa das 11 perguntas do MEGA_PROMPT §11
```

- **Texto novo exato:**

```text
### P-25 — Leitura das regras no catálogo (nova)

- **Pergunta:** Para montar os catálogos, confirmam estas quatro leituras? (1) Quando o documento de regras de 2026 e a Tabela 7 do Anexo I dos requisitos divergem, vale o documento de regras para o estado, a vigência e o tipo de mensagem: a DFC-005, que não está na Tabela 7, aplica-se a partir do relato de 2027; as regras com `*` e estado "Ativa" (DOREC-001 a 004, DODES-001 a 005) mantêm no perfil NT2017 a redação de 2017 e só em 2027 passam à redação nova (D-15). (2) DOREC-005, DODES-007 e DODES-008 não se aplicam ao período 13, porque no período 13 só se envia o BA (D-16). (3) AI/AFT/PI-002 e 003 comparam quadros do mesmo ficheiro, e todo o PI traz os dois modelos, justo valor e custo (D-23). (4) As dez regras "aplicáveis apenas à Administração Central" aplicam-se à EDIA, e as regras que dependem de dados que só o S3CP tem (orçamento corrigido, lista de entidades, dados mestre de CPV e de fontes) ficam sempre "não verificada pela aplicação" (D-21).
- **Porquê:** (1) os dois documentos de 2026 divergem em três pontos: a DFC-005 só está no documento de regras, DTAS-001 a 004 têm redação alterada pela Tabela 7 sem `*`, e a BLC-002 muda de tipo sem constar da Tabela 7 (L1 2.9); (2) as regras dizem "períodos 01 a 12" e "período 14", sem o 13 (L4 D8; D-L2-06); (3) as regras falam de "ficheiros" AI-A e AI-D, mas os três quadros vivem no mesmo XML (L4 D7; L5 2.2), e os requisitos apresentam os dois modelos do PI como alternativos (D-L1-12); (4) os documentos não dizem se uma EPR conta como Administração Central (D-L2-08).
- **Bloqueia:** Fase 2 (catálogos e regras dentro do ficheiro: T2.2, T2.3, T2.4, T2.6); o ponto 1 também a Fase 4 (DFC-005 no formulário DFC, T4.4).
- **PRESSUPOSTO:** sim às quatro (texto completo em D-15, D-16, D-23 e D-21).

### P-26 — Agregados que as regras não escrevem (nova)

- **Pergunta:** (1) As regras que mandam um agregado ser "coerente com a restante informação de detalhe" (DDORC-003 a 010, DFC-005, BLC-044, DR-001, DR-025) não dão a fórmula. Aceitam que a aplicação use as fórmulas das tabelas fonte do perfil (por exemplo, no DDORC, `RA06 = RA04 + RA05 + RI01`, o que faz da coluna [1] do layout a rubrica `RI01`) e que só verifique as fórmulas a que uma regra numerada se refere? (2) No DFC, o SAP põe DFC31 a DFC36 (e DFC42, DFC43) também no bloco `Registos`, com a agregadora `DFCX04`; mas o total de `DFCX04` no ficheiro é só a soma de DFC21 a DFC30, como manda a tabela, e o S3CP aceitou-o. Confirmam que as agregadoras se calculam pela fórmula da tabela, e não pela etiqueta `RubricaAgregadora` de cada registo, e que a etiqueta se mantém como o SAP a gera?
- **Porquê:** as regras e os layouts não escrevem a composição de todos os agregados (D-17; L1 2.5; L3 D10; D-L2-12); a etiqueta dos registos e a fórmula da tabela não coincidem no DFC de outubro, que foi aceite (D-18).
- **Bloqueia:** Fase 2 (regras de agregados, T2.6) e Fase 4 (recálculo dos formulários DDORC e DFC, T4.1, T4.3, T4.4).
- **PRESSUPOSTO:** sim às duas (texto completo em D-17 e D-18).

### Pressupostos para aceitação (A-01 a A-17)

Pressupostos de que o PLANO depende e que não ficam como pergunta: ou são escolhas técnicas da aplicação, ou aplicam o que uma fonte diz expressamente, ou são a leitura de um critério de aceitação da pessoa. Os que são interpretação da norma em aberto ou matéria contabilística estão nas perguntas (P-25, P-26). A pessoa aceita ou recusa cada item; um item recusado passa a pergunta e bloqueia o que a última coluna indica, até haver resposta. A D-06 e a D-44 não estão aqui: confirmam-se com a resposta a P-07 e a P-20.

| # | Dúvida | Pressuposto (texto completo na dúvida) | Natureza | Se for recusado, bloqueia |
|---|---|---|---|---|
| A-01 | D-02 | Os períodos admissíveis são os pares (`Periodo`, `Periodicidade`) da tabela `Periodo` do perfil: `014T` é válido, `013T` não | Aplica a tabela fonte, que o diz expressamente (L5 2.7) | Fase 1: T1.7 (períodos de AI, AFT e PI) |
| A-02 | D-03 | É reporte só o ficheiro com o nome oficial e extensão `.xml` ou `.XML`; o resto é ignorado e listado com o motivo, sem abrir o conteúdo; um reporte de ano anterior com nome válido é reporte | Aplica o MEGA_PROMPT §8.1; o tratamento do `.HTML` que é XML é escolha técnica | Fase 1: T1.6 (receção) |
| A-03 | — (PLANO, Fase 1, leitura do critério; C-09) | "Todos os XML reais de 2026" são os 99 reportes distintos que a receção reconhece numa cópia plana da pasta real, incluindo os 7 de 2025 e os 3 EC e 3 DPPI; se um EC ou DPPI falhar no XSD de 2017, analisa-se com a pessoa | Leitura do critério de aceitação da pessoa | Fecho da Fase 1 (critério da T1.8) |
| A-04 | D-08 | A P7 replica no perfil NT2017 os tipos do XSD de 2026: `StringAlfaNum3` nos 7 elementos e `totalDigits` 18 | Os requisitos de 2026 dizem que o servidor já aplica estes tipos (Tabela 6, 6.1, 6.8, 6.9) | Fase 1: T1.4 (g) e o critério da fase (os BA de 009 e 010 têm `31E` e `31F`) |
| A-05 | D-12 | BA-008 e BLC-002: aviso nos períodos 001 e 002, erro de 003 a 013 | Leitura literal das notas 1 e 9 ("primeiros dois meses do ano") | Fase 2: T2.2 (tipo de mensagem destas duas regras) |
| A-06 | D-13 | Os mensais dependem dos ficheiros do mesmo período; AI, AFT e PI do BLC do último mês do trimestre; o `014T` do BLC `014`; só gera avisos | Decide só avisos da fila da aplicação; não muda nenhuma validação | Fase 5: T5.4 (avisos de dependência) |
| A-07 | D-14 | Estado ou tipo em branco no documento fica "em branco no documento", sem inventar valor | Transcrição literal da fonte | Fase 2: T2.2 (DTAS-004, BA-006, BA-007) |
| A-08 | D-22 | Catálogo NT2017 com AI-001 a 005, AFT-001 a 005 e PI-001 a 005 (15 registos), com a grafia original em nota | Os relatórios reais escrevem `AFT-004` (L6 2.7.4) | Fase 2: T2.3 (261 registos) |
| A-09 | D-24 | Rubrica fora da tabela fonte do perfil dá erro local | Aplica o MEGA_PROMPT §8.2, n.º 3 ("valores admissíveis pelas tabelas fonte") | Fase 2: T2.5 |
| A-10 | D-30 | O conversor mantém o `TipoOrcamento` que vem do SAP | Não acrescenta nem apaga dados (restrições 5 e 6) | Fase 3: T3.4 |
| A-11 | D-37 | O conversor remove os quatro `Nivel…` do DPPI e regista cada valor removido | O XSD de 2026 não os tem (Tabela 6, 6.13; L5 2.3) | Fase 3: T3.4 (DPPI) |
| A-12 | D-38 | O "mês real" da Fase 3 é setembro de 2026 com o `Ano` alterado para 2027; o DTAS (e o DFC com DFC42 ou DFC43 diferentes de zero) aceita-se com os pendentes listados e valida depois da Fase 4 | Leitura do critério de aceitação da pessoa | Fecho da Fase 3 (T3.5) |
| A-13 | D-47 | `REJEITADO` se houver um `Tipo` = `Erro`; `ACEITE_COM_AVISOS` se houver `Aviso` sem `Erro`; `ACEITE` se só houver a linha de sucesso; `Tipo` sem distinguir maiúsculas; regras pelo `NumeroDaRegra` | Tirado dos 43 relatórios reais (L6 2.7.1) | Fase 5: T5.3 e T5.5 |
| A-14 | D-50 | Componentes do `style.css` do DKPI; tokens, tipografia e princípios do `DESIGN-SYSTEM.md` | Escolha de apresentação (L6 2.8) | Fase 1: T1.9 |
| A-15 | D-51 | No perfil NT2017, a presença ou a falta dos campos "de 2018" e "de 2019" não dá erro nem aviso | Nenhuma regra numerada o pede (L3 D11) | Fase 2: T2.6 (lote 2, NT2017) |
| A-16 | D-52 | Os emparelhamentos das regras cruzadas e entre períodos perguntam-se no plano da Fase 7; até lá, essas regras aparecem "não verificada pela aplicação" | Adiamento: as regras cruzadas são da Fase 7 (MEGA_PROMPT §5.9) | Nenhuma das Fases 1 a 6; as perguntas da D-52 passam a fazer-se já |
| A-17 | D-53 | As 14 resoluções da tabela da D-53 | Cada uma vem da fonte indicada na linha | A linha recusada passa a dúvida própria e bloqueia a fase indicada para ela no campo "Bloqueia" da D-53 |

### Mapa das 11 perguntas do MEGA_PROMPT §11
```

---

## 6. Passos no `PLANO.md`

### Passo 31 — Cabeçalho: números

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
(D-01 a D-53; P-01 a P-24)
```

- **Texto novo exato:**

```text
(D-01 a D-53; perguntas P-01 a P-27; pressupostos para aceitação A-01 a A-17)
```

### Passo 32 — Convenção da marca PRESSUPOSTO

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
> Marcas: **CONFIRMA**, **CORRIGE**, **ACRESCENTA** (face ao MEGA_PROMPT); **PRESSUPOSTO** (usado pelo plano enquanto a pessoa não responde; indica a pergunta P-xx); **[exige validador]** (só se confirma com `lxml` na Fase 1).
```

- **Texto novo exato:**

```text
> Marcas: **CONFIRMA**, **CORRIGE**, **ACRESCENTA** (face ao MEGA_PROMPT); **PRESSUPOSTO** (usado pelo plano enquanto a pessoa não responde ou não aceita; indica a pergunta P-xx ou o item A-xx da lista de pressupostos para aceitação, ambos em `docs/DUVIDAS.md`; nas linhas "Pressupostos" de cada fase, cada dúvida D-xx leva entre parênteses a P-xx ou A-xx a que está ligada); **[exige validador]** (só se confirma com `lxml` na Fase 1).
```

### Passo 33 — Fase 1: leitura do critério

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
**Leitura do critério (PRESSUPOSTO, D-03, C-09):**
```

- **Texto novo exato:**

```text
**Leitura do critério (PRESSUPOSTO A-03; D-03, C-09):**
```

### Passo 34 — Fase 1: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** P-01 (instalação), P-02 (pastas), D-01, D-02, D-03, D-06, D-08, DT-04, DT-07, DT-09.
```

- **Texto novo exato:**

```text
- **Pressupostos:** P-01 (instalação), P-02 (pastas), P-27 (git), D-01 (P-03), D-02 (A-01), D-03 (A-02), D-06 (P-07), D-08 (A-04), D-50 (A-14), leitura do critério (A-03), DT-04, DT-07, DT-09.
```

### Passo 35 — Fase 2: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-04, D-11, D-12, D-14 a D-18, D-21 a D-25, DT-02, DT-05.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-04 (P-05), D-11 (P-04), D-12 (A-05), D-14 (A-07), D-15 (P-25), D-16 (P-25), D-17 (P-26), D-18 (P-26), D-19 (P-06), D-20 (P-06), D-21 (P-25), D-22 (A-08), D-23 (P-25), D-24 (A-09), D-25 (P-13), D-51 (A-15), DT-02, DT-05.
```

### Passo 36 — Fase 2: perguntas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-04, P-05, P-06, P-13.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-04, P-05, P-06, P-13, P-25, P-26.
```

### Passo 37 — Fase 3: leitura do critério

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
**Leitura do critério (PRESSUPOSTO, D-38):**
```

- **Texto novo exato:**

```text
**Leitura do critério (PRESSUPOSTO A-12, D-38):**
```

### Passo 38 — Fase 3: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-27 a D-38.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-27 (P-07), D-28 (P-08), D-29 (P-09), D-30 (A-10), D-31 (P-10), D-32 (P-10), D-33 (P-11), D-34 (P-11), D-35 (P-12), D-36 (P-12), D-37 (A-11), D-38 (A-12).
```

### Passo 39 — Fase 4: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-18, D-34, D-39, D-40, D-42.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-17 (P-26), D-18 (P-26), D-34 (P-11), D-39 (P-14), D-40 (P-15), D-42 (P-17).
```

### Passo 40 — Fase 4: perguntas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-10, P-11, P-14, P-15, P-16, P-17.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-10, P-11, P-14, P-15, P-16, P-17, P-26.
```

### Passo 41 — Fase 5: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-09, D-10, D-13, D-43 a D-47, DT-01, DT-08, DT-10, DT-11.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-09 (P-18), D-10 (P-19), D-13 (A-06), D-43 (P-20), D-44 (P-20), D-45 (P-20), D-46 (P-20, P-21), D-47 (A-13), DT-01, DT-08, DT-10, DT-11.
```

### Passo 42 — Fase 6: pressupostos

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Pressupostos:** D-05, D-09, D-10. **Perguntas:** P-18, P-19, P-22, P-23.
```

- **Texto novo exato:**

```text
- **Pressupostos:** D-05 (P-23), D-09 (P-18), D-10 (P-19). **Perguntas:** P-18, P-19, P-22, P-23.
```

### Passo 43 — Fase 7: dúvidas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Dúvidas:** D-52 (emparelhamentos), D-49.
```

- **Texto novo exato:**

```text
- **Dúvidas:** D-52 (A-16; emparelhamentos, que se perguntam no plano desta fase), D-49 (P-24).
```

### Passo 44 — §8, ponto 1: aceitação item a item

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
1. A pessoa responde às perguntas P-01 a P-24 (`docs/DUVIDAS.md`) ou aceita os pressupostos, e aprova este plano (incluindo as decisões técnicas da secção 4 e as leituras dos critérios das Fases 1, 3 e 4).
```

- **Texto novo exato:**

```text
1. A pessoa, em `docs/DUVIDAS.md` (secção "Perguntas para a pessoa"), responde a cada pergunta P-01 a P-27 ou aceita o pressuposto dessa pergunta, e aceita ou recusa, um a um, os pressupostos A-01 a A-17 (cada item diz o que fica bloqueado se for recusado). Aceita ou recusa, uma a uma, as decisões técnicas DT-01 a DT-12 (secção 4). E aprova este plano, incluindo as leituras dos critérios das Fases 1 (A-03), 3 (A-12) e 4 (P-14).
```

---

## 7. Verificação (validador)

Depois de aplicados o E-006, o E-007 e o E-013. Comandos só de leitura, na mesma sessão PowerShell:

```powershell
$t = [System.IO.File]::ReadAllText('C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md', [System.Text.Encoding]::UTF8)
$p = [System.IO.File]::ReadAllText('C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md', [System.Text.Encoding]::UTF8)
$sec = [regex]::Matches($t, '(?ms)^### (D-\d{2}) .*?(?=^### |^## |\z)')
$estado = @{}
foreach ($s in $sec) { $id = $s.Groups[1].Value
  if ($s.Value -match '(?m)^- \*\*Estado:\*\* (aberta|assumida) → ((?:P|A)-\d{2})') { $estado[$id] = "$($Matches[1]) $($Matches[2])" } else { "$id sem Estado ligado" } }
# 1. cada ligação aponta para uma pergunta ou um item que existe
foreach ($k in $estado.Keys) { $r = $estado[$k].Split(' ')[1]
  if ($r -like 'P-*') { if ($t -notmatch "(?m)^### $r ") { "$k liga a $r, que não existe" } } elseif ($t -notmatch "(?m)^\| $r \| ") { "$k liga a $r, que não existe" } }
# 2. contagens
"aberta: " + ($estado.Values | Where-Object { $_ -like 'aberta *' }).Count
"assumida: " + ($estado.Values | Where-Object { $_ -like 'assumida *' }).Count
"perguntas: " + ([regex]::Matches($t, '(?m)^### P-\d{2} ')).Count
"itens A: " + ([regex]::Matches($t, '(?m)^\| A-\d{2} \| ')).Count
# 3. o resumo bate com os estados
$ra = [regex]::Match($t, '(?m)^\| aberta \| \d+ \| (.*) \|$').Groups[1].Value -split ', '
$rs = [regex]::Match($t, '(?m)^\| assumida \| \d+ \| (.*) \|$').Groups[1].Value -split ', '
Compare-Object $ra ($estado.Keys | Where-Object { $estado[$_] -like 'aberta *' } | Sort-Object)
Compare-Object $rs ($estado.Keys | Where-Object { $estado[$_] -like 'assumida *' } | Sort-Object)
# 4. todas as P-xx, A-xx e D-xx citadas no PLANO existem no DUVIDAS
foreach ($r in ([regex]::Matches($p, '\b[PAD]-\d{2}\b') | ForEach-Object { $_.Value } | Sort-Object -Unique)) {
  if ($r -like 'A-*') { if ($t -notmatch "(?m)^\| $r \| ") { "PLANO cita $r, que não existe" } } elseif ($t -notmatch "(?m)^### $r ") { "PLANO cita $r, que não existe" } }
# 5. nas linhas "Pressupostos" e "Dúvidas" do PLANO, cada D-xx tem a ligação certa
foreach ($l in ($p -split "`n" | Where-Object { $_ -match '^- \*\*(Pressupostos|Dúvidas):\*\*' })) {
  foreach ($m in [regex]::Matches($l, '(D-\d{2}) \(((?:P|A)-\d{2})')) { $d = $m.Groups[1].Value; $x = $m.Groups[2].Value
    if ($estado[$d] -notlike "* $x") { "PLANO: $d ($x) não bate com o DUVIDAS ($($estado[$d]))" } }
  foreach ($m in [regex]::Matches($l, '(D-\d{2})(?! \()')) { "PLANO: $($m.Groups[1].Value) sem ligação" } }
```

Resultado esperado: só as quatro linhas de contagem, com `aberta: 35`, `assumida: 18`, `perguntas: 27` e `itens A: 17`. Nenhuma outra linha (as duas `Compare-Object` não devolvem nada).

Verificações adicionais:

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern '(PRESSUPOSTO, D-'` não devolve nada (l. 476 e 515 ligadas a A-03 e A-12).
2. `Select-String … PLANO.md -SimpleMatch -Pattern 'A-01 a A-17'` devolve 2 linhas (cabeçalho e §8, ponto 1); `-Pattern 'DT-01 a DT-12'` devolve 1 linha (§8, ponto 1).
3. Na tabela A-01 a A-17, a última coluna ("Se for recusado, bloqueia") está preenchida nas 17 linhas.
4. As D-15, D-16, D-17, D-18, D-21 e D-23 estão `aberta` e cada uma é citada no texto da P-25 ou da P-26.
5. As perguntas P-01 a P-24 ficaram iguais (comparar as secções `### P-01` a `### P-24` com a versão anterior).

## 8. Ordem e sobreposições

- **Com o E-006:** editam linhas vizinhas das mesmas dúvidas (o E-006 acrescenta "Interpretações" e "Bloqueia"; este plano muda "Estado"), sem texto em comum. A D-52 e a D-53 ficam com o E-006. Qualquer ordem.
- **Com o E-013:** o E-013 insere a linha da P-27 depois da linha da P-26 (passo 28 deste plano) e a secção da P-27 antes do título "### Pressupostos para aceitação (A-01 a A-17)" (passo 30): **aplicar este plano antes do E-013**. Os passos 4, 29, 31, 34 e 44 já contam ou citam a P-27: o validador só verifica depois dos dois.
- **Com o E-012:** o E-012 muda a linha 7 dos dois cabeçalhos (citações); este plano muda as linhas 4 e 6 do PLANO e a linha 4 do DUVIDAS. Sem texto em comum.
- Ordem sugerida para todos: E-006, E-007, E-013, E-008, E-009, E-010, E-011, E-012.
