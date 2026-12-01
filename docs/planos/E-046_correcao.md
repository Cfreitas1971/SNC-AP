# E-046 — Plano de correção: versões novas sem fim com dois nomes do mesmo reporte na `entrada`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote B, B2). Gravidade indicada: corrigir antes de fechar.
> Executa: **criador** (`app/rececao/leitura.py`, `tests/test_rececao.py`, `docs/DECISOES.md`). Verifica: validador.
> **Opção escolhida pelo gestor (2026-11-29): C.** Os passos da secção 4 são os da opção C.

## 1. Confirmação

**Confirmado pela leitura do código** (não executado pelo planeador; o validador relatou 5 leituras → 10 versões). `_registar_ficheiro` (`app/rececao/leitura.py`) procura o `Ficheiro` pela identidade (tipo, ano, período, periodicidade; F1-D4) e compara o SHA-256 só com a **última** `Versao` de origem `SAP`. `_ler_entrada` lê a `entrada` por ordem alfabética.

Com `…2027000ACPLC.xml` (conteúdo A) e `…20270115CPLC.xml` (conteúdo B) na `entrada`, os dois com a identidade (`CPLC`, 2027, `000`, `A`):

| Leitura | `…000ACPLC` (lido primeiro: `000A` < `0115`) | `…0115CPLC` | Versões |
|---|---|---|---|
| 1 | novo, v1 = A | última = A ≠ B → v2 = B | 2 |
| 2 | última = B ≠ A → v3 = A | última = A ≠ B → v4 = B | 4 |
| n | … | … | 2n |

Cada versão nova arquiva (endereçado pelo conteúdo: os ficheiros já existem e não se regravam), regista auditoria `rececao` e corre a validação. A leitura periódica (F1-D6) repete isto de 300 em 300 s.

O teste 4 da T1.6 (`test_cplc_mesmo_nome_conteudo_novo_e_forma_com_data`) não o apanha: deixa os dois nomes na `entrada` e para na leitura em que o segundo entra.

## 2. Causa

- **Erro do plano.** A F1-D4 junta numa só identidade nomes diferentes (as duas formas do CPLC; e, mais raro, várias datas da forma com mês e dia, ou `.xml` e `.XML` numa partilha que distinga maiúsculas), e a T1.6 define "versão nova" só por comparação com a última versão SAP. O plano não previu dois nomes da mesma identidade presentes na mesma leitura.
- **Código.** Segue o plano (`_registar_ficheiro`).

Outros sítios: só a receção decide versões nesta fase. A T5.7 (Fase 5) usa "a última versão" do `Ficheiro`: com o código atual, essa última versão alterna entre os dois nomes a cada leitura.

Fora deste erro (observação): a auditoria `leitura_entrada` regista o número de `erros`, mas não os nomes; a página `/` mostra-os ("Ficheiros que não foram recebidos").

## 3. Opções (decisão técnica; nenhuma toca na resposta à P-03)

| | O quê | Para o ciclo? | Esconde alguma coisa? |
|---|---|---|---|
| A | Comparar com **todas** as versões SAP do `Ficheiro` (igual a qualquer delas → `sem_alteracao`) | Sim | **Sim.** Se a equipa repuser um conteúdo antigo (A → B → A, com o mesmo nome), a terceira leitura dá "sem alteração" e a versão atual fica B, embora a `entrada` tenha A |
| B | `sem_alteracao` se o SHA-256 for igual ao da última versão SAP **ou** ao da última versão SAP com o **mesmo nome** | Sim (a partir da 2.ª leitura) | Na 1.ª leitura cria as duas versões, e a versão atual passa a ser a do nome lido em último lugar (a forma com mês e dia, por ordem alfabética), sem ninguém o decidir. Na Fase 5 seria essa a preparada para envio |
| **C, recomendada** | Se, na mesma leitura, dois ou mais nomes da `entrada` tiverem a mesma identidade, **nenhum** é recebido: cada um vai para `erros` com uma mensagem que diz quais são e pede para deixar só um | Sim (não cria nenhuma versão enquanto os dois lá estiverem) | Não: a equipa vê os dois nomes em "Ficheiros que não foram recebidos" em cada leitura e decide qual fica. É o "bloqueia e pede" da restrição 6, aplicado à receção |

Efeito na resposta à P-03 ("mesmo nome, conteúdo novo → versão nova"): **nenhum**, nas três opções. Com um só nome na `entrada`, a comparação continua a ser com a última versão SAP: o mesmo nome com outro conteúdo é versão nova; o mesmo conteúdo não. A forma com mês e dia continua aceite com aviso quando está sozinha. Com a C, a equipa não pode deixar as duas formas do CPLC na `entrada` ao mesmo tempo.

**Decisão da pessoa:** não é precisa (é comportamento técnico da receção; não muda nenhuma regra nem a P-03). O gestor escolhe. Se escolher a B, os passos mudam no passo 1 (comparação em vez do agrupamento) e nos testes (o teste 1 espera 2 versões na 1.ª leitura e 0 novas nas seguintes).

Na pasta plana não há dois nomes com a mesma identidade (99 reportes, 99 `Ficheiro`: `test_criterio_99_reportes_recebidos_sem_erros`), por isso nenhuma das opções muda as contagens dos testes com ficheiros reais.

## 4. Passos (opção C)

**Passo 1 — `app/rececao/leitura.py`, `_ler_entrada`.** Separar a listagem do registo:

1. Primeiro percurso: para cada entrada da listagem, como hoje, as subpastas e os `Ignorado` vão para `ignorados`; os reportes identificados guardam-se numa lista `(entrada, ident)`.
2. Agrupar os reportes pela identidade `(ident.tipo, ident.ano, ident.periodo, ident.periodicidade)` (a mesma chave da F1-D4 e de `_registar_ficheiro`).
3. Para cada grupo com mais de um nome: cada nome vai para `resultado.erros` com a mensagem, em português, "Há mais de um ficheiro na pasta de entrada para o mesmo reporte (<tipo> <ano>, período <período>, periodicidade <periodicidade>): <nomes, separados por vírgula>. Nenhum foi recebido nesta leitura; deixe na pasta só o que deve ser recebido." Não se leem os bytes nem se toca na base.
4. Os outros reportes seguem pelo caminho atual (ler bytes, SHA-256, `_registar_ficheiro`), pela mesma ordem alfabética.

`_registar_ficheiro`, `arquivar` e a auditoria `leitura_entrada` não mudam.

**Passo 2 — `tests/test_rececao.py`.**

1. Teste novo `test_dois_nomes_do_mesmo_reporte_nao_criam_versoes(tmp_path)`: `config_temporaria`, `nova_base`; copiar o CPLC sintético para `…2027000ACPLC.xml` com `<Ano>2027</Ano>` (como o teste 4) e escrever `…20270115CPLC.xml` com outro conteúdo (por exemplo `_mudar_data` sobre uma cópia). Ler três vezes. Em cada leitura: `novos == []`, `versoes_novas == []`, `len(erros) == 2`, cada mensagem contém os dois nomes. No fim: 0 `Ficheiro`, 0 `Versao`, 0 `Auditoria` com `acao == "rececao"`, 3 com `acao == "leitura_entrada"`. Antes do passo 1 falha (2, 4 e 6 versões).
2. Teste novo `test_segundo_nome_com_versao_anterior_nao_cria_versoes(tmp_path)`: ler só o `…000ACPLC.xml` (1 versão); acrescentar o `…0115CPLC.xml` com outro conteúdo; ler duas vezes → `len(erros) == 2` em cada uma e o número de versões continua 1; apagar do `entrada` do teste o `…000ACPLC.xml` e ler → `versoes_novas == [nome da forma com data]`, 2 versões. Antes do passo 1 falha (versões a crescer).
3. **Mudar** `test_cplc_mesmo_nome_conteudo_novo_e_forma_com_data`: antes de escrever o `…0115CPLC.xml`, apagar o `…000ACPLC.xml` da `entrada` do teste (a pasta é temporária; a aplicação nunca apaga nada na `entrada`). O resto das asserções mantém-se (3 versões, a 3.ª com o nome da forma com data). Este teste prova a P-03 e a F1-D4 com um só nome de cada vez.

**Passo 3 — `docs/DECISOES.md`.** Próximo `I-` livre: "Se, na mesma leitura, dois ou mais nomes da `entrada` tiverem a mesma identidade (F1-D4), nenhum é recebido: todos vão para `erros`, com os nomes, até ficar só um. | E-046: comparar só com a última versão criava duas versões novas em cada leitura; escolher um dos nomes seria decidir em silêncio qual é o reporte."

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py tests\test_web.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa, sem saltados no PC com `tests/fixtures_reais/`; os testes com a pasta plana mantêm 99 novos, 47 ignorados e 0 erros.

O validador repete o seu ensaio (as duas formas do CPLC, 5 leituras): 0 versões e 2 erros por leitura; e confirma que o teste 1 falha com o passo 1 desfeito.

## 6. Alterações a documentos (planeador)

Aplicadas em 2026-11-29, depois da escolha da opção C: `F1_plano.md` (F1-D4; T1.6, `leitura.py` e testes 4, 8 e 9) e `DUVIDAS.md` (A-19, ligado à D-01 e à P-03: a equipa não pode deixar as duas formas do CPLC na `entrada` ao mesmo tempo). A frase do `PLANO.md` T1.6 indicada abaixo ficou por aplicar nessa sessão (fora do âmbito pedido); o gestor autorizou-a e foi aplicada em 2026-11-29, com as correções E-051 a E-055, com a referência ao A-19 (linha "Pressupostos" da Fase 1 com D-01 (A-19)).

`docs/planos/F1_plano.md`:

- F1-D4: acrescentar "Dois nomes ou mais da mesma identidade na mesma leitura: nenhum é recebido; todos vão para `erros` (E-046)".
- T1.6, `leitura.py`: o mesmo, antes do item "Para cada reporte".
- T1.6, testes: o teste 4 passa a ter o `…000ACPLC.xml` fora da `entrada` antes de entrar a forma com data; teste 8 novo, "dois nomes da mesma identidade na `entrada`: nenhuma versão em três leituras, dois erros em cada (E-046)".

`docs/PLANO.md` T1.6 ("mesmo nome com conteúdo diferente → nova versão …"): acrescentar "; dois nomes do mesmo reporte na `entrada` ao mesmo tempo → nenhum é recebido até ficar só um (E-046)".
