# E-080 a E-087 — Plano de correção: `docs/PLANO.md` e `docs/DUVIDAS.md` depois da integração do plano da Fase 2

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md` pelo validador (documentos, erros 3 a 10). Gravidade: E-080 "corrigir antes de fechar"; E-081 a E-087 menores.
> Executa: planeador (os ficheiros são do planeador; as correções **já foram aplicadas**, salvo o E-080, que não se confirma). Verifica: `validador`.
> Números de linha: os do `docs/PLANO.md` e do `docs/DUVIDAS.md` antes desta correção, como o validador os cita; as verificações procuram texto, não linhas.

## Resumo

| Erro | Confirmado? | Ficheiros e secções alterados |
|---|---|---|
| E-080 | **Não** no ficheiro atual (secção 1) | `PLANO.md` §8: só o parágrafo novo desta correção |
| E-081 | Sim | `PLANO.md` 2.10 (bloco "Perfil NT2017", fórmulas de coluna e frase final), T4.2; `DUVIDAS.md` D-58, P-40 e a sua linha na tabela |
| E-082 | Sim | `PLANO.md` 2.10 (DFC, "Linhas"; bloco NT2017, "Linhas"), T4.4 e "Pressupostos" da Fase 4; `DUVIDAS.md` A-35 (novo) |
| E-083 | Sim | `DUVIDAS.md` P-42 e D-60 |
| E-084 | Sim | `PLANO.md` 2.10 (título do bloco NT2017), 5.1 (nota inicial, "Ordem aprovada", "O que isto implica" ponto 2), nota da secção 6, Fase 4 ("Duas partes", "Paragens", "Respostas", "Pressupostos"), R-18; `DUVIDAS.md` P-31, P-38 (ponto 1 novo) e as suas linhas na tabela |
| E-085 | Sim, as três partes | `PLANO.md` 5.1 (prioridade 2; "Opção, fora da ordem aprovada"), T1.5 |
| E-086 | Sim | `PLANO.md` 5.1, ponto de partida 4; `DUVIDAS.md` P-30 e a sua linha na tabela |
| E-087 | Sim | `PLANO.md` 5.1, "Paragens para aprovação" |
| todos | — | Cabeçalhos do `PLANO.md` e do `DUVIDAS.md`, `PLANO.md` §8 (parágrafo novo), contagens (A-01 a A-35) e "Resumo" do `DUVIDAS.md` |

## 1. E-080 — §8 sem a integração do F2_plano

**Não se confirma no ficheiro atual.** O `docs/PLANO.md` §8 tem, a seguir à atualização das decisões da pessoa (l. 731), o parágrafo "**Atualização (2026-11-29, plano da Fase 2):**" (l. 733 antes desta correção), que regista a integração: "as dúvidas F2-D1 a F2-D6 são as D-59 a D-64; as perguntas F2-P1 a F2-P4 são as P-41 a P-44; os pressupostos F2-A1 a F2-A12 são os A-23 a A-34; entrou a P-45 …; as correções C-F2-1 a C-F2-9 estão aplicadas …; Os assumidos até resposta passam a ser as perguntas não respondidas até à P-45, os A-01 a A-34 e as DT-01 a DT-13". É o que o cabeçalho (l. 3) diz que foi feito ("secção 8").

O erro cita a l. 731, que é o parágrafo anterior (decisões da pessoa sobre a ordem e os prazos), e esse, de facto, não fala do F2_plano nem precisa. Não há histórico (não há git) para saber se o parágrafo da l. 733 foi escrito antes ou depois da leitura do validador. Explicações possíveis: o validador leu uma versão anterior à integração completa, ou leu só até à l. 731. Nenhuma alteração para este erro; o §8 ganhou só o parágrafo desta correção (secção 10).

**Verificação:** `Select-String -LiteralPath docs\PLANO.md -Pattern '^\*\*Atualização \(2026-11-29, plano da Fase 2\):\*\*'` → 1 linha, no §8 (a 5.1, "O que isto implica", ponto 4, tem uma atualização com o mesmo título a meio de uma linha, que este padrão não apanha); esse parágrafo contém `D-59 a D-64`, `P-41 a P-44`, `P-45`, `A-23 a A-34`.

## 2. E-081 — o [H] do DTAS do NT2017 tem o estatuto do [E]

**Confirmado.** Fontes: o layout de 2017 escreve "[H]=[F]+[G]" (requisitos 2017 p. 23, transcrito em L3 2.5, tabela das colunas: "[H] | Total dívida por natureza da despesa — SOMA | [H]=[F]+[G]"); as regras de 2017 só conferem [F] (DTAS-001, "[A] e [C] … coincidente com … [F]") e [G] (DTAS-002, "[B] … coincidente com … [G]") (RV p. 13; catálogo `app/normas/nt2017/regras.yaml`, resumos de DTAS-001 e 002); a L3 D8 pergunta "[E], [F], [G] e [H] são calculados ou editáveis?". O [H] é `TotalDividaPorNaturezaDespesa` no `Registo` (XSD de trabalho do NT2017, `NT2017n1_01_DTAS.xsd` l. 101). O PLANO 2.10 (l. 358), a T4.2 (l. 645), a D-58 e a P-40 levavam à pergunta só o [E] e davam [H] como calculado.

**Causa.** Ao escrever a D-58, o planeador separou "fórmula escrita no layout" de "fórmula verificada por regra" só para o [E] (onde a L3 D8 o dizia com mais ênfase) e tratou [F], [G] e [H] em bloco, como "as fórmulas do layout". O [F] e o [G] têm regra; o [H] não.

**Mesma causa noutros sítios.** Procura de `[H]` no `PLANO.md` e no `DUVIDAS.md`: além dos sítios do erro, a frase final do 2.10 ("O que é interpretação da norma …: … o [E] do DTAS") e a linha da P-40 na tabela de perguntas. As referências ao [H] do NT2026 ([H] = [C]) não são afetadas: é outra coluna, com regra (DTAS-002 de 2026). No DTAS do NT2017 não há outras colunas na mesma situação: [C] é etiqueta do grupo (A-24) e [A], [B], [1] a [4], [D] são editáveis.

**Facto novo (contagem do planeador, 2026-11-29, só de leitura, sem valores):** nos 200 registos dos 10 DTAS de `tests/fixtures_reais/2026_plana/`, [H] = [F] + [G] em todos. É compatível com as duas leituras e não as distingue (como os zeros do [E]).

**Correção (aplicada), como pergunta e não como decisão:**

- `PLANO.md` 2.10, bloco "Perfil NT2017", linha "Fórmulas de coluna", DTAS: "[F] e [G] são verificadas pelas DTAS-001 e 002 (RV p. 13); [E] e [H] não são verificadas por nenhuma regra de 2017, e a L3 (D8) deixou [E] a [H] em aberto: se [E] e [H] se calculam ou se editam é a P-40, ponto 2 (D-58; E-081)".
- `PLANO.md` 2.10, frase final: "as colunas [E] e [H] do DTAS no NT2017 (P-40, D-58)".
- `PLANO.md` T4.2 (E6a): "[F] e [G] calculadas pelas fórmulas do layout (verificadas pelas DTAS-001 e 002); [E] = [2]+[3]+[4]−[D] e [H] = [F]+[G] calculadas pelas fórmulas do layout (PRESSUPOSTO P-40, ponto 2; E-081)".
- `DUVIDAS.md` D-58: título com [E] e [H]; ponto novo "DTAS, [H] total" com as fontes acima e a contagem; interpretações (a) calcula-se, (b) edita-se, para cada uma das duas colunas; PRESSUPOSTO (a) nas duas, como estava para o [E]; origem com o E-081.
- `DUVIDAS.md` P-40: título; ponto (2) pergunta pelo [E] e pelo [H], podendo a resposta ser diferente para as duas; "Porquê" (2) com as duas fórmulas; PRESSUPOSTO (2) "[E] e [H] calculam-se pelas fórmulas do layout"; linha da tabela de perguntas com "[E] e [H]".

O pressuposto do [H] é o mesmo que o plano já usava (calculado): a T4.2 não muda de comportamento, só deixa de o dar como facto.

**Verificação:**

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'se [E] e [H] se calculam ou se editam é a P-40, ponto 2').Count   # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern '[H] = [F]+[G] calculadas pelas fórmulas do layout (PRESSUPOSTO P-40, ponto 2').Count   # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'Se [E] se calcula ou se edita').Count   # 0
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'DTAS, [H] total').Count               # 1 (D-58)
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '(2) [E] e [H] calculam-se pelas fórmulas do layout').Count   # 1 (P-40)
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '`Total` de cada linha do DDORC e [E] e [H] do DTAS').Count   # 1 (tabela)
```

## 3. E-082 — DFC: `DFC31` e `DFC34` aparecem duas vezes no layout

**Confirmado.** O layout de 2017 (p. 30, transcrito em L3 2.5, "Fecho" e "Conciliação") tem "Caixa e seus equivalentes no início do período" e "… no fim do período" no fecho do quadro principal e de novo na conciliação; a tabela do perfil tem um só código para cada (`NT2017n1_RubricasDFC_2019.xml`, `DFC31` l. 633, `DFC34` l. 648). "43, na ordem do layout de 2017" fica ambíguo para estas duas.

**Mesma causa noutro sítio.** O layout de 2026 tem a mesma repetição (L1 2.5, DFC, "Linhas repetidas"; `NT2026n1_RubricasDFC_aPartirDe2027.xml`, `DFC31` l. 619, `DFC34` l. 634): a linha "Linhas" do DFC do 2.10 ("41 rubricas no NT2026 (43 no NT2017), na ordem do layout") e a T4.4 ("Nos dois: ordem do layout") têm a mesma ambiguidade.

**É matéria contabilística?** Não, na parte que fica por decidir. Que cada uma seja um só valor não se escolhe: a tabela tem um só código por designação, a T4.4 e a D-18 já gravam a rubrica nos dois blocos do XML, e nos 9 DFC reais os valores de `DFC31` a `DFC36`, `DFC42` e `DFC43` são iguais nos dois blocos (contagem do planeador, 2026-11-29, só de leitura: 72 pares, nenhuma diferença). O que fica por decidir é onde o formulário mostra e edita esse valor: escolha de apresentação, que vai à pessoa como pressuposto para aceitação.

**Correção (aplicada):**

- `DUVIDAS.md`, pressuposto novo **A-35**: as duas linhas aparecem nas duas posições do layout, como um só campo, editável na posição da conciliação (onde a tabela as põe nas fórmulas de `DFCX07` e `DFCX10`) e só de leitura, com o mesmo valor, na do fecho; grava-se nos dois blocos; 45 posições para 43 rubricas no NT2017, 43 para 41 no NT2026. Se for recusado, a T4.4 fica com esta questão como pergunta.
- `PLANO.md` 2.10, bloco "Perfil NT2017", "Linhas", DFC: "43 rubricas … em 45 posições. A ordem destas duas é o PRESSUPOSTO A-35 (E-082)".
- `PLANO.md` 2.10, DFC, "Linhas" (comum): a repetição, a contagem do NT2026 e o A-35.
- `PLANO.md` T4.4: "ordem do layout, com `DFC31` e `DFC34` nas duas posições … (A-35)", e na verificação "o formulário mostra `DFC31` e `DFC34` nas duas posições do layout (45 posições no NT2017, 43 no NT2026), só editáveis na da conciliação (A-35)"; "Pressupostos" da Fase 4 com o A-35.

**Verificação:**

```powershell
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| A-35 \|').Count                               # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern '43 rubricas em 45 posições').Count     # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern '41 rubricas em 43 posições').Count     # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'só editáveis na da conciliação (A-35)').Count   # 1 (T4.4)
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern '| 43, na ordem do layout de 2017;').Count   # 0
```

## 4. E-083 — P-42: "em vigor para 2026"

**Confirmado.** A P-42 abria com "A tabela de rubricas do DAPL em vigor para 2026 tem 18 rubricas". Que a `_2019` seja a aplicável a 2026 é inferência do plano: a L5 2.8 intitula a tabela das versões "Inferência por leitura, a confirmar em L3/L4" e dá como fundamento, para o DAPL, "igual a `_Desde2019`"; a própria D-60 tem a interpretação (b), "o S3CP usa para 2026 outra versão da tabela (a base, com 16)".

**Causa.** Ao redigir a pergunta em linguagem para a pessoa, o planeador trocou "a tabela do perfil" (escolha do plano) por "em vigor" (afirmação sobre a norma).

**Mesma causa noutros sítios.** Procura de "em vigor" no `PLANO.md`, no `DUVIDAS.md` e no `F2_plano.md`: nenhuma outra ocorrência. A D-60 dizia "A tabela do perfil" sem dizer que a escolha é do plano: acrescentado.

**Correção (aplicada):** P-42, "Pergunta": as normas de 2017 trazem duas versões (base, 16; 2019, 18); nenhuma fonte diz qual vale para 2026; o plano usa a de 2019 (escolha do plano, não facto da norma); com ela, a DAPL-002 pede as 18. "Porquê": a escolha é inferência por leitura (L5 2.8), e a D-60 admite a tabela base. D-60, "Lado A": "(escolhida pelo plano por inferência, L5 2.8: nenhuma fonte diz que versão vale para 2026; E-083)". O pressuposto da P-42 não muda.

**Verificação:**

```powershell
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'em vigor para 2026').Count            # 0
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'escolha do plano, não facto da norma').Count   # 1 (P-42)
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'escolhida pelo plano por inferência, L5 2.8').Count   # 1 (D-60)
```

## 5. E-084 — a divisão da Fase 4 (E6b depois de E5) é leitura do planeador

**Confirmado.** A decisão da pessoa (P-31, "Resposta"): "a correção por formulário (Fase 4: DTAS, DDORC e DFC) entra no caminho prioritário, antes do NT2026 (E4) e do conversor (E5)". Não distingue perfis. O PLANO 5.1 (l. 489: "A alteração está aplicada abaixo: a Fase 4 divide-se em E6a … e E6b (parte NT2026, depois de E5)") e a P-31 ("Estado", l. 1021) apresentavam a divisão como aplicação da decisão; a lista do que "é proposta do planeador" (5.1, l. 489; P-31) não a incluía, e nenhuma pergunta a levava à pessoa. Outros sítios com a mesma apresentação: 2.10, título do bloco NT2017 ("a Fase 4 entra no caminho NT2017"); 5.1, "Ordem aprovada" ("A decisão da pessoa fixa que E6a vem antes de E4 e de E5"); Fase 4, "Duas partes (decisão da pessoa …)" e "Respostas da pessoa" ("a Fase 4 entra no caminho NT2017"); R-18; tabela de perguntas, linha da P-31.

**Causa.** O planeador leu a decisão com o fim que a pessoa lhe deu (servir 012) e escreveu a leitura como se fosse a decisão.

**Correção (aplicada):** a divisão marca-se como leitura do planeador e vai à **P-38, que ganha um ponto 1** (a P-38 já tinha como premissa as duas partes). A P-38 passa a "Fase 4 em duas partes e com duas paragens": (1) confirma a leitura (formulários dos dados de 2026 no caminho prioritário; a parte NT2026 depois do conversor) ou quer a Fase 4 inteira antes de E4 e de E5?; (2) as duas paragens (o que já perguntava). "Porquê" (1): a decisão não distingue perfis; a razão do plano para pôr a E6b depois de E5 (regras do NT2026 vêm de E4; o teste de ponta a ponta do DTAS de 2027 usa um DTAS convertido, T4.2); com a outra leitura, muda a janela de janeiro (R-18). PRESSUPOSTO (1): a leitura do plano. No `PLANO.md`: 5.1, nota inicial (parágrafo "A divisão é leitura do planeador, não está na decisão (E-084)" e a divisão na lista do que é proposta ou leitura), "Ordem aprovada", "O que isto implica" ponto 2; 2.10, título do bloco NT2017; nota da secção 6; Fase 4 ("Duas partes", "Paragens" e "Respostas" com o texto literal da decisão; "Pressupostos"); R-18; §8, parágrafo das decisões da pessoa (l. 731), com o texto literal da decisão e a marca da leitura. No `DUVIDAS.md`: P-31 ("Estado"), linhas da P-31 e da P-38 na tabela, nota das origens; cabeçalho (l. 3), com o texto literal da decisão e a marca da leitura. As referências às paragens da Fase 4 passam a "P-38, ponto 2".

**Verificação:**

```powershell
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'A divisão é leitura do planeador, não está na decisão (E-084)').Count   # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'a Fase 4 entra no caminho NT2017').Count   # 0
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'Duas partes (decisão da pessoa').Count     # 0
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'P-38, ponto 1').Count                      # >= 6
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'Fase 4 em duas partes e com duas paragens').Count   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'com a Fase 4 no caminho NT2017').Count   # 0
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'Fase 4 entra no caminho NT2017').Count   # 0
```

## 6. E-085 — restos desatualizados no `PLANO.md`

**Confirmado, nas três partes.**

- (a) 5.1, "Opção, fora da ordem aprovada" (l. 550): "E4 a E6 atrasam nesse tempo". Escrito para a ordem original (E2 → E3 → E4 → E5 → E6); hoje há E6a e E6b, e a antecipação cairia depois de E6a (o próprio parágrafo o diz). Procura de `E6` sem `a` ou `b` no `PLANO.md` e no `DUVIDAS.md`: só esta.
- (b) T1.5 (l. 587): "só `perfis.py` l. 52, 169 e 182". Hoje `app/normas/perfis.py` tem `dia_prazo` nas l. 52, 170 e 184 (procura de 2026-11-29). Nos `.py` de `app/`, `tests/` e `scripts/` não há outras ocorrências de `prazo` além de `tests/test_perfis.py` l. 79; a palavra aparece também nos resumos e descrições de regras do `app/normas/nt2017/regras.yaml` (catálogo da Fase 2), que não calculam nada. A afirmação "nenhum código calcula ainda uma data de prazo" mantém-se verdadeira.
- (c) 5.1, prioridade 2 (l. 545): "DOREC-001 a 005 e DODES-001 a 008 (nos períodos 001 a 012)". O F2_plano 6.3, ponto 4, só restringe DOREC-005, DODES-007 e DODES-008 a `001`–`012`; o catálogo (`app/normas/nt2017/regras.yaml`) tem `periodos` só nessas três, entre as DOREC-001 a 005 e DODES-001 a 008.

**Causa.** (a) e (c): texto da 5.1 que não foi revisto ao aplicar a ordem aprovada e o F2_plano. (b): o `perfis.py` mudou na Fase 2 (as linhas andaram) depois de a T1.5 citar os números.

**Correção (aplicada):** (a) "as etapas que vêm a seguir (na ordem aprovada, E3, E4, E5 e E6b) atrasam nesse tempo (E-085)"; (b) "procura de `dia_prazo` e `prazo` nos `.py` de `app/`, `tests/` e `scripts/`, revista em 2026-11-29 (E-085): só `perfis.py` l. 52, 170 e 184 e `tests/test_perfis.py` l. 79; a palavra "prazo" também aparece no texto de regras do catálogo …, que não calcula nada"; (c) "(a DOREC-005, a DODES-007 e a DODES-008 só nos períodos 001 a 012: a parte do período 14 é prioridade 3; F2_plano 6.3, ponto 4; E-085)".

Nota: o criador está a mexer em `app/` (E-074 a E-076). Se o `perfis.py` mudar outra vez, os números de linha da T1.5 voltam a andar; a afirmação que importa ("só o `perfis.py` guarda `dia_prazo`; nenhum código calcula uma data de prazo") confere-se pela procura, não pelos números.

**Verificação:**

```powershell
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'E4 a E6 atrasam').Count                     # 0
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'l. 52, 169 e 182').Count                   # 0
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'DODES-001 a 008 (nos períodos 001 a 012)').Count   # 0
Get-ChildItem -Recurse -File -Filter *.py app,tests,scripts | Select-String -CaseSensitive -Pattern 'dia_prazo|prazo' | ForEach-Object { "$($_.Path):$($_.LineNumber)" }   # só perfis.py (52, 170, 184) e test_perfis.py (79)
```

(Com `-CaseSensitive`: sem ele, a procura apanha também os nomes de elementos do DTAS `…CurtoPrazo` e `…MedioLongoPrazo` nos construtores, nas regras e nos testes, que não são cálculo de prazo.)

## 7. E-086 — P-30: a subpergunta ficou sem resposta

**Confirmado.** A P-30 perguntava "Em que dias a equipa costuma receber os ficheiros do SAP e preparar o reporte? Estas datas servem?". A resposta registada (2026-11-29) só responde à segunda parte ("as datas servem: 14/12/2026 para 011 e 11/01/2027 para 012 …"), e o "Estado" dava a pergunta como respondida sem dizer que a primeira parte ficava em aberto.

**Causa.** O planeador registou a resposta à decisão (as datas) e não conferiu as subperguntas uma a uma.

**Mesma causa noutros sítios.** Revistas as outras perguntas respondidas em 2026-11-29 com mais de uma subpergunta: P-31 (a segunda parte, "se o tempo não chegar … ceda a Fase 5", já está tratada no "Estado": passa à P-39), P-35 (a segunda parte, "Sabem como o S3CP tratou, em anos anteriores, um dia 20 ao fim de semana?", fica sem objeto com a resposta (b), que fixa a regra; não se marca em aberto), P-29 e P-18 (uma só pergunta). Só a P-30 tem uma subpergunta com objeto e sem resposta.

**Correção (aplicada), sem pressuposto novo:** P-30, "Estado": respondida quanto às datas; a subpergunta fica em aberto (E-086); não bloqueia nenhuma tarefa (as datas confirmadas bastam; a resposta diz a margem real); até lá, só os indícios do "Porquê". Linha da P-30 na tabela, cabeçalho e "Resumo" do `DUVIDAS.md` ("a P-30 só quanto às datas"), `PLANO.md` 5.1 ponto de partida 4 e cabeçalho do `PLANO.md`.

**Verificação:**

```powershell
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'não teve resposta e fica em aberto (E-086)').Count   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'a subpergunta sobre os dias em que a equipa recebe os ficheiros do SAP e prepara o reporte fica em aberto').Count   # 1 (tabela)
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'ficou sem resposta e está em aberto (E-086)').Count   # 1
```

## 8. E-087 — paragens sem a E7

**Confirmado.** O `PLANO.md` 5.1, "Paragens para aprovação" (l. 519), enumerava E1 a E6b. O MEGA_PROMPT §9 (l. 269): "No fim de cada fase: corre os testes, atualiza a documentação, mostra-me o que ficou feito e **pára à espera de aprovação**." A E7 tem a Fase 6 e a Fase 7, e ainda a prioridade 3 da Fase 2 (NT2017), que vem depois da paragem de E2.

**Correção (aplicada):** "E7, com uma paragem no fim da Fase 6 e outra no fim da Fase 7, cada uma com o seu critério (… MEGA_PROMPT §9; E-087); as regras da prioridade 3, que completam a Fase 2 no NT2017 e se fazem em E7, depois da paragem de E2, mostram-se na primeira dessas paragens que vier depois de feitas." Esta última parte não é escolha nova: aplica a mesma regra do §9 ("mostra-me o que ficou feito") a trabalho que fica fora da paragem de E2.

**Verificação:** `(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'E7, com uma paragem no fim da Fase 6 e outra no fim da Fase 7').Count` → 1.

## 9. A afirmação "a pessoa mandou arrancar a Fase 2"

Não é erro registado, mas o pedido de correção pede que fique citada a origem. É verdadeira: instrução da pessoa transmitida ao gestor em 2026-11-29, "Arranca a Fase 2 no perfil NT2017, conforme o plano revisto". Mantém-se, com a citação, no `PLANO.md` 5.1 ("Conflito de capacidade", ponto 1; a linha E2 da tabela remete para lá), na P-39, ponto 4, e no F2_plano, secção 2 (E-078).

**Verificação:** `(Select-String -LiteralPath docs\PLANO.md,docs\DUVIDAS.md,docs\planos\F2_plano.md -SimpleMatch -Pattern 'Arranca a Fase 2 no perfil NT2017, conforme o plano revisto').Count` → 3.

## 10. Cabeçalhos, §8 e contagens

- `PLANO.md`: cabeçalho (l. 3) com a lista desta atualização; l. 4 com "A-01 a A-35" e a subpergunta da P-30; §8, parágrafo novo "**Atualização (2026-11-29, correções E-078 a E-087):**", que termina "Os assumidos até resposta passam a ser as perguntas não respondidas até à P-45 (com a subpergunta da P-30), os A-01 a A-35 e as DT-01 a DT-13".
- `DUVIDAS.md`: cabeçalho (l. 3 e l. 5); "Resumo" (35 pressupostos, A-01 a A-35; a P-30 só quanto às datas); introdução das perguntas e título da lista ("A-01 a A-35"); nota das origens (ponto 1 da P-38, [H] da P-40). Não há dúvidas novas: a tabela do "Resumo" (43 abertas, 18 assumidas, 3 respondidas, 64) não muda.

**Verificação:**

```powershell
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'Atualização (2026-11-29, correções E-078 a E-087):').Count   # 1
Select-String -LiteralPath docs\PLANO.md,docs\DUVIDAS.md -SimpleMatch -Pattern 'A-01 a A-34' | ForEach-Object { "$($_.Filename):$($_.LineNumber)" }   # só PLANO.md, no parágrafo histórico "Atualização (2026-11-29, plano da Fase 2)" do §8
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'pressupostos para aceitação: 35 (A-01 a A-35)').Count   # 1
```

## 11. O que não se conseguiu confirmar nesta correção

- As páginas 23 e 30 dos requisitos de 2017 não se voltaram a ler no PDF: o leitor de PDF não está disponível neste posto (falta o `pdftoppm`, e o `.venv` não tem biblioteca de PDF). As fórmulas do DTAS e as linhas do DFC citam-se pela transcrição da L3 2.5, a mesma que o validador usou, e conferem com os XSD de trabalho e as tabelas do perfil.
- O E-080: sem histórico, não se sabe se o parágrafo do §8 foi escrito antes ou depois da leitura do validador (secção 1).
