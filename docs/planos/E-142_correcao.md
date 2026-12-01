# Plano de correção — E-142 (regex com `\|` em células de tabela, erradas no texto em bruto)

Erro registado pelo validador em `docs/ERROS.md` (E-142, gravidade menor), na reverificação do E-140 e do E-141. Os documentos são do planeador, que aplica a correção (2026-11-30).

## 1. Confirmação

- `docs/PLANO.md` l. 41 tinha, no texto em bruto, `Grep 'name="(Programa\|Medida\|FonteFinanciamento)"'`. Corrido como está escrito em `dados\NT2017`, dá 0 coincidências (no ripgrep `\|` é uma barra literal); sem as `\` dá 10 (BA l. 64–66, DODES l. 82–84, DOREC l. 74–76, EC l. 106). Confirmado.
- `docs/leituras/L3_requisitos_2017.md` l. 286 tinha `(E\|I\|NA){1}`; o XSD (`NT2017n1_01_TiposDadosS3CP.xsd` l. 174) diz `<xs:pattern value="(E|I|NA){1}" />`. Lida em bruto, a expressão não é a do XSD. Confirmado.
- Observação do validador: a coluna "Resultado" da l. 41 não referia `NT2017n1_01_EC.XSD` l. 106 (`FonteFinanciamento`, tipo `ValoresParaFFinancNoFichEC`, que é `(RP|RG|UE|EMPR){1}` em `NT2017n1_01_TiposDadosS3CP.xsd` l. 146–151). A linha afirma o que a procura encontrou e omitia uma das 10 coincidências: trato-a como erro (resultado incompleto) e corrijo-a aqui.

## 2. Causa

Em Markdown (GFM) um `|` dentro de uma linha de tabela separa células mesmo dentro de código; o escape `\|` acerta a tabela apresentada, mas o texto em bruto fica com `\|`. Numa regex isso não é um erro evidente: é outra expressão válida (barra literal), que dá outro resultado sem aviso. A correção do E-141 escolheu o escape para tudo e deixou uma nota ("quem copiar … tem de tirar as `\`") em vez de tirar a regex da tabela.

**Porque é que a verificação do E-141 não o apanhou.** Verificou só a forma da tabela apresentada (número de `|` não escapados de cada linha igual ao do cabeçalho) e que a única diferença era o `\` acrescentado. Não correu o comando copiado do texto em bruto, nem comparou a expressão com a fonte (o XSD). A regra que passa a valer: um comando ou uma regex citada num documento verifica-se correndo-a tal como está no texto em bruto.

**A mesma causa noutros sítios.** Procura de código entre acentos graves com `\|` (`` `[^`]*\\\|[^`]*` ``) em `docs\`, e leitura de cada caso:

| Sítio | O que é | Decisão |
|---|---|---|
| `docs/PLANO.md` l. 41 e L3 l. 286 | Regex (o E-142) | Corrigidas (secção 3) |
| `docs/PLANO.md` l. 599 (T1.6) | Regex do nome do ficheiro, com 16 `\|` | Corrigida (secção 3): em bruto era outra regex |
| `docs/planos/E-067_correcao.md` l. 113 e l. 116 | Padrões de Grep da tabela de verificação | Corrigidos (secção 3) |
| `docs/planos/F4a_plano.md` l. 110 e `docs/planos/F2_plano.md` l. 313 | Código Python (`ESTADOS_DE_VALIDACAO \| {CORRIGIDO}`, `str \| None`) | Ficam: em Python `\|` não é código válido, logo não se lê como outra coisa; é o escape do E-141 |
| `docs/planos/E-115_correcao.md` l. 45 | Citação, entre aspas, de linhas de tabela | Fica: não é comando nem regex |
| `docs/planos/E-115_correcao.md` l. 102, `E-069_correcao.md` l. 15, `E-140_correcao.md` l. 39 | Regex fora de tabela em que `\|` quer mesmo dizer barra literal | Ficam: estão certas em bruto |
| `docs/DECISOES.md` l. 136 | Código Python numa tabela | Não é documento do planeador; mesmo caso do F4a l. 110 |

## 3. Linhas alteradas (o número de linhas de cada ficheiro não muda)

1. `docs/PLANO.md` l. 41, coluna "Como" e coluna "Resultado".
   - Antes: `` `Grep 'name="(Programa\|Medida\|FonteFinanciamento)"'` em `dados\NT2017` `` | `… DOREC l. 74–76 `StringNum3` (E-003)`
   - Depois: `` Três `Grep` em `dados\NT2017`, um por nome: `name="Programa"`, `name="Medida"` e `name="FonteFinanciamento"` (3, 3 e 4 linhas) `` | `` … DOREC l. 74–76 `StringNum3` (E-003); EC l. 106, só `FonteFinanciamento`, do tipo `ValoresParaFFinancNoFichEC` (`RP`, `RG`, `UE` ou `EMPR`; `NT2017n1_01_TiposDadosS3CP.xsd` l. 146–151) ``
2. `docs/leituras/L3_requisitos_2017.md` l. 286, coluna "Evidência".
   - Antes: ``… `ValoresParaTipoOrcamento` = `(E\|I\|NA){1}` ``
   - Depois: ``… `ValoresParaTipoOrcamento` só admite um valor, `E`, `I` ou `NA` (`NT2017n1_01_TiposDadosS3CP.xsd` l. 174: `xs:pattern` com as três alternativas e `{1}`) ``
3. `docs/PLANO.md` l. 599 (T1.6), coluna do conteúdo.
   - Antes: ``padrão `^(\d{9})(\d{4})(\d{3})([A-Z])(CPLC\|BA\|…\|DPPI)\.(xml\|XML)$` e forma …``
   - Depois: ``padrão do nome inteiro: 9 dígitos (NIF), 4 (ano), 3 (período), uma letra maiúscula (periodicidade), um dos 15 tipos (CPLC, BA, DDORC, DOREC, DODES, DTAS, BLC, DR, DAPL, DFC, EC, AI, AFT, PI, DPPI), um ponto e a extensão `xml` ou `XML` (a regex exata está em `app/rececao/nomes.py`, `PADRAO`), e forma …``
4. `docs/planos/E-067_correcao.md` l. 113 (linha 9 da tabela).
   - Antes: `` `test_l_teste_4_2_so_xsd\|test_teste_4_2_pelo_validador_completo` `` | `1 linha (l. 95)`
   - Depois: `` `test_l_teste_4_2_so_xsd` e `test_teste_4_2_pelo_validador_completo` (dois Grep) `` | `1 linha cada, a mesma (l. 95)`
5. `docs/planos/E-067_correcao.md` l. 116 (linha 12 da tabela).
   - Antes: `` `^(1[01]\|[1-9])\. ` `` | `11 (as restrições invioláveis, sem alteração)`
   - Depois: `` `^[1-9]\. ` e `^1[01]\. ` (dois Grep) `` | `11 no total (as restrições invioláveis, sem alteração)`
6. `docs/planos/E-140_correcao.md` l. 33 (o plano original, corrigido também).
   - Antes: `Nota: no texto em bruto as expressões ficam com \|; … tem de tirar as \.`
   - Depois: ``Nota (E-142): nas duas regex (`PLANO.md` l. 41 e L3 l. 286) o `\|` deixava a expressão errada no texto em bruto, que é como os agentes o leem; o `docs/planos/E-142_correcao.md` substituiu-as por formas sem `|`. As duas linhas acima ficam como registo do que se fez no E-141.``

## 4. Verificação (validador)

1. Os três padrões da l. 41 do `PLANO.md`, copiados do texto em bruto e passados ao Grep em `dados\NT2017`: `name="Programa"` → 3 (BA, DODES, DOREC), `name="Medida"` → 3 (os mesmos), `name="FonteFinanciamento"` → 4 (os mesmos e EC l. 106). As 10 linhas e os tipos conferem com a coluna "Resultado". (Corrido pelo planeador: 3, 3 e 4.)
2. `NT2017n1_01_TiposDadosS3CP.xsd` l. 174 é `<xs:pattern value="(E|I|NA){1}" />`, como diz a L3 l. 286; l. 146–151 definem `ValoresParaFFinancNoFichEC` com `(RP|RG|UE|EMPR){1}`.
3. `PLANO.md` l. 599: a descrição confere com `app/rececao/nomes.py` l. 11–14 (`PADRAO`).
4. `E-067_correcao.md` linhas 9 e 12, sobre o `CLAUDE.md` atual: cada um dos dois nomes de teste → 1 linha, a mesma (hoje l. 98; era a l. 95 quando o E-067 foi verificado, e o `CLAUDE.md` mudou desde então); `^[1-9]\. ` → 9 e `^1[01]\. ` → 2, 11 no total. (Corrido pelo planeador.)
5. Nenhuma tabela partida: para cada tabela (fora de blocos de código cercados) de `docs/planos/*.md`, `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/leituras/*.md`, cada linha tem o mesmo número de `|` não precedidos de `\` que o cabeçalho. (Corrido pelo planeador: 0 linhas fora do número.)
6. A procura `` `[^`]*\\\|[^`]*` `` em `docs\` só dá os sítios que a tabela da secção 2 deixa ficar (`E-140_correcao.md`, `E-115_correcao.md`, `F4a_plano.md`, `F2_plano.md`, `E-069_correcao.md`, `DECISOES.md`, `ERROS.md`) e este plano; já não dá `PLANO.md`, `L3_requisitos_2017.md` nem `E-067_correcao.md`.
7. Número de linhas igual ao de antes: `PLANO.md` 764, `L3_requisitos_2017.md` 1264, `E-067_correcao.md` 127, `E-140_correcao.md` 42 (`(Get-Content -Encoding utf8 <ficheiro>).Count`).

Não há testes de código a correr: só muda documentação.
