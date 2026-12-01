# E-101 a E-109 — Plano de correção: citações de XSD, tabelas consultadas, testes de contagem, CPLC-006, CPLC-008 e AI-003

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md`: E-101 e E-102 pelo validador (reverificação documental de E-088 a E-100, novos 1 e 2); E-103 a E-106 pelo criador (lote 2b, problemas 1 a 3, e execução sobre os reais); **E-107 a E-109 pelo validador (lote 2b, novos 1 a 3), acrescentados a este plano no mesmo dia: secções 10 a 12 (análise), 6.8 a 6.10 (tarefas do criador) e as linhas novas da 6.4 a 6.7 e da 7.**
> Executa: **criador** (código e testes, secção 6), **depois de o validador fechar a verificação em curso do lote 2b e de E-092 a E-100**. Se essa verificação abrir erros nos mesmos ficheiros, o gestor decide a ordem; o criador não mistura as correções. Documentos: planeador (**já aplicados**, secção 7). Verifica: `validador`.
> Fontes lidas: `docs/ERROS.md` (E-101 a E-106); `docs/DECISOES.md` (I-49 a I-52); `docs/planos/F2_plano.md` (4.2, 5.2, 5.3, 6.6, 6.8, 7.2, 8, 9, 12, 14); `docs/planos/E-096_correcao.md` (2.1, 2.2, 4.2, 7.1); `docs/DUVIDAS.md` (D-07, D-28, D-61, D-65, D-66, A-23, A-36, P-47); `docs/PLANO.md` (cabeçalho, 3, T1.4, Fase 2, 8); `docs/leituras/L2` (l. 441, 607, 895–934), `L3` (l. 755–778), `L4` (2.2, Anexo A, l. 510–550 e 815–818); XSD originais de `dados\NT2017` (`NT2017n1_01_DOREC.XSD`, `NT2017n1_01_DODES.XSD`, `NT2017n1_01_DPPI.XSD`, `NT2017n1_01_CPLC.xsd`, `NT2017n1_01_AI.XSD`, `NT2017n1_01_DDORC.XSD`, `NT2017n1_01_DTAS.xsd`, `NT2017n1_01_BA.xsd`, `NT2017n1_01_TiposDadosS3CP.xsd`) e de `dados\NT2026` (`NT2026n1_01_CPLC.XSD`, `NT2026n1_01_BA.XSD`, `NT2026n1_01_DODES.XSD`, `NT2026n1_01_TiposDadosRubricas.XSD`, `NT2026n1_01_TiposDadosS3CP.XSD`) e as cópias de trabalho em `app\normas\<perfil>\xsd_trabalho\`; `app/normas/nt2017/regras.yaml` (VG-009, CPLC-001 a 011, AI/AFT/PI-001 a 005); `app/normas/tabelas.py`, `app/normas/catalogo.py`, `app/normas/perfis.py`; `app/validacao/regras/verificadores.py` (`pertence_a_tabela`, `coluna_igual_coluna`, `comprimento_do_texto`, `cplc_conta_local_sob_a_central`); `app/validacao/regras/nt2017.py` (l. 241–310, 430–444); `tests/test_cobertura_regras.py`, `tests/test_catalogo_nt2017.py`, `tests/test_tabelas.py`, `tests/test_regras_lote2.py`, `tests/test_regras_lote2b.py`, `tests/test_web.py::test_catalogo_filtros`, `tests/casos.py`; `scripts/validar_reais.py` (cabeçalho); `tests/fixtures_reais/` (só leitura, só contagens) e os relatórios do S3CP dos AI de 2026 na subpasta `Report\` da pasta real (só leitura: tipos e códigos das linhas, sem valores).
> O PDF das regras de 2017 (`dados\NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf`, RV p. 6 e 17) **não se abriu** neste PC (a ferramenta de leitura pede o `pdftoppm`, como na I-36 e no E-096). O texto das regras citado é o da transcrição literal do catálogo (`descricao_transcrita: true`), conferido com a L4 Anexo A e a L2.
> Fontes lidas para E-107 a E-109: `docs/ERROS.md` (E-107 a E-109); `docs/DECISOES.md` (I-49, I-50, I-52); `app/validacao/regras/verificadores.py` (`cplc_conta_local_sob_a_central`, l. 1002–1046); `app/validacao/regras/motor.py` (`_pelo_nivel_3`, `avaliar`); `app/validacao/regras/nt2017.py` (l. 244–260, 439–442); `app/normas/nt2017/regras.yaml` (CPLC-006 a 009); `tests/test_regras_lote2b.py` (l. 154–195, 246–266, 300–337); `tests/casos.py` (`caso`, `verificar_caso`); `tests/construtores.py` (`cplc`, `_quadro`, colunas dos quadros de AI, AFT e PI); `tests/test_tabelas_fonte.py` (`_cplc`); `tests/fixtures/sinteticos/5034501892026000ACPLC.xml`; `docs/leituras/L4` (l. 547–548) e `L2` (l. 609–610); `docs/planos/F2_plano.md` (7.2, 9); e, só para contagens, a tabela `app\normas\nt2017\tabelas\NT2017n1_PlanoContasCentral_Desde2022.xml` e o CPLC de `tests/fixtures_reais/`.
> Valores reais: este ficheiro não tem nenhum. As contagens sobre `tests/fixtures_reais/` são do planeador (2026-11-29, só de leitura) e não são valores no sentido da P-27.

## Resumo

| Erro | Causa | Decisão | Quem muda o quê |
|---|---|---|---|
| E-101 | Citação de duas linhas de XSD com o texto de uma só; e, de forma geral, linhas de XSD citadas sem dizer de que ficheiro são (o XSD de trabalho tem mais uma linha no início do que o original) | Cada linha cita-se com o texto dela e com o ficheiro: original em `dados\` ou XSD de trabalho em `app\normas\<perfil>\xsd_trabalho\` | Planeador: F2_plano 4.2, E-096 (2.1, 2.2, 4.2), DUVIDAS (D-07, D-28, A-36), PLANO (2.1 P6, 2.10, 3.3, T1.4) (aplicado). Criador: nada |
| E-102 | A mesma do E-101 | Idem | Idem |
| E-103 | O catálogo só admitia uma `tabela_fonte` por regra, embora a fonte (L4 Anexo A) dê duas à CPLC-008 (e à VG-009); o teste 9 do E-096 só espiava duas das três funções que leem tabelas; para o teste ver a CPLC-009, o criador pôs o plano de contas a ser lido por duas funções (I-50) | `tabela_fonte` aceita uma lista; o plano de contas lê-se só por `plano_contas_central(perfil, nome)`, com o nome explícito; o teste 9 espia os três leitores e falha se aparecer um quarto. **A alteração de `valores_tabela_pequena` da I-50 desfaz-se** | Criador: `tabelas.py`, `catalogo.py`, `regras.yaml`, `verificadores.py`, `nt2017.py`, testes (6.1). Planeador: F2_plano 5.2, 5.3, 6.6, 6.8, 7.2, 12; E-096 7.1 (aplicado) |
| E-104 | O F2_plano 6.8 só tinha listas por lote (1 e 2a) e o lote 2b não tinha a sua; faltava a regra geral de que cada lote que implementa regras muda os testes que as contam (mesma causa do E-094) | Os três testes alterados mantêm o que protegiam (confirmado, 3.1); o 6.8 ganha a regra geral e a tabela do lote 2b | Planeador: F2_plano 6.8 (aplicado). Criador: `docs/DECISOES.md` (I-51) |
| E-105 | O F2_plano 7.2 pôs um mínimo de 1 carater na CPLC-006 sem fonte; o texto só fixa o máximo e o XSD (`xs:string`) não tem facetas de comprimento | Retira-se o mínimo. A contagem sem `strip` tem fonte: o `xs:string` conserva os espaços (`whiteSpace` `preserve`). "Alfanumérico" lê-se como o tipo do campo: pressuposto **A-37** | Criador: `verificadores.py`, `nt2017.py`, `regras.yaml`, testes (6.2). Planeador: F2_plano 7.2; A-37 (aplicado) |
| E-106 | O F2_plano 7.2 fixou, sem citar fonte nem pressuposto, que as AI/AFT/PI-002 e 003 comparam também a linha do total (o `Resumo`); a fonte é ambígua e um AI aceite pelo S3CP contradiz essa leitura | **A regra fica como está.** Leitura da norma em aberto: dúvida **D-67**, pergunta **P-48**, PRESSUPOSTO (a) (a coluna inclui a linha do total). As 2 ocorrências ficam no `analise_nt2017.tsv`, `por analisar`, para a paragem de E2 | Criador: só comentários (6.3). Planeador: F2_plano 7.2, 9, 14; D-67, P-48 (aplicado) |
| E-107 | A I-50 fixou, sem fonte, que na CPLC-008 uma conta central que não consta do plano "não se avalia"; o código fá-lo com `plano.get(conta_central, "M")`, que trata essa conta como de movimento e dá `passou` sem a ter verificado; nenhum caso tem uma conta local de movimento debaixo de uma conta central fora do plano | A regra "não se avalia" sai (não tem fonte). Leitura em aberto, registada: dúvida **D-68**, PRESSUPOSTO **A-38**: uma conta local `M` debaixo de uma conta central que não consta do plano **falha a CPLC-008** (não é conta central de movimento), além da CPLC-009. Protegida por dois casos de comportamento | Criador: `verificadores.py`, `regras.yaml`, testes (6.8). Planeador: F2_plano 7.2; D-68, A-38 (aplicado) |
| E-108 | A mesma do E-105: o "alfanumérico" do texto não estava tratado nem escrito | Confirmado: com o A-37, "alfanumérico" é o tipo do campo (`xs:string`), que o XSD verifica no nível 2, e o nível 3 só corre com o XSD sem erros. A CPLC-006 fica **completa**: `passou`, sem `parte_nao_verificada`. Escreve-se nas `notas` | Criador: `regras.yaml` (notas da 6.2, ponto 3, revistas; 6.9). Validador: uma mutação nova (6.6). Planeador: F2_plano 7.2 e 12 (aplicado) |
| E-109 | A docstring de `test_002_e_003_so_o_total_do_quadro_de_origem_conta` cita colunas que o teste não usa | Corrige-se a docstring para as colunas que o teste usa; o teste fica | Criador: docstring (6.10) |

Perguntas e pressupostos novos: **D-67**, **P-48** (E-106), **A-37** (E-105), **D-68** e **A-38** (E-107). Nenhum outro.

## 1. E-101 e E-102 — linhas de XSD sem o ficheiro de que são

### 1.1 Confirmação

Confirmado pela leitura dos ficheiros (2026-11-29):

| Ficheiro | Original (`dados\NT2017`) | XSD de trabalho (`app\normas\nt2017\xsd_trabalho`) |
|---|---|---|
| `NT2017n1_01_DOREC.XSD`, resumo | l. 39 `TipoReceitaDespesa` (`xs:integer`); l. 40 "Consultar tabela de Tipos de Receita ou Despesa "TipoReceitaDespesa.xml"" | l. 40; l. 41 |
| `NT2017n1_01_DOREC.XSD`, registo | l. 78 `TipoReceitaDespesa`; l. 79 "Consultar tabela de Tipos de Receita "TipoReceitaDespesa.xml"" (**sem "ou Despesa"**) | l. 79; l. 80 |
| `NT2017n1_01_DODES.XSD`, resumo e registo | l. 39 e 90 `TipoReceitaDespesa`; l. 40 e 91 "… de Tipos de Receita ou Despesa …" | l. 40 e 91; l. 41 e 92 |
| `NT2017n1_01_DPPI.XSD` | l. 39 `Resumo/NumeroDoProjeto`; l. 73 `Registo/NumeroDoProjeto`; l. 74 `DesignacaoDoProjeto`; l. 76 `RubricaOrcamental` | l. 40; l. 74; l. 75; l. 77 |
| `NT2017n1_01_CPLC.xsd` | l. 50 `Descricao` da conta local; l. 51 `TipoConta` | l. 51; l. 52 |

- **E-101:** o F2_plano (F2-T12, l. 125) e o E-096 2.2 atribuem a frase "Consultar tabela de Tipos de Receita ou Despesa" às l. 41 e 80 do DOREC (de trabalho); a l. 80 diz "Consultar tabela de Tipos de Receita". Confirmado. A frase não sustenta mais do que já sustentava (os dois comentários remetem para a mesma tabela `TipoReceitaDespesa.xml`), por isso a F2-T12 não muda: muda a citação.
- **E-102:** a A-36 cita `NT2017n1_01_DPPI.XSD` l. 40 e 74, que são do XSD de trabalho (no original, l. 39 e 73), sem o dizer; a D-65 cita linhas do original (`dados\NT2017\…`, l. 631, 457, 230). Confirmado.

### 1.2 Causa

O XSD de trabalho tem **uma linha a mais no início** (o comentário de origem que o gerador escreve na l. 2) em todos os 34 ficheiros; no `NT2026n1_01_TiposDadosS3CP.XSD` de trabalho tem, no total, mais 9 (a P5 acrescenta o tipo `StringAlfaNum9`) (contagem de linhas do planeador, 2026-11-29). Os documentos citavam linhas sem dizer de que ficheiro, e as duas numerações estão a uma linha de distância: a citação parece certa em qualquer dos dois e só o está num.

**Outros sítios com a mesma causa** (procura do planeador por linhas de XSD citadas nos quatro documentos que este plano revê): E-096 2.1 (DOREC l. 40 e 79, DODES l. 40 e 91, CPLC l. 52: de trabalho, certas), E-096 4.2 (DPPI l. 40, 74, 77: de trabalho, certas); DUVIDAS D-07 (`NT2026n1_01_TiposDadosRubricas.XSD` l. 450 e 451: original, certas) e D-28 (BA e DODES de 2026, DODES de 2017: originais, certas); PLANO 2.1 (P6, l. 450–451: original, certas), 2.10 (tabela de layouts, DTAS e DDORC: originais, certas), 3.3 ("Evidência": BA l. 64, DODES l. 82, DOREC l. 74: originais, certas) e T1.4 (l. 16, 26, 35 do original de 2017, l. 17 do original de 2026: certas). Todas conferidas contra os ficheiros nesta data. Os planos de correção fechados (E-004 a E-080) e o F1_plano citam linhas de XSD com a mesma omissão; são históricos e não se reescrevem (a regra vale daqui para a frente).

### 1.3 Decisão

Regra de citação (vale para todos os documentos do planeador a partir de agora): **uma linha de XSD cita-se com o ficheiro de que é**, "original" (`dados\NT2017\…` ou `dados\NT2026\…`) ou "XSD de trabalho" (`app\normas\<perfil>\xsd_trabalho\…`), e com o texto **dessa** linha; duas linhas com textos diferentes citam-se com os dois textos. Não se converte uma numeração na outra por regra (a diferença não é sempre 1).

Aplicado (secção 7): F2_plano 4.2 (F2-T12); E-096 2.1, 2.2 e 4.2; DUVIDAS D-07, D-28 e A-36; PLANO 2.1 (P6), 2.10 (tabela de layouts), 3.3 ("Evidência") e T1.4.

**O criador não muda nada** por estes dois erros.

## 2. E-103 — regras que consultam mais de uma tabela, e o teste 9

### 2.1 Confirmação

- `tests/test_cobertura_regras.py::test_cada_regra_consulta_so_a_tabela_do_catalogo` (l. 64–92) espia `verificadores.tabela_rubricas` e `verificadores.valores_tabela_pequena` e compara o conjunto dos nomes consultados com `{regra.tabela_fonte}`.
- `verificadores.py` importa de `app.normas.tabelas` três funções de leitura (l. 17): `tabela_rubricas`, `valores_tabela_pequena` e `plano_contas_central`. A terceira não é espiada. A CPLC-008 (`cplc_conta_local_sob_a_central`, l. 1002–1046) lê `TiposContasCPLC` por `valores_tabela_pequena` (espiada) e o plano por `plano_contas_central(ctx.perfil)` (não espiada, e sem nome: escolhe a tabela do perfil que tem "PlanoContasCentral" no nome, `tabelas.py` l. 151–167). O teste passa sem ver a segunda tabela.
- O catálogo (`catalogo.py` l. 67 e 164–166) só admite uma `tabela_fonte` por regra. A fonte dá duas: L4 Anexo A, CPLC-008, "Tabela fonte ou dados externos": "`PlanoContasCentral*.xml`, `TiposContasCPLC.xml`" (L4 l. 547). O catálogo tem só a segunda (`regras.yaml` l. 337).
- **Mesma causa, outro sítio:** a VG-009 tem, na mesma coluna da L4, "`TiposFicheiros.xml`, `Periodicidade.xml`" (L4 l. 521); o catálogo tem só a segunda e põe as duas em `notas` ("Tabelas fonte: Periodicidade e TiposFicheiros."). Não entra no teste 9 (é `nivel_1`, fora do registo), mas o catálogo, que a pessoa revê, fica incompleto face à fonte. As outras linhas da L4 com várias tabelas são versões da mesma tabela, de que o perfil usa uma (L4 l. 745–829): não são o caso.
- **I-50:** para a CPLC-009 passar no teste 9, `valores_tabela_pequena` passou a aceitar o plano de contas central (`tabelas.py` l. 125), que continua a ser lido também por `plano_contas_central`. Confirmado.

### 2.2 Causa

O teste 9 foi escrito (E-096 7.1) sobre a hipótese, que não se verificou, de que cada regra consulta no máximo uma tabela e de que todas as leituras passam por duas funções com o nome da tabela. Quando a CPLC-008 precisou de duas tabelas, nem o catálogo as podia escrever nem o teste as podia ver; a I-50 ajustou o código ao ângulo cego do teste.

### 2.3 Decisão

1. **O catálogo diz todas as tabelas que a regra consulta.** `tabela_fonte` aceita um nome ou uma lista de nomes (não vazia, sem repetidos, cada um em `perfil.tabelas`). CPLC-008: `[NT2017n1_TiposContasCPLC.xml, NT2017n1_PlanoContasCentral_Desde2022.xml]`; VG-009: `[NT2017n1_Periodicidade.xml, NT2017n1_TiposFicheiros.xml]` (as duas da L4, as duas em `perfil.tabelas`). As outras regras não mudam.
2. **Cada tabela lê-se por uma só função, e todas as funções de leitura recebem o nome da tabela.** `plano_contas_central(perfil, nome)` passa a receber o nome (como as outras duas). O plano de contas central lê-se **só** por ela.
3. **A alteração da I-50 desfaz-se:** `valores_tabela_pequena` volta a só aceitar `PlanosContas`, `TipoReceitaDespesa` e `TiposContasCPLC`. Razões: (a) foi feita para o teste ver a CPLC-009, não por necessidade do código; (b) com ela, o mesmo ficheiro lê-se por duas funções com validações diferentes (`plano_contas_central` recusa contas repetidas e tipos fora de `A`/`M`; `valores_tabela_pequena` não), e a CPLC-008 e a CPLC-009 podiam dar respostas diferentes sobre a mesma tabela; (c) "tabela pequena" para 1702 contas descreve mal o que é. A CPLC-009 passa a `pertence_a_tabela(…, nivel="plano")`, que usa `plano_contas_central`. O resultado da CPLC-009 não muda (os mesmos códigos, `CodConta` com `strip`, e a mesma mensagem).
4. **O teste 9 espia os três leitores e não enfraquece com o tempo:** compara com `set(regra.tabela_fonte)`; e, antes de espiar, afirma que as funções de `app.normas.tabelas` presentes em `verificadores` são exatamente as três espiadas (lista escrita no teste) e que `nt2017` não importa nenhuma. Uma função de leitura nova em `verificadores` faz falhar o teste até ser espiada.

Não se acrescenta nenhuma outra função nem campo. O que fica igual: o teste 9 continua a ser uma igualdade (nada de ⊆); a mensagem das falhas da CPLC-009 continua a nomear `NT2017n1_PlanoContasCentral_Desde2022.xml`.

## 3. E-104 — testes de contagem alterados no lote 2b

### 3.1 Confirmação (por leitura dos testes, 2026-11-29)

`tests/casos.py` tem `LOTE_2B` como tuplo literal com os 14 códigos do F2_plano 7.2 (AI, AFT e PI-002, 003 e 005; CPLC-001, 006, 008, 009 e 011), escritos à mão, não lidos do registo nem do catálogo.

| Teste | Como está | O que protegia | Mantém? |
|---|---|---|---|
| `tests/test_catalogo_nt2017.py::test_implementacao_por_nivel` | `sorted(nivel_3) == sorted(LOTE_1 + LOTE_2A + LOTE_2B)`; `len(LOTE_2B) == 14` e disjunto dos anteriores; `nivel_1` e `nivel_2` iguais | Que o catálogo marca `nivel_3` exatamente nas regras planeadas, nem mais nem menos | Sim: continua igualdade, com um lote literal a mais |
| `tests/test_cobertura_regras.py` | `test_as_39_do_lote_2a_estao_implementadas` fica com ⊆, tamanho 39 e disjunto; a igualdade `set(REGISTOS["NT2017"]) == LOTE_1 ∪ LOTE_2A ∪ LOTE_2B` passa para o teste novo `test_as_14_do_lote_2b_estao_implementadas_e_com_o_lote_1_e_o_2a_sao_todas` (com ⊆, tamanho 14 e disjunto) | Que o registo tem exatamente as regras planeadas | Sim: a igualdade existe, agora com os três lotes |
| `tests/test_web.py::test_catalogo_filtros` | `implementacao=nivel_3` → 72 linhas (antes 58 = 19 + 39; agora 19 + 39 + 14), `BA-001` presente e `BA-002` ausente | Que o filtro devolve as regras implementadas e só essas | Sim: contagem literal igual à soma dos três lotes |

Nenhum dos três passou de igualdade a ⊆, nem passou a ler a contagem do catálogo ou do registo.

### 3.2 Causa

A mesma do E-094: o F2_plano 6.8 enumera "os testes que mudam, e só estes" lote a lote, e o lote 2b não tinha a sua lista. O 6.6, ponto 4, já dizia "no lote 2, também os da secção 7", o que obriga a mudar os testes de contagem; o 6.8 não o dizia, e o criador teve de decidir sem plano.

### 3.3 Decisão

O F2_plano 6.8 ganha (aplicado):

1. **Regra geral:** cada lote que implementa regras (E2 e, depois, E4 e E7) muda os testes que contam as regras implementadas, sem precisar de linha própria, e só assim: (1) `tests/casos.py` ganha o tuplo literal do lote, com os códigos da tabela do plano desse lote escritos à mão; (2) `test_implementacao_por_nivel` (ou o equivalente do perfil) passa a incluí-lo na igualdade; (3) `test_cobertura_regras.py` ganha o teste do lote (⊆, tamanho, disjunto dos anteriores) e a igualdade do registo com a união dos lotes passa para ele; (4) `test_catalogo_filtros` passa à soma dos tamanhos dos lotes. Igualdades continuam igualdades e contagens continuam literais. O criador regista em `docs/DECISOES.md` os que mudou; qualquer outro teste existente que mude precisa de linha no plano ou é S2.
2. A tabela do lote 2b, com os três testes de 3.1 (confirmados).
3. A tabela dos testes que mudam por este plano (secção 6.5).

## 4. E-105 — CPLC-006

### 4.1 Fontes

- **Texto da regra** (catálogo, transcrição literal da RV p. 6; L4 l. 545; L2 l. 607 para 2026): "A descrição da conta local é um campo alfanumérico com limite máximo de 150 carateres." Só o máximo.
- **XSD:** `Descricao` da conta local é `xs:string`, sem facetas (`NT2017n1_01_CPLC.xsd` original l. 50, XSD de trabalho l. 51; `NT2026n1_01_CPLC.XSD` original l. 50). Nenhum `minLength`, `maxLength` ou `length` em `NT2017n1_01_TiposDadosS3CP.xsd` nem em `NT2026n1_01_TiposDadosS3CP.XSD` (procura do planeador). O XSD aceita uma descrição vazia e não impõe máximo: o máximo é só da regra.
- **XML Schema 1.0, parte 2:** `string` tem `whiteSpace` fixo em `preserve` (3.2.1; 4.3.6): o valor é o texto tal como está, com os espaços; o comprimento de um `string` conta carateres desse valor (4.3.1). Contar sem `strip` é contar o valor do tipo que o XSD declara; contar com `strip` seria normalizar em silêncio (restrição 5).
- **Reais (contagem do planeador, 2026-11-29, só de leitura):** o CPLC real tem 1983 contas locais; nenhuma descrição vazia, só com espaços, com espaços nas pontas ou com mais de 150 carateres. Nenhuma das leituras muda o resultado nos reais.

### 4.2 Decisão

- **O mínimo de 1 retira-se:** não tem fonte (o F2_plano 7.2 tornou a regra mais severa do que o texto). A família passa a verificar só o máximo.
- **A contagem sem `strip` confirma-se**, fundamentada no tipo do XSD (4.1); a I-49 tinha o fundamento certo para esta parte.
- **"Campo alfanumérico"** lê-se como o tipo do campo (texto), que o XSD já declara; a aplicação não restringe os carateres. Uma leitura estrita (só letras e algarismos) recusaria descrições com espaços, que o XSD aceita e que o CPLC aceite pelo S3CP usa. Como é leitura do texto, vai à aceitação da pessoa: **A-37** (uma descrição vazia não falha a CPLC-006; contam-se os carateres do valor como está; "alfanumérico" = tipo do campo). Se o A-37 for recusado, a pessoa diz o mínimo ou os carateres admitidos e muda um parâmetro.

## 5. E-106 — AI-003 nos AI reais

### 5.1 Fontes

- **Texto da AI-003** (catálogo, transcrição literal da RV p. 17; L4 l. 816): "A coluna do total de cada um dos ficheiros identificados (AI-D, AFT-D e PI-D para o modelo do justo valor e modelo do custo) deve ser coincidente com a coluna "Diminuições" do respetivo ficheiro (AI, AFT, PI para o modelo do justo valor e modelo do custo)." A AI-002 é igual, com AI-A e "Adições". O texto compara **colunas**; não diz se a linha do total entra.
- **Layout de 2017** (requisitos 2017 p. 35–37, Layouts 11, 12 e 13; L3 l. 757–760): os três quadros do AI têm as mesmas linhas, as rubricas e uma linha "total". No XML, a linha "total" é o `Resumo` de cada quadro (um só por quadro, com `RubricaAgregadora`; original `NT2017n1_01_AI.XSD` l. 35–52, 84–101 e 133–145; colunas `TotalDiminuicoes` no principal, l. 48, e `TotalGeral` na desagregação, l. 142). No AFT há resumos de agregadoras e de macro rubricas.
- **O que o F2_plano 7.2 fixou:** "em cada linha (registo pela `Rubrica`; resumos pela `RubricaAgregadora` e, no AFT, pela `MacroRubrica`)", sem citar o layout nem pressuposto. O código faz isso (`nt2017.py` l. 244–288).
- **Regras de 2017 sobre resumos:** o documento de 2017 tem regras de coerência do Resumo com os Registos (resumo da L4: "Os valores do Resumo são coerentes com os dos Registos"; E-113) no BA (BA-020), DOREC (DOREC-023), DODES (DODES-036) e DPPI (DPPI-003) (L4 l. 575, 625, 667, 826), e **nenhuma** para AI, AFT e PI.
- **Documento de 2026:** mantém a AI-003 (Ativa, sem asterisco) e acrescenta, como regras novas ativas a partir de 2027, "Quadro AI-D (diminuições): Resumo coerente com Registos" (AI-008) e as equivalentes dos outros quadros de AI, AFT e PI (L2 l. 896, 899–901, 915–917, 931–933).
- **Reais (contagem do planeador, 2026-11-29, só de leitura, sem valores):** há 3 AI (2025/004, 2026/002, 2026/003). No quadro principal e no das adições, o `Resumo` é a soma dos registos nos 3. No quadro das diminuições, o `TotalGeral` do `Resumo` **não é a soma dos `Total` dos registos** em 2 (2025/004 e 2026/003); nesses 2, o `TotalDiminuicoes` do resumo principal é a soma dos `Diminuicoes`. A AI-003 falha, portanto, só na linha do total, como o criador relatou. O relatório do S3CP do AI de 2026/003 (as duas cópias na subpasta `Report\`) só tem a linha `Informação`: aceite. O de 2025/004 não tem relatório. Nos AFT e PI não há ocorrências das 002 e 003 (`analise_nt2017.tsv`, só as duas linhas da AI-003).

### 5.2 Decisão

A verificação da linha do total **não está escrita** no texto da AI-003, mas também não está excluída: a linha "total" faz parte das colunas do mapa. A fonte é **ambígua**, e um ficheiro aceite pelo S3CP contradiz uma das leituras: pelo `CLAUDE.md`, não se escolhe.

- Interpretações: (a) a coluna inclui a linha do total (o `Resumo`): o que o plano fixou e o código faz; (b) só as linhas das rubricas (os `Registo`): a coerência do total com as rubricas não é desta regra (em 2017 não há regra de resumo para AI, AFT e PI; em 2026 passa a havê-la, separada, a partir de 2027).
- **A regra fica como está** (PRESSUPOSTO (a) até resposta). Dúvida **D-67**, pergunta **P-48** (aplicadas). As 2 ocorrências ficam no `analise_nt2017.tsv` (já lá estão, `por analisar`; o `scripts/validar_reais.py` só acrescenta linhas e nunca as altera), para a paragem de E2.
- **O que muda no plano:** o F2_plano 7.2 passa a citar a fonte da linha do total (layout) e o pressuposto; a secção 9 passa a ter o resultado das AI/AFT/PI-002 e 003 nos reais; a secção 14 ganha a divergência. **O que o criador muda:** só comentários que marcam o pressuposto e o sítio a mudar se a resposta for (b) (6.3).
- Se a resposta à P-48 for (b): retira-se o ciclo dos resumos em `_pares_adicoes_e_diminuicoes` (`nt2017.py`), os casos "falha" só no resumo (AI, AFT, PI) passam a "passa", e as 2 ocorrências passam a `desaparecida` no registo. Faz-se por plano de correção.

## 6. Tarefas do criador

Comandos na raiz do projeto, com `& .\.venv\Scripts\python.exe` por extenso. Sem commits. Não mexe em `docs/` além de `docs/DECISOES.md`. Valores sintéticos, inventados. Nada se escreve em `tests/fixtures_reais/` além do que o `scripts/validar_reais.py` já escreve.

### 6.1 E-103 — tabelas consultadas

1. `app/normas/tabelas.py`:
   - `_TABELAS_PEQUENAS` sem a entrada `"PlanoContasCentral"`; docstring de `valores_tabela_pequena` volta às três tabelas.
   - `plano_contas_central(perfil: Perfil, nome: str) -> Mapping[str, str]`: lê `_raiz(perfil, nome)` (que já recusa um nome fora de `perfil.tabelas`); cache por `(perfil.codigo, nome)`; as validações das linhas (`CodConta` não vazio, `Tipo` em `A`/`M`, conta repetida) mantêm-se. Sai a procura "exatamente um plano no perfil".
2. `app/validacao/regras/verificadores.py`:
   - `pertence_a_tabela`: `nivel` ganha `"plano"`: `validos = set(plano_contas_central(ctx.perfil, tabela))`. Docstring com os quatro níveis.
   - `cplc_conta_local_sob_a_central(tabela_tipos: str, tabela_plano: str, tipo_movimento: str = "M")`: `plano = plano_contas_central(ctx.perfil, tabela_plano)`. Docstring.
3. `app/validacao/regras/nt2017.py`: `"CPLC-008": cplc_conta_local_sob_a_central(T_TIPOS_CONTAS_CPLC, T_PLANO_CONTAS_CENTRAL)`; `"CPLC-009": pertence_a_tabela(T_PLANO_CONTAS_CENTRAL, "ContasCentrais/ContaCentral", "ContaCentral", "plano")`.
4. `app/normas/catalogo.py`: `Regra.tabela_fonte: tuple[str, ...] = ()`. No carregador: texto → tuplo de um; lista não vazia de textos → tuplo pela ordem do YAML; lista vazia, nomes repetidos ou outro tipo → `ValueError` com o código da regra e "tabela_fonte"; cada nome em `perfil.tabelas` (mensagem como hoje, com o nome em falta).
5. `app/normas/nt2017/regras.yaml`: CPLC-008 `tabela_fonte: [NT2017n1_TiposContasCPLC.xml, NT2017n1_PlanoContasCentral_Desde2022.xml]`; VG-009 `tabela_fonte: [NT2017n1_Periodicidade.xml, NT2017n1_TiposFicheiros.xml]` (as `notas` da VG-009 ficam). Comentário do cabeçalho, se descrever o campo: "um nome, ou uma lista quando a regra consulta mais de uma tabela (E-103)".
6. Testes:
   - `tests/test_cobertura_regras.py::test_cada_regra_consulta_so_a_tabela_do_catalogo`: **antes de espiar**, `LEITORES = {"tabela_rubricas", "valores_tabela_pequena", "plano_contas_central"}` (literal) e `{n for n, o in vars(verificadores).items() if inspect.isfunction(o) and o.__module__ == "app.normas.tabelas"} == LEITORES`; e nenhuma função de `app.normas.tabelas` em `vars(app.validacao.regras.nt2017)`. Espiões para os três (o de `plano_contas_central` guarda o `nome`). `esperadas = set(regra.tabela_fonte)`. Docstring: E-096 e E-103.
   - `tests/test_tabelas.py`: `plano_contas_central(NT2017, "NT2017n1_PlanoContasCentral_Desde2022.xml")` em `test_plano_de_contas_central_1702_contas_425_agregadoras_1277_movimento`; `plano_contas_central(perfil, nome)` em `test_o_plano_de_contas_nao_aceita_contas_repetidas`; em `test_tabela_pequena_desconhecida_ou_fora_do_perfil_levanta_valueerror`, mais: `valores_tabela_pequena(NT2017, "NT2017n1_PlanoContasCentral_Desde2022.xml")` levanta "não é uma das tabelas pequenas", e `plano_contas_central(NT2017, "NT2017n1_PlanoContasCentral_Inexistente.xml")` levanta "não está na lista".
   - `tests/test_regras_lote2.py::test_cada_conta_citada_nas_regras_do_ba_existe_no_plano_de_contas_central`: `plano_contas_central(NT2017, nt2017.T_PLANO_CONTAS_CENTRAL)`.
   - `tests/test_catalogo_nt2017.py::test_tabelas_fonte_estao_no_perfil`: cada nome de cada `r.tabela_fonte` em `NT2017.tabelas`; e, por literal (L4 Anexo A, l. 521 e 547), `CATALOGO.por_codigo["CPLC-008"].tabela_fonte == ("NT2017n1_TiposContasCPLC.xml", "NT2017n1_PlanoContasCentral_Desde2022.xml")`, `CATALOGO.por_codigo["VG-009"].tabela_fonte == ("NT2017n1_Periodicidade.xml", "NT2017n1_TiposFicheiros.xml")` e `{r.codigo for r in CATALOGO.regras if len(r.tabela_fonte) > 1} == {"CPLC-008", "VG-009"}`.
   - `tests/test_catalogo_nt2017.py::test_carregador_recusa`: três parâmetros novos, todos com o fragmento "tabela_fonte": `tabela_fonte: [NT2017n1_RubricasDTAS.xml, NT2017n1_NaoExiste.xml]`; `tabela_fonte: [NT2017n1_RubricasDTAS.xml, NT2017n1_RubricasDTAS.xml]`; `tabela_fonte: []`.
   - `tests/test_regras_lote2.py::test_nomes_das_tabelas_do_lote_2a_estao_em_perfil_tabelas` (l. 497–498) e `tests/test_regras_lote2b.py::test_as_tabelas_do_lote_2b_estao_em_perfil_tabelas` (l. 423–424): `t = CATALOGO.por_codigo[codigo].tabela_fonte; assert t and set(t) <= set(NT2017.tabelas)`.
   - Os casos e testes de comportamento da CPLC-008 e da CPLC-009 não mudam e continuam a passar (incluindo a mensagem "não consta da tabela NT2017n1_PlanoContasCentral_Desde2022.xml", `test_regras_lote2b.py` l. 337).

### 6.2 E-105 — CPLC-006

1. `verificadores.comprimento_do_texto(caminho: str, campo: str, maximo: int)`: sem `minimo`; falha quando `len(filho.text or "") > maximo`; mensagem `"…: {campo} com {n} carateres; o máximo é {maximo}."`. Docstring: "Conta os carateres do valor como está no ficheiro: o campo é `xs:string`, que conserva os espaços (XML Schema 1.0, parte 2, 3.2.1 e 4.3.6). Só o máximo: o texto da CPLC-006 não fixa mínimo (A-37; E-105)."
2. `nt2017.py`: `"CPLC-006": comprimento_do_texto(_CONTAS_LOCAIS, "Descricao", 150),  # só o máximo do texto da regra (A-37; E-105)`.
3. `regras.yaml`, CPLC-006 (texto revisto pelo E-108, 6.9): `notas: 'Só o máximo de 150 (o texto não fixa mínimo); contam-se os carateres do valor como está no ficheiro (xs:string conserva os espaços); "alfanumérico" lido como o tipo do campo (texto, xs:string), que o XSD verifica no nível 2: a regra fica verificada por inteiro (A-37; E-105, E-108).'` Sem `parte_nao_verificada`.
4. `tests/test_regras_lote2b.py`:
   - Comentário do bloco de casos: "CPLC-006: no máximo 150 carateres (A-37)". O caso "descrição vazia" passa a **"passa"** ("descrição vazia: o texto não fixa mínimo (A-37)").
   - `test_cplc_006_os_limites`: `[(0, "passa"), (1, "passa"), (150, "passa"), (151, "falha")]`, comentário "(A-37: só o máximo)".
   - `test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho`: `"Descricao com 151 carateres" in o.mensagem and "o máximo é 150" in o.mensagem`.
   - Novo `test_cplc_006_conta_os_espacos_como_estao_no_ficheiro`: descrição `" " + "x" * 150` (151 carateres) → **falha**, com "151 carateres" na mensagem; `"x" * 148 + "  "` (150) → **passa**. Se o construtor do CPLC tirar espaços ao texto, é erro do construtor: corrige-o e relata (não muda o teste).

### 6.3 E-106 — AI/AFT/PI-002 e 003: só comentários

1. `nt2017.py`, docstring de `_pares_adicoes_e_diminuicoes` e comentário antes do ciclo dos resumos: "As linhas de resumo (a linha "total" de cada quadro do layout) comparam-se pelo PRESSUPOSTO da P-48 (D-67; E-106). Se a resposta for (b), retira-se este ciclo (é o único sítio)."
2. `tests/test_regras_lote2b.py`, por cima dos casos "falha" só no resumo (AI-002, AI-003, AFT-002, AFT-003 com agregadora e com macro, PI-002, PI-003): "PRESSUPOSTO da P-48 (D-67; E-106): se a resposta for (b), estes casos passam a "passa"."
3. Nenhuma mudança de comportamento nem de testes. O `analise_nt2017.tsv` não se edita.

### 6.4 `docs/DECISOES.md`

- **I-49:** acrescentar "Corrigida pelo E-105: sem mínimo (o texto só fixa o máximo); a contagem sem `strip` fica, fundamentada no tipo `xs:string` (whiteSpace `preserve`); "alfanumérico" = tipo do campo, que o XSD verifica no nível 2, por isso a regra fica completa (`passou`, sem parte não verificada; E-108); PRESSUPOSTO A-37."
- **I-50:** acrescentar "Desfeita em parte pelo E-103: `valores_tabela_pequena` deixa de aceitar o plano de contas; a CPLC-009 usa `pertence_a_tabela(…, "plano")` e a CPLC-008 `plano_contas_central(perfil, nome)`; o catálogo da CPLC-008 tem as duas tabelas. Corrigida pelo E-107: sai "uma conta central que não está no plano não se avalia" (sem fonte); uma conta local de movimento debaixo de uma conta central que não consta do plano falha a CPLC-008 (PRESSUPOSTO A-38, D-68). O resto da leitura da CPLC-008 (ponto 1; ponto 2 nas contas centrais do plano; local agregadora debaixo de central de movimento não falha) não muda."
- **I-51:** acrescentar "Confirmada pelo E-104 (F2_plano 6.8, regra geral e tabela do lote 2b)."
- **I-52:** acrescentar "Resolvida pelo E-103: `tabela_fonte` com lista; o teste 9 espia os três leitores e afirma que não há outros."

### 6.5 Testes existentes que mudam por este plano (e só estes)

Os da 6.1 (`test_cada_regra_consulta_so_a_tabela_do_catalogo`, `test_plano_de_contas_central_1702_contas_425_agregadoras_1277_movimento`, `test_o_plano_de_contas_nao_aceita_contas_repetidas`, `test_tabela_pequena_desconhecida_ou_fora_do_perfil_levanta_valueerror`, `test_cada_conta_citada_nas_regras_do_ba_existe_no_plano_de_contas_central`, `test_tabelas_fonte_estao_no_perfil`, `test_carregador_recusa`, `test_nomes_das_tabelas_do_lote_2a_estao_em_perfil_tabelas`, `test_as_tabelas_do_lote_2b_estao_em_perfil_tabelas`) e os da 6.2 (o caso "descrição vazia" de `CASOS`, `test_cplc_006_os_limites`, `test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho`). Os da 6.3 só ganham comentários. E-107 (6.8): nenhum teste existente muda; entram dois casos e um teste novos. E-108 (6.9): nenhum. E-109 (6.10): só a docstring de `test_002_e_003_so_o_total_do_quadro_de_origem_conta`. Qualquer outro teste existente que falhe: S2 (para e relata; não altera o teste). Esta lista está também no F2_plano 6.8.

### 6.6 Verificação (o criador corre; o validador repete)

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_cobertura_regras.py tests\test_tabelas.py tests\test_catalogo_nt2017.py tests\test_regras_lote2.py tests\test_regras_lote2b.py -q
& .\.venv\Scripts\python.exe -m pytest -q          # todos; com tests\fixtures_reais\ presente, 0 saltados
& .\.venv\Scripts\python.exe scripts\validar_reais.py   # resumo sem valores igual ao de antes: as 2 AI-003 ficam; nenhuma combinação nova nem desaparecida; nenhum "ERRO INTERNO"
git status --porcelain --untracked-files=all
```

**Mutações (o validador, numa cópia do projeto fora do repositório; nunca no projeto):** cada linha, aplicada sozinha, faz falhar pelo menos o teste indicado; desfeita, tudo passa.

| Mutação | Teste que falha |
|---|---|
| CPLC-008 no `regras.yaml` só com `NT2017n1_TiposContasCPLC.xml` | `test_cada_regra_consulta_so_a_tabela_do_catalogo` e `test_tabelas_fonte_estao_no_perfil` |
| VG-009 no `regras.yaml` só com `NT2017n1_Periodicidade.xml` | `test_tabelas_fonte_estao_no_perfil` |
| `verificadores.py` importa também `tabela_periodos` | `test_cada_regra_consulta_so_a_tabela_do_catalogo` (guarda) |
| Em `test_cada_regra_consulta_so_a_tabela_do_catalogo`, retirar o espião de `plano_contas_central` | o próprio teste (CPLC-008 e CPLC-009 deixam de mostrar o plano) |
| `_TABELAS_PEQUENAS` volta a ter `"PlanoContasCentral"` | `test_tabela_pequena_desconhecida_ou_fora_do_perfil_levanta_valueerror` |
| CPLC-009 com `nivel="pequena"` | casos da CPLC-009 (o verificador levanta exceção → `nao_verificada`) |
| Carregador aceita `tabela_fonte: []` | `test_carregador_recusa` |
| `comprimento_do_texto` com `len((filho.text or "").strip())` | `test_cplc_006_conta_os_espacos_como_estao_no_ficheiro` |
| CPLC-006 com mínimo 1 reposto | `test_cplc_006_os_limites` (0 → "passa") e o caso "descrição vazia" |
| E-107: na CPLC-008, a conta central fora do plano volta a contar como de movimento (por exemplo, `plano.get(conta_central, "M") != "M"`, a forma da I-50) | o caso CPLC-008 "falha" "conta local de movimento debaixo de uma conta central fora do plano" e `test_cplc_008_central_fora_do_plano_falha_e_a_mensagem_diz_porque` |
| E-107: a mesma conta central fora do plano passa a contar como agregadora **sem** a mensagem própria (volta a `plano[conta_central]` na mensagem) | `test_cplc_008_central_fora_do_plano_falha_e_a_mensagem_diz_porque` (a exceção dá `nao_verificada` e não há ocorrência) |
| E-107: a parte 2 aplica-se a todas as contas locais, sem a condição `TipoConta` = `M` | o caso CPLC-008 "passa" "conta local agregadora debaixo de uma conta central fora do plano" |
| E-108: CPLC-006 com uma `parte_nao_verificada` no `regras.yaml` (por exemplo, "alfanumérico") | `test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho` (afirma `== "passou"`, l. 315 de hoje) |

E-109 (por leitura, sem mutação): a docstring de `test_002_e_003_so_o_total_do_quadro_de_origem_conta` nomeia `QuantiaEscrituradaInicial` e `Outras` e não nomeia `Revalorizacoes` nem `Compra`:

```powershell
Select-String -LiteralPath tests\test_regras_lote2b.py -Pattern 'Revalorizacoes. ou .Compra' | Measure-Object | % Count   # 0
Select-String -LiteralPath tests\test_regras_lote2b.py -SimpleMatch -Pattern 'não é `Total` (`Outras`)' | Measure-Object | % Count   # 1
```

E, por leitura do código (E-107): a função não usa `plano[conta_central]` sem antes saber que a conta está no plano; a condição da parte 2 continua a ser só para `TipoConta` = `tipo_movimento`; o comentário `PRESSUPOSTO A-38 (D-68; E-107)` está no ramo da conta fora do plano.

E, por leitura do código: nenhuma das listas novas dos testes (`LEITORES`, as tabelas da CPLC-008 e da VG-009, `{"CPLC-008", "VG-009"}`) é lida de `nt2017.py`, de `tabelas.py` ou do catálogo em teste.

### 6.7 Condições de paragem

- Um teste existente fora da 6.5 falha: S2 do F2_plano.
- O teste 9 falha numa regra depois das mudanças: para e relata o código (é o catálogo ou o registo a rever pelo planeador; não se ajusta o teste).
- O resumo de `scripts/validar_reais.py` muda: para e relata, sem valores (pelas contagens das secções 4.1, 5.1 e 10.1, nenhuma regra muda de resultado nos reais).
- E-107: um teste existente da CPLC-008, da CPLC-009 ou do `test_tabelas_fonte.py` falha com a mudança da 6.8: para e relata (nenhum tem uma conta local `M` debaixo de uma conta central fora do plano: 10.1).

### 6.8 E-107 — CPLC-008: conta central fora do plano (depois da 6.1)

1. `app/validacao/regras/verificadores.py`, `cplc_conta_local_sob_a_central` (já com `tabela_plano`, 6.1):
   - Parte 2: `tipo_central = plano.get(conta_central)` (sem valor por omissão); falha quando `_texto(local, "TipoConta") == tipo_movimento and tipo_central != "M"`.
   - Mensagem quando `tipo_central is None`, com o comentário `# PRESSUPOSTO A-38 (D-68; E-107): uma conta que não consta do plano não é conta central de movimento`: `f": a conta local «{conta_local}» é de movimento ({tipo_movimento}) mas a conta central «{conta_central}» não consta do plano de contas central ({tabela_plano}), por isso não é uma conta central de movimento; as contas locais de movimento só correspondem a contas centrais de movimento."`. Quando é `A`, a mensagem de hoje, com `tipo_central` em vez de `plano[conta_central]`.
   - Docstring: sai "Uma conta central que não está no plano não se avalia aqui (é a CPLC-009)."; entra "Uma conta local de movimento debaixo de uma conta central que não consta do plano também falha aqui: não é conta central de movimento (PRESSUPOSTO A-38, D-68; E-107). A falta da conta central no plano é, além disso, a CPLC-009."
2. `app/normas/nt2017/regras.yaml`, CPLC-008: `notas: 'Parte 2: uma conta local de movimento cuja conta central não consta do plano de contas central também falha (não é conta central de movimento; PRESSUPOSTO A-38, D-68; E-107). A falta no plano dá ainda a CPLC-009.'`
3. `tests/test_regras_lote2b.py`:
   - Em `CASOS`, no bloco da CPLC-008, dois casos novos: `caso("CPLC-008", "falha", _cplc([("99.9", [("99.9", _DESCRICAO, "M")])]), "CPLC", "conta local de movimento debaixo de uma conta central fora do plano (A-38)", periodo="000", periodicidade="A")` e `caso("CPLC-008", "passa", _cplc([("99.9", [("99.9", _DESCRICAO, "A")])]), "CPLC", "conta local agregadora debaixo de uma conta central fora do plano: a parte 2 só restringe as de movimento", periodo="000", periodicidade="A")`.
   - Novo `test_cplc_008_central_fora_do_plano_falha_e_a_mensagem_diz_porque`: `resultado, ocorrencias = correr(c.cplc(contas=[("99.9", [("99.9", _DESCRICAO, "M")])]), "CPLC", "CPLC-008", "000", "A")`; `resultado == "erro"`; uma só ocorrência da CPLC-008, com `"«99.9» não consta do plano de contas central"` e `"NT2017n1_PlanoContasCentral_Desde2022.xml"` na mensagem (literais) e `id_registo == "ID_ContaLocal=1"`; e uma só ocorrência da CPLC-009 nas mesmas `ocorrencias` (as duas regras dizem coisas diferentes). Comentário: "PRESSUPOSTO A-38 (D-68; E-107): se for recusado, este teste e o caso "falha" mudam por plano de correção."
4. Nada mais: o caso existente "99.9 não consta do plano" da CPLC-009 (conta local `A`) e `test_cplc_009_diz_o_valor_e_a_tabela` não mudam.

### 6.9 E-108 — CPLC-006: a regra fica completa

1. Nenhum código além da 6.2. As `notas` da CPLC-006 são as da 6.2, ponto 3 (revistas por este erro): dizem que o "alfanumérico" é o tipo do campo, que o XSD verifica no nível 2.
2. A CPLC-006 **não** tem `parte_nao_verificada`: o resultado sem falhas é `passou`. A afirmação `resultado_de(relatorio(c.cplc(), "CPLC", "000", "A"), "CPLC-006") == "passou"` de `test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho` (hoje l. 315) fica como está: é ela que o protege (6.6).

### 6.10 E-109 — docstring

`tests/test_regras_lote2b.py`, `test_002_e_003_so_o_total_do_quadro_de_origem_conta`, a docstring passa a: `"""Só a coluna do total do quadro de origem e a `Adicoes`/`Diminuicoes` do principal entram: uma coluna do principal que não é `Adicoes`/`Diminuicoes` (`QuantiaEscrituradaInicial`) e uma coluna do quadro de origem que não é `Total` (`Outras`), as duas a 5.00, não mexem na comparação."""`. O corpo do teste não muda.

## 7. Documentos (aplicado pelo planeador)

- `docs/planos/F2_plano.md`: cabeçalho; 4.2 (F2-T12: citação do XSD, E-101); 5.2 (`tabela_fonte` com lista); 5.3 (`plano_contas_central(perfil, nome)`; `valores_tabela_pequena` só com as três tabelas); 6.6 (teste 9 com os três leitores); 6.8 (regra geral, tabela do lote 2b, testes que mudam por este plano); 7.2 (AI/AFT/PI-002 e 003 com a fonte da linha do total e o pressuposto da P-48; CPLC-006 sem mínimo, A-37; CPLC-008 e 009 com as tabelas e a função); 9 (AI/AFT/PI-002 e 003 nos reais; CPLC-006 sem mínimo); 12 (pontos 3 e 4); 13.5 (armadilhas para o `CLAUDE.md`, que o gestor leva no fim de E2); 14 (divergência 7, nova; a antiga 7 passa a 8).
- `docs/planos/E-096_correcao.md`: cabeçalho; 2.1, 2.2 e 4.2 (linhas de XSD com o ficheiro, E-101); 7.1, teste 9 (revisto pelo E-103).
- `docs/DUVIDAS.md`: cabeçalho e "Resumo" (46 abertas, 67 dúvidas; 48 perguntas; 37 pressupostos); D-07 e D-28 (linhas dos originais, E-102); D-67 (nova, secção L); P-48 (tabela, notas e corpo); A-36 (linhas do XSD de trabalho e do original, E-102); A-37 (lista de pressupostos e título).
- `docs/PLANO.md`: cabeçalho e l. 4 (D-01 a D-67, P-01 a P-48, A-01 a A-37); 2.1 (P6), 2.10 (tabela de layouts), 3.3 ("Evidência") e T1.4 (linhas dos originais, E-101); Fase 2, "Pressupostos" (D-67, A-37) e "Perguntas" (P-48); secção 8, "Atualização (2026-11-29, correções E-101 a E-106)".
- **E-107 a E-109 (aplicado, 2026-11-29):** `docs/DUVIDAS.md`: cabeçalho, l. 5 e "Resumo" (46 abertas, 19 assumidas, 68 dúvidas; 48 perguntas; 38 pressupostos); D-68 (nova, secção L); A-38 (lista, título e "Estado"); l. 762 (A-01 a A-38). `docs/PLANO.md`: cabeçalho, l. 4 (D-01 a D-68, A-01 a A-38), Fase 2, "Pressupostos" (D-68, A-38), secção 8 (atualização E-107 a E-109). `docs/planos/F2_plano.md`: cabeçalho; 6.8 (testes que mudam por E-107 a E-109); 7.2 (CPLC-006 completa, E-108; CPLC-008 com a conta central fora do plano, A-38, E-107); 12, ponto 3 (mutações do E-107 e do E-108).

**Verificação dos documentos:**

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### D-67 ').Count                                    # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### P-48 ').Count                                    # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| P-48 \|').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| A-37 \|').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| aberta | 46 |').Count                  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| **Total** | **68** |').Count           # 1 (67 + D-68, E-107)
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| assumida | 19 |').Count                # 1 (E-107)
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### D-68 ').Count                                    # 1 (E-107)
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| A-38 \|').Count                                   # 1 (E-107)
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### P-49 ').Count                                    # 0 (o E-107 não abre pergunta)
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'Perguntas para a pessoa: 48 (P-01 a P-48)').Count   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'pressupostos para aceitação: 38 (A-01 a A-38)').Count  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '### Pressupostos para aceitação (A-01 a A-38)').Count  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'A-01 a A-37').Count                       # 0
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'XSD de trabalho, l. 40 e 74').Count      # 1 (A-36)
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'D-01 a D-68; perguntas P-01 a P-48').Count  # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'pressupostos para aceitação A-01 a A-38').Count  # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'PRESSUPOSTO A-38').Count         # 1 (7.2, CPLC-008)
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'Consultar tabela de Tipos de Receita ou Despesa", `NT2017n1_01_DOREC.XSD` l. 41 e 80').Count   # 0
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'Regra geral (E-104)').Count       # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'PRESSUPOSTO da P-48').Count      # 3 (7.2, duas linhas; 12, ponto 3)
(Select-String -LiteralPath docs\planos\E-096_correcao.md -SimpleMatch -Pattern '**Teste 9 revisto pelo E-103**').Count  # 1
(Select-String -LiteralPath docs\planos\E-096_correcao.md -SimpleMatch -Pattern 'DOREC l. 41 e 80;').Count     # 0
```

E os factos citados, repetíveis só com leitura (sem valores):

```powershell
Select-String -LiteralPath dados\NT2017\NT2017n1_01_DOREC.XSD -Pattern 'Tipos de Receita' | % { "$($_.LineNumber): $($_.Line.Trim())" }                       # 40 "ou Despesa"; 79 sem
Select-String -LiteralPath app\normas\nt2017\xsd_trabalho\NT2017n1_01_DOREC.XSD -Pattern 'Tipos de Receita' | % { "$($_.LineNumber): $($_.Line.Trim())" }   # 41; 80
Select-String -LiteralPath dados\NT2017\NT2017n1_01_DPPI.XSD -Pattern 'NumeroDoProjeto|RubricaOrcamental' | % { $_.LineNumber }                           # 39 73 76
Select-String -LiteralPath app\normas\nt2017\xsd_trabalho\NT2017n1_01_DPPI.XSD -Pattern 'NumeroDoProjeto|RubricaOrcamental' | % { $_.LineNumber }        # 40 74 77
Select-String -Path dados\NT2017\NT2017n1_01_TiposDadosS3CP.xsd, dados\NT2026\NT2026n1_01_TiposDadosS3CP.XSD -Pattern 'Length' | Measure-Object | % Count  # 0
```

## 8. Pressupostos, dúvidas e perguntas novos

- **D-67** (aberta → **P-48**): AI/AFT/PI-002 e 003, a "coluna do total" inclui a linha do total do mapa (o `Resumo`)? PRESSUPOSTO (a): sim (a regra fica como está).
- **P-48:** a pergunta da D-67, com o AI de 2026/003 aceite pelo S3CP. Bloqueia o resultado dos AI (e, se o SAP repetir o padrão, de AFT e PI) de T004, prazo 20/01/2027, e o critério "sem falsos erros" (A-23) quanto a esse AI.
- **A-37** (aceitação): CPLC-006 só com o máximo de 150 carateres, contados no valor como está no ficheiro; "alfanumérico" = tipo do campo; uma descrição vazia não falha a CPLC-006.
- **D-68** (assumida → **A-38**; E-107): na CPLC-008, uma conta local de movimento debaixo de uma conta central que não consta do plano de contas central: (a) falha a CPLC-008; (b) a CPLC-008 não se pronuncia (só a CPLC-009); (c) essa parte fica "não verificada" para essa conta.
- **A-38** (aceitação): a leitura (a) da D-68. Sem pergunta: nos reais não muda nada (nenhuma conta central fora do plano, 10.1) e o estado do ficheiro é `COM_ERROS` nas três leituras (a CPLC-009 já falha); a pessoa pode recusá-lo e escolher (b) ou (c).
- Nenhum outro. A regra de citação das linhas de XSD (E-101, E-102), a lista em `tabela_fonte` e o leitor único do plano de contas (E-103), a regra geral do 6.8 (E-104), a CPLC-006 completa pelo A-37 (E-108) e a docstring (E-109) são decisões de método e técnicas, sem matéria contabilística.

## 9. O que não se conseguiu ler ou confirmar

- O PDF das regras de 2017 (RV p. 6 e 17) não se abriu como imagem (falta o `pdftoppm`); o texto da CPLC-006 e da AI-003 é o da transcrição do catálogo, conferido com a L4 e a L2. O layout do AI (requisitos 2017 p. 35–37) cita-se pela L3, sem abrir o PDF.
- Não se viu a versão anterior dos três testes do E-104 (não há git nem cópia): a confirmação é pela leitura do estado atual, pelo que a I-51 diz que mudou e pelo F2_plano.
- As mutações não foram corridas pelo planeador (não executa código); a tabela 6.6 diz porque cada teste as mata, e o validador confirma-o.
- Se o S3CP verifica a AI-003 de outra forma (por exemplo, só nas rubricas, ou de todo) não se sabe por nenhuma fonte lida; é isso que a P-48 pergunta.
- Se o construtor sintético do CPLC conserva os espaços nas pontas da descrição não foi verificado; a 6.2 diz o que fazer se não conservar.
- E-107: nenhuma fonte lida diz o que o S3CP faz na CPLC-008 com uma conta central fora do plano (não há relatório do S3CP com CPLC-008 ou CPLC-009 na pasta real); o PDF das regras de 2017 (RV p. 6) não se abriu, e o texto é o da transcrição do catálogo, conferido com a L4 (l. 547) e a L2 (l. 609). A mutação do validador (`"M"` → `"A"`) não foi corrida pelo planeador: a ausência de teste confirmou-se por leitura dos casos.

## 10. E-107 — CPLC-008 e a conta central que não consta do plano

### 10.1 Confirmação

- `verificadores.py` l. 1030: `if _texto(local, "TipoConta") == tipo_movimento and plano.get(conta_central, "M") != "M":`. Uma conta central ausente do plano conta como de movimento e a conta local `M` debaixo dela não falha; a CPLC-008 dá `passou` nesse ponto. A docstring (l. 1006) e a I-50 dizem "uma conta central que não está no plano não se avalia (é a CPLC-009)". Se o `"M"` mudar para `"A"`, a mensagem da l. 1039 (`plano[conta_central]`) levanta `KeyError` e a regra fica `nao_verificada`; nenhum teste o vê.
- Testes (leitura de `tests/test_regras_lote2b.py`, l. 175–187 e 318–337): as contas locais debaixo de uma conta central fora do plano (`99.9`) são sempre `A` (o caso "falha" da CPLC-009 e `test_cplc_009_diz_o_valor_e_a_tabela`); nenhum caso tem uma conta local `M` debaixo de uma conta central fora do plano. O `_cplc` de `tests/test_tabelas_fonte.py` e o CPLC sintético de `tests/fixtures/sinteticos/` usam a conta central `01`, que está no plano. **Confirmado:** a regra da I-50 não tem teste.
- **Fonte:** o texto da CPLC-008 (catálogo, transcrição literal da RV p. 6; L4 l. 547; L2 l. 609 para 2026) é "A conta local deve ser coincidente com a respetiva conta central, podendo os níveis inferiores serem objeto de utilização livre por parte das entidades. As contas locais de movimento apenas podem corresponder para contas centrais de movimento." A tabela fonte da L4 é `PlanoContasCentral*.xml` e `TiposContasCPLC.xml`. Nada no texto, na L4, na L2 nem no F2_plano 7.2 diz que uma conta central fora do plano "não se avalia": a regra é da I-50, do criador, **sem fonte**. A CPLC-009 ("A Conta Central deve constar do Plano de Contas Central") trata a falta, mas não diz que a CPLC-008 se cala.
- **Reais (contagem do planeador, 2026-11-29, só de leitura, sem valores):** no CPLC real, 576 contas centrais, nenhuma fora do plano (1702 contas); nenhuma conta local `M` debaixo de uma conta central fora do plano. Nenhum dos 43 relatórios do S3CP na pasta real tem a CPLC-008 ou a CPLC-009.

### 10.2 Causa

A I-50 resolveu um caso que o plano não previa (a conta central sem tipo no plano) com uma escolha que dá `passou` sem ter verificado a parte 2, e o F2_plano 7.2 não pedia caso de teste para ele. É a mesma causa do E-105: uma leitura sem fonte, fixada no código, sem plano nem pressuposto.

### 10.3 Interpretações

- (a) **Falha a CPLC-008:** "as contas locais de movimento **apenas** podem corresponder para contas centrais de movimento"; a conta central de movimento é a que o plano marca `M` (a tabela fonte da regra); uma conta que não consta do plano não é uma delas, por isso a conta local `M` debaixo dela não cumpre. É a leitura literal da restrição.
- (b) **A CPLC-008 não se pronuncia:** a parte 2 só se avalia nas contas centrais do plano; a falta é só da CPLC-009. É o que a I-50 faz, e dá `passou` na CPLC-008.
- (c) **"Não verificada" para essa conta:** a aplicação não sabe o tipo, e a parte 2 fica por verificar nesse ficheiro. O motor não tem forma de o dizer por ficheiro: só tem a `parte_nao_verificada` fixa do catálogo (`motor.py`, `_pelo_nivel_3`), que poria a CPLC-008 em `passou_parcial` em todos os CPLC, incluindo o real, que não tem o caso. Exigiria um mecanismo novo no motor.

### 10.4 Decisão

- **Sai a regra "não se avalia"**: não tem fonte, e dá `passou` a uma verificação que não se fez.
- **PRESSUPOSTO A-38: (a)**, registado na **D-68** (secção L do `docs/DUVIDAS.md`). Razões: é a leitura literal do "apenas"; não dá `passou` sem verificar; é uma mudança de uma condição, sem mecanismo novo; nos reais não muda nada (10.1); e o estado do ficheiro é `COM_ERROS` em (a), (b) e (c), porque a CPLC-009 já falha (muda só o resultado da CPLC-008 e o número de ocorrências). Por isso vai a aceitação (A-38) e não a pergunta. Se a pessoa recusar: (b) é a mudança inversa de uma condição; (c) exige um plano próprio para o motor.
- **Teste, pelo comportamento:** o caso "falha" (conta local `M` debaixo de `99.9`) e o caso "passa" (conta local `A` debaixo de `99.9`), mais um teste que afirma a mensagem própria e que a CPLC-009 também falha (6.8). As mutações da 6.6 mostram o que cada um protege.
- **O que acontece ao plano do E-103:** o E-103 muda a forma como a CPLC-008 lê o plano (`plano_contas_central(perfil, nome)`) e desfaz a parte da I-50 sobre `valores_tabela_pequena`; não tocava nesta regra. A 6.4 (I-50) passa a dizer que o E-107 também a corrige, e a 6.8 faz-se depois da 6.1 (usa o `tabela_plano` na mensagem).

## 11. E-108 — CPLC-006 e o "alfanumérico"

### 11.1 Confirmação

`nt2017.py` l. 440: `comprimento_do_texto(_CONTAS_LOCAIS, "Descricao", 1, 150)`; o `regras.yaml` (CPLC-006, l. 306–316) não tem `notas` nem `parte_nao_verificada`. O "alfanumérico" do texto não aparece em nenhum dos dois. Confirmado.

### 11.2 Decisão: o A-37 resolve-o; a regra fica completa

- Com o A-37, "campo alfanumérico" é o tipo do campo, texto, que o XSD declara (`xs:string`: `NT2017n1_01_CPLC.xsd`, original l. 50, XSD de trabalho l. 51). O XSD verifica-o no nível 2, e o nível 3 só corre quando o nível 2 não tem erros (`motor.py`, `avaliar`: com `parado_em`, as regras `nivel_3` ficam `nao_verificada`). Quando a CPLC-006 corre, o tipo já está verificado; o máximo de 150 verifica-o o nível 3. Nada fica por verificar: o resultado sem falhas é **`passou`**, não `passou_parcial`.
- Fica escrito nas `notas` (6.2, ponto 3, revisto) e na I-49 (6.4). Protege-o a afirmação `== "passou"` de `test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho` (mutação na 6.6); o `verificar_caso` não chega, porque aceita `passou_parcial` quando a regra tem `parte_nao_verificada` (`tests/casos.py`, `verificar_caso`).
- Se a pessoa recusar o A-37 e der uma lista de carateres admitidos, a regra continua completa, com esse parâmetro; só ficaria parcial se a pessoa quisesse uma restrição que não se consegue verificar, e isso seria um plano novo.

## 12. E-109 — docstring do teste das colunas 002 e 003

### 12.1 Confirmação

`tests/test_regras_lote2b.py` l. 257–258: a docstring diz "`Revalorizacoes` ou `Compra` a 5.00"; o corpo (l. 259–260) põe `QuantiaEscrituradaInicial` = 5.00 no registo do quadro principal e `Outras` = 5.00 no registo do quadro de origem. Confirmado. O teste prova o que o nome diz: com as outras colunas a `0.00` (`tests/construtores.py`, `ZERO`, e `_quadro`: "as chaves em falta valem `0.00`"), comparar `Outras` com `Adicoes`/`Diminuicoes` ou `Total` com `QuantiaEscrituradaInicial` daria 5.00 contra 0.00 e falharia. As duas colunas existem nos três tipos (`tests/construtores.py`, colunas dos quadros, l. 553–580).

### 12.2 Decisão

Corrige-se só a docstring, para as colunas que o teste usa (6.10). O teste não muda.
