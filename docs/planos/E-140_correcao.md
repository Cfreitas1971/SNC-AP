# Plano de correção — E-140 e E-141 (contagem de linhas do `DECISOES.md` no E-138; barras não escapadas em células de tabela)

Erros comunicados pelo gestor em 2026-11-30 (E-140 e E-141, gravidade menor). Os dois estão em documentos do planeador, que aplica a correção. No momento da correção, nenhum dos dois estava ainda no `docs/ERROS.md` (procura `E-14[01]` sem coincidências); o registo é do gestor.

## 1. E-140: o `DECISOES.md` tem 171 linhas, não 172

**Confirmação.** `(Get-Content -Encoding utf8 docs\DECISOES.md).Count` dá 171. O plano do E-138 dizia 172 em dois sítios (secção 1 e secção 5, ponto 4).

**Causa.** A contagem anterior contou também o pedaço vazio que fica depois do último LF (o ficheiro termina com fim de linha), em vez de contar linhas. A correção do E-138 só acrescenta pontos, não linhas: o ficheiro tinha e continua a ter 171. Não há outras contagens de linhas do `DECISOES.md` nos documentos do planeador (procura `17[12] linhas` em `docs\`: só as duas linhas abaixo).

**Linhas alteradas em `docs/planos/E-138_correcao.md`:**

- l. 7, antes: ``… sobre o `docs/DECISOES.md` atual (172 linhas).``
- l. 7, depois: ``… sobre o `docs/DECISOES.md` atual (171 linhas, contadas com `(Get-Content -Encoding utf8 docs\DECISOES.md).Count`; E-140).``
- l. 52, antes: ``4. O ficheiro continua com 172 linhas e as linhas fora de 130 a 141 não mudaram; …``
- l. 52, depois: ``4. O ficheiro continua com 171 linhas (`(Get-Content -Encoding utf8 docs\DECISOES.md).Count`) e as linhas fora de 130 a 141 não mudaram; …``

## 2. E-141: barras `|` não escapadas dentro de células de tabela

**Confirmação.** No `docs/planos/F4a_plano.md`, l. 110 (F4a-T7, tabela da secção 4.2), o código `ESTADOS_REVALIDAVEIS = ESTADOS_DE_VALIDACAO | {CORRIGIDO}` tem um `|` sem `\`: a linha tem 5 separadores para 4 no cabeçalho e a célula parte-se em duas. No `DECISOES.md` (l. 136) a mesma expressão está com `\|`.

**Causa.** Em Markdown (GFM), um `|` dentro de uma linha de tabela separa células mesmo dentro de código entre acentos graves; tem de se escrever `\|`. O planeador escreveu as expressões com `|` (operador de conjuntos, alternativa de regex, citação de uma linha de tabela) sem as escapar.

**Procura da mesma causa.** Para cada linha de tabela (fora de blocos de código cercados), contou-se o número de `|` não precedidos de `\` e comparou-se com o da linha de cabeçalho da mesma tabela. Feita em `docs/planos/F4a_plano.md` e em todos os `docs/planos/E-12*_correcao.md` e `E-13*_correcao.md` (E-122, E-124, E-130, E-131, E-135, E-138), como pedido, e alargada a todos os `docs/planos/*.md`, ao `docs/PLANO.md`, ao `docs/DUVIDAS.md` e a `docs/leituras/*.md` (todos do planeador). Resultado: 4 linhas, uma por ficheiro; nos planos de correção E-12* e E-13* não há nenhuma. A l. 276 do `F4a_plano.md` tem a mesma expressão com `|`, mas está num bloco de código Python (não é tabela) e fica como está.

**Linhas alteradas** (só se acrescenta `\` antes de cada `|` interior; nenhum outro carácter muda):

- `docs/planos/F4a_plano.md` l. 110: `ESTADOS_DE_VALIDACAO | {CORRIGIDO}` passa a `ESTADOS_DE_VALIDACAO \| {CORRIGIDO}` (1 barra).
- `docs/planos/E-115_correcao.md` l. 45 (tabela das alterações, linha do `F2_plano.md`): `"… | A-18 |"` passa a `"… \| A-18 \|"` e `"… | A-18 (sem objeto: as 261 transcritas no lote 2a, I-36; E-115) |"` passa a `"… \| A-18 (sem objeto: as 261 transcritas no lote 2a, I-36; E-115) \|"` (4 barras).
- `docs/PLANO.md` l. 41 (tabela das verificações da Fase 0): `Grep 'name="(Programa|Medida|FonteFinanciamento)"'` passa a `Grep 'name="(Programa\|Medida\|FonteFinanciamento)"'` (2 barras).
- `docs/leituras/L3_requisitos_2017.md` l. 286 (`TipoOrcamento`): `(E|I|NA){1}` passa a `(E\|I\|NA){1}` (2 barras).

Nota (E-142): nas duas regex (`PLANO.md` l. 41 e L3 l. 286) o `\|` deixava a expressão errada no texto em bruto, que é como os agentes o leem; o `docs/planos/E-142_correcao.md` substituiu-as por formas sem `|`. As duas linhas acima ficam como registo do que se fez no E-141.

## 3. Verificação (validador)

1. `(Get-Content -Encoding utf8 docs\DECISOES.md).Count` dá 171; a procura `17[12] linhas` em `docs\planos\E-138_correcao.md` dá 2 coincidências, ambas `171 linhas` (l. 7 e l. 52).
2. A mesma procura da secção 2 (por cada tabela, número de `|` não escapados de cada linha igual ao do cabeçalho; ignorar blocos de código cercados), sobre `docs/planos/*.md`, `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/leituras/*.md`, não dá nenhuma linha.
3. `ESTADOS_DE_VALIDACAO \\\| \{CORRIGIDO\}` (regex) dá 1 coincidência no `F4a_plano.md` (l. 110) e `ESTADOS_DE_VALIDACAO \| \{CORRIGIDO\}` sem barra invertida antes do `|` só a l. 276 (bloco de código).
4. Nas quatro linhas da secção 2, a única diferença face à versão anterior é o `\` acrescentado (o número de linhas de cada ficheiro não muda).

Não há testes de código a correr: só muda documentação.
