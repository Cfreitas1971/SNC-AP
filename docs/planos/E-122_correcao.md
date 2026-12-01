# E-122 — Plano de correção: o nome do elemento do [H] do DTAS do NT2017 na D-58

> Planeador, 2026-11-30. Erro registado em `docs/ERROS.md` (l. 134), relatado pelo planeador ao escrever o `docs/planos/F4a_plano.md`. Gravidade: menor.
> Executa: o planeador (documento seu: `docs/DUVIDAS.md`), **já aplicado** (secção 4). Nada para o criador. Verifica: `validador` (secção 6).
> Fontes lidas: `dados\NT2017\NT2017n1_01_DTAS.xsd` (inteiro, só leitura); `app/normas/nt2017/xsd_trabalho/NT2017n1_01_DTAS.xsd` e `dados\NT2026\NT2026n1_01_DTAS.XSD` (procura dos nomes, só leitura); `docs/DUVIDAS.md` (l. 1–8, 651–662, 810, 1169–1175); `docs/PLANO.md` (l. 298–365, 648–651); `docs/planos/F4a_plano.md` (l. 150–211); `docs/planos/F2_plano.md` (l. 433–434); `docs/planos/E-080_correcao.md` (l. 29–47).
> Valores reais: este ficheiro não tem nenhum.

## 1. Confirmação

**Confirmado, como imprecisão (não como nome errado).** O XSD de 2017 do DTAS dá ao [H] (layout 5 de 2017, "[H]=[F]+[G]") dois nomes, conforme o bloco:

| Bloco | Elemento | Original `dados\NT2017\NT2017n1_01_DTAS.xsd` | Cópia de trabalho `app/normas/nt2017/xsd_trabalho/NT2017n1_01_DTAS.xsd` |
|---|---|---|---|
| `Resumo/ResumoMacroRubrica` | `TotalGeralDividaPorNaturezaDespesa` | l. 51 | l. 52 |
| `Resumo/ResumoRubricaAgregadora` | `TotalGeralDividaPorNaturezaDespesa` | l. 73 | l. 74 |
| `Registos/Registo` | `TotalDividaPorNaturezaDespesa` | l. 100 | l. 101 |

(A cópia de trabalho tem uma linha a mais antes do `Resumo`: E-101.) As outras colunas têm, no resumo, o nome do registo com o prefixo `Total` (`DividaVincendaCurtoPrazo` → `TotalDividaVincendaCurtoPrazo`, l. 90 e 41, …) ou o mesmo nome quando o do registo já começa por `Total` ([F] e [G]: `TotalDividaPorNaturezaDespesaCurtoPrazo` e `…MedioLongoPrazo`, l. 98–99 e 49–50, 71–72). O [H] é a única coluna cujo nome no resumo não se deduz do do registo por nenhuma das duas regras.

O NT2026 tem a mesma diferença (original `dados\NT2026\NT2026n1_01_DTAS.XSD`: `TotalGeralDividaPorNaturezaDespesa` nas l. 56 e 83, resumos; `TotalDividaPorNaturezaDespesa` na l. 115, `Registo`), aí na coluna [I].

`docs/DUVIDAS.md` D-58, l. 656 (antes da correção): "**DTAS, [H] total (`TotalDividaPorNaturezaDespesa`; E-081):**". O nome é o do `Registo`, mas a frase não diz de que bloco é; como o formulário recalcula também os resumos (`PLANO.md` 2.10, linha "Resumos e agregadoras"), lida sem o XSD a frase leva a usar `TotalDividaPorNaturezaDespesa` também em `ResumoMacroRubrica` e `ResumoRubricaAgregadora`, onde o XSD o recusa.

## 2. Causa

Na correção E-081 (`docs/planos/E-080_correcao.md` l. 31) o nome foi tirado do `Registo` e lá está qualificado ("O [H] é `TotalDividaPorNaturezaDespesa` no `Registo` (… l. 101)"). Ao passar para a D-58 (mesmo plano, l. 44, "ponto novo 'DTAS, [H] total'"), a qualificação "no `Registo`" caiu, e nunca se viu o nome nos resumos, porque a D-58 trata de se o [H] se calcula ou se edita, não do XML. A diferença só apareceu ao escrever o `formularios.yaml` de exemplo do `F4a_plano.md` (5.2), que precisa dos dois nomes.

## 3. Mesma causa noutros sítios (procura feita)

Procura de `TotalDividaPorNaturezaDespesa\b|TotalGeralDividaPorNaturezaDespesa` em todo o projeto, fora de `dados/`, e leitura das passagens pedidas:

| Sítio | Texto | Resultado |
|---|---|---|
| `docs/DUVIDAS.md` l. 656 (D-58) | "`TotalDividaPorNaturezaDespesa`" sem bloco | **Imprecisa: corrige-se** |
| `docs/DUVIDAS.md` P-40 (l. 1169–1175) e a sua linha na tabela (l. 810) | não nomeiam elementos ("o total da dívida [H]") | Certa; não muda |
| `docs/PLANO.md` l. 312–314 (2.10, DTAS NT2026) | tabela com a coluna "Elemento (`Registo`)"; [I] = `TotalDividaPorNaturezaDespesa` | Certa (o bloco está na cabeça da coluna); não muda. A l. 317 ("Resumos … recalculados (`Total…`)") não dá nomes |
| `docs/PLANO.md` l. 357–358 (2.10, bloco "Perfil NT2017", DTAS) | cita "`Registo` l. 86–100" do original, sem nomes | Certa; não muda |
| `docs/PLANO.md` Fase 4 (l. 649–666, T4.1 a T4.4) | não nomeia elementos do DTAS | Não muda |
| `docs/planos/F4a_plano.md` l. 171 (`formularios.yaml` de exemplo, 5.2) | `registo: TotalDividaPorNaturezaDespesa, resumo: TotalGeralDividaPorNaturezaDespesa` | Certa (bate com o XSD, l. 100 e 51/73 do original); não muda |
| `docs/planos/F4a_plano.md` l. 208 | "no resumo, o [H] chama-se `TotalGeralDividaPorNaturezaDespesa`; no registo, `TotalDividaPorNaturezaDespesa`" | Certa; não muda |
| `docs/planos/F4a_plano.md` l. 166–170 e restantes colunas | [A] a [G]: `registo`/`resumo` conferidos com o original l. 41–50 e 90–99 | Certos; não mudam |
| `docs/planos/F2_plano.md` l. 433–434 (DTAS-001 e 002) | só [F] e [G] (`…CurtoPrazo`, `…MedioLongoPrazo`), iguais no registo e nos resumos | Certa; não muda |
| `docs/planos/E-080_correcao.md` l. 31 | "`TotalDividaPorNaturezaDespesa` no `Registo` (… l. 101)" | Certa (qualificada; l. 101 é a da cópia de trabalho); é registo, não muda |
| `docs/leituras/` | nenhuma ocorrência | — |
| `tests/construtores.py` l. 103 e 110; `tests/fixtures/sinteticos/5034501892026001MDTAS.xml` l. 25, 41, 60 | registo `TotalDividaPorNaturezaDespesa`, resumos `TotalGeralDividaPorNaturezaDespesa` | Certos (só lidos; não são do planeador e estão a ser trabalhados pelo criador) |

Conclusão: a imprecisão só existe na D-58.

## 4. O que o planeador mudou (já aplicado)

Só `docs/DUVIDAS.md`. Nenhuma linha nova (as alterações são dentro de linhas existentes); a numeração de dúvidas, perguntas e pressupostos não muda; nenhuma pergunta passa a respondida; o PRESSUPOSTO da D-58 e da P-40 não muda.

| Ficheiro e linha | Antes | Depois |
|---|---|---|
| `DUVIDAS.md` l. 656 (D-58, ponto "DTAS, [H] total") | "(`TotalDividaPorNaturezaDespesa`; E-081)" | "(`TotalDividaPorNaturezaDespesa` no `Registo`; `TotalGeralDividaPorNaturezaDespesa` em `ResumoMacroRubrica` e `ResumoRubricaAgregadora`; XSD original `dados\NT2017\NT2017n1_01_DTAS.xsd` l. 100, 51 e 73; E-081, E-122)" |
| `DUVIDAS.md` l. 662 (D-58, "Origem") | "… [H] acrescentado pelo E-081." | "… [H] acrescentado pelo E-081; nomes dos elementos do [H] no registo e nos resumos precisados pelo E-122." |
| `DUVIDAS.md` l. 3 (cabeça) | — | no fim: "Atualizado ainda em 2026-11-30, na correção E-122 (`docs/planos/E-122_correcao.md`): a D-58 dá o nome do elemento do [H] do DTAS no registo e nos resumos (…); nenhuma dúvida, pergunta ou pressuposto muda." |

O plano original (`F4a_plano.md`) já estava certo e não muda.

## 5. Fora do âmbito (para o gestor)

1. `docs/ERROS.md` l. 134: preencher "Correção" com este plano e passar a "corrigido e verificado" depois do validador.
2. Nada no código, nos testes, no `CLAUDE.md`, no `MEGA_PROMPT.md`, no `docs/PLANO.md` nem no `docs/DECISOES.md`.

## 6. Verificação (o validador repete)

Tudo só de leitura.

1. **Nomes no XSD.** `Grep` `TotalDividaPorNaturezaDespesa"|TotalGeralDividaPorNaturezaDespesa"` em `dados\NT2017\NT2017n1_01_DTAS.xsd` → l. 51 e 73 (`TotalGeral…`, dentro de `ResumoMacroRubrica`, l. 35, e `ResumoRubricaAgregadora`, l. 55) e l. 100 (`TotalDivida…`, dentro de `Registo`, l. 83). Na cópia de trabalho: l. 52, 74 e 101.
2. **D-58.** `Grep` com `-SimpleMatch` em `docs\DUVIDAS.md`:
   ```powershell
   (Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '(`TotalDividaPorNaturezaDespesa` no `Registo`; `TotalGeralDividaPorNaturezaDespesa` em `ResumoMacroRubrica` e `ResumoRubricaAgregadora`').Count   # 1 (l. 656)
   (Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '(`TotalDividaPorNaturezaDespesa`; E-081)').Count   # 0
   (Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'precisados pelo E-122').Count   # 1 (l. 662)
   (Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'na correção E-122').Count   # 1 (l. 3)
   ```
3. **Procura exaustiva.** `Grep` `TotalDividaPorNaturezaDespesa\b|TotalGeralDividaPorNaturezaDespesa` em `docs/` → só `DUVIDAS.md` l. 3 (nota da cabeça, "no registo e nos resumos") e l. 656 (os dois nomes, cada um com o seu bloco), `ERROS.md` l. 134, `PLANO.md` l. 314 (coluna "Elemento (`Registo`)"), `E-080_correcao.md` l. 31 ("no `Registo`"), `F4a_plano.md` l. 171 e 208 (os dois nomes, cada um com o seu bloco) e este plano. Nenhuma ocorrência dá um dos nomes sem dizer o bloco, ou dá `TotalDividaPorNaturezaDespesa` a um resumo.
4. **Nada mais mudou na D-58 e na P-40.** O PRESSUPOSTO da D-58 (l. 660) e o da P-40 (l. 1174) estão iguais; a linha da P-40 na tabela (l. 810) acaba em "assumida até resposta"; o número de linhas do `DUVIDAS.md` não mudou face a antes desta correção (as l. 651, 656, 662, 810, 1169 e 1174 continuam a ser as mesmas entradas).
5. **Sem valores reais.** O texto acrescentado tem só nomes de elementos, números de linha e identificadores de erros.

O E-122 fica corrigido quando os passos 1 a 5 passam.
