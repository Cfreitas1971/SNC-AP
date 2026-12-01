# E-112 e E-113 — Plano de correção: entradas "(Fase 2)" do `CLAUDE.md` e citações da RV nas dúvidas D-59 a D-68

> Planeador, 2026-11-30. Erros registados em `docs/ERROS.md` pelo validador no fecho da etapa (novos 3 e 4): **E-112** (`CLAUDE.md`, "Armadilhas já verificadas", entradas DAPL e AI) e **E-113** (`docs/DUVIDAS.md`, D-61 "Fontes"). Gravidade: menor nos dois.
> Executa: **criador**, só o `CLAUDE.md` (secção 2). Os documentos do planeador (`docs/DUVIDAS.md`, `docs/planos/F2_plano.md`, `docs/planos/E-101_correcao.md`) **já foram corrigidos** (secção 4). Verifica: `validador` (secção 5).
> Fontes lidas: `docs/ERROS.md` (E-112, E-113); `CLAUDE.md` (l. 95, 104–112); `docs/DUVIDAS.md` (D-59 a D-68, P-04, P-42 a P-48); `app/normas/nt2017/regras.yaml` (CPLC-002, 006 a 010, BA-013, BA-014, DODES-001 a 006, DODES-037, DAPL-002, AI-002 a 004, DPPI-001, 003, 007, 008); `docs/leituras/L2_regras_2026.md` (2.1, l. 56–68; Anexo A, legenda l. 558, l. 603–611, 637, 675–708, 893–934); `docs/leituras/L4_regras_2017_norma_tecnica_2017.md` (Anexo A, l. 541–549, 568–569, 575, 625, 667, 815–817, 826); `docs/planos/F2_plano.md` (13.1, l. 788, 791 e 802; 13.5, l. 865); `docs/planos/E-101_correcao.md` (l. 128); `dados\NT2017\NT2017n1_RubricasDAPL_2019.xml` (l. 90–97); e, só para contagens e nomes, `tests/fixtures_reais/2026_plana/` (nomes dos DAPL e dos AI, `Tipo` das linhas dos relatórios do S3CP, presença de `DAPL17` e `DAPL18`).
> O PDF das regras de 2017 (`dados\NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf`, p. 6, 8 e 17) **não se abriu** neste PC (a ferramenta de leitura pede o `pdftoppm`; o `.venv` não tem biblioteca de PDF). O texto literal das regras citado aqui é o do catálogo (`descricao_transcrita: true`), que o validador conferiu com o PDF nas CPLC-002, 007 e 010 e na AI/AFT/PI-004 (mensagem do gestor de 2026-11-30).
> Valores reais: este ficheiro não tem nenhum. Só tem contagens, anos e períodos (`AAAA/PPP`), como a D-60 e a D-67.

## 1. Confirmação e causa

### E-112 (confirmado)

As duas frases estão no `CLAUDE.md`, hoje nas **l. 108 e 111** (o `ERROS.md` diz l. 107 e 110: o ficheiro mudou uma linha; o criador localiza pelo texto, não pelo número):

- l. 108 (DAPL): "… e o S3CP aceitou-os." Generaliza aos 9 DAPL reais um facto que só vale para três. Confirmado pelo planeador em 2026-11-30, só de leitura: na pasta plana há 9 DAPL (2025/012; 2026/001, 002, 003, 005, 006, 007, 009 e 010), nenhum com `DAPL17` ou `DAPL18` (16 rubricas no de 2026/010); há relatório do S3CP só para 2026/008, 009 e 010, cada um com uma única linha `Tipo` `Informação` (aceites); o DAPL de 2026/008 não está na pasta. Os outros 7 DAPL da pasta não têm relatório. É o que a D-60 já dizia ("Lado B").
- l. 111 (AI): "no AI real, …" Fala de um AI como se houvesse um só. Há 3 AI reais na pasta (2025/004, 2026/002, 2026/003); o desacerto da linha do total está em 2 (2025/004, sem relatório; 2026/003, aceite: relatório só com `Informação`), pela contagem da D-67 (planeador, 2026-11-29). Confirmado agora só o que não exige valores: os 3 nomes e os relatórios dos AI de 2026/001, 002 e 003 (uma linha `Informação` cada); 2025/004 não tem relatório. A contagem "2 de 3" não foi repetida (exige comparar valores) e vem da D-67.

**Causa.** As entradas "(Fase 2)" do `CLAUDE.md` foram escritas a partir do texto que o planeador propôs no `docs/planos/F2_plano.md` 13.5 (l. 865), que resumia a D-60 e a D-67 sem as contagens ("os DAPL reais", "nos AI reais", "num AI aceite"); na passagem para o `CLAUDE.md` o resumo generalizou ("aceitou-os", "no AI real"). **A mesma causa afeta a l. 110 (CPLC):** "dá 33 falsos erros no CPLC real aceite" chama "falsos" a erros que só o são se a leitura literal da CPLC-002 estiver errada, o que é a pergunta em aberto (D-61, P-43; a D-61 diz "33 contas locais sem um antepassado"). O F2_plano 13.5 também dizia "falsos erros". A l. 109 (DDORC) tem fonte (F2_plano secção 9, l. 710; D-17, D-39) e não muda.

### E-113 (confirmado)

A D-61 "Fontes" (l. 688) punha entre aspas, atribuídos a "(RV p. 6; L4 Anexo A)", os resumos da L4 (Anexo A, l. 541, 546 e 549), palavra por palavra, e não o texto da regra (catálogo, `regras.yaml` l. 271, 324 e 360). Exemplo: "hierarquia completa: contas de movimento e agregadoras" (L4) contra "a estrutura hierárquica completa, abrangendo tanto as contas de movimento como as contas agregadoras" (RV).

**Causa.** Ao escrever as dúvidas da Fase 2, o planeador citou entre aspas o resumo da nota de leitura em vez da transcrição literal do catálogo. A origem está no `F2_plano.md` 13.1 (l. 802), de onde a D-61 foi copiada. **A mesma causa aparece em:** D-59 (Âmbito do documento de 2026: "vinculativas … apenas trimestralmente" não é o texto; "E/A trim" é a abreviatura da L2, não do documento; e a citação da P-04 não era literal), D-63 (BA-013 e BA-014: "a 12.00.00 só na conta 072" e "a 17.00.00 só na conta 071" são os resumos da L4, l. 568 e 569), D-67 ("o Resumo é coerente com os Registos" não é o texto da L4, l. 575 e seguintes; o resumo da L2 da AI-008 vinha atribuído ao "documento de 2026"), P-43 (os três resumos da D-61) e, nos planos, F2_plano 13.1 (l. 788 e 802) e E-101_correcao (l. 128). Revisão completa na secção 3.

## 2. O que o criador muda (só o `CLAUDE.md`)

Secção "Armadilhas já verificadas". Substituir cada linha inteira pelo texto da coluna da direita, sem outra alteração no ficheiro. A 2.3 é da mesma causa (encontrada pelo planeador); o gestor decide se entra nesta correção, e o validador só a verifica se entrar.

### 2.1 DAPL (hoje l. 108)

Texto atual:

```
- DAPL (Fase 2): os DAPL reais não trazem `DAPL17` nem `DAPL18`, que a tabela do perfil tem e a DAPL-002 exige (mesmo a zero), e o S3CP aceitou-os. A aplicação dá erro, listado para análise, até a pessoa responder (D-60, P-42).
```

Texto novo:

```
- DAPL (Fase 2): os 9 DAPL reais da pasta (8 de 2026 e 1 de 2025) não trazem `DAPL17` nem `DAPL18`, que a tabela do perfil tem e a DAPL-002 exige (mesmo a zero). Só há relatório do S3CP para os de 2026/008, 009 e 010, os três aceites (o de 008 não está na pasta); os outros 7 não têm relatório. A aplicação dá erro, listado para análise, até a pessoa responder (D-60, P-42).
```

### 2.2 AI (hoje l. 111)

Texto atual:

```
- AI (Fase 2): no AI real, a linha do total do quadro das diminuições não acompanha as rubricas, e a AI-003 que a inclui dá erro num AI aceite pelo S3CP. Leitura da norma por esclarecer; a regra fica como está (D-67, P-48; E-106).
```

Texto novo:

```
- AI (Fase 2): em 2 dos 3 AI reais (2025/004, sem relatório; 2026/003, aceite pelo S3CP), a linha do total do quadro das diminuições não acompanha as rubricas, e a AI-003, que a inclui, dá erro nos dois, só nessa linha. Leitura da norma por esclarecer; a regra fica como está (D-67, P-48; E-106).
```

### 2.3 CPLC (hoje l. 110; mesma causa, a decidir pelo gestor)

Texto atual:

```
- CPLC (Fase 2): a CPLC-002 lida à letra (cada antepassado de uma conta local existe como conta local) dá 33 falsos erros no CPLC real aceite; a CPLC-007 e a CPLC-010, lidas à letra, já são garantidas pelo XSD. As três ficam "não verificada pela aplicação" até se lerem com a pessoa (D-61, P-43).
```

Texto novo:

```
- CPLC (Fase 2): a CPLC-002 lida à letra (cada antepassado de uma conta local existe como conta local) dá erro em 33 contas locais do CPLC real, que o S3CP aceitou; a CPLC-007 e a CPLC-010, lidas à letra, já são garantidas pelo XSD. As três ficam "não verificada pela aplicação" até se lerem com a pessoa (D-61, P-43).
```

Não mudam: a l. 95 (introdução da secção), a l. 109 (DDORC), a l. 112 (linhas de XSD) e o resto do ficheiro. O criador não acrescenta valores, códigos de contas nem caminhos dos ficheiros reais.

## 3. Revisão das citações nas D-59 a D-68 e nas P-41 a P-48

Critério: um texto entre aspas atribuído a um documento (RV, documento de 2026, P-04) tem de ser o texto desse documento (para as regras, a `descricao` do catálogo, `descricao_transcrita: true`); um resumo de nota de leitura vai sem aspas ou atribuído à nota.

| Onde | Citação | Resultado | Ação |
|---|---|---|---|
| D-59 Fontes | "vinculativas … apenas trimestralmente" (doc. 2026, p. 4) | não literal (L2 l. 64: "efetuadas de forma vinculativa (com mensagem de erro), apenas trimestralmente") | substituída pelo texto citado na L2 2.1, l. 64 |
| D-59 Fontes | tipo "E/A trim" | abreviatura da L2 (legenda, l. 558), não texto do documento | atribuída à L2, com o significado |
| D-59 PRESSUPOSTO | P-04: "os tipos … que o documento de 2026 define" | não literal (P-04, l. 864: "documento de regras de 2026 define para 2026") | substituída pelo texto da P-04 |
| D-60 | DAPL-002 "Todas as rubricas previstas … mesmo que apresentem valor igual a zero"; designações de `DAPL17` e `DAPL18` | literais (catálogo l. 2565; tabela l. 91 e 96) | nenhuma |
| D-61 Fontes | CPLC-002, 007, 010 | resumos da L4 (E-113) | substituídas pelo texto do catálogo (l. 271, 324, 360) |
| D-62 | DODES-037 (título e Fonte) | literal (catálogo l. 1517; só o tipo de aspas muda) | nenhuma |
| D-63 Fonte | "a 12.00.00 só na conta 072", "a 17.00.00 só na conta 071" | resumos da L4 (l. 568, 569) | substituídas pelo texto do catálogo (l. 532, 544) |
| D-64 | "ao nível do classificador" | literal (DODES-001 a 005) | nenhuma |
| D-65 | sem citações da RV | — | nenhuma |
| D-66 | DPPI-007, 008; "por Projeto e, dentro deste, por rubrica orçamental"; "por projeto" | literais (catálogo l. 2967, 2978, 2898, 2920) | nenhuma |
| D-67 Lado A | AI/AFT/PI-003 | literal (catálogo l. 2737) | nenhuma; acrescentado o contraste com a 004 (secção 4) |
| D-67 Lado B | "o Resumo é coerente com os Registos" (L4); "Quadro AI-D (diminuições): Resumo coerente com Registos" (atribuído ao documento de 2026) | o primeiro não é o texto da L4 (l. 575: "Os valores do Resumo são coerentes com os dos Registos"); o segundo é o resumo da L2 (l. 901) | o primeiro citado como está na L4; o segundo atribuído à L2 |
| D-68 | CPLC-008, CPLC-009 | literais (catálogo l. 335, 348) | nenhuma |
| P-43 | os três resumos da D-61 | mesma causa | substituídas pelo texto do catálogo |
| P-44, P-45, P-47, P-48 | "classificação 12.00.00"; DODES-037; "ao nível do classificador"; DPPI-001; "a coluna do total", "Adições", "Diminuições" | literais | nenhuma |
| F2_plano 13.1, l. 788, 791 e 802 | as mesmas da D-59 (Âmbito e P-04) e da D-61 (origem) | mesma causa | corrigidas como nas dúvidas |
| F2_plano 13.5, l. 865 | texto proposto para o `CLAUDE.md` | origem do E-112 | corrigido (contagens; sem "falsos") |
| E-101_correcao, l. 128 | "o Resumo é coerente com os Registos" | mesma da D-67 | citado como está na L4 |

## 4. O que o planeador já mudou

`docs/DUVIDAS.md`:

- **D-59** Fontes e PRESSUPOSTO: citações substituídas (secção 3). O pressuposto não muda.
- **D-61** Fontes (E-113): o texto entre aspas passa a ser o literal da RV p. 6, pelo catálogo: CPLC-002 "O plano de contas local deve apresentar a estrutura hierárquica completa, abrangendo tanto as contas de movimento como as contas agregadoras."; CPLC-007 "A correspondência com as contas centrais deverá ser efetuada para todas as contas locais, incluindo as agregadoras."; CPLC-010 "A Conta Local deve ser apresentada por graus/níveis, sendo que cada grau/nível pode ter o número de dígitos necessários." Com a nota de que os resumos da L4 (l. 541, 546, 549) não são o texto da regra. O resto da D-61 (leitura literal, facto dos 33, interpretações, pressuposto) não muda.
- **D-63** Fonte: as partes "12.00.00" e "17.00.00" citadas com o texto do catálogo (RV p. 8). Interpretações e pressuposto não mudam.
- **D-67** Lado A: acrescentado o contraste da RV p. 17: a AI/AFT/PI-004 diz "sendo esta regra aplicada a cada uma das naturezas de ativo apresentadas em linha nos respetivos ficheiros (AI, AFT e PI para o modelo do justo valor e modelo do custo)"; a 002 e a 003 não têm frase equivalente; o contraste não decide, por si, entre (a) e (b). Lado B: as duas citações de notas de leitura atribuídas à nota (secção 3). Origem: uma frase sobre o acrescento. **Interpretações, Bloqueia, Estado e PRESSUPOSTO não mudam.**
- **P-48** Porquê: uma frase com o mesmo contraste (a regra 004 diz que se aplica "a cada uma das naturezas de ativo apresentadas em linha nos respetivos ficheiros"; a 002 e a 003 não dizem a que linhas se aplicam). Pergunta, Bloqueia e PRESSUPOSTO não mudam.
- **P-43** Pergunta: as três citações passam ao texto literal.

`docs/planos/F2_plano.md` 13.1 (l. 788, 791, 802) e 13.5 (l. 865), e `docs/planos/E-101_correcao.md` (l. 128): como na secção 3.

Não mudam: nenhuma pergunta, nenhum pressuposto, nenhum estado; nenhum A-nn; `docs/DECISOES.md`, `docs/ERROS.md`, `MEGA_PROMPT.md`, código e testes.

## 5. Verificação (o validador repete)

Tudo só de leitura. Nenhum passo imprime valores dos ficheiros reais.

**E-112 (`CLAUDE.md`):**

1. `Grep` em `CLAUDE.md`: `aceitou-os` → 0; `no AI real` → 0. Se a 2.3 entrou: `falsos erros` → 0.
2. As linhas DAPL e AI (e CPLC, se entrou) da secção "Armadilhas" são iguais, carater a carater, aos blocos "Texto novo" da secção 2; o número de linhas da secção não muda; nenhuma outra linha do `CLAUDE.md` mudou (comparar com a versão anterior ou verificar as l. 95, 104–107, 109 e 112 contra a leitura deste plano).
3. Contagens que sustentam os textos, em `tests/fixtures_reais/2026_plana/`:
   - `*MDAPL.xml`: 9 ficheiros (1 de 2025, 8 de 2026; nenhum de 2026/008); em cada um, `[regex]::Matches($c, '>\s*DAPL1[78]\s*<').Count` é 0 (e `'>\s*DAPL\d\d\s*<'` dá 16 no de 2026/010, controlo do padrão).
   - `*MDAPL_RELATORIO.XML`: 3 (2026/008, 009, 010); em cada um, os nós `Tipo` (por `local-name()`) agrupados dão só `Informação=1`.
   - `*TAI.XML`: 3 (2025/004, 2026/002, 2026/003); `*TAI_RELATORIO*.XML`: só de 2026/001, 002 e 003 (com cópias `(1)`), cada um só `Informação=1`; nenhum de 2025/004.
   - "2 dos 3 AI" vem da D-67 (contagem do planeador de 2026-11-29); o validador pode repeti-la pelo método da D-67 (resumo do quadro das diminuições contra a soma dos `Total` dos seus registos, só igual/diferente) ou pelo resultado da AI-003 no `scripts/validar_reais.py` (2 ocorrências, uma por ficheiro).
4. O texto novo não tem valores, códigos de contas dos reais nem caminhos `C:\Users\…`: `Grep` em `CLAUDE.md` por `C:\\Users` → 0.

**E-113 e mesma causa (`docs/DUVIDAS.md` e planos):**

5. `Grep` em `docs/DUVIDAS.md`, `docs/planos/F2_plano.md` e `docs/planos/E-101_correcao.md` (não neste plano, que cita os textos antigos): `"hierarquia completa` → 0; `"por graus ou níveis` → 0; `"todas as contas locais têm correspondência` → 0; `"a 1[27]\.00\.00 só na conta` → 0 (a P-44 diz, sem aspas, "só na conta 071", e o `F2_plano.md` l. 628–629 cita entre aspas o valor do campo `parte_nao_verificada` do catálogo: ficam, não são citações da RV); `"vinculativas` → 0; `"o Resumo é coerente com os Registos"` → 0; `os tipos … que o documento de 2026 define` → 0.
6. Cada texto entre aspas das D-61 e P-43 é substring da `descricao` da regra no `app/normas/nt2017/regras.yaml` (CPLC-002 l. 271, CPLC-007 l. 324, CPLC-010 l. 360); os da D-63, das BA-013 e BA-014 (l. 532, 544); o acrescento da D-67 e da P-48, da AI-004 (l. 2749, que no catálogo é a AI/AFT/PI-004); a citação do Âmbito na D-59, da L2 l. 64; a da P-04 na D-59, da P-04 l. 864. Feito com `Grep` de cada texto nos dois ficheiros (o `regras.yaml` usa aspas tipográficas nos nomes de colunas; as citações acima não as contêm, exceto onde a D-67 cita a AI-003, que já estava e não mudou).
7. D-67 e P-48: as linhas **Interpretações**, **Bloqueia**, **Estado** e **PRESSUPOSTO** da D-67, e **Pergunta**, **Bloqueia** e **PRESSUPOSTO** da P-48, são as mesmas de antes (só Lado A, Lado B e Origem da D-67 e Porquê da P-48 mudaram).
8. Sem valores nem códigos dos reais e sem `C:\Users` nos textos acrescentados (`Grep` nos três ficheiros).

O E-112 fica corrigido quando os passos 1 a 4 passam; o E-113 quando os passos 5 a 8 passam.
