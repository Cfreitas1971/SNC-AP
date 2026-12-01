# Plano de correção — E-149 a E-155 (verificação da tarefa 0 e dos lotes 2 e 3 da E6a)

> Planeador, 2026-12-01. Executa: `criador` (§1, §2, §3, §5 e §6; os §4, §7 e §8 já estão feitos pelo planeador nos documentos). Verifica: `validador`. Erros em `docs/ERROS.md`: E-149 a E-154 (validador, verificação da tarefa 0 e dos lotes 2 e 3 contra `docs/planos/F4a_lotes2e3_plano.md`; veredicto "COM ERROS", seis erros menores, `pytest` 1163 passados) e E-155 (planeador, ao escrever este plano).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais** (só nomes de campos, contagens de fins de linha e valores inventados para testes sintéticos).
> Não muda código de `app/`: só testes (acrescentar asserções e dois testes novos), os fins de linha de três ficheiros de teste e documentação. Nenhuma rota, regra, decisão F4a-T ou dado do perfil muda.
> **Corrigido pelo planeador em 2026-12-01, depois da reverificação (`docs/planos/E-156_correcao.md`):** §6.1, §6.2, §6.3, §6.4 e §9, porque o teste 66 já conferia o ficheiro real (E-157). As mutações dos §1.4, §2.4 e §3.4 fazem-se sempre numa cópia fora do projeto, com caminhos absolutos para a cópia, e nunca na árvore real, seja quem for que as corra (E-156; regra 14 do `docs/planos/F4a_plano.md`; `docs/PLANO.md` §6).
> **Nota (2026-12-01, E-158):** os §1 e §3 descrevem os testes do DFC com `DFCX08` editável na coluna N (`TotalAnoCorrente`), como estavam quando este plano foi executado. A pessoa corrigiu depois a coluna para a N-1 (`TotalAnoAnterior`). As mesmas verificações valem com a célula editável na N1, e as agregadoras sem fórmula só de leitura do teste 60 passam a incluir `DFCX08` e `DFCX09` na N (`docs/planos/F4a_lotes2e3_plano.md`, secção 9).
> Regras: as da secção 0 do `docs/planos/F4a_plano.md` e do `docs/planos/F4a_lotes2e3_plano.md` (sem commits; o servidor da pessoa não se toca nem recebe pedidos; isolamento dos testes; nenhum valor real em ficheiros versionáveis; os valores esperados escrevem-se à mão).

## 0. Ordem para o criador

1. §5 (fins de linha) primeiro, nos três ficheiros, para que as edições seguintes partam de ficheiros uniformes.
2. §1, §2, §3 e §6 (testes), por qualquer ordem.
3. §5.3 outra vez no fim (as edições podem reintroduzir CRLF), e o `pytest` completo.

## 1. E-149 — nenhum teste distingue o caminho da F4a-T5 ("tudo igual ao SAP → os bytes do original")

### 1.1 Confirmação (leitura do código e dos testes)

- `app/correcao/gravacao.py` l. 372–375: `dados = ctx.dados_sap if not diferencas(ctx.valores_sap, valores) else gerar(ctx.dados_ultima, …)`.
- `gerar` só reescreve o texto das células cujo valor muda (F4a-T4, E-129). Ao repor o valor do SAP, a célula muda de `10.00` para o valor do SAP e é escrita na forma canónica (`5.00`). Se o original já tinha essa forma, o XML gerado é igual, byte a byte, ao original.
- `app/rececao/leitura.py` l. 89–110 (`arquivar`): o caminho é `<ano>\<período>\<sha256>\<nome>` e, se o destino já existe com o mesmo SHA-256, não grava nada. Bytes iguais dão o mesmo SHA-256, o mesmo caminho e nenhum ficheiro novo.
- Os dois testes que repõem o SAP partem de valores canónicos: `tests/test_correcao_gravacao.py` l. 357–377 (`test_reversao_volta_ao_original_do_sap`, DTAS, `0.00`) e l. 604–622 (`test_dfc_grava_dfcx08_com_uma_alteracao_e_repor_o_sap_devolve_o_original`, DFC, `0.00`). As asserções de SHA-256, de caminho e de "o arquivo não ganhou nenhum ficheiro" valem pelos dois caminhos.
- Conclusão: confirmado. Com `dados = gerar(...)` estes testes continuam a passar. A contraprova do validador (DFC com `<TotalAnoCorrente> 5.00</TotalAnoCorrente>` em `DFCX08`) separa os dois caminhos: o XML gerado escreveria `5.00` sem o espaço.
- O XSD de trabalho aceita o espaço: `DecimalS3CP` (`app/normas/nt2017/xsd_trabalho/NT2017n1_01_TiposDadosS3CP.xsd` l. 24–30) deriva de `xs:decimal`, que recolhe os espaços antes do `pattern` `\-?\d+\.\d{2}`. A forma `5.0` não serve (falha o `pattern`).

### 1.2 Causa

A mesma do E-126: os testes partem de valores já na forma canónica e não distinguem "reescrever" de "manter os bytes". O E-126 tratou o `gerar` (`tests/test_correcao_xml.py`); o caminho da F4a-T5, em `gravacao`, ficou com a mesma lacuna. O plano dos lotes (teste 63) pedia "repor o SAP e gravar → versão com os bytes e o SHA-256 do original" sem exigir uma partida não canónica. É erro do plano, corrigido na secção 9, teste 63.

Mesma causa noutros sítios: o teste DTAS (`test_reversao_volta_ao_original_do_sap`, marca `p40`) tem a mesma lacuna. Não se muda, porque um teste sem marca chega para apanhar a mutação e mexer nele traria as expectativas da P-40. Os testes com reais (57, 66) não gravam uma reversão.

### 1.3 Correção (`tests/test_correcao_gravacao.py`, teste novo, sem mudar os existentes)

`test_dfc_repor_um_valor_de_partida_nao_canonico_devolve_os_bytes_do_original(tmp_path)`, junto do teste 63:

1. Partida: `construtor.dfc(conciliacao_em_registos=True, agregadoras={"DFCX08": {"TotalAnoCorrente": " 5.00"}})`.
   - Se o construtor não deixar o espaço no texto, o teste muda o texto desse elemento com `lxml` antes de serializar.
   - Pré-condição escrita no teste: `b"<TotalAnoCorrente> 5.00</TotalAnoCorrente>"` aparece exatamente uma vez em `amb.dados`.
   - Ambiente: `Ambiente(tmp_path, dados, NOME_DFC)`. Estado inicial `VALIDO`. Guardar `sha_sap`.
2. Gravar `{X08_N: "10.00"}`: versão 2, `editado`.
3. Gravar `{X08_N: "5.00"}`: versão 3; `(editados, calculados, revertidos) == (0, 0, 1)`.
4. Na base:
   - `v3.sha256 == v1.sha256 == sha_sap`;
   - `v3.caminho_arquivo == v1.caminho_arquivo`;
   - `(pasta_arquivo / v3.caminho_arquivo).read_bytes() == amb.dados`, com o espaço;
   - a alteração da versão 3 tem tipo `revertido`, `valor_anterior == "10.00"` e `valor_novo == "5.00"`.
5. O arquivo não ganhou nenhum ficheiro entre a versão 2 e a versão 3 (`amb.instantaneo()["arquivo"]`, como no teste DTAS l. 376–377). A `entrada` fica igual à de antes.

### 1.4 Verificação

- O teste novo passa. `pytest` completo sem outros testes mudados.
- Mutação (validador, numa cópia, **sem** `tests/fixtures_reais/`): `dados = gerar(ctx.dados_ultima, ctx.formulario, ctx.valores_ultima, valores)` em l. 373. O teste novo falha (bytes sem o espaço, SHA-256 diferente, ficheiro novo no arquivo).

## 2. E-150 — "nenhuma outra rubrica no espelho" (F4a-T17) sem teste

### 2.1 Confirmação

- `app/correcao/grelha.py` l. 154 junta «a rubrica X não devia estar no espelho» para cada código do espelho fora da lista `rubricas`.
- O teste 61 (`tests/test_correcao_grelha.py` l. 617–647) cobre: as 8 em falta nos registos, um valor diferente nos dois blocos, uma rubrica em falta no espelho e uma repetida. Nenhum caso põe uma rubrica a mais em `RegistosConciliacao`.
- Conclusão: confirmado por leitura. Sem esta linha nenhum teste falha (a mutação G12 do validador).

### 2.2 Causa

O plano (teste 61) listou os casos de falta, diferença e repetição, mas esqueceu o "e nenhuma outra" da F4a-T17. É erro do plano, corrigido na secção 9, teste 61.

Mesma causa noutros sítios: nos blocos `registos` e `agregadoras` o caso equivalente ("não existe na tabela", `grelha.py` l. 107) vem do lote 1 e não foi apontado pelo validador; fica fora deste plano.

### 2.3 Correção (`tests/test_correcao_grelha.py`, teste novo, a seguir aos do 61)

`test_dfc_com_uma_rubrica_a_mais_no_espelho_nomeia_a()`:

- Com `_modificar(_dfc_dados(), a_mais)`, onde `a_mais` copia um `RegistosConciliacao/Conciliacao` (`copy.deepcopy`), lhe põe `Rubrica` = `DFC01` (rubrica da tabela que não é do espelho) e o acrescenta ao bloco.
- Resultado esperado: `ler(DFC, PERFIL, …)` levanta `EstruturaIncompativel`, e um dos problemas contém `"DFC01"` e `"não devia estar no espelho"`.

### 2.4 Verificação

- O teste passa.
- Mutação G12 (`problemas += [] and [...]` em l. 154): o teste falha, sem os reais.

## 3. E-151 — dar `0.00` às agregadoras sem fórmula só é apanhado com os reais

### 3.1 Confirmação

- O teste 60 (`tests/test_correcao_grelha.py` l. 599–611) dá valores só a `DFC31`, `DFC32` e `DFCX07`/N.
- As agregadoras sem fórmula que não são editáveis estão todas a `0.00` na base:
  - `DFCX06`, `DFCX11` e `DFCX12` nas duas colunas;
  - `DFCX08` e `DFCX09` na N-1.
  - Fonte: a tabela tem 5 agregadoras sem fórmula (`docs/planos/F4a_lotes2e3_plano.md`, cabeça, l. 5); as editáveis são só `DFCX08`/N e `DFCX09`/N.
- Pô-las a `0.00` não muda nada nesta base. Sem `tests/fixtures_reais/`, os testes 65 e 66 são saltados e a mutação passa.
- Conclusão: confirmado por leitura. A 12.5 do plano atribuía a mutação a "60, 65" sem que o teste 60 pudesse apanhá-la.

### 3.2 Causa

Erro do plano: o teste 60 descrevia a base só pelo que a edição toca. Não exigia valores nas células que a mutação zeraria. Corrigido na secção 9, teste 60, e na 12.5, que agora diz que as mutações de testes sintéticos se apanham sem os reais.

### 3.3 Correção (`tests/test_correcao_grelha.py`, teste 60, muda só a base e acrescenta asserções)

- Na base do `_dfc_dados(...)` acrescentam-se, em `agregadoras`, valores inventados, diferentes de zero e diferentes entre si:
  - `DFCX06`: N `6.00`, N-1 `16.00`;
  - `DFCX08`: N-1 `18.00`;
  - `DFCX09`: N-1 `19.00`;
  - `DFCX11`: N `11.00`, N-1 `21.00`;
  - `DFCX12`: N `12.00`, N-1 `22.00`.
  - Os elementos são `TotalAnoCorrente` (N) e `TotalAnoAnterior` (N-1).
- `DFCX08`/N e `DFCX09`/N ficam a `0.00`: a asserção existente `(DFCX08/N, 0.00, 10.00)` não muda.
- As asserções existentes ficam (a lista de diferenças só com `DFCX08`/N; `DFCX07` e `DFCX10`).
- Acrescenta-se: cada uma das oito células acima tem em `novos` o valor escrito à mão.
- É um dos testes que este plano muda (lista no §9); a secção 10 do plano de tarefa, que é sobre os testes do lote 1, não muda.

### 3.4 Verificação

- O teste 60 passa.
- Mutação (validador, numa cópia sem os reais): as agregadoras sem fórmula só de leitura passam a `0.00` em `recalcular`. Por exemplo, em `valor()`, para uma agregadora sem elementos na tabela, devolver `Decimal("0")` antes de olhar para `leitura`. O teste 60 falha.

## 4. E-152 — o JSON do `calcular` no DTAS difere em mais do que a 12.2 admitia

### 4.1 Confirmação (leitura do código)

- A página manda `<código>:<coluna>`; `app/web/correcao.py` l. 76–82 (`_celula_do_pedido`) faz dela `(registos, código, coluna)`.
- `app/correcao/grelha.py` l. 315–334 (`resolver_entradas`) trata a chave assim:
  - se há uma célula editável com o mesmo código e a mesma coluna, vai para essa;
  - senão, se é uma célula conhecida, fica;
  - senão, vai para a primeira célula calculada ou só de leitura com o mesmo código e a mesma coluna, em qualquer bloco.
- Com `DTAS11:A` não há `(registos, DTAS11, A)`, e a chave vai para `(agregadoras, DTAS11, A)`, que é calculada no DTAS. A mensagem continua a ser «Esta célula é calculada e não aceita valores.»; a diferença é a célula que a recebe. O mesmo acontece com uma macro (`DTAS1:A` vai para `macros:DTAS1:A`).
- Antes dos lotes não havia resolução, e a chave ficava `registos:DTAS11:A`, célula que a página não tem.
- `gravar` recusa da mesma forma (422, nada gravado).
- A página só envia campos `v:` das células editáveis (`app/web/correcao.py` l. 152), por isso estas chaves só chegam num pedido feito à mão.
- Conclusão: confirmado. É exatamente o que a I-77 e a F4a-T20 do `docs/DECISOES.md` (l. 149) descrevem: "sem célula editável, para a célula do formulário com esse código e coluna (para a mensagem certa …); sem nenhuma, como veio".

### 4.2 Causa

Erro do plano, em dois sítios:

1. A F4a-T20 (1) da 5.2 do plano dizia "sem célula editável, como hoje: `(registos, código, coluna)`, com a mensagem atual se a célula for calculada … e uma nova se for só de leitura". Isto contradiz-se para as agregadoras. Por exemplo, `DFCX11:N` ficaria `(registos, DFCX11, N)`, que não é célula do formulário, e receberia a mensagem de calculada em vez da de só de leitura. O criador seguiu a segunda metade da frase (I-77), e `tests/test_web_formulario.py` l. 699–703 confirma que `DFCX11:N` dá o erro em `agregadoras:DFCX11:N` com «não é editável».
2. A 12.2 listou as diferenças do DTAS sem contar com este efeito da F4a-T20 (1).

### 4.3 Decisão: admitir na 12.2 (só documento); não repor o comportamento anterior

As duas opções:

| Opção | O que implica |
|---|---|
| (A) Admitir: a 12.2 passa a listar esta diferença; a F4a-T20 da 5.2 do plano fica igual à do `DECISOES.md` | Nenhum código muda. O erro cai numa célula que existe na página, com a mesma mensagem. O DFC precisa desta resolução para dar a mensagem certa (`DFCX11:N`). |
| (B) Repor: manter `(registos, código, coluna)` quando a célula do mesmo par é calculada e resolver só quando é só de leitura | Uma regra a mais em `resolver_entradas`, sem razão de negócio, só para manter o erro numa célula que a página não tem. Mudaria a I-77 e a F4a-T20 já registadas, e o comportamento do DTAS deixaria de ser igual ao do DDORC (`RA01:N1` resolve para `agregadoras:RA01:N1`, `tests/test_correcao_grelha.py` l. 578–584). |

Escolho (A), pelas razões seguintes:

- A regra 2 da secção 0 do plano (não mudar o comportamento do DTAS) protege o uso pela pessoa, e este caso não chega à pessoa: a página não envia estas chaves, nada se grava, a mensagem é a mesma e a resposta é 200 ou 422 como antes.
- (B) acrescentaria código só para guardar uma forma pior.
- Não é matéria contabilística nem de leitura da norma, por isso não vai para o `DUVIDAS.md`.

### 4.4 Correção (feita pelo planeador em `docs/planos/F4a_lotes2e3_plano.md`; nada para o criador)

- 5.2, F4a-T20 (1): o texto passa a ser o do `docs/DECISOES.md`, com a nota do E-152.
- 12.2: acrescenta a chave `tipo` do JSON (já admitida pelo validador) e a diferença do sítio do erro numa chave de agregadora ou de macro.
- O `docs/DECISOES.md` (F4a-T20, I-77) já está certo e não muda.

### 4.5 Verificação

- O validador repete o diff do HTML e do JSON do DTAS da 12.2. As diferenças são só as que a 12.2 lista agora.
- `tests/test_correcao_grelha.py::test_resolver_entradas_leva_a_chave_do_pedido_a_celula_editavel_ou_a_conhecida` e o teste do `DFCX11:N` em `tests/test_web_formulario.py` continuam a passar sem mudanças.

## 5. E-153 — fins de linha misturados em três ficheiros de teste

### 5.1 Confirmação (contagem pelo planeador, 2026-12-01, só leitura)

| Ficheiro | CRLF | LF sozinho |
|---|---|---|
| `tests/test_correcao_gravacao.py` | 548 | 104 |
| `tests/test_correcao_grelha.py` | 392 | 279 |
| `tests/test_web_formulario.py` | 520 | 198 |

Para comparação, os outros ficheiros de teste dos lotes são uniformes:

- `test_correcao_reais.py`: 0 CRLF e 507 LF;
- `test_correcao_xml.py`: 0 CRLF e 289 LF;
- `test_correcao_definicao.py`: 502 CRLF e 0 LF;
- `construtores.py`: 746 CRLF e 0 LF;
- `test_web.py`: 674 CRLF e 0 LF.

Em `app/`, `tests/`, `scripts/` e `docs/` (sem `fixtures_reais` nem `leituras`, extensões `.py`, `.html`, `.js`, `.css`, `.yaml`, `.md`) há 155 ficheiros só com LF, 25 só com CRLF e só estes 3 misturados.

### 5.2 Decisão: os três passam a só LF

- O `.gitattributes` só tem `dados/** -text`, `app/normas/** -text` e `tests/fixtures/** -text`. Não há regra de fim de linha para `tests/*.py`.
- O git do PC tem `core.autocrlf=true` (em `C:/Program Files/Git/etc/gitconfig`). Com isso, os ficheiros de texto entram no repositório com LF, e LF é a forma que fica guardada.
- LF é também a forma da maioria dos ficheiros (155 de 183) e a que `tests/test_web_formulario.py` tinha no fim do lote 1.
- O Python traduz CRLF em LF ao ler o código-fonte, incluindo dentro de cadeias com várias linhas. Por isso a mudança não altera o comportamento dos testes, e o `pytest` confirma-o.
- Os ficheiros que já são só CRLF ficam como estão (são uniformes, e o pedido é uniformizar cada ficheiro).
- Uma regra `*.py text eol=lf` no `.gitattributes` evitaria a repetição, mas é configuração do repositório e não foi pedida. Fica para o gestor decidir.

Causa provável, não confirmada: edições feitas com ferramentas que escrevem CRLF em ficheiros que estavam em LF. Não deixa rasto no `git status` (o projeto não tem commits).

### 5.3 Correção e verificação

1. Antes de qualquer outra edição, para cada um dos três ficheiros, com um script de uma só vez no scratchpad (fora do projeto):
   - ler os bytes;
   - guardar o SHA-256 de `bytes.replace(b"\r\n", b"\n")`;
   - escrever esses bytes;
   - confirmar que o SHA-256 do ficheiro escrito é o guardado e que não há nenhum `\r`.
2. No fim de todas as edições deste plano, a contagem dá `CRLF=0` nos três e nos outros ficheiros que este plano tocou (`tests/test_correcao_reais.py`, que é LF). Comando, só de leitura:

   ```powershell
   foreach ($t in 'test_correcao_gravacao.py','test_correcao_grelha.py','test_web_formulario.py','test_correcao_reais.py') { $b = [IO.File]::ReadAllBytes("c:\Dev\EDIA\SNC-AP_Report\tests\$t"); $c = 0; $l = 0; for ($i = 0; $i -lt $b.Length; $i++) { if ($b[$i] -eq 10) { if ($i -gt 0 -and $b[$i-1] -eq 13) { $c++ } else { $l++ } } }; "$t CRLF=$c LF=$l" }
   ```

3. `pytest` completo: o mesmo número de testes passados que antes, mais os novos dos §1 e §2.

## 6. E-154 — o teste 56 não confirma a `entrada` temporária nem o arquivo da versão 1

### 6.1 Confirmação

- `tests/test_correcao_reais.py` l. 264–329 (teste 56) só confirma, no fim, os dois ficheiros em `tests/fixtures_reais/` (l. 329). Não volta a ler a cópia na `entrada` temporária (`copia`, l. 283–284) nem o ficheiro da versão 1 no arquivo.
- O teste 57 faz as duas coisas (l. 391 e 411–412).
- O teste 66 confirma o arquivo da versão 1 (l. 490), a cópia (l. 506) e o ficheiro em `tests/fixtures_reais/` (l. 507, hoje l. 511). **Corrigido pelo E-157:** este ponto dizia que o teste 66 não conferia o ficheiro real; o planeador tinha lido o teste só até à l. 506.
- O teste 63 (`tests/test_correcao_gravacao.py` l. 604–622) não confirma a `entrada` nem lê o ficheiro da versão 1 (só compara SHA-256 na base). A 12.6 do plano lista-o também.
- Conclusão: confirmado, com o mesmo desvio no teste 63.

### 6.2 Causa

Erro do plano: a 12.6 atribuía a garantia aos testes 50b, 56, 57, 63 e 66, mas a descrição dos testes 56 e 63 na 8.5 e na 9 não a pedia. O criador seguiu as descrições. A descrição do 66 remetia para o 57 só quanto à forma, mas o teste já conferia tudo. O plano foi corrigido: teste 56, ponto (5); teste 63; o teste 66 passa a descrever por extenso o que já fazia; e a 12.6 diz o que cada teste confere.

### 6.3 Correção (só se acrescentam asserções)

- **Teste 56** (`tests/test_correcao_reais.py`), no fim:
  - `_sha(copia) == sha_ant`;
  - o ficheiro da versão 1 no arquivo tem o SHA-256 `sha_ant` (lido de `config.pasta_arquivo / v1.caminho_arquivo`; buscar a `Versao` número 1 na base, como já se faz com a 2);
  - a l. 329 fica.
- **Teste 63** (`tests/test_correcao_gravacao.py`, `test_dfc_grava_dfcx08_com_uma_alteracao_e_repor_o_sap_devolve_o_original`):
  - `antes = amb.instantaneo()` no início;
  - no fim, `amb.instantaneo()["entrada"] == antes["entrada"]` e `(amb.config.pasta_arquivo / v1.caminho_arquivo).read_bytes() == amb.dados`.
- **Teste 66** (`tests/test_correcao_reais.py`, `test_ponta_a_ponta_com_um_dfc_real_de_2026`): **não muda** (E-157). Já tinha `_sha(real) == sha_real and real.stat().st_size == tamanho_real` (então l. 507, hoje l. 511). Este ponto mandava acrescentá-lo, e o criador não o duplicou.

### 6.4 Verificação

- Os testes 56, 63 e 66 passam. Com `tests/fixtures_reais/` presente, 0 saltados.
- Leitura: cada um dos testes 50b, 56, 57, 63 e 66 confere a cópia na `entrada` e o ficheiro da versão 1 no arquivo, e os de reais também o ficheiro em `tests/fixtures_reais/`, como diz a 12.6.

## 7. E-155 — testes colados na secção 9 do plano de tarefa

- **Confirmação:** em `docs/planos/F4a_lotes2e3_plano.md` (antes desta correção, l. 409–412), os testes 59, 61, 63, 64, 65 e 67 vinham na mesma linha do anterior ("… à base.61. **Estrutura …"). Um Grep de `\.\d{2}\. \*\*` em `docs/planos/` só os encontra neste ficheiro.
- **Causa:** mudanças de linha perdidas numa revisão do plano. Não se sabe em qual (o projeto não tem histórico git).
- **Correção (feita pelo planeador):** cada teste de 58 a 67 começa a sua linha.
- **Verificação:** o mesmo Grep não dá nenhuma coincidência em `F4a_lotes2e3_plano.md`, e cada um dos números 58 a 67 aparece uma vez no início de uma linha da secção 9.

## 8. Observação do validador: a l. 401 do plano de tarefa ("I-82, corrigido pelo criador")

- **Factos:** o plano foi gravado às 01:07, depois dos testes do criador (01:04).
- **O conteúdo está certo.** Contagem feita pelo planeador em 2026-12-01, só leitura, em `tests/fixtures_reais/2026_plana/`:
  - os 7 DDORC da assinatura A (003, 004, 006, 007, 008, 009 e o `_ant` de 010) e os 9 DFC de 2026 têm 0 CRLF e 1 LF, logo depois da declaração `<?xml version="1.0" encoding="utf-8"?>`;
  - os 3 DDORC da assinatura B (001, 002, 010) têm 1254 CRLF e 0 LF sozinhos.
  - Por isso "nenhum LF sozinho" falharia em todos os da assinatura A, e a comparação com o próprio ficheiro (`tests/test_correcao_reais.py` l. 401–404 e 499–502) é a forma certa.
  - A asserção do plano veio do teste 22a do DTAS (`docs/planos/F4a_plano.md` l. 415), que só vale para a assinatura B. O erro era do plano.
- **O conteúdo é coerente:** a I-82 do `docs/DECISOES.md` (l. 192) diz o mesmo, e os testes 57 e 66 fazem o que o texto diz.
- **Não consigo confirmar quem gravou a alteração:** sem commits nem cópia anterior, não há evidência além da hora e do texto.
- **O processo:** o plano é do planeador. Se foi o criador a escrevê-lo, saiu do seu papel. O caminho certo era registar a decisão (como fez, na I-82) e deixar o plano ao planeador.
- **O que fica:**
  - o planeador assume agora o texto e reescreveu o parêntese da l. 401 (teste 57), que passa a dizer de onde veio o erro, que a I-82 o tratou e que o planeador o conferiu;
  - o resto do plano não foi tocado por essa alteração: não encontrei outra referência a "corrigido pelo criador";
  - não registo um erro novo, porque não fica nenhum conteúdo errado. Proponho ao gestor que lembre ao criador que os planos só os altera o planeador.

## 9. O que mudou nos documentos (feito pelo planeador) e testes que mudam

**`docs/planos/F4a_lotes2e3_plano.md`:**

- cabeça (nota desta correção);
- 2.1, consequência 5: as alíneas (a) e (b), da observação do validador para a paragem;
- 5.2, F4a-T20 (1) (E-152);
- 8.5: teste 56, ponto (5) (E-154), e teste 57, parêntese da I-82 (§8);
- 9: testes 60 (E-151), 61 (E-150), 63 (E-149, E-154) e 66 (E-154); um teste por linha (E-155);
- 12.2 (E-152), 12.5 (E-149, E-150, E-151), 12.6 (E-154) e 12.9 (paragem).

**`docs/DUVIDAS.md`:** D-39, um ponto novo, "Efeito no formulário, a dizer na paragem de E6a". Nos três DDORC da assinatura B, o formulário abre "sujo" e repor o SAP não volta ao original. Não é erro nem pergunta nova; é uma consequência a mostrar à pessoa com a P-14.

**`docs/ERROS.md`:** E-149 a E-155, "em correção".

**Testes (criador):**

| Teste | O que muda |
|---|---|
| `tests/test_correcao_gravacao.py`: novo `test_dfc_repor_um_valor_de_partida_nao_canonico_devolve_os_bytes_do_original` | §1.3 |
| `tests/test_correcao_grelha.py`: novo `test_dfc_com_uma_rubrica_a_mais_no_espelho_nomeia_a` | §2.3 |
| `tests/test_correcao_grelha.py::test_dfc_editar_dfcx08_so_muda_essa_celula` (60) | base e asserções (§3.3) |
| `tests/test_correcao_reais.py`, teste 56; `tests/test_correcao_gravacao.py`, teste 63 | só asserções acrescentadas (§6.3; o teste 66 não muda, E-157) |
| `tests/test_correcao_gravacao.py`, `tests/test_correcao_grelha.py`, `tests/test_web_formulario.py` | fins de linha (§5) |

Nenhum outro teste muda. Nenhum ficheiro de `app/` muda.

**Ponto de entrega do criador:**

- a saída do `pytest` completo (esperado: 1165 passados com `tests/fixtures_reais/`, 0 saltados; isto é, 1163 mais os 2 testes novos);
- a contagem do §5.3;
- `git status --porcelain --untracked-files=all` (nada de `tests/fixtures_reais/`; nenhum commit);
- se registar decisões de implementação, a partir da I-84.

## 10. Para o gestor

- E-149 a E-155 registados em `docs/ERROS.md`.
- O `CLAUDE.md` "Estado" muda no número de testes (1163 para 1165, depois do criador) e no último erro (E-155).
- Para a paragem de E6a:
  - a 12.9 do plano de tarefa e a D-39 têm agora as duas consequências dos DDORC da assinatura B (formulário "sujo" ao abrir; repor o SAP não volta ao original);
  - o E-152 não tem nada a perguntar à pessoa.
- Opção para o gestor, não pedida e não feita: uma regra `*.py text eol=lf` no `.gitattributes` (§5.2).
