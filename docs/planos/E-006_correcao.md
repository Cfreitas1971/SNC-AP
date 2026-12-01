# E-006 — Plano de correção: dúvidas sem os campos que o cabeçalho do `DUVIDAS.md` promete

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador. Aplica-se em conjunto com o E-007 (ver "Ordem" no fim).

## 1. Confirmação

**Confirmado.** Verificação só de leitura sobre `docs/DUVIDAS.md` (PowerShell, divisão do ficheiro pelos títulos `### D-xx`):

- 53 secções `### D-xx`.
- Sem linha `- **Interpretações…**`: 30 — D-12, 13, 14, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 30, 32, 33, 35, 36, 37, 41, 42, 44, 45, 46, 47, 48, 50, 51, 52 e 53. Coincide com a lista do validador (29 nomeadas mais a D-53, que ele conta como "tabela agregada sem campos").
- Sem linha `- **Bloqueia:**`: 17 — D-12, 14, 15, 16, 17, 21, 22, 23, 24, 30, 37, 38, 44, 47, 50, 51 e 53. Coincide.
- União: 32 dúvidas. Coincide com "32 das 53".
- D-52: `- **Estado:** aberta. Trata-se no plano da Fase 7; não se pergunta agora.`, sem `P-xx` e sem linha `PRESSUPOSTO`. Confirmado.
- D-53: só tem `- **Estado:** assumida (cada linha tem a resolução e a fonte).` e a tabela. Confirmado.

## 2. Causa

O cabeçalho (l. 4) foi escrito como modelo, mas o modelo só foi aplicado às dúvidas com conflito entre fontes. As dúvidas que o planeador julgou resolvidas ou de uma só leitura ficaram com "Fonte" e "PRESSUPOSTO", sem as interpretações alternativas e sem o que bloqueiam. Não houve uma verificação por entrada antes de entregar.

A mesma causa (pressuposto sem ligação à pessoa) está nos campos "Estado" das dúvidas `assumida`: é o E-007, que trata desses campos. As secções `P-xx` têm todos os campos que a introdução da secção promete (Pergunta, Porquê, Bloqueia, PRESSUPOSTO): não são afetadas. O `CLAUDE.md` não tem dúvidas: não é afetado.

## 3. O que este plano muda e o que deixa ao E-007

| Plano | Muda no `DUVIDAS.md` |
|---|---|
| E-006 (este) | Acrescenta as linhas `Interpretações` e `Bloqueia` em falta nas 32 dúvidas; completa a D-52 e a D-53, incluindo o "Estado" delas (→ A-16 e → A-17) |
| E-007 | Reescreve o cabeçalho (l. 4) e o resumo; liga o "Estado" das outras 22 dúvidas `assumida` a uma pergunta `P-xx` ou a um item `A-xx`; cria P-25, P-26 e a lista A-01 a A-17 |

Os dois planos nunca editam o mesmo texto: este plano ancora as inserções em linhas que não são "Estado" (exceto nas D-20, D-42, D-45, D-52 e D-53, cujo "Estado" o E-007 não toca).

## 4. Regras para o criador

- Ferramenta Edit, ficheiro `C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md` em todos os passos.
- `old_string` = o bloco "Texto atual exato"; `new_string` = o bloco "Texto novo exato", tal como estão (sem as linhas ```` ``` ````). Os blocos de várias linhas usam fins de linha LF, como o ficheiro.
- Muitos "Texto atual exato" são o fim de uma linha (um fragmento único no ficheiro); o texto novo repete esse fragmento e acrescenta as linhas novas logo a seguir. Não alterar o resto da linha.
- Se um "Texto atual exato" não aparecer exatamente uma vez, **parar** e relatar (o ficheiro mudou desde este plano).
- Não acrescentar, reformular nem resumir nada: as interpretações e os bloqueios são do planeador e vêm escritos aqui.
- Os passos são independentes entre si; a ordem é a do ficheiro.

---

## 5. Passos

### Passo 1 — D-12 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
BA-008 "Aplicável aos períodos 1 a 13".
```

- **Texto novo exato:**

```text
BA-008 "Aplicável aos períodos 1 a 13".
- **Interpretações:** (a) "primeiros dois meses do ano" são os períodos 001 e 002 do `Ano` do cabeçalho; (b) são os dois primeiros meses de calendário em que o ficheiro é submetido (D-L2-05). Nas duas, a BA-008 não se aplica ao período 014 ("Aplicável aos períodos 1 a 13").
- **Bloqueia:** Fase 2 (tipo de mensagem de BA-008 e BLC-002 no catálogo NT2026, T2.2).
```

### Passo 2 — D-13 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 5 (avisos da fila).
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) AI, AFT e PI de cada trimestre dependem do BLC do último mês do trimestre (003, 006, 009, 012) e o `014T` do BLC `014` (leitura provável, L3 D15); (b) a Tabela 2 só fixa a ordem entre tipos, porque o S3CP reordena a fila "pelo número de ficheiros, tipo de ficheiros e dependência entre eles" (requisitos 2026 p. 8–9; L1 2.4; PLANO 2.5, n.º 3), e a aplicação não emparelha períodos.
- **Bloqueia:** Fase 5 (avisos da fila).
```

### Passo 3 — D-14 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
BA-006 e BA-007 "Inativa" com tipo em branco (p. 7) (L2 2.4).
```

- **Texto novo exato:**

```text
BA-006 e BA-007 "Inativa" com tipo em branco (p. 7) (L2 2.4).
- **Interpretações:** DTAS-004: (a) lapso de edição, é "Ativa" e "Erro" como a DTAS-003, sua gémea; (b) não está ativa; (c) célula unida à de cima no original e perdida na conversão do PDF (D-L2-01). BA-006 e BA-007: (a) inativas, logo sem tipo; (b) lapso (D-L2-02).
- **Bloqueia:** nenhuma fase: a DTAS-004 é cruzada (Fase 7) e a BA-006 e a BA-007 estão inativas; só fixa o que o catálogo guarda (T2.2).
```

### Passo 4 — D-15 (Interpretações gerais e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
As duas levam à mesma aplicação: só a partir do relato de 2027.
```

- **Texto novo exato:**

```text
As duas levam à mesma aplicação: só a partir do relato de 2027.
- **Interpretações sobre o documento que manda:** (a) para estado, vigência e tipo de mensagem vale o documento de regras, e a Tabela 7 serve para saber o que mudou; (b) onde os dois divergem, vale a Tabela 7; (c) cada divergência é um lapso de um dos documentos e pergunta-se caso a caso.
- **Interpretações para o `*` com estado "Ativa" simples (DOREC-001 a 004, DODES-001 a 005):** (a) a regra já existia e só a redação nova vale a partir do relato de janeiro de 2027; (b) a regra inteira só vale a partir de 2027 (D-L2-03).
- **Bloqueia:** Fase 2 (estado, vigência, tipo e "nova ou alterada" no catálogo NT2026, T2.2; redação usada no catálogo NT2017, T2.3); Fase 4 (DFC-005 no formulário DFC, T4.4).
```

### Passo 5 — D-16 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(RV p. 10–11; L4 D8; D-L2-06).
```

- **Texto novo exato:**

```text
(RV p. 10–11; L4 D8; D-L2-06).
- **Interpretações:** (a) no período 13 o valor também tem de ser zero (só o 14 pode ter valor); (b) o período 13 não é validado por estas regras (L4 D8; D-L2-06); (c) a questão não se põe, porque no período 13 só se envia o BA (requisitos 2026 p. 10; requisitos 2017 p. 11 e p. 69).
- **Bloqueia:** Fase 2 (DOREC-005, DODES-007 e DODES-008, T2.6), só se chegar um DOREC ou um DODES do período 13.
```

### Passo 6 — D-17 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
`RA01 = RI01 + RI02 + RI03 - RI04` (L1 2.5; L5 B.3).
```

- **Texto novo exato:**

```text
`RA01 = RI01 + RI02 + RI03 - RI04` (L1 2.5; L5 B.3).
- **Interpretações:** composição: (a) a fórmula da tabela fonte do perfil (`ResumoDaFuncao` e `Funcao/Elemento` com `Sinal`), o que faz da coluna [1] do layout do DDORC a rubrica `RI01`; (b) a do layout dos requisitos, que só a escreve em parte, perguntando-se o resto (L1 2.5; L3 D10); (c) sem fórmula escrita na regra, a regra não se implementa (D-L2-12). Âmbito: (i) verificam-se só as fórmulas a que uma regra numerada se refere; (ii) verificam-se todas as fórmulas da tabela.
- **Bloqueia:** Fase 2 (DDORC-003 a 010, DFC-005, BLC-044, DR-001 e DR-025, T2.6); Fase 4 (recálculo dos formulários, T4.1, T4.3, T4.4).
```

### Passo 7 — D-19 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 2 (parte da regra).
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) há uma correspondência entre a orgânica e o campo a preencher (projeto ou atividade) num documento que não está nas fontes lidas; (b) a regra valida contra o Orçamento Corrigido, que só o S3CP tem (D-L2-07).
- **Bloqueia:** Fase 2 (parte da regra).
```

### Passo 8 — D-20 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 2.
- **Estado:** aberta → P-06.
```

- **Texto novo exato:**

```text
- **Interpretações:** BA-002: (a) todas as contas do ficheiro; (b) só as classes 1 a 8, porque a classe 0 está na BA-001 (L4 D9). BA-004: (a) regra literal, que rejeita um BA com a classe 6 ou a classe 7 a zero; (b) só deteta um BA já encerrado (L4 D10). BA-015: a operação interna às AP reconhece-se (a) pelo tipo de movimento, (b) por um conjunto de contas, ou (c) não é verificável localmente (L4 D11; D-L2-17). BA-016: fora da classe 0 e nas contas 08 e 09, `TipoEconomica` (a) vai vazio ou (b) pode ter qualquer valor e não se valida (L4 D12). BA-018: (a) nenhum registo tem saldo devedor e credor ao mesmo tempo; (b) somados os registos com a mesma chave, não há os dois (L4 D13).
- **Bloqueia:** Fase 2.
- **Estado:** aberta → P-06.
```

### Passo 9 — D-21 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
EC-001, EC-002, VG-003, VG-005) (L2 2.7; L4 D14).
```

- **Texto novo exato:**

```text
EC-001, EC-002, VG-003, VG-005) (L2 2.7; L4 D14).
- **Interpretações:** aplicabilidade: (a) a EDIA, EPR da Administração Central (MEGA_PROMPT §2), está abrangida pelas regras "aplicáveis apenas à Administração Central"; (b) não está, porque os documentos não dizem que as EPR contam como Administração Central nestas regras (D-L2-08). Regras com dados que só o S3CP tem: (a) ficam sempre "não verificada pela aplicação", com o motivo; (b) a equipa carrega na aplicação o orçamento corrigido e a lista de entidades, o que o MEGA_PROMPT não pede (L4 D14).
- **Bloqueia:** Fase 2 (aplicabilidade das dez regras e motivo "dados só do S3CP" no catálogo e no motor, T2.2, T2.4, T2.6).
```

### Passo 10 — D-22 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
`…003TAFT…`; L6 2.7.4).
```

- **Texto novo exato:**

```text
`…003TAFT…`; L6 2.7.4).
- **Interpretações:** (a) 5 registos com o código comum, para os três ficheiros; (b) 15 registos, um por ficheiro (`AI-001`, `AFT-001`, `PI-001`, …) (L4 D6).
- **Bloqueia:** Fase 2 (catálogo NT2017 e a contagem de 261 registos, T2.3).
```

### Passo 11 — D-23 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
`Report\…002TPI_RELATORIO.XML`, `…003TPI…`).
```

- **Texto novo exato:**

```text
`Report\…002TPI_RELATORIO.XML`, `…003TPI…`).
- **Interpretações:** AI/AFT/PI-002 e 003: (a) os quadros A e D são secções do mesmo XML e as regras são dentro do ficheiro; (b) são ficheiros à parte e as regras são cruzadas (L4 D7; D-L2-19). Modelos do PI: (a) os dois são obrigatórios em todos os PI, como no XSD (`1..1`, L5 2.2); (b) são alternativos, como os requisitos de 2026 os apresentam (D-L1-12).
- **Bloqueia:** Fase 2 (nível de AI/AFT/PI-002 e 003 e validação do PI, T2.2, T2.3, T2.6 lote 3).
```

### Passo 12 — D-24 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
o Anexo I não regista a mudança do BLC (D-L1-08).
```

- **Texto novo exato:**

```text
o Anexo I não regista a mudança do BLC (D-L1-08).
- **Interpretações:** um código que o XSD aceita e a tabela fonte do perfil não tem dá (a) erro; (b) aviso; (c) nada, e decide só o XSD (L5 5.12: "Presumo que as regras os rejeitem"). O MEGA_PROMPT §8.2, n.º 3, põe "valores admissíveis pelas tabelas fonte" entre as regras dentro do ficheiro, sem dizer o tipo de mensagem.
- **Bloqueia:** Fase 2 (validações pelas tabelas fonte, T2.5).
```

### Passo 13 — D-25 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 2 (validação de `FonteFinanciamento`; relação fonte → grupo no DDORC e no EC).
```

- **Texto novo exato:**

```text
- **Interpretações:** `FonteFinanciamento`: (a) não se valida contra tabela; (b) valida-se contra uma tabela mais recente que não está em `dados\` (a "Fontes Financiamento_2026 e 2027" da Tabela 8); (c) valida-se só o formato (L5 5.8; L3 D16). Restantes tabelas para `Ano` = 2026: escolher a versão mais recente de cada pelo nome é inferência, não regra escrita (L5 5.10).
- **Bloqueia:** Fase 2 (validação de `FonteFinanciamento`; relação fonte → grupo no DDORC e no EC).
```

### Passo 14 — D-26 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 5 (fila do arranque de 2027).
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) a entidade envia todos os anos dois CPLC, o do ano N e o do ano N-1; (b) cada CPLC é de um ano, e o do ano N-1 é o que já está no S3CP (L4 D18).
- **Bloqueia:** Fase 5 (fila do arranque de 2027).
```

### Passo 15 — D-30 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
desativadas a partir do relato de 2027 (L2 secção 3 n.º 9).
```

- **Texto novo exato:**

```text
desativadas a partir do relato de 2027 (L2 secção 3 n.º 9).
- **Interpretações:** (a) o conversor mantém o valor que vem do SAP; (b) o conversor retira o elemento, que passou a facultativo "podendo no futuro ser retirado do esquema" (Tabela 6, 6.2 a 6.4; L5 5.7).
- **Bloqueia:** Fase 3 (conversão de BA, DOREC e DODES, T3.4).
```

### Passo 16 — D-32 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3; Fase 4; entrega de 15/02/2027.
```

- **Texto novo exato:**

```text
- **Interpretações:** [A]: o documento só dá o conceito (LCPA, alínea c) do art.º 3.º) e não diz de onde vem o valor: (a) a equipa introdu-lo; (b) calcula-se a partir de contas que a equipa indique. [E]: (a) mantém o sentido de 2017; (b) muda de sentido em 2026 (L3 secção 6, linha 3). [F]: (a) passa a valor introduzido, porque o layout de 2026 não tem fórmula e a definição passou a ser a da Lei n.º 24/2026 (L1 2.5, DTAS, nota 2); (b) continua a calcular-se como em 2017 ("[E]=[2]+[3]+[4]-[D]"), adaptado aos intervalos novos.
- **Bloqueia:** Fase 3; Fase 4; entrega de 15/02/2027.
```

### Passo 17 — D-33 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3 (conversão do DFC). Não bloqueia janeiro
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) as rubricas saem do ficheiro e um valor que tivessem deixa de ser reportado nelas; (b) o valor passa para outra rubrica, segundo a Orientação Técnica n.º 2 da CNC, que não está em `dados\`; (c) as rubricas ficam a zero, porque o XSD ainda as aceita (D-07).
- **Bloqueia:** Fase 3 (conversão do DFC). Não bloqueia janeiro
```

### Passo 18 — D-35 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3 (EC); entrega de 15/02/2027 se houver EC de janeiro.
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) o SAP é corrigido para gerar, em 2027, valores não negativos; (b) a equipa corrige os valores antes do envio, fora dos formulários previstos (o MEGA_PROMPT §5.10 só prevê DTAS, DDORC e DFC). O significado dos negativos não está nas fontes lidas (L6 2.4.1).
- **Bloqueia:** Fase 3 (EC); entrega de 15/02/2027 se houver EC de janeiro.
```

### Passo 19 — D-36 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 3 (conversor de EC e DPPI); Fase 5 (fila); Fase 6 (painel).
```

- **Texto novo exato:**

```text
- **Interpretações:** EC e DPPI de 001 a 007 de 2026: (a) a EDIA não os enviou e o S3CP não os exige; (b) foram enviados e não estão na pasta; (c) deviam ter sido enviados (L3 D12; L4 D19). DPPI: (a) é enviado ao S3CP; (b) não é enviado (não há relatório de DPPI, L6 2.4.2).
- **Bloqueia:** Fase 3 (conversor de EC e DPPI); Fase 5 (fila); Fase 6 (painel).
```

### Passo 20 — D-37 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
preenchidos nos 54 resumos e 54 registos (L6 2.4.2).
```

- **Texto novo exato:**

```text
preenchidos nos 54 resumos e 54 registos (L6 2.4.2).
- **Interpretações:** (a) o conversor remove os quatro campos e regista os valores removidos; (b) o DPPI não se converte e falha o XSD de 2026 até o SAP ser adaptado, por ser de envio facultativo (requisitos 2026, Tabela 1, nota ***; L1 2.3).
- **Bloqueia:** Fase 3 (conversão do DPPI, T3.4).
```

### Passo 21 — D-38 (Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
aceitam-se com os pendentes listados e validam depois da Fase 4.
```

- **Texto novo exato:**

```text
aceitam-se com os pendentes listados e validam depois da Fase 4.
- **Bloqueia:** Fase 3 (aceitação da fase, T3.5).
```

### Passo 22 — D-41 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** nenhuma fase; risco para a entrega de 15/02/2027 se o SAP repetir o caso.
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) corrige-se no SAP, com nova extração para a `entrada`, e a aplicação só mostra o erro; (b) a aplicação passa a permitir corrigir o BA (remover registos e ajustar o `LstResumo`), o que alarga o âmbito do MEGA_PROMPT §5.10.
- **Bloqueia:** nenhuma fase; risco para a entrega de 15/02/2027 se o SAP repetir o caso.
```

### Passo 23 — D-42 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 4 (âmbito).
- **Estado:** aberta → P-17.
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) o formulário DTAS abre só ficheiros do perfil NT2026; (b) abre também os do perfil NT2017 (dezembro e período 14 de 2026), com as colunas e as fórmulas de 2017.
- **Bloqueia:** Fase 4 (âmbito).
- **Estado:** aberta → P-17.
```

### Passo 24 — D-44 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
registam a mudança de endereço em 2018 (L3 2.6).
```

- **Texto novo exato:**

```text
registam a mudança de endereço em 2018 (L3 2.6).
- **Interpretações:** (a) vale o endereço `https://` dos requisitos (2026 p. 48; 2017 p. 52); (b) vale o `http://` do `soap:address` do WSDL; (c) valem os endereços `wservfin.dgo.pt` da NT 1/2017 (p. 5, pt 18.6).
- **Bloqueia:** Fase 5, só o modo real (endereço obrigatoriamente `https://`, T5.2); o simulador não depende disto.
```

### Passo 25 — D-45 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 5, só o modo real.
- **Estado:** aberta → P-20.
```

- **Texto novo exato:**

```text
- **Interpretações:** formato dos parâmetros: (a) os valores do cabeçalho e do nome, no mesmo formato (`Periodo` "001", `TipoFicheiro` "BA", `DesignacaoFicheiro` com `.xml`); (b) outro formato (por exemplo `Periodo` "1"), que só os testes da EDIA mostram. Parâmetros com `minOccurs="0"`: (a) enviam-se sempre; (b) podem omitir-se (L3 D6).
- **Bloqueia:** Fase 5, só o modo real.
- **Estado:** aberta → P-20.
```

### Passo 26 — D-46 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 5 (mapeamento de estados no modo real).
```

- **Texto novo exato:**

```text
- **Interpretações:** VG-011 e VG-014: (a) cada envio é validado logo e conta o último aceite; (b) parte do processamento só acontece no fim do prazo (D-L2-22). `Processamento` do relatório: (a) é o identificador devolvido por `Submeter_Ficheiro`; (b) é outro identificador (D-L6-07).
- **Bloqueia:** Fase 5 (mapeamento de estados no modo real).
```

### Passo 27 — D-47 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
sempre vazio (57 ocorrências); textos das regras de 2017.
```

- **Texto novo exato:**

```text
sempre vazio (57 ocorrências); textos das regras de 2017.
- **Interpretações:** o estado final deduz-se (a) do `Tipo` dos `Registo` do relatório, como nos 43 relatórios reais; (b) de `EstadoDoFicheiro`, cujos valores não se conhecem (L6 2.7.9). `Tipo`: (a) compara-se sem distinguir maiúsculas (`Informação` e `informação` são o mesmo); (b) compara-se literalmente.
- **Bloqueia:** Fase 5 (estado depois da consulta, T5.5; cenários do simulador, T5.3).
```

### Passo 28 — D-48 (Interpretações)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 1 e Fase 2 (como se rotulam estas fixtures).
```

- **Texto novo exato:**

```text
- **Interpretações:** (a) os AFT da pasta são os rejeitados e não houve reenvio; (b) houve reenvio aceite cujo relatório não está na pasta; (c) os ficheiros da pasta são versões posteriores às rejeitadas (L6 2.7.6: "podem, portanto, não ser ficheiros aceites").
- **Bloqueia:** Fase 1 e Fase 2 (como se rotulam estas fixtures).
```

### Passo 29 — D-50 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
aqui .cartao)" (L6 2.8).
```

- **Texto novo exato:**

```text
aqui .cartao)" (L6 2.8).
- **Interpretações:** (a) copiam-se os componentes do `style.css` e tomam-se do `DESIGN-SYSTEM.md` os tokens, a tipografia e os princípios; (b) segue-se o `DESIGN-SYSTEM.md` à letra e criam-se as classes que o `style.css` não tem (L6 2.8; D-L6-09).
- **Bloqueia:** Fase 1 (estilo da interface mínima, T1.9).
```

### Passo 30 — D-51 (Interpretações e Bloqueia)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
facultativos em 2017 (L6 2.4.2).
```

- **Texto novo exato:**

```text
facultativos em 2017 (L6 2.4.2).
- **Interpretações:** no perfil NT2017, um campo "a eliminar" presente (`RecebimentosDiferidos`, `PrecoContratual`, os quatro do DAPL, os `Nivel…` do DPPI) dá (a) erro, (b) aviso ou (c) nada; a falta de um campo obrigatório desde 2019 (os quatro do DAPL, `PrecoContratualComIVA` e `PrecoContratualSemIVA`) dá (a) erro ou (b) nada (L3 D11).
- **Bloqueia:** Fase 2 (regras do perfil NT2017, T2.6 lote 2).
```

### Passo 31 — D-52 (Interpretações, Estado ligado e PRESSUPOSTO)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Bloqueia:** Fase 7.
- **Estado:** aberta. Trata-se no plano da Fase 7; não se pergunta agora.
```

- **Texto novo exato:**

```text
- **Interpretações:** DDORC-001 e 002: o "período precedente" é (a) o mês anterior ou (b) o período 14 de N-1 (D-L2-11; L4 D17). DODES-010: compara (a) os totais dos mapas, (b) por fonte de financiamento ou (c) por outra chave (D-L2-13). Período 14 do BLC, DDORC-011 e DFC-003: valida-se com (a) o BA do período 14 ou (b) o do período 13, como nas regras que o dizem (D-L2-15; L4 D15). Contas da DR: vale (a) `RubricasContasDR_Desde2019` ou (b) o Excel de 2022 (L5 5.9). As contas repetidas em regras do DOREC registam-se literalmente, sem interpretação (L4 D22).
- **Bloqueia:** Fase 7.
- **Estado:** assumida → A-16.
- **PRESSUPOSTO:** estas dúvidas perguntam-se à pessoa no plano da Fase 7, antes de se implementarem as regras; até lá, as regras afetadas aparecem "não verificada pela aplicação", com o motivo "Fase 7", como todas as cruzadas e entre períodos (PLANO T2.4).
```

### Passo 32 — D-53 (Fontes, Interpretações, Bloqueia, Estado ligado e PRESSUPOSTO)

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
- **Estado:** assumida (cada linha tem a resolução e a fonte).
```

- **Texto novo exato:**

```text
- **Fontes:** as da coluna "Fonte" de cada linha da tabela.
- **Interpretações:** as da nota de origem de cada linha (coluna "Origem"); a coluna "Resolução" regista a leitura que a fonte da coluna "Fonte" sustenta.
- **Bloqueia:** nenhuma fase enquanto as resoluções forem aceites. Se a pessoa recusar uma linha, essa linha passa a dúvida própria e bloqueia: Fase 1 — L4 D20; Fases 1 e 6 — L5 5.1 e 4.3; Fase 2 — D-L2-20, D-L2-21, D-L2-23, L3 D14 e L4 N7, L4 D16, L4 D21, L5 5.13 e N8; Fases 2 e 3 — D-L2-10; Fases 3 e 4 — L4 N6; Fase 4 — L3 D13; Fase 5 — L4 D3; Fases 5 e 6 — D-L1-05.
- **Estado:** assumida → A-17 (cada linha tem a resolução e a fonte).
- **PRESSUPOSTO:** as resoluções da tabela.
```

---

## 6. Verificação (validador)

Depois de aplicados o E-006 e o E-007 (o cabeçalho que promete os campos é reescrito pelo E-007, passo 1). Comando só de leitura, numa sessão PowerShell:

```powershell
$t = [System.IO.File]::ReadAllText('C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md', [System.Text.Encoding]::UTF8)
$sec = [regex]::Matches($t, '(?ms)^### (D-\d{2}) .*?(?=^### |^## |\z)')
"secções D: $($sec.Count)"
foreach ($s in $sec) { $id = $s.Groups[1].Value; $b = $s.Value; $f = @()
  if ($b -notmatch '(?m)^- \*\*Interpreta') { $f += 'Interpretações' }
  if ($b -notmatch '(?m)^- \*\*Bloqueia:\*\* ') { $f += 'Bloqueia' }
  if ($b -notmatch '(?m)^- \*\*Estado:\*\* ') { $f += 'Estado' }
  if ($b -notmatch '(?m)^- \*\*PRESSUPOSTO:\*\* ') { $f += 'PRESSUPOSTO' }
  if ($f.Count -gt 0) { "$id sem: $($f -join ', ')" } }
```

Resultado esperado: só a linha `secções D: 53`.

Verificações adicionais:

1. D-52: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md -SimpleMatch -Pattern 'não se pergunta agora'` não devolve nada; `-Pattern '- **Estado:** assumida → A-16.'` devolve 1 linha.
2. D-53: `-Pattern '- **Estado:** assumida → A-17'` devolve 1 linha; a tabela da D-53 continua com 14 linhas de dados.
3. Cada interpretação acrescentada cita a fonte entre parênteses (conferir por amostragem: D-14, D-20, D-32, D-52).
4. Nenhuma outra linha do ficheiro mudou além das indicadas neste plano e no E-007 (comparar com a cópia anterior, se o gestor a guardou, ou rever o diff das secções D-12 a D-53).

## 7. Ordem

- Este plano e o E-007 não editam o mesmo texto; podem aplicar-se por qualquer ordem, mas o erro só fecha com os dois aplicados (o E-007 reescreve o cabeçalho e cria A-16 e A-17, a que a D-52 e a D-53 passam a ligar).
- O E-009 (D-33, D-42) e o E-012 (D-25, D-28) editam outras linhas das mesmas dúvidas; não há sobreposição de texto.
- Ordem sugerida para todos os planos E-006 a E-013: E-006, E-007, E-013, E-008, E-009, E-010, E-011, E-012.
