# Plano de correção — E-124 a E-129 (verificação do lote 1a da E6a)

> Planeador, 2026-11-30. Executa: `criador` (código e testes) e planeador (documentos, já aplicado: secção 9). Verifica: `validador`.
> Origem: `docs/ERROS.md`, E-124 a E-129 (verificação do lote 1a pelo validador; o E-129 registado pelo gestor).
> Fontes: `docs/planos/F4a_plano.md` (§2, F4a-T4, F4a-T5, 5.5, 5.6, 5.8, 7.2 a 7.9, 10); `app/correcao/xml.py`, `app/correcao/gravacao.py`, `app/rececao/leitura.py` (`arquivar`, `_registar_ficheiro`); `tests/test_correcao_grelha.py`, `test_correcao_xml.py`, `test_correcao_gravacao.py`, `tests/construtores.py` (`_documento`); `app/normas/nt2017/formularios.yaml`; a tabela `app/normas/nt2017/tabelas/NT2017n1_RubricasDTAS.xml`; o XSD de trabalho `app/normas/nt2017/xsd_trabalho/NT2017n1_01_TiposDadosS3CP.xsd` (`DecimalS3CP`, l. 24–31); `docs/leituras/L6_ficheiros_reais_design.md` 2.1.3; `docs/DECISOES.md` (I-59, I-62, I-63, F1-D6). Tudo lido pelo planeador nesta data.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**. As contagens da secção 7.2 vêm de um protótipo só de leitura (scratchpad, fora do projeto) e não são valores no sentido da P-27.

## 0. Regras desta correção (para o criador)

1. As regras da secção 0 do `F4a_plano.md` continuam a valer (servidor da pessoa em `127.0.0.1:8000` intocado, sem commits, sem dependências novas, sem valores reais em ficheiros versionáveis, nunca o webservice).
2. **Concorrência com o lote 1b.** Esta correção muda ficheiros do lote 1a (`app/correcao/xml.py`, `app/correcao/gravacao.py`, `tests/test_correcao_grelha.py`, `tests/test_correcao_xml.py`, `tests/test_correcao_gravacao.py`, `tests/construtores.py`, `pytest.ini`) e acrescenta requisitos a dois ficheiros do lote 1b, que o criador está a escrever: `tests/test_correcao_reais.py` (E-129, secção 7.4) e, só com a marca `p40`, `tests/test_web_formulario.py` e `tests/test_correcao_reais.py` (E-124, secção 2.4). **Não toca** em `app/web/` (rotas, templates, JavaScript, CSS): a recusa nova do E-129 chega à interface como as outras `Recusa` 409 de `abrir` (página de erro com o motivo), sem código novo. Se o 1b já chamar `gerar` fora de `app/correcao/`, isso é condição de paragem (o mecanismo só se usa por `abrir`/`calcular`/`gravar`).
3. Ordem sugerida: E-129 (muda a assinatura de `gerar`), depois E-126, E-124, E-125, E-127, E-128. Um só ponto de entrega para os seis (secção 8).

## 1. Resumo

| Erro | Causa | Onde estava o erro | Quem corrige | Toca o 1b? |
|---|---|---|---|---|
| E-124 | O plano prometeu que uma resposta à P-40 diferente do pressuposto muda "o `formularios.yaml` e um teste", mas mandou escrever os testes sobre a definição do perfil, com [E] e [H] calculadas: mudam 16 testes no 1a, mais os do 1b. O auxiliar do teste 12 parte com o YAML alterado (`KeyError`) | Plano (§2, §5.8, 7.2 teste 1, 7.3 teste 12) e teste (`_form_com_e_h_editaveis`) | Planeador (plano e `DUVIDAS.md`, aplicado); criador (marca `p40`, teste 12) | Sim: a marca `p40` nos testes do 1b que dependam do pressuposto |
| E-125 | Os testes de agregação só editam a primeira rubrica de uma agregadora (`DTAS111`) e uma agregadora de rubrica única (`DTAS151`); nenhum teste põe valores em elementos que não são os primeiros | Plano (7.3 não pedia este caso; a 10.6 pedia a mutação) | Criador (teste novo) | Não |
| E-126 | Os valores sintéticos já estão na forma canónica `0.00`: reescrever todas as células dá o mesmo texto | Plano (teste 14 sem valores não canónicos) | Criador (teste alterado) | Não |
| E-127 | A asserção compara um caminho com `\\` com `as_posix()` e passa só pelo `or` | Teste | Criador | Não |
| E-128 | `arquivar` corre antes da segunda verificação "a versão de partida ainda é a última" | Código (a 5.6 do plano não fixava onde fica a segunda verificação) | Criador (código e teste); planeador (5.6, aplicado) | Não |
| E-129 | A F4a-T4 mandou escrever sempre a declaração da assinatura A (`utf-8`, LF) e tomou-a por "a do SAP"; nos DTAS reais (todos com a assinatura B) isso dá uma forma híbrida que o S3CP nunca recebeu, e o `lxml` troca os CRLF por LF. Contra o "tudo o resto fica como está" da própria F4a-T4 e a restrição 5 | Plano (F4a-T4, 5.5, testes 14 e 16) | Planeador (plano, aplicado); criador (código e testes) | Sim: `tests/test_correcao_reais.py` (testes 33 e 34) |

**Nenhuma pergunta nova à pessoa** e nenhuma dúvida nova (secção 7.6 explica porque o E-129 não é pergunta).

## 2. E-124 — o custo de mudar a P-40

### 2.1 Confirmação

Reproduzido pelo planeador numa cópia de `app/`, `tests/` (sem `fixtures_reais/`) e `pytest.ini` no scratchpad, com o `.venv` do projeto, a correr `tests/test_correcao_definicao.py`, `test_correcao_grelha.py`, `test_correcao_xml.py`, `test_correcao_gravacao.py` e `test_web.py`. Sem mudanças falham 2 testes de `test_web.py` que dependem de ficheiros fora da cópia (`arrancar.py`); descontados esses:

| YAML da cópia | Testes que falham |
|---|---|
| sem `formula` em [E] | 6: `test_correcao_definicao.py::test_o_ficheiro_do_perfil_carrega_com_o_dtas_do_layout`; `test_correcao_grelha.py::test_e_calcula_se_na_linha_partilhada_da_agregadora_igual_a_rubrica`, `::test_p40_por_dados_e_e_h_editaveis_sem_mudar_o_codigo`, `::test_celulas_calculadas_e_agregadoras_nao_aceitam_valores`; `test_correcao_gravacao.py::test_abrir_mostra_os_valores_do_ficheiro_e_as_regras`, `::test_valor_invalido_ou_para_celula_nao_editavel_e_recusado[celula4-5.00]` |
| sem `formula` em [H] | 15: os 4 primeiros acima, mais `test_correcao_grelha.py::test_a_de_dtas111_propaga_se_a_f_e_h_e_aos_agregados_e_a_soma`, `::test_valor_negativo_que_o_xsd_aceita_propaga_se_sem_trocar_sinais`; `test_correcao_xml.py::test_so_mudam_os_elementos_das_celulas_que_mudaram`, `::test_valores_com_duas_casas_e_ponto`, `::test_partida_indentada_com_tabulacoes_e_crlf_e_partida_numa_linha`; `test_correcao_gravacao.py::test_abrir_mostra_os_valores_do_ficheiro_e_as_regras`, `::test_calcular_mostra_diferencas_face_ao_sap_sem_gravar`, `::test_gravar_valido_cria_a_versao_correcao_com_alteracoes_e_revalidacao`, `::test_a_versao_gravada_e_a_que_o_formulario_abre_a_seguir`, `::test_reversao_volta_ao_original_do_sap`, `::test_o_formulario_corrige_um_ficheiro_com_erro_de_regra_e_a_revalidacao_da_o_estado` |
| sem `formula` nas duas | 16: a união das duas listas |

O `test_p40_por_dados_…` falha nos três casos com `KeyError` em `_form_com_e_h_editaveis` (`tests/test_correcao_grelha.py` l. 186–191: `del coluna["formula"]` numa coluna que já não a tem). Os números coincidem com os do validador. O código de `app/correcao/` não muda em nenhum dos casos (confirmado: nenhuma falha é de código).

### 2.2 Causa

O erro é do plano. A 5.8 e a §2 mediram o custo só pelo código ("`app/correcao/` não muda"), que é verdade, e esqueceram que o próprio plano (secção 7: valores esperados escritos à mão sobre o DTAS do perfil) fixa nos testes o comportamento do perfil com [E] e [H] calculadas. Esses testes **devem** mudar com outra resposta: provam o que o formulário faz hoje com os dados do perfil, e o que faz muda. A promessa "um teste" era falsa; a correção não é esconder essa dependência, é dizê-la e torná-la verificável. Além disso o teste 12, que existe para provar as duas formas por dados, dependia do estado do YAML (o auxiliar e a recusa final de [E] sobre `FORM`).

### 2.3 Correção nos documentos (planeador, aplicada)

- `F4a_plano.md` §2 (parágrafo "P-40"), 5.8, 7.2 (teste 1), 7.3 (teste 12), 10.1, 10.9: uma resposta diferente do pressuposto muda o `formularios.yaml` (tirar a chave `formula` da coluna) **e as expectativas dos testes marcados `p40`**; o código de `app/correcao/` não muda; no 1a falhavam 16 testes e, com o teste 12 tornado independente (2.4), ficam 15 marcados; o número no fim do lote 1 conta-o o validador (`pytest -m p40 --collect-only -q`) e é esse que o gestor diz à pessoa. Estimativa do planeador, sem medição: cerca de um dia de semana (plano de correção com os valores esperados novos escritos à mão, alteração dos testes, verificação). Com a resposta até 15/12, cabe antes de 21/12.
- `DUVIDAS.md`, P-40, "O que muda com outra resposta": o mesmo texto, sem o "e um teste".

### 2.4 Correção nos testes (criador)

1. **`pytest.ini`:** registar a marca, sem mudar mais nada (nem `addopts`):

   ```ini
   markers =
       p40: o resultado depende de [E] e [H] do DTAS do NT2017 serem calculadas no formularios.yaml (pressuposto da P-40; docs/planos/E-124_correcao.md)
   ```

2. **Marcar com `@pytest.mark.p40`** cada teste cujo resultado dependa de [E] ou [H] terem `formula` no `formularios.yaml` do perfil; num teste parametrizado, só os casos que dependem (`pytest.param(..., marks=pytest.mark.p40)`; no `test_valor_invalido_ou_para_celula_nao_editavel_e_recusado`, só o caso `(("registos", "DTAS111", "E"), "5.00")`). No 1a são os 16 da 2.1 menos o teste 12 (que deixa de depender: ponto 3) — 15. **No 1b**, o criador marca da mesma forma os testes de `tests/test_web_formulario.py` e de `tests/test_correcao_reais.py` que dependam do pressuposto (pelo plano, pelo menos os testes 27, 28, 30 e 34; o 33, fidelidade, não depende, porque lê [E] e [H] do ficheiro quando são editáveis). Regra: **marcado se e só se** falha com alguma das três variantes do YAML da 2.1. Nenhum teste muda de expectativa por este ponto. Os testes novos desta correção (3.2, 6.3 e os novos da 7.4) foram desenhados para não depender da P-40 e não levam a marca; o teste 14, alterado pelo E-126, já a leva.
3. **Teste 12 independente do YAML.** Substituir `_form_com_e_h_editaveis` por um auxiliar que parte do `formularios.yaml` do perfil e **fixa** as duas colunas, em vez de assumir o estado delas: para [E] e para [H], `coluna["formula"] = <texto>` quando se pede calculada e `coluna.pop("formula", None)` quando se pede editável. Parametrizar o teste 12 nas três formas da 5.8, com os valores esperados à mão (DTAS sintético a zeros, edições só em `DTAS111`):

   | Variante | Editáveis (ordem) | Calculadas | Edição | Esperado em `DTAS111`, `DTAS11`, `DTAS1` e na Soma |
   |---|---|---|---|---|
   | [E] editável, [H] calculada | `A, B, 1, 2, 3, 4, D, E` | `F, G, H` | [E] = `7.00` | [E] = `7.00`; [H] = `0.00` |
   | [E] calculada, [H] editável | `A, B, 1, 2, 3, 4, D, H` | `E, F, G` | [H] = `99.00` | [H] = `99.00`; [E] = `0.00` |
   | as duas editáveis | `A, B, 1, 2, 3, 4, D, E, H` | `F, G` | [E] = `7.00`, [H] = `99.00` | [E] = `7.00`; [H] = `99.00` |

   Em todas: [F] e [G] de `DTAS111` a `0.00`; o XML gerado (com a assinatura nova de `gerar`, E-129) passa as DTAS-001 e 002 e não tem ocorrências de nível 1 ou 2. A parte final ("com a definição do pressuposto, um valor enviado para [E] é recusado", F4a-T2) usa o auxiliar com as duas fórmulas do pressuposto (`"[2] + [3] + [4] - [D]"` e `"[F] + [G]"`, escritas no teste), não `FORM`. O teste 12 **não** leva a marca `p40` e passa nos quatro estados do YAML (o atual e os três da 2.1).

### 2.5 Verificação (validador)

1. `pytest` completo passa; `& .\.venv\Scripts\python.exe -m pytest -m p40 --collect-only -q` lista os marcados (15 no 1a, mais os do 1b); o número total vai para o gestor (paragem, `F4a_plano.md` 10.9).
2. Numa cópia fora do repositório, para cada uma das três variantes do YAML da 2.1: `pytest -m "not p40"` (ficheiros de correção e web) passa, sem `KeyError` nem erros de recolha; e cada teste marcado `p40` falha em pelo menos uma das três (a marca não está a mais).
3. O teste 12 corre as três formas (`-v` mostra três casos) e passa nos quatro estados do YAML.

## 3. E-125 — sinal dos elementos que não são os primeiros

### 3.1 Confirmação e causa

Confirmado por leitura: `tests/test_correcao_grelha.py` só edita `DTAS111` (primeiro elemento de `DTAS11`; teste 8, teste 10) e `DTAS151` (única rubrica de `DTAS15`; teste 9); com os outros a zero, trocar o sinal de `DTAS112`, `DTAS122`, `DTAS132`, `DTAS133`, `DTAS172` ou `DTAS222` na fórmula não muda nenhum resultado. O mesmo vale para as agregadoras que não são as primeiras das macros, exceto `DTAS15` (teste 9). O plano (7.3) não pedia o caso, embora a 10.6 pedisse a mutação: erro do plano.

### 3.2 Correção (criador): um teste novo em `tests/test_correcao_grelha.py`

`test_cada_elemento_das_formulas_da_tabela_entra_com_o_seu_sinal` — DTAS sintético a zeros (`construtor.dtas()`), definição do perfil; põe o [A] de cada uma das 20 rubricas numa potência de 2 distinta (a soma de potências de 2 distintas com sinais trocados nunca dá a mesma soma, por isso qualquer sinal trocado se vê); `recalcular`; afirma o [A] das 14 agregadoras, das 2 macros e da "Soma" com os valores abaixo, **escritos à mão no teste**. Só a coluna [A] (editável com qualquer resposta à P-40): o teste não leva a marca `p40`.

Fórmulas conferidas pelo planeador na tabela `NT2017n1_RubricasDTAS.xml` (2026-11-30): todas com sinal `+`; `DTAS11 = 111 + 112`, `DTAS12 = 121 + 122`, `DTAS13 = 131 + 132 + 133`, `DTAS17 = 171 + 172`, `DTAS22 = 221 + 222`, as outras 9 agregadoras com uma só rubrica; `DTAS1 = DTAS11 + … + DTAS19`, `DTAS2 = DTAS21 + … + DTAS25`.

| Rubrica | [A] | Rubrica | [A] |
|---|---|---|---|
| DTAS111 | 1.00 | DTAS181 | 4096.00 |
| DTAS112 | 2.00 | DTAS191 | 8192.00 |
| DTAS121 | 4.00 | DTAS211 | 16384.00 |
| DTAS122 | 8.00 | DTAS221 | 32768.00 |
| DTAS131 | 16.00 | DTAS222 | 65536.00 |
| DTAS132 | 32.00 | DTAS231 | 131072.00 |
| DTAS133 | 64.00 | DTAS241 | 262144.00 |
| DTAS141 | 128.00 | DTAS251 | 524288.00 |
| DTAS151 | 256.00 | | |
| DTAS161 | 512.00 | | |
| DTAS171 | 1024.00 | | |
| DTAS172 | 2048.00 | | |

| Agregado | [A] esperado | Agregado | [A] esperado |
|---|---|---|---|
| DTAS11 | 3.00 | DTAS21 | 16384.00 |
| DTAS12 | 12.00 | DTAS22 | 98304.00 |
| DTAS13 | 112.00 | DTAS23 | 131072.00 |
| DTAS14 | 128.00 | DTAS24 | 262144.00 |
| DTAS15 | 256.00 | DTAS25 | 524288.00 |
| DTAS16 | 512.00 | **DTAS1** (macro) | **16383.00** |
| DTAS17 | 3072.00 | **DTAS2** (macro) | **1032192.00** |
| DTAS18 | 4096.00 | **Soma** | **1048575.00** |
| DTAS19 | 8192.00 | | |

Conferência: `DTAS1` = 2^14 − 1; `DTAS2` = 2^20 − 2^14; Soma = 2^20 − 1. O teste afirma também que o [A] das 20 rubricas ficou como foi posto.

### 3.3 Verificação (validador)

O teste existe e passa. Mutações numa cópia, uma de cada vez, sem os reais: trocar o sinal (na tabela da cópia, `<Sinal> + </Sinal>` → `<Sinal> - </Sinal>`, ou no código que aplica o sinal) de cada elemento que não é o primeiro — `DTAS112`, `DTAS122`, `DTAS132`, `DTAS133`, `DTAS172`, `DTAS222` nas agregadoras, `DTAS12` a `DTAS19` em `DTAS1`, `DTAS22` a `DTAS25` em `DTAS2` — e cada uma tem de fazer falhar este teste. (Se a mutação for na tabela, outros testes também podem falhar; o que conta é que este falhe.)

## 4. E-126 — reescrever só as células que mudam

### 4.1 Confirmação e causa

Confirmado por leitura: o construtor sintético escreve todos os valores como `0.00` (`tests/construtores.py`), que é exatamente o que `texto_do_valor` escreveria; por isso, tirar a condição de `app/correcao/xml.py` l. 38 (`valores_partida[celula] == valor`) e reescrever todas as células não muda nenhum texto e nenhum teste falha. O código está certo por leitura. Erro do plano (teste 14 sem valores em forma não canónica).

### 4.2 Correção (criador): partida com textos não canónicos no teste 14

Em `tests/test_correcao_xml.py`, o teste 14 (`test_so_mudam_os_elementos_das_celulas_que_mudaram`) passa a partir de um DTAS sintético em que alguns valores estão escritos numa forma **que o XSD aceita** mas que não é a canónica. O `DecimalS3CP` é `xs:decimal` com o padrão `\-?\d+\.\d{2}` (`NT2017n1_01_TiposDadosS3CP.xsd`, l. 24–31): os espaços das pontas são retirados antes do padrão (o `xs:decimal` colapsa espaços; o BA real tem valores com espaços à esquerda e passa no XSD, `CLAUDE.md`), e `00.00` e `-0.00` cumprem o padrão. Os textos, todos de valor zero (`ler` lê-os como `0.00`):

| Célula | Texto na partida | Muda com a edição do teste 8? |
|---|---|---|
| `DTAS112` [A] (registo) | `"  0.00"` | não |
| `DTAS112` [H] (registo) | `"00.00"` | não |
| `DTAS12` [A] (agregadora) | `"-0.00"` | não |
| `DTAS2` [H] (macro) | `"0.00 "` | não |
| `DTAS111` [A] (registo) | `" 0.00"` | sim, para `"10.00"` |
| `DTAS11` [A] (agregadora) | `"000.00"` | sim, para `"10.00"` |

O teste: (1) confirma que a partida passa no XSD de trabalho (`validar_xsd(...) == []`); (2) aplica a edição do teste 8 ([A] de `DTAS111` = `10.00`); (3) os 9 elementos que mudam têm o texto `"10.00"`; **todos os outros elementos têm `text` e `tail` iguais, como texto, aos da partida** (a comparação que o teste já faz, agora com textos que uma reescrita mudaria), incluindo os quatro da tabela que não mudam; (4) o XML gerado passa na validação completa, estado `VALIDO`.

O construtor pode ganhar um parâmetro para isto, ou o teste altera os textos com `lxml` e volta a serializar com o mesmo prefixo (`<?xml version="1.0" encoding="utf-8"?>` sem LF, como em `construtores._documento`); o criador escolhe. Se o passo (1) mostrar que o XSD recusa algum destes textos, o criador não o troca por outro: para e relata (é erro deste plano).

### 4.3 Verificação (validador)

O teste passa. Mutação: em `xml.py`, escrever o texto em todas as células (tirar a condição de igualdade) → este teste falha (e também o teste de ida e volta do E-129, 7.4).

## 5. E-127 — asserção que passava pelo `or`

### 5.1 Confirmação e causa

Confirmado por leitura: `tests/test_correcao_gravacao.py` l. 264–266 compara `(f"2026\\001\\{v2.sha256}\\{NOME}", …)` com entradas de `instantaneo()["arquivo"]`, que usam `relative_to(...).as_posix()` (l. 51–54), com `/`; o primeiro ramo nunca é verdadeiro e a asserção passa só por `or len(...) == len(...) + 1`. Erro de teste.

### 5.2 Correção (criador)

Substituir as l. 263–266 por duas asserções, sem `or`, com o caminho escrito à mão em forma POSIX:

```python
depois = amb.instantaneo()["arquivo"]
assert [c for c in depois if c not in antes["arquivo"]] == [(f"2026/001/{v2.sha256}/{NOME}", v2.sha256)]
assert len(depois) == len(antes["arquivo"]) + 1
```

### 5.3 Verificação (validador)

O teste passa. Mutações: (a) escrever o caminho esperado com `\\` → falha; (b) numa cópia, fazer a gravação deixar um segundo ficheiro no arquivo (por exemplo, arquivar também o original com outro nome) → falha.

## 6. E-128 — ficheiro órfão no arquivo numa recusa tardia

### 6.1 Confirmação e causa

Confirmado por leitura de `app/correcao/gravacao.py`: `arquivar` (l. 373–378) corre antes da segunda verificação "outro processo gravou entretanto" (l. 381–385); se esta recusar, a versão não se cria mas o ficheiro fica no arquivo, contra "recusado, não grava nada" (F4a-T5). Só acontece com dois processos sobre a mesma base: no mesmo processo o `BLOQUEIO` (F1-D6, `threading.Lock`) e a primeira verificação, em `_carregar`, já excluem o caso. A 5.6 do plano não dizia onde fica a segunda verificação (lacuna do plano); a ordem é erro de código.

### 6.2 Correção (criador)

Em `_gravar`, abrir a sessão que cria a versão **antes** de `arquivar`, e por esta ordem: (1) reler a última versão do ficheiro e recusar com 409 (`_MENSAGEM_DESATUALIZADO`) se não for `numero_base`; (2) `arquivar` (com as recusas de `ErroArquivo`/`OSError` como estão); (3) criar a `Versao`, as `Alteracao`, a auditoria, o estado e o commit, como hoje. Nenhuma outra mudança.

**Limite que fica (registar em `docs/DECISOES.md`, I- seguinte):** com dois processos, entre a releitura (1) e o commit (3) outro processo ainda pode criar a mesma versão; o commit falha pela restrição única `(ficheiro_id, numero)` (`app/core/modelos.py` l. 98) e o ficheiro pode ficar no arquivo sem versão. É o mesmo limite da receção (`leitura.py`, `_registar_ficheiro`: `arquivar` antes do commit). Não se trata agora: a aplicação corre num só processo (F1-D6) e o arquivo é endereçado pelo conteúdo e nunca sobrescrito, por isso um ficheiro sem versão não muda nenhum dado registado.

### 6.3 Teste novo (criador), em `tests/test_correcao_gravacao.py`

`test_partida_desatualizada_por_outro_processo_nao_deixa_nada_no_arquivo`: simula outro processo **entre** a primeira verificação (em `_carregar`) e a segunda. Por exemplo, substituir com `monkeypatch` o `validar` de `app.correcao.gravacao` (que `_gravar` chama entre as duas) por uma função que chama o verdadeiro e, na primeira chamada, cria noutra sessão da mesma fábrica uma `Versao` 2 do ficheiro (origem `SAP`, `sha256` e `caminho_arquivo` inventados, `autor` `"outro"`) e faz commit. Depois `amb.gravar({A_111: "10.00"}, numero_base=1)`: recusada com 409 e "mudou entretanto"; e, comparado com o `instantaneo()` tirado antes da gravação (a versão inserida pelo "outro processo" acrescentada às `versoes` esperadas): nenhuma `Alteracao`, nenhuma auditoria nova, o estado igual e **o `arquivo` igual** (nenhum ficheiro novo). O ponto de inserção pode ser outro, se o criador reorganizar `_gravar`, desde que fique entre as duas verificações.

### 6.4 Verificação (validador)

O teste passa; com a ordem antiga (`arquivar` antes da releitura), numa cópia, falha pelo `arquivo`. Por leitura: em `_gravar`, a releitura vem antes de `arquivar`, e nenhuma recusa depois de `arquivar` além das do próprio `arquivar`. O limite da 6.2 está registado em `docs/DECISOES.md`.

## 7. E-129 — declaração e fins de linha da versão de correção

### 7.1 Confirmação

Confirmado por leitura: a F4a-T4 do plano manda escrever `<?xml version="1.0" encoding="utf-8"?>` + LF + a raiz serializada pelo `lxml`, e a 5.5 dá o mesmo código; `app/correcao/xml.py` l. 18 e 42 fazem exatamente isso. O `lxml` normaliza CRLF para LF ao ler, e a I-59 registou-o. A L6 2.1.3 diz que os **10 DTAS reais** têm todos a assinatura B: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`, CRLF, tabulações, `<DTAS xmlns:xsi="…">`. Logo, a versão `CORRECAO` de um DTAS real tem a declaração da assinatura A e o corpo da B com LF: uma forma que não está em nenhum ficheiro recebido pelo S3CP.

### 7.2 Causa e decisão

**Erro do plano, não pergunta à pessoa.** A F4a-T4 contradiz-se: diz "tudo o resto fica como está" e, ao mesmo tempo, fixa uma declaração, justificando-a como "a do SAP (assinatura A)". A justificação parte de uma premissa errada para o DTAS: a assinatura A é a dos outros tipos, e todos os DTAS que o S3CP recebeu vêm com a B (a L6 2.5.2 já avisava que a assinatura não prova quem editou). Não é matéria contabilística nem leitura da norma: é fidelidade técnica ao ficheiro de partida, que a F4a-T4 e a restrição 5 ("nada é corrigido em silêncio") já decidem — a declaração e os fins de linha mudavam sem linha de alteração. Mantê-los é também a única forma com prova de aceitação: é a forma exata dos DTAS que o S3CP recebeu, com valores diferentes. A forma híbrida não tem prova nenhuma, e não há como a obter sem um envio real.

**Protótipo do planeador (2026-11-30, só leitura, `lxml` e o `.venv` do projeto, script no scratchpad):** para cada um dos 101 XML de reporte de `tests/fixtures_reais/2026_plana/` (os 99 reportes e os 2 `_ant`), prefixo (os bytes antes da etiqueta de abertura da raiz) + `etree.tostring(raiz, encoding="utf-8")`, com cada `\n` trocado por `\r\n` quando o troço da raiz no original tem `\r\n`, + sufixo (os bytes depois da etiqueta de fecho da raiz) **reproduz o ficheiro byte a byte nos 101**, incluindo os 10 DTAS e os 3 DDORC com a assinatura B e o BA de uma só linha. Prefixos encontrados: declaração A sem nada a seguir (BA, BLC, DR), declaração A + LF (os outros tipos com a assinatura A), declaração B + CRLF (DTAS e 3 DDORC); sufixo vazio em todos.

### 7.3 Correção no plano (planeador, aplicada)

F4a-T4 reescrita (`F4a_plano.md` 4.2), 5.5, 5.6 (a recusa nova em `abrir`), testes 14 e 16 (7.4), 33 e 34 (7.8), 10.5 e 10.6. Texto da F4a-T4 nova, em resumo: o XML gera-se a partir dos **bytes** da versão de partida; só muda o texto das células cujo valor muda; tudo o resto fica byte a byte como está, incluindo a declaração XML, o que vem antes e depois da raiz, os fins de linha e as tabulações; se a aplicação não conseguir reproduzir os bytes de partida sem mudanças, o formulário não abre esse ficheiro (409) e nada se grava. A I-59 fica substituída.

### 7.4 Correção no código e nos testes (criador)

**`app/correcao/xml.py`:**

- `gerar(dados_partida: bytes, formulario, valores_partida, valores_novos) -> bytes` (recebe os bytes, não a árvore). Lê a árvore dos bytes (com o mesmo `XMLParser(resolve_entities=False, no_network=True)` de `gravacao._arvore`), altera os textos como hoje (só as células cujo valor muda) e devolve `prefixo + corpo + sufixo`: `prefixo` = os bytes de partida antes da etiqueta de abertura da raiz; `sufixo` = os bytes de partida depois da etiqueta de fecho da raiz; `corpo` = `etree.tostring(raiz, encoding="utf-8")`, com `\n` → `\r\n` se o troço da raiz nos bytes de partida contiver `\r\n`.
- **Condição de reprodução:** a mesma operação sem nenhuma mudança tem de dar exatamente `dados_partida`; se não der, `gerar` levanta a exceção nova `FormaNaoReproduzivel` (com uma frase sobre o que não se reproduz, sem valores). A verificação corre dentro de `gerar`, sempre.
- Sai a constante `DECLARACAO`. Nada muda em `texto_do_valor`.

**`app/correcao/gravacao.py`:**

- `_Contexto` guarda também os bytes da última versão (`dados_ultima`); `_vista` e `_gravar` chamam `gerar(ctx.dados_ultima, …)`.
- Em `_carregar`, depois da leitura da estrutura (F4a-T9), chamar `gerar` sem mudanças (valores da última versão nos dois argumentos); `FormaNaoReproduzivel` → `Recusa` 409: "A aplicação não consegue gravar uma correção deste ficheiro mudando só os valores corrigidos (a forma do XML não se reproduz byte a byte: <motivo>). Corrija-o na origem, como até agora." — o formulário não abre, `calcular` e `gravar` recusam e nada muda. A ordem das recusas da I-63 ganha esta a seguir à estrutura.
- A regra da F4a-T5 (todos os valores iguais aos do SAP → os bytes do original SAP) fica como está.

**`tests/construtores.py` (ou auxiliares nos testes, à escolha do criador):** duas transformações de um DTAS sintético, para os testes abaixo: forma A2 (`<?xml version="1.0" encoding="utf-8"?>` + `\n` + raiz numa linha) e forma B (`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>` + `\r\n` + `<DTAS xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">`, indentado com tabulações, CRLF em todas as linhas: a assinatura B da L6 2.1.3). A forma do construtor atual é a A1 (declaração e raiz sem nada entre elas).

**Testes em `tests/test_correcao_xml.py`** (1a; `gerar` recebe bytes em todos):

| # | Teste | O que afirma |
|---|---|---|
| 14 (muda) | `test_so_mudam_os_elementos_das_celulas_que_mudaram` | Além do E-126: `saida.startswith(b'<?xml version="1.0" encoding="utf-8"?><DTAS>')` (o prefixo do construtor, escrito à mão) e sem BOM. Sai a asserção sobre `DECLARACAO` |
| (muda) | `test_sem_mudancas_a_arvore_fica_igual` | Parametrizado nas formas A1, A2 e B: `gerar` sem mudanças devolve **exatamente** os bytes de partida |
| 16 (muda) | `test_partida_indentada_com_tabulacoes_e_crlf_e_partida_numa_linha` | A partida "indentada" passa a ser a forma B completa. Além do que já afirma: a saída começa pelos bytes `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n<DTAS xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">` (escritos à mão); `saida.count(b"\r\n") == dados.count(b"\r\n")` e `saida.count(b"\n") == saida.count(b"\r\n")` (nenhum LF sozinho); `b"\r\n\t<Cabecalho>\r\n\t\t<Entidade>"` está na saída |
| novo | `test_ida_e_volta_da_os_bytes_de_partida` | Nas formas A1, A2 e B, com a edição do teste 8: `v2 = gerar(partida, …, valores_partida, novos)`; `v2 != partida`; `gerar(v2, …, novos, valores_partida) == partida`. Sem contar as células que mudam (esse número depende da P-40; o teste 14 já o fixa), para o teste não precisar da marca `p40` |
| novo | `test_partida_que_nao_se_reproduz_levanta_erro` | Forma B com um único `\r\n` trocado por `\n` (fins de linha mistos): `gerar` levanta `FormaNaoReproduzivel`, com ou sem mudanças |

O teste 12 (E-124) e os outros de `test_correcao_xml.py` e `test_correcao_grelha.py` que chamam `gerar` passam a dar-lhe os bytes.

**Testes em `tests/test_correcao_gravacao.py`** (1a):

- `test_dtas_na_forma_b_grava_a_versao_com_a_mesma_declaracao_e_crlf`: `Ambiente` com o DTAS sintético na forma B; `gravar({A_111: "10.00"})` → os bytes da versão 2 no arquivo começam pelos mesmos bytes da forma B até à etiqueta de abertura da raiz (escritos à mão, como no teste 16), têm o mesmo número de `\r\n` que a versão 1 e nenhum `\n` sozinho. Sem contar as células que mudam, para não depender da P-40 (sem marca `p40`).
- `test_ficheiro_que_nao_se_reproduz_nao_abre_e_nada_muda`: `Ambiente` com a forma B de fins de linha mistos (o ficheiro passa no XSD e fica `VALIDO` na receção); `abrir` → `Recusa` 409 com "byte a byte" no motivo; `gravar` → recusada 409; `instantaneo()` igual ao de antes.

**Testes em `tests/test_correcao_reais.py` (1b; o criador acrescenta-os ao escrever o ficheiro):**

- Teste 33 (fidelidade): para cada um dos 10 DTAS, também `gerar(bytes, …, valores, valores) == bytes` (reprodução byte a byte, sem `FormaNaoReproduzivel`).
- Teste 34 (ponta a ponta): a versão `CORRECAO` tem, como o ficheiro real, os mesmos bytes antes da etiqueta de abertura da raiz (comparados no teste a partir do próprio ficheiro, sem os escrever) e o mesmo número de `\r\n`, nenhum `\n` sozinho; e `gerar` da versão `CORRECAO` de volta aos valores do ficheiro real dá os bytes do ficheiro real.

**`docs/DECISOES.md` (criador):** a I-59 passa a "substituída pela correção do E-129 (`docs/planos/E-124_correcao.md`, 7.4)"; uma I- nova com a forma da reprodução (prefixo, corpo, sufixo, CRLF, condição de reprodução) e o lugar da recusa na ordem da I-63.

### 7.5 Verificação (validador)

1. Os testes da 7.4 existem e passam (com os reais presentes, os 10 DTAS reproduzem-se byte a byte e o teste 34 confirma a declaração e os CRLF do real).
2. Por leitura de `xml.py`: nenhuma declaração escrita pelo código; a condição de reprodução corre sempre dentro de `gerar`.
3. Mutações numa cópia, uma de cada vez, cada uma tem de fazer falhar pelo menos um teste **sem os reais**: (a) voltar a escrever a declaração fixa `<?xml version="1.0" encoding="utf-8"?>\n`; (b) não repor os CRLF; (c) não verificar a reprodução (devolver o resultado sem a comparar); (d) reescrever o texto de todas as células (E-126); (e) `abrir` sem a recusa da forma não reproduzível.
4. Confirmar que o S3CP nunca é contactado e que nenhum teste escreve um valor real (procura como na 10.7 do `F4a_plano.md`).

### 7.6 Porque não vai à pessoa

A pessoa não tem de escolher entre a forma híbrida e a forma do ficheiro de partida: a F4a-T4 ("tudo o resto fica como está") e a restrição 5 já decidem, e a forma do ficheiro de partida é a única que o S3CP já recebeu nesse tipo. O que a pessoa fica a saber na paragem (10.9): a versão de correção é o ficheiro de partida com os valores corrigidos e mais nada, byte a byte; um ficheiro cuja forma a aplicação não reproduz não abre no formulário (nos 101 reais, nenhum). Não se regista dúvida nem pressuposto novo.

## 8. Ponto de entrega e testes existentes que mudam

**Testes existentes que mudam por esta correção (e só estes):**

| Teste | Muda porquê |
|---|---|
| `test_correcao_grelha.py::test_p40_por_dados_e_e_h_editaveis_sem_mudar_o_codigo` | E-124 (auxiliar, parametrização, recusa final) e E-129 (bytes em `gerar`) |
| `test_correcao_xml.py::test_so_mudam_os_elementos_das_celulas_que_mudaram` | E-126 e E-129 |
| `test_correcao_xml.py::test_sem_mudancas_a_arvore_fica_igual` | E-129 |
| `test_correcao_xml.py::test_partida_indentada_com_tabulacoes_e_crlf_e_partida_numa_linha` | E-129 |
| `test_correcao_xml.py`, os outros que chamam `gerar` (`test_a_arvore_de_partida_nao_e_alterada`, `test_valores_com_duas_casas_e_ponto`, `test_passa_no_xsd_…`) | E-129: só o argumento (bytes) e o que daí decorre. `test_a_arvore_de_partida_nao_e_alterada` perde o objeto (`gerar` deixa de receber a árvore e `bytes` não se alteram): o criador retira-o e di-lo no ponto de entrega |
| `test_correcao_gravacao.py::test_gravar_valido_cria_a_versao_correcao_com_alteracoes_e_revalidacao` | E-127 |
| Os 15 testes da 2.1 (menos o 12) | E-124: só a marca `p40`, sem mudar asserções |

Qualquer outro teste existente que falhe é condição de paragem (S1 do `F4a_plano.md`).

**Ponto de entrega (junto com o do lote 1b ou antes, como o gestor indicar):** saída do `pytest` completo (0 saltados com `tests/fixtures_reais/` presente); a lista dos testes `p40` (`pytest -m p40 --collect-only -q`); a lista dos testes que mudaram (só os da tabela); as I- novas em `docs/DECISOES.md`; `git status --porcelain --untracked-files=all`.

## 9. Documentos do planeador alterados (aplicado em 2026-11-30)

| Documento | O quê |
|---|---|
| `docs/planos/F4a_plano.md` | Nota de correção no cabeçalho; §2 (parágrafo P-40); F4a-T4 (reescrita) e F4a-T5 (a recusa nova); 5.5; 5.6 (`gravar`: releitura antes de `arquivar`; `abrir`: recusa da forma não reproduzível); 5.8; 7.2 (teste 1); 7.3 (teste 12 e teste novo do E-125); 7.4 (testes 14 e 16 e os novos); 7.5 (testes novos do E-128 e do E-129); 7.8 (testes 33 e 34); 10.1, 10.5, 10.6 e 10.9 |
| `docs/DUVIDAS.md` | P-40, "O que muda com outra resposta" (sem "e um teste"; a marca `p40`; a estimativa) |

Não tocados: `MEGA_PROMPT.md`, `CLAUDE.md`, `docs/ERROS.md`, `docs/DECISOES.md`, `docs/PLANO.md`, `app/`, `tests/`, `scripts/`, `pytest.ini`.
