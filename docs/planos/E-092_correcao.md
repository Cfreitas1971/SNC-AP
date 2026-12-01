# E-092 a E-095 — Plano de correção: decisões do lote 2a da Fase 2 tomadas sem plano

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md` pelo criador (lote 2a, pontos 1 a 4). Gravidade: não indicada.
> Executa: **criador** (código e testes, secção 6) e planeador (documentos: **já aplicados**, secção 7). Verifica: `validador`.
> Fontes lidas: `docs/DECISOES.md` (F2-T6, F2-T9, I-36 a I-46); `app/validacao/regras/motor.py`, `app/validacao/regras/nt2017.py` (l. 232–242, 364–368), `app/validacao/regras/__init__.py`, `app/validacao/tabelas_fonte.py`, `app/web/main.py` (`_vista_regras`, lista, relatório), `app/web/templates/relatorio.html`, `app/rececao/leitura.py` (`_gravar_relatorio`), `scripts/validar_reais.py` (resumo); `tests/test_tabelas_fonte.py`, `tests/test_motor.py`, `tests/test_web.py`, `tests/test_regras_lote2.py`, `tests/test_reais_fase2.py`, `tests/casos.py`; `docs/planos/F2_plano.md` (4.2, 5.4, 5.8, 6.4, 6.7, 6.8, 7.1, 12); `docs/DUVIDAS.md` (D-24, D-25, D-60, D-62, P-45); MEGA_PROMPT §8.2; XSD e tabelas de `dados\NT2017` e `dados\NT2026` (só leitura).
> Valores reais: este ficheiro não tem nenhum. As contagens sobre `tests/fixtures_reais/` são do planeador (2026-11-29, só de leitura) e não são valores no sentido da P-27; os códigos de rubrica citados são das tabelas publicadas em `dados\`.

## Resumo

| Erro | Decisão | Quem muda o quê |
|---|---|---|
| E-092 | **Corrige-se a I-37** na parte da exceção e no silêncio com a estrutura com erros; **confirma-se** onde correm | Criador: motor, registo, web, testes (secção 6). Planeador: F2_plano 4.2, 5.4, 5.8, 6.4, 6.8, 7.1, 12 (aplicado) |
| E-093 | É leitura da norma: **vai à P-45, ponto 1b novo**, com a escolha da I-41 como PRESSUPOSTO até resposta | Planeador: D-62, P-45, F2_plano 7.1 (aplicado). Criador: só o registo na I-41 |
| E-094 | **Confirmadas** as duas alterações; o 6.8 ganha a tabela do lote 2a | Planeador: F2_plano 6.8 (aplicado). Criador: nada pelas duas; as outras linhas da tabela vêm do E-092 |
| E-095 | A D-24 cobre a contagem mas não a causa: **dúvida nova D-65 e pergunta P-46** (divergência entre o XSD e a tabela da mesma norma; não é erro de código). A mesma causa existe no DDORC (19 códigos) | Planeador: D-24, D-65, P-46, contagens (aplicado). Criador: só o registo na I-46 |

## 1. E-092 — verificações `APP-`: onde correm e o que dá uma exceção

### 1.1 Confirmação

O F2_plano dizia o que as `APP-` verificam e que aparecem num bloco à parte (7.1, 5.8), não onde correm nem o que acontece numa exceção (a F2-T6 só falava de "um verificador", lido como o das regras). O código (`app/validacao/regras/motor.py`, `_verificacoes_da_aplicacao` e o fim de `avaliar`) faz o que a I-37 descreve: correm depois das regras, só com `parado_em is None`, não correm com catálogo ou registo injetados, deixam só ocorrências e, numa exceção, deixam um aviso com a mensagem "Não foi possível fazer esta verificação da aplicação (erro interno; ver o registo)." e registam a exceção no log. Confirmado.

### 1.2 O que se confirma da I-37

- Correm em `avaliar`, depois das regras do catálogo, só com a estrutura sem erros (níveis 1 e 2), pelo registo `VERIFICACOES_APP` do perfil.
- Não correm quando um teste injeta um catálogo ou um registo (os testes do motor ficam isolados).
- Uma exceção vai ao log e nunca dá "passou".

### 1.3 O que se corrige, e porquê

**(a) Uma exceção não deixa aviso: deixa a verificação "não verificada pela aplicação", motivo "erro interno ao verificar (ver o registo)", sem ocorrência, como a F2-T6 manda para as regras.** Razões, todas verificadas no código:

1. Um erro interno não é uma constatação sobre o ficheiro. Como aviso, aparece na tabela de ocorrências com o tipo "aviso" e o código `APP-TAB-01`, que é uma verificação de tipo erro: um ficheiro com códigos fora da tabela, que daria `COM_ERROS`, fica `COM_AVISOS`, e a equipa lê "só avisos". É assim que esconde um erro.
2. O `scripts/validar_reais.py` (l. 168–190) assinala "ERRO INTERNO" a partir das linhas de resultado com "erro interno" no motivo; um aviso `APP-` escapa a essa contagem. E a combinação (ficheiro, `APP-TAB-01`, aviso) entraria no registo de análise (`combinacoes`) como se fosse uma ocorrência do ficheiro, para levar à pessoa.
3. Como erro também não serve: seria um falso erro sobre o ficheiro (critério da Fase 2, A-23) e uma regra contrária à F2-T6 sem razão.

**(b) Com a estrutura com erros, as `APP-` deixam de ficar em silêncio: ficam "não verificada pela aplicação", motivo "A validação parou no nível N (erros de estrutura)".** Hoje, com paragem nos níveis 1 ou 2, as regras de nível 3 aparecem como não verificadas e as `APP-` não aparecem em lado nenhum. O MEGA_PROMPT §8.2 põe "unicidade de IDs" e "valores admissíveis pelas tabelas fonte" entre as regras do nível 3 e diz que o que não se verifica aparece como "não verificada pela aplicação"; o relatório diz, no cartão das regras, "O que a aplicação não verifica aparece como «não verificada pela aplicação», nunca como «passou»". É a F2-T11 aplicada às `APP-`.

**(c) Para (a) e (b) terem onde ficar, cada `APP-` tem uma linha em `resultado_regra`** (`passou`, `erro`, `aviso` ou `nao_verificada`, com motivo), só nos tipos de ficheiro a que se aplica. A tabela já é "uma linha por versão e código" (F2-T3), sem colunas novas. As `APP-` continuam fora do catálogo e do cartão "Regras de conteúdo (nível 3)" e das suas contagens (F1-D5: "Os `APP-` nunca aparecem como regras da norma").

**(d) Aplicabilidade explícita.** Hoje a `APP-TAB-01` devolve `[]` no EC e no DPPI (não tem tabela para eles, I-42); com uma linha de resultado, isso daria `passou` sem ter verificado nada. Por isso o registo diz a que tipos cada verificação se aplica, e um tipo fora da lista não tem linha.

O estado do ficheiro (F2-T4) não muda de regra: vem das ocorrências. Uma `APP-` que não correu deixa o ficheiro como estaria sem ela, com a linha "não verificada" no relatório, exatamente como uma regra do catálogo cujo verificador falha (F2-T5, F2-T6).

### 1.4 O que fica no plano (aplicado no F2_plano)

4.2 (F2-T6 e F2-T9), 5.4 (parágrafo "Verificações da aplicação"), 5.8 (cartão das regras sem `APP-`; bloco das verificações da aplicação), 6.4 (teste 11), 6.8 (tabela do lote 2a), 7.1 (remissão) e 12 (ponto 5).

## 2. E-093 — DODES-037: registo todo a zeros

**Confirmado.** O F2_plano 7.1 dizia "exceto nos registos cujos valores diferentes de zero estão só nos 10 campos de períodos futuros (F2-D4)". Para um registo com os 26 campos a zero a frase tem duas leituras: (a1) não tem valores nesses campos, não está excluído, e a parte E/I verifica-se; (a2) não tem valores fora deles, está excluído. O criador escolheu (a1) (I-41) e fixou-a num teste (`tests/test_regras_lote2.py::test_dodes_037_a_exclusao_dos_periodos_futuros_depende_de_haver_valores_so_neles`, primeira afirmação: `TipoOrcamento` `E`, tudo a zeros → `aviso`).

**É interpretação da norma**, não pormenor de implementação: decide se a DODES-037 ("não é aplicável aos campos …") exige atividade ou projeto num registo sem valores. Não se decide aqui: vai à P-45, ponto 1b (novo), com a escolha da I-41 como PRESSUPOSTO até resposta. Razão para manter esse pressuposto e não a outra leitura: é a leitura literal da forma como a própria P-45 formula a exclusão ("os registos que só têm valores nesses campos": um registo sem valores não os tem), e com a leitura (b) da D-62 o resultado é o mesmo.

**Nos reais:** nos 10 DODES de `tests/fixtures_reais/2026_plana/`, nenhum registo tem os 26 campos a zero (contagem do planeador, 2026-11-29, só de leitura). O caso não pesa nos avisos reproduzidos (F2_plano, secção 8, teste 3), o que explica que a I-41 tenha encontrado o mesmo número de avisos com as três variantes.

**O que o criador faz:** nada no código nem no teste. Regista na I-41 de `docs/DECISOES.md` que a escolha do caso limite é o PRESSUPOSTO da P-45, ponto 1b (E-093), e acrescenta ao teste citado um comentário com essa referência. Se a resposta for (a2), o verificador e a primeira afirmação desse teste invertem-se (é o único sítio).

## 3. E-094 — testes do lote 1 alterados no lote 2a

**`tests/test_motor.py::test_receber_grava_as_ocorrencias_de_nivel_3` — confirmado.** Protegia três coisas: que `ler_entrada` grava as ocorrências de nível 3 com nível, código e tipo; que só avisos dão `COM_AVISOS`; e que não há ocorrências a mais nem a menos (a lista compara-se por igualdade). Depois da alteração a lista esperada é `[(3, "DOREC-001", "aviso"), (3, "DOREC-023", "aviso")]`: o DOREC sintético tem `ReceitasLiquidadas` 1.00 e `PrevisoesCorrigidas` 0.00 na mesma chave, que a DOREC-001 (aviso em todos os períodos, documento 2017; chave do A-34) tem de assinalar. As três proteções mantêm-se: a comparação continua a ser por igualdade, os tipos continuam afirmados, o estado também. Uma alternativa seria mudar o sintético para não disparar a DOREC-001; não é melhor, porque o teste passaria a depender de evitar uma regra em vez de a registar.

**`tests/test_web.py`, teste 4 da 6.7 ("Catálogo provisório") — confirmado.** O teste original afirmava, com o catálogo real, que uma regra sem descrição literal mostra o resumo, a marca "resumo" e o aviso "Catálogo provisório". Com as 261 transcritas (fim do A-18, I-36) já não há essa regra no catálogo real, e o teste deixaria de exercitar o mecanismo. Os dois que o substituem: `test_todas_as_regras_mostram_a_descricao_literal_e_nao_ha_catalogo_provisorio` (catálogo real: nem aviso nem marca; descrições literais de BA-002 e BA-020) e `test_regra_sem_descricao_literal_mostra_o_resumo_e_a_marca` (catálogo em que só a BA-002 não está transcrita, substituído com `monkeypatch` em `app.web.main.carregar_catalogo`, que é o que `_vista_regras` usa: "Catálogo provisório: 1 regras", "(A-18)" e "(resumo)" na linha da BA-002). O mecanismo continua protegido (para o catálogo do NT2026, em E4) e ganha-se a afirmação de que o real está completo.

**O que o criador muda por isto: nada.** As duas alterações entram no F2_plano 6.8, numa tabela nova "Lote 2a", junto das que o E-092 obriga (secção 6). A I-45 diz "Nenhum teste da Fase 1 mudou": não há histórico (não há git) para o confirmar; o validador confere-o pela leitura dos testes da Fase 1 contra o F1_plano.

## 4. E-095 — códigos que o XSD aceita e a tabela do perfil não tem

**A D-24 cobre a contagem, não a causa.** A D-24 regista "`RubricaDPPI` e `RubricaEC` 48 e 35" e "`RubricaDDORC` tem 95 valores distintos e a tabela 76", com o tipo de mensagem como dúvida (PRESSUPOSTO erro, A-09). Os 13 códigos da I-46 são exatamente 48 − 35. O que a D-24 não diz, e o planeador verificou agora (2026-11-29, só de leitura):

- Os 13 códigos do EC e do DPPI estão todos na versão base das tabelas (`dados\NT2017\NT2017n1_RubricasEC.xml` e `NT2017n1_RubricasDPPI.xml`, 32 rubricas cada) e em nenhuma das de 2019 (35) nem das do NT2026 (`…_Desde2019`, 35). Os 19 códigos a mais do DDORC estão todos em `NT2017n1_RubricasDDORC.xml` (69) e não na `_2019` (76). O XSD é a união das duas versões. No XSD de 2026 os números são os mesmos (48, 48, 95).
- Nos outros tipos (AI, AFT, PI, BA, BLC, DR, DAPL, DFC, DTAS, nos três níveis de rubrica), XSD e tabela do perfil coincidem.
- Nenhum dos 3 EC, 3 DPPI e 9 DDORC reais usa um destes códigos; os reais usam só códigos comuns às duas versões, por isso não distinguem qual vale.

Isto é uma divergência entre duas fontes da mesma norma (XSD e tabela), com a escolha da versão da tabela já registada como inferência (L5 2.8; D-25; a D-60 e a P-42 são o mesmo problema no DAPL). Pela hierarquia das fontes não se resolve (as duas são do NT2017, e o NT2026 repete a divergência). **Não é erro de código:** a aplicação faz o que o plano manda (EC-003 e DPPI-006 são regras numeradas que verificam contra a tabela; no DDORC, `APP-TAB-01` pelo A-09).

**Registado (aplicado):** D-65 (aberta → P-46), P-46 (pergunta curta para a pessoa, sem bloqueio), remissão na D-24. PRESSUPOSTO: vale a tabela do perfil (como hoje). O caso "falha" da EC-003 e da DPPI-006 com `D11` (I-46) já fixa o pressuposto nos testes.

**O que o criador faz:** nada no código. Regista na I-46 que a observação ficou como D-65 e P-46 (E-095).

## 5. Pressupostos, dúvidas e perguntas novos

- **D-65** (aberta → P-46) e **P-46**: códigos antigos das tabelas de rubricas do EC, do DPPI e do DDORC que o XSD ainda aceita. PRESSUPOSTO: vale a tabela do perfil; dão erro.
- **P-45, ponto 1b** (e D-62, "Caso limite"): DODES-037 num registo todo a zeros. PRESSUPOSTO: a parte E/I verifica-se (I-41).
- Nenhum pressuposto A-xx novo. A decisão do E-092 é técnica (como se mostra um erro interno) e cabe na F2-T6 e na F2-T9, que o criador atualiza em `docs/DECISOES.md`.

## 6. Tarefas do criador

Comandos na raiz do projeto, com `& .\.venv\Scripts\python.exe` por extenso. Sem commits. Não mexe em `docs/` além de `docs/DECISOES.md`.

### 6.1 Registo das verificações da aplicação (`app/validacao/regras/nt2017.py`, `app/validacao/regras/__init__.py`)

- `VERIFICACOES_APP: dict[str, tuple[str, Verificador, frozenset[str] | None]]`: código → (tipo da ocorrência, verificador, tipos de ficheiro a que se aplica; `None` = todos).
- `APP-TAB-01`: `frozenset(TABELAS_POR_TIPO) | frozenset(SALDOS_POR_TIPO) | frozenset(PEQUENAS_POR_TIPO)` (13 tipos; sem EC nem DPPI). `APP-ID-01`: `None`.
- A anotação de tipo em `__init__.py` acompanha.

### 6.2 Motor (`app/validacao/regras/motor.py`)

`_verificacoes_da_aplicacao(ctx, verificacoes, parado_em, novas) -> list[ResultadoRegraCalc]`, chamada **sempre** no fim de `avaliar` (não só com `parado_em is None`), e o que devolve junta-se a `saida.resultados` depois das regras. Para cada (código, (tipo, verificador, tipos)), pela ordem do registo, se `tipos is None or ctx.tipo in tipos`:

1. `parado_em is not None` → `ResultadoRegraCalc(código, "nao_verificada", f"A validação parou no nível {parado_em} (erros de estrutura)")`; não chama o verificador.
2. Exceção → `log.exception(...)`; `ResultadoRegraCalc(código, "nao_verificada", MOTIVO_ERRO_INTERNO)`; **nenhuma ocorrência**.
3. Falhas → uma `Ocorrencia(nivel=3, codigo, tipo, …)` por falha em `novas`; resultado = `tipo`.
4. Sem falhas → `passou`.

Retira `MENSAGEM_ERRO_INTERNO_APP` (deixa de ser usada). As regras de injeção (`verificacoes_app` por omissão `{}` quando há catálogo ou registo injetado) não mudam. Docstrings de `avaliar`, `_verificacoes_da_aplicacao`, `app/validacao/tabelas_fonte.py` (l. 3–4: "nem têm linha em `resultado_regra`") e `_gravar_relatorio` (`app/rececao/leitura.py`) passam a dizer que as `APP-` têm linha.

### 6.3 Web (`app/web/main.py`, `app/web/templates/relatorio.html`)

- `_vista_regras`: ignora as linhas cujo código começa por `APP-` (grupos e contagens só das regras do catálogo).
- Lista (`/`): a contagem de "Regras não verificadas" (hoje `ResultadoRegra.resultado == "nao_verificada"` da última versão) exclui os códigos que começam por `APP-`.
- Relatório: o bloco "Verificações da aplicação (sem regra numerada na norma)" aparece quando a versão tem linhas `APP-` (já não depende de haver ocorrências): uma tabela com código, resultado (os títulos de `_GRUPOS_REGRAS`: "Passou", "Com erro", "Com aviso", "Não verificada pela aplicação"), motivo e número de ocorrências; a seguir, havendo ocorrências `APP-`, a tabela de ocorrências que já existe. O parágrafo explicativo (l. 101) mantém-se. A condição `{% elif not sem_erros and not ocorrencias_app %}` da secção "Validação da versão" continua a usar as ocorrências.
- Sem `http://` nem `https://`; "Envio: simulado" como sempre.

### 6.4 Testes

Exatamente os da tabela "Lote 2a" do F2_plano 6.8 (as linhas marcadas E-092), mais estes dois novos em `tests/test_tabelas_fonte.py`:

- `test_verificacao_da_aplicacao_nao_aplicavel_ao_tipo_nao_tem_linha`: `avaliar` com `verificacoes_app={"APP-TESTE": ("erro", lambda ctx: [], frozenset({"BA"}))}` num DTAS → nenhuma linha `APP-TESTE`; num BA → linha `passou`.
- `test_excecao_numa_verificacao_da_aplicacao_nao_muda_o_estado`: pelo `validar` completo, com `monkeypatch.setitem(app.validacao.regras.nt2017.VERIFICACOES_APP, "APP-TAB-01", ("erro", <verificador que levanta exceção>, <os mesmos tipos>))`, num DTAS do construtor (válido) → o estado é o mesmo que sem a exceção (`VALIDO`), nenhuma ocorrência `APP-TAB-01`, linha `APP-TAB-01` `nao_verificada` com "erro interno".

O `tests/test_reais_fase2.py` não muda: `test_nenhuma_regra_nivel_3_com_erro_interno_nos_reais` passa a cobrir também as linhas `APP-`.

### 6.5 `docs/DECISOES.md`

- I-37: substituída na parte da exceção e do resultado ("Corrigida pelo E-092: cada `APP-` tem linha em `resultado_regra`; exceção → `nao_verificada` com 'erro interno'; estrutura com erros → `nao_verificada` 'parou no nível N'; sem linha nos tipos a que não se aplica").
- F2-T6 e F2-T9: o texto novo do F2_plano 4.2.
- I-41: o caso limite é o PRESSUPOSTO da P-45, ponto 1b (E-093).
- I-45: as alterações a testes existentes estão no F2_plano 6.8, tabela "Lote 2a" (E-094).
- I-46: registada como D-65 e P-46 (E-095).

### 6.6 Verificação (o criador corre; o validador repete)

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_tabelas_fonte.py tests\test_motor.py tests\test_web.py -q
& .\.venv\Scripts\python.exe -m pytest -q          # todos; com tests\fixtures_reais\ presente, 0 saltados
& .\.venv\Scripts\python.exe scripts\validar_reais.py   # resumo sem valores: nenhum "ERRO INTERNO"; as combinações APP- iguais às de antes
git status --porcelain --untracked-files=all
```

E, por leitura do código:

- `Get-ChildItem -Recurse -File -Filter *.py app,tests | Select-String -SimpleMatch 'MENSAGEM_ERRO_INTERNO_APP'` → nenhuma linha.
- Em `motor.py`, o `except` de `_verificacoes_da_aplicacao` não acrescenta nada a `novas`.
- Num relatório de um ficheiro com erro de XSD, o bloco "Verificações da aplicação" mostra `APP-TAB-01` e `APP-ID-01` em "Não verificada pela aplicação" (teste da 6.8).

### 6.7 Condições de paragem

- Um teste existente fora da tabela "Lote 2a" do 6.8 falha: S2 (para e relata).
- O resumo do `scripts/validar_reais.py` muda nas combinações `APP-` ou mostra "ERRO INTERNO": para e relata (sem valores).

## 7. Documentos (aplicado pelo planeador)

- `docs/planos/F2_plano.md`: cabeçalho; 4.2 (F2-T6, F2-T9); 5.4 ("Verificações da aplicação"); 5.8; 6.4 (teste 11); 6.8 (tabela "Lote 2a", 12 linhas: as 2 do E-094 e as 10 do E-092); 7.1 (remissão das `APP-`; DODES-037 com o caso limite); 12 (ponto 5).
- `docs/DUVIDAS.md`: D-24 (remissão), D-62 (caso limite), D-65 (nova), P-45 (ponto 1b), P-46 (nova), tabela das perguntas (P-45, P-46), "Resumo" (44 abertas, 65 dúvidas; 46 perguntas), cabeçalho, notas a seguir à tabela.
- `docs/PLANO.md`: cabeçalho e l. 4 (D-01 a D-65, P-01 a P-46), linhas "Pressupostos" e "Perguntas" da Fase 2, §8.

**Verificação dos documentos:**

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### D-65 ').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### P-46 ').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| P-46 \|').Count                                  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '(1b) E num registo com todos os valores a zero').Count   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| aberta | 44 |').Count                 # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| **Total** | **65** |').Count          # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'Perguntas para a pessoa: 46 (P-01 a P-46)').Count       # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'D-01 a D-65; perguntas P-01 a P-46').Count  # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'Lote 2a: testes já existentes').Count           # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'Verificações da aplicação (`APP-`, F2-T9; E-092)').Count   # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'PRESSUPOSTO da P-45, ponto 1b').Count          # 1
```

E os factos da D-65, repetíveis só com leitura (contagens; nenhum valor real):

```powershell
[xml]$x = [IO.File]::ReadAllText((Resolve-Path dados\NT2017\NT2017n1_01_TiposDadosRubricas.xsd))
foreach ($t in 'RubricaEC','RubricaDPPI','RubricaDDORC') { $n = $x.SelectSingleNode("//*[local-name()='simpleType' and @name='$t']"); "$t " + (@($n.SelectNodes(".//*[local-name()='enumeration']/@value") | % Value) | Sort-Object -Unique).Count }   # 48, 48, 95
function Get-Rubricas($f) { [xml]$t = Get-Content -Raw -Encoding UTF8 $f; @($t.SelectNodes('/TabelaRubricas/Rubricas/Rubrica/Rubrica') | % { $_.InnerText.Trim() }) }
$base = Get-Rubricas dados\NT2017\NT2017n1_RubricasEC.xml; $novo = Get-Rubricas dados\NT2017\NT2017n1_RubricasEC_2019.xml
"$($base.Count) $($novo.Count) $(@($base | ? { $novo -notcontains $_ }).Count)"   # 32 35 13
```

## 8. O que não se conseguiu confirmar

- Sem git, não se pode provar que nenhum outro teste da Fase 1 mudou no lote 2a (I-45); fica para o validador, por leitura.
- Não se correu o código nem os testes (o planeador não executa a aplicação): o efeito das alterações da secção 6 confirma-se pelo criador e pelo validador.
- Se o S3CP aceita hoje os códigos da tabela base (P-46) não se sabe por nenhuma fonte lida.
