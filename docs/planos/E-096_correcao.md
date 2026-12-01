# E-096 a E-100 — Plano de correção: verificação do lote 2a da Fase 2 (validador, novos 1 a 5)

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md` pelo validador (lote 2a, novos 1 a 5). Gravidade: menor (os cinco).
> Executa: **criador** (código e testes, secção 7), **depois de aplicado e verificado o `docs/planos/E-092_correcao.md`** (secção 6). Documentos: planeador (**já aplicados**, secção 8). Verifica: `validador`.
> Fontes lidas: `app/validacao/regras/nt2017.py`, `app/validacao/regras/motor.py`, `app/validacao/regras/verificadores.py` (`_agrupar`, `menor_ou_igual_por_chave`, `igualdade_de_somas`, `pertence_a_tabela`, imports), `app/validacao/tabelas_fonte.py`, `app/normas/tabelas.py` (`valores_tabela_pequena`), `app/web/main.py`, `app/web/templates/relatorio.html`, `app/rececao/leitura.py` (`_registar_ficheiro`, `_gravar_relatorio`, `revalidar`), `app/core/modelos.py` (estados); `tests/test_regras_lote2.py`, `tests/casos.py`, `tests/construtores.py` (BA, DOREC, DODES, DPPI, EC), `tests/test_web.py` (revalidação, bloco `APP-`); `app/normas/nt2017/regras.yaml` (DPPI-001 a 008, `tabela_fonte`, `parte_nao_verificada`); XSD de trabalho do NT2017 (`NT2017n1_01_DOREC.XSD` l. 40 e 79–80, `NT2017n1_01_DODES.XSD` l. 40 e 91, `NT2017n1_01_DPPI.XSD`, `NT2017n1_01_BA.xsd` l. 60–72, `NT2017n1_01_CPLC.xsd` l. 52, `NT2017n1_01_TiposDadosRubricas.xsd`, `NT2017n1_01_TiposDadosS3CP.xsd`) e do NT2026 (DOREC, DODES, CPLC: os mesmos tipos); tabelas `NT2017n1_TipoReceitaDespesa.xml`, `NT2017n1_TiposContasCPLC.xml`, `NT2017n1_RubricasEC_2019.xml`, `NT2017n1_RubricasDPPI_2019.xml`; `docs/planos/F2_plano.md` (4.2, 5.4, 5.8, 6.6, 6.8, 7.1, 12); `docs/planos/E-092_correcao.md`; `docs/DECISOES.md` (I-36 a I-46); `docs/DUVIDAS.md` (A-29, A-31, A-34, D-36, D-62, D-64, P-45); `docs/PLANO.md` (T3.4, T4.1, T5.5, T5.7); MEGA_PROMPT §7.4 e §8.2.
> RV p. 18 (DPPI): o PDF não se abre neste PC (a ferramenta de leitura pede o `pdftoppm`, como diz a I-36). O texto citado é o da transcrição literal do catálogo (`regras.yaml`, DPPI-001 a 008, `descricao_transcrita: true`), conferido com a L4 Anexo A (l. 824–831) e a L2 (l. 948–953).
> Valores reais: este ficheiro não tem nenhum. As contagens sobre `tests/fixtures_reais/` são do planeador (2026-11-29, só de leitura) e não são valores no sentido da P-27.
> Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-101_correcao.md`: 2.1, 2.2 e 4.2 dizem de que ficheiro é cada linha de XSD citada, original (`dados\NT2017`) ou XSD de trabalho (`app\normas\nt2017\xsd_trabalho`), e a 2.2 cita o texto de cada uma das duas linhas do DOREC (E-101); 7.1, teste 9, revisto pelo E-103.

## Resumo

| Erro | Causa | Decisão | Quem muda o quê |
|---|---|---|---|
| E-096 | Os casos "passa"/"falha" de cada regra usam um só valor de cada lista de parâmetros; o F2_plano 6.6 pedia um caso por sentido, não um por parâmetro | Testes por comportamento, com as listas escritas no teste (nunca lidas da constante em teste); para o EC-003, cujo mutante é equivalente pelo comportamento, um teste de que cada regra consulta a tabela do seu `tabela_fonte` | Criador: testes (7.1). Planeador: F2_plano 6.6 e 12 (aplicado) |
| E-097 | O F2_plano 7.1 não dizia como se compara um campo com a tabela; a I-42 comparou texto | Compara-se no espaço de valores do tipo do XSD do campo: `TipoReceitaDespesa` (`xs:integer`) como inteiro; os outros campos (todos de tipo texto) como hoje. Nova F2-T12 | Criador: `nt2017.py`, `tabelas_fonte.py`, testes (7.2). Planeador: F2_plano 4.2 e 7.1 (aplicado) |
| E-098 | O relatório só mostra o motivo nos grupos "parcial", "não verificada" e "não aplicável"; numa parcial que falha, o motivo fica gravado e escondido | Nos grupos "Com erro" e "Com aviso", coluna "Parte não verificada pela aplicação" sempre que uma linha a tenha | Criador: `main.py`, `relatorio.html`, teste (7.3). Planeador: F2_plano 5.8 (aplicado) |
| E-099 | O F2_plano 7.1 fixou "por registo" nas DPPI-001, 002 e 008 sem fonte nem pressuposto | DPPI-001 e 002: a leitura literal (soma por `NumeroDoProjeto` e `RubricaOrcamental`), com o pressuposto **A-36**. DPPI-007 e 008 (mesma causa: a regra não diz o nível): dúvida **D-66**, pergunta **P-47**, PRESSUPOSTO por registo (o código não muda) | Criador: `verificadores.py`, `nt2017.py`, testes (7.4). Planeador: D-66, P-47, A-36, F2_plano 7.1, PLANO (aplicado) |
| E-100 | `_gravar_relatorio` escreve `ficheiro.estado` sem olhar ao ciclo de vida, e a revalidação chama-o em qualquer estado | **Guarda já:** a revalidação a pedido só se faz nos quatro estados que a validação dá; fora deles, 409 e nada muda. O que fazer nos outros estados decide-se nos planos das Fases 3, 4 e 5 | Criador: `modelos.py`, `leitura.py`, `main.py`, `relatorio.html`, testes (7.5). Planeador: F2_plano 4.2 (F2-T8), 7.1, 12; PLANO Fases 3, 4 e 5 (aplicado) |

Perguntas e pressupostos novos: **D-66**, **P-47**, **A-36** (secção 5). Nenhum A-xx nem P-xx novo pelos E-096, E-097, E-098 e E-100.

## 1. E-096 — parâmetros explícitos sem teste que os proteja

### 1.1 Confirmação

Confirmado pela leitura dos testes e do registo (não se correram as mutações; o planeador não executa código):

| Mutação do validador | Porque sobrevive (caso existente que devia apanhá-la) |
|---|---|
| `CHAVE_DODES` sem `Medida` (`nt2017.py` l. 182) | Os casos de chave (`tests/test_regras_lote2.py` l. 164–167) só variam `Funcional`; nenhum varia `Medida` |
| BA-013 sem `044` (l. 206) | O "passa" usa `02.1` e `04.4` com `D` (passa com ou sem a conta `044`); o "falha" usa `02.1` |
| BA-014 sem `032` (l. 207) | Os casos usam `01.1`, `03.2` ("passa") e `03.1` ("falha"): retirar `032` não muda nenhum |
| BA-010 sem `Projeto` (l. 201) | O único "falha" esvazia `Economica` |
| BA-008 com `81` em vez de `818` (l. 203) | `converter_conta("81")` = `81` apanha `81.8` (subconta): os dois casos usam `81.8` e dão o mesmo resultado |
| BA-011 sem `07.9.1` (l. 205) | O "falha" usa `07.1`; o "passa" usa `07.1` e `07.9.2` |
| DPPI-001 sem `AnosSeguintes` (l. 215, 337) | Os casos só têm valores em `AnoN` e `AnoNmais1` |
| DPPI-003 com 5 dos 15 pares (l. 353) | Os casos só têm valores em `ReceitasGerais`, `Emprestimos` e `MontantePrevistoAnoN`. O `test_campos_do_dppi_conferem_com_o_xsd` conta os 15 pares na constante, não no que o registo passa à família (a mutação no registo escapa-lhe) |
| EC-003 com a tabela do DPPI (l. 332) | **Mutante equivalente pelo comportamento:** `NT2017n1_RubricasEC_2019.xml` e `NT2017n1_RubricasDPPI_2019.xml` têm os mesmos 35 códigos (contagem do planeador, 2026-11-29; os ficheiros diferem, SHA-256 distintos, mas não nos códigos). Nenhum caso sintético distingue as duas tabelas |

### 1.2 Causa

O F2_plano 6.6 pede "um caso que passa e um que falha" por regra; não pede que cada elemento de uma lista de parâmetros (contas, campos, pares, chave) tenha um caso que só falha com ele. A mesma causa atinge, além das 9 mutações, a BA-023 (`2431` → `243` sobrevive: os dois casos usam `24.3.1`) e os outros campos das chaves do DOREC e do DODES (só `Funcional` e `Programa` têm caso). Não atinge a DPPI-002 (os dois campos têm valor no caso "passa") nem a BA-003 (`31` → `3` deixa de apanhar `31`, e o "falha" deteta-o).

### 1.3 Decisão

Para cada lista de parâmetros, um teste parametrizado **sobre a lista escrita no próprio teste** (da fonte: RV, A-29, A-31, A-34, F2_plano 7.1), nunca sobre a constante de `nt2017.py` (uma mutação da constante encolheria também a parametrização e o teste passaria). Cada caso usa o `validar` completo (`correr`), para apanhar mutações no registo e não só nas constantes. Para o EC-003 (e para todas as regras com tabela), um teste de que o verificador consulta a tabela do `tabela_fonte` do catálogo, e só essa (7.1, teste 9). Os testes estão na secção 7.1, com a mutação que cada um mata.

## 2. E-097 — `APP-TAB-01` e campos de tipo numérico

### 2.1 Confirmação e alcance

Confirmado: `rubricas_nas_tabelas` (`app/validacao/tabelas_fonte.py` l. 57–63) compara `(el.text or "").strip()` com os valores de texto da tabela; `<TipoReceitaDespesa>01</TipoReceitaDespesa>` passa no XSD (`xs:integer`) e dá erro `APP-TAB-01`, enquanto a DOREC-023 o lê como 1 (`_inteiro`, `nt2017.py` l. 52).

Alcance (verificado nos XSD de trabalho, 2026-11-29): dos campos que se comparam com tabelas (`APP-TAB-01`, VG-002, EC-003, DPPI-006), **só o `TipoReceitaDespesa` é numérico** (`xs:integer`; XSD de trabalho: DOREC l. 40 e 79, DODES l. 40 e 91; originais em `dados\NT2017`: DOREC l. 39 e 78, DODES l. 39 e 90; o mesmo no NT2026). `Rubrica`, `RubricaAgregadora`, `MacroRubrica`, `SaldosEMovimentos` e `RubricaOrcamental` são enumerações de base `xs:normalizedString` (`NT2017n1_01_TiposDadosRubricas.xsd`); `TipoConta` (CPLC, XSD de trabalho l. 52; original l. 51) e `PlanoContasLocal` são `xs:string` ou `ValoresParaPlanoContasLocal` (base `xs:string`). Nos reais: os 2935 `TipoReceitaDespesa` estão todos na forma `1` ou `2`, sem espaços (contagem do planeador, só de leitura): o erro é latente.

### 2.2 Fundamento e decisão (F2-T12, nova)

O XSD declara o campo como `xs:integer` e remete para a tabela num comentário a seguir ao elemento: no DOREC, "Consultar tabela de Tipos de Receita ou Despesa "TipoReceitaDespesa.xml"" a seguir ao do resumo e "Consultar tabela de Tipos de Receita "TipoReceitaDespesa.xml"" a seguir ao do registo (XSD de trabalho l. 41 e 80; original l. 40 e 79); no DODES, "Consultar tabela de Tipos de Receita ou Despesa "TipoReceitaDespesa.xml"" nos dois (XSD de trabalho l. 41 e 92; original l. 40 e 91). Os dois textos remetem para a mesma tabela (E-101). Em `xs:integer`, `01`, `+1` e `1` são representações do mesmo valor (XML Schema 1.0, parte 2, `integer`: sequência de dígitos com sinal facultativo; a forma canónica proíbe zeros à esquerda e o `+`). A tabela não tem esquema: lista os códigos `1` e `2`. O que se compara é, portanto, o **valor** do campo, no tipo que o XSD lhe dá, com os valores da tabela lidos no mesmo tipo. Não é leitura contabilística nem da norma: é o tipo de dados que a própria fonte declara, e é o que a DOREC-023 e a DODES-036 já fazem.

**F2-T12:** um campo comparado com uma tabela fonte compara-se no espaço de valores do seu tipo no XSD do perfil: tipos inteiros, como inteiros (valores da tabela convertidos da mesma forma; um valor da tabela que não seja inteiro é erro da aplicação, F2-T6); tipos de texto, como hoje (texto com `strip`). A mensagem mostra o valor como está no ficheiro.

**O que não muda:** a comparação dos campos de texto. Uma leitura estrita do `xs:string` (espaços preservados) faria `" A"` diferente de `A`; a aplicação faz `strip` (I-42) e nenhum real tem espaços nestes campos (contagem acima). Fica como está; não é pedido por nenhum erro aberto.

## 3. E-098 — o que ficou por verificar numa parcial que falha

**Confirmado:** `motor.py` l. 191 grava o `parte_nao_verificada` como motivo de um `erro`/`aviso` parcial; `main.py` l. 54–57 (`_GRUPOS_REGRAS`) só mostra a coluna do motivo em "Passou, em parte", "Não verificada" e "Não aplicável"; `relatorio.html` l. 2–19 e 84–94 seguem essa marca. Numa BA-010, 013 ou 014 que falha, o relatório não diz o que não se verificou. O MEGA_PROMPT §8.2 manda mostrar as regras não verificadas e nunca as dar como verificadas; uma parcial em "Com erro" sem a parte em falta parece verificada por inteiro.

**Causa:** o F2_plano 5.8 só previa motivo em "não verificada" e "não aplicável" (a 5.4, linha 8, já mandava gravar a parte não verificada também com falhas). Não há outro sítio com a mesma causa: o `scripts/validar_reais.py` escreve o motivo em `resultados_regras.tsv`; a exportação (T6.4) é da Fase 6 e terá de o levar (o validador confere então).

**Decisão:** nos grupos "Com erro" e "Com aviso", a coluna aparece quando alguma linha do grupo tem motivo, com o título "Parte não verificada pela aplicação"; o mesmo título passa a valer em "Passou, em parte". "Não verificada" e "Não aplicável" mantêm "Motivo". Uma regra completa num grupo com coluna fica com a célula vazia.

## 4. E-099 — DPPI-001, 002 e 008: "por registo"

### 4.1 Confirmação

Texto (catálogo, transcrição literal da RV p. 18):

- DPPI-001: "O Montante Previsto Total, **por Projeto e, dentro deste, por rubrica orçamental**, tem de ser igual à soma do Montante Previsto para o Ano N com o Montante Previsto para Períodos Futuros."
- DPPI-002: "O Montante Executado Total, **por Projeto e dentro deste por rubrica orçamental**, tem de ser igual à soma do Montante Executado de Anos Anteriores com o Montante Executado Ano N."
- DPPI-007: "O somatório dos valores apresentados nas fontes de financiamento (RG + RP + UE + EMPR + ND) tem de ser igual ao Montante Previsto Total [coluna 20] + Montante executado de Anos anteriores [coluna 21]" (sem nível).
- DPPI-008: "O Montante Executado no Ano N não pode ser superior ao Montante Previsto no Ano N." (sem nível).

O código verifica as quatro por registo (`nt2017.py` l. 333–361; I-39), como o F2_plano 7.1 mandava, sem fonte nem pressuposto para isso. Confirmado.

**A mesma causa atinge a DPPI-007**, que o validador não nomeou: também não diz o nível e também foi fixada "por registo" sem pressuposto.

**Nos reais:** nos 3 DPPI (008, 009, 010), cada ficheiro tem 54 registos, 54 pares (`NumeroDoProjeto`, `RubricaOrcamental`) distintos e 54 projetos distintos (contagem do planeador, 2026-11-29, só de leitura). Todas as leituras abaixo dão o mesmo resultado nos reais (sem falhas, F2_plano secção 9).

### 4.2 DPPI-001 e 002: leitura literal (A-36)

O texto fixa o nível: o projeto e, dentro dele, a rubrica orçamental. A leitura literal é somar os registos com o mesmo par e comparar as somas, como a A-34 fez para "ao nível do classificador" (o montante de um projeto numa rubrica com várias linhas é a soma delas). Duas coisas não estão escritas palavra por palavra, e por isso vão a aceitação (A-36) e não ficam caladas:

1. "Projeto" é o `NumeroDoProjeto`: o registo tem também `DesignacaoDoProjeto` (texto descritivo), mas o `Resumo`, que é "por projeto" (DPPI-003), identifica o projeto só pelo `NumeroDoProjeto` (`NT2017n1_01_DPPI.XSD`, XSD de trabalho l. 40 e 74; original l. 39 e 73). "Rubrica orçamental" é o elemento `RubricaOrcamental` (XSD de trabalho l. 77; original l. 76).
2. A comparação é das somas do par, não de cada registo. Por registo é mais estrito: com dois registos do mesmo par que se compensam, daria duas falhas onde o par fecha.

**O código passa a fazer:** DPPI-001 e 002 pela família `igualdade_de_somas` com chave (`NumeroDoProjeto`, `RubricaOrcamental`) (7.4). Se a pessoa recusar o A-36, voltam a "por registo" (é só tirar a chave).

### 4.3 DPPI-007 e 008: sem nível escrito (D-66, P-47)

O texto não diz a que nível se compara. Leituras: (a) cada registo (cada linha do mapa); (b) por (`NumeroDoProjeto`, `RubricaOrcamental`), como as DPPI-001 e 002 da mesma página; (c) por projeto, como a DPPI-003; (d) totais do ficheiro. É leitura da norma: vai à **P-47**.

**PRESSUPOSTO até resposta: (a), por registo (o código não muda).** Razões: é o que o F2_plano 7.1 já fixava e o validador já verificou; o texto compara dois campos que estão em cada registo, sem falar de soma, ao contrário das DPPI-001 e 002; e a leitura (a) é a mais estrita: uma falha em qualquer das outras implica uma falha em pelo menos um registo (uma soma que não fecha ou excede tem uma parcela que não fecha ou excede), por isso não se perde nenhum erro que o S3CP possa dar; o risco é de falso erro, só com registos do mesmo grupo que se compensem, que os reais não têm. Mesmo tipo de escolha da D-64? Não: na DODES-006 as regras vizinhas (DODES-001 a 005) comparam campos do mesmo grupo e dizem o nível; aqui as vizinhas com nível escrito (DPPI-001, 002) são igualdades de soma de colunas da mesma linha, e a DPPI-007 refere "colunas" do mapa ([20], [21]).

Se a resposta for (b), (c) ou (d), muda o parâmetro `chave` dos dois registos (7.4) e invertem-se as afirmações do teste `test_dppi_007_e_008_comparam_por_registo_pressuposto_p_47` (é o único sítio).

## 5. E-100 — a revalidação e o ciclo de vida

### 5.1 Confirmação e causa

Confirmado: `_revalidar` (`app/rececao/leitura.py` l. 328–378) chama `_gravar_relatorio`, que faz `ficheiro.estado = relatorio.estado` (l. 292) sem olhar ao estado anterior; a F2-T8 e a I-43 não tratam o caso. Hoje é latente: nenhum código escreve `CONVERTIDO`, `CORRIGIDO`, `PRONTO`, `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO` ou `VALIDADO_PARA_TDC` (procura em `app/`, `tests/` e `scripts/`: só as constantes em `modelos.py` e a lista em `tests/test_modelos.py`).

**Causa:** o estado do ciclo de vida está num só campo do `Ficheiro`, e quem grava uma validação escreve-o sempre. **A mesma causa tem outro sítio:** a receção de uma versão nova (`_registar_ficheiro`, l. 261). Esse não se guarda aqui: uma versão nova do SAP tem de ser recebida e validada (MEGA_PROMPT §8.1), e a T5.7 já diz que uma versão nova tira o `PRONTO` ("o estado passa a ser o da validação da versão nova"); o que acontece a um ficheiro `ENVIADO`, `EM_VALIDACAO_S3CP` ou já respondido quando chega uma versão nova é desenho da Fase 5 (o envio e a resposta guardam-se no `Envio`, MEGA_PROMPT §7.5). Fica registado na Fase 5 do `PLANO.md` (aplicado).

### 5.2 Decisão: guarda já, desenho nas fases que criam os estados

**Corrige-se já com uma guarda mínima**, e não só com um registo, porque: (1) custa uma constante, uma condição e um teste; (2) torna o invariante verificável por um teste em vez de depender de alguém se lembrar dele na Fase 5; (3) não muda nada no uso atual (os quatro estados permitidos são os únicos que existem); (4) o comportamento certo nos outros estados não está definido em nenhuma fonte: revalidar um `PRONTO` com um catálogo novo que dá erro tira-o de `validados`? E um `ACEITE`, cujo estado é a resposta do S3CP sobre a versão enviada? Isso decide-se nos planos das fases que criam os estados (T3.4 `CONVERTIDO`, T4.1 `CORRIGIDO`, T5.5 e T5.7 os do envio), e cada um que alargue a guarda fá-lo com teste.

**Guarda:** a revalidação a pedido só se faz com o ficheiro num dos estados que a validação dá (F2-T4): `RECEBIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO`. Noutro estado: `ErroRevalidacao` (409), mensagem "O ficheiro está no estado X: a revalidação a pedido só se faz nos estados que a validação dá (RECEBIDO, COM_ERROS, COM_AVISOS, VALIDO). Nada foi alterado.", e nada se escreve (nem auditoria, como nos outros 409 da I-43). O botão "Revalidar com o catálogo atual" só aparece nesses estados. A recusa vem antes de ler o arquivo.

## 6. Coordenação com o E-092

Os dois planos mexem em `app/validacao/tabelas_fonte.py`, `app/validacao/regras/nt2017.py`, `app/web/main.py`, `app/web/templates/relatorio.html`, `app/rececao/leitura.py` (docstring de `_gravar_relatorio`) e `tests/`. **Este aplica-se depois de o E-092 estar aplicado e os seus testes a passar** (`docs/planos/E-092_correcao.md`, 6.6). O que este plano supõe do estado depois do E-092:

- `VERIFICACOES_APP` com triplos (tipo, verificador, tipos) e `APP-TAB-01` aplicável às chaves de `TABELAS_POR_TIPO`, `SALDOS_POR_TIPO` e `PEQUENAS_POR_TIPO` (as chaves não mudam aqui: só os valores de `PEQUENAS_POR_TIPO`).
- `_vista_regras` ignora as linhas `APP-`; o bloco "Verificações da aplicação" usa os títulos de `_GRUPOS_REGRAS`. Este plano **não muda a forma** de `_GRUPOS_REGRAS` (triplos chave, título, mostra motivo), para não partir esse bloco.
- `tests/casos.py::direto` desempacota os dois primeiros elementos do registo de três.

Se, ao começar, algum teste do E-092 falhar, o criador para e relata (não mistura as duas correções).

## 7. Tarefas do criador

Comandos na raiz do projeto, com `& .\.venv\Scripts\python.exe` por extenso. Sem commits. Não mexe em `docs/` além de `docs/DECISOES.md`. Valores sintéticos, inventados (`1.00`, `2.00`, `5.00`, `10.00`; projetos `P1`, `P2`; rubricas `D1`, `D2`; códigos `001`, `002`).

### 7.1 E-096 — testes dos parâmetros (`tests/test_regras_lote2.py`, secção nova "Parâmetros explícitos (E-096)"; teste 9 em `tests/test_cobertura_regras.py`)

Todos pelo `validar` completo (`correr`), período `011`, a não ser que se diga outra coisa. "Falha" = resultado `erro`/`aviso` e uma ocorrência com o código; "passa" = `passou` (ou `passou_parcial` nas BA-010, 013, 014) e nenhuma ocorrência com o código. **As listas escrevem-se no teste**, como literais, com a fonte em comentário.

| # | Teste | Casos | Mata |
|---|---|---|---|
| 1 | `test_chave_do_dorec_e_do_dodes_tem_cada_campo` | Parametrizado por (regra, a, b) × campo da chave. Regras e campos: as listas que já estão no ficheiro (l. 121–126 e 151–159: DOREC-001 a 004, DODES-001 a 006) **copiadas para um literal deste teste**; campos da chave (A-34): DOREC `TipoOrcamento`, `Programa`, `Medida`, `Economica`; DODES `TipoOrcamento`, `Funcional`, `Programa`, `Medida`, `Economica`. Dois registos que só diferem nesse campo (`E`/`I` no `TipoOrcamento`; `001`/`002` em `Funcional`, `Programa`, `Medida`; `0000000001`/`0000000002` na `Economica`): o 1.º com `a` = `10.00`, o 2.º com `b` = `10.00` → **falha** | `CHAVE_DODES` sem `Medida`; qualquer campo retirado de qualquer das chaves, na constante ou no registo |
| 2 | `test_campos_fora_da_chave_somam_no_mesmo_grupo` | DOREC-001 com dois registos que só diferem em `FonteFinanciamento` (`001`/`002`), o 1.º com `ReceitasLiquidadas` `10.00`, o 2.º com `PrevisoesCorrigidas` `10.00` → **passa**; o mesmo na DODES-001 com `FonteFinanciamento`, `Atividade` e `Projeto` (um caso por campo) → **passa** | Um campo a mais na chave (A-34: "sem `FonteFinanciamento`") |
| 3 | `test_ba_013_e_014_cada_conta_citada` | BA-013: contas `021` a `029` e `041` a `044` (RV p. 8; F2_plano 7.1), na notação do plano por literal (`02.1` … `02.9`, `04.1` … `04.4`), um registo com `TipoEconomica` `R` → **falha**. BA-014: `011` a `018`, `031`, `032` (`01.1` … `01.8`, `03.1`, `03.2`) com `D` → **falha**. E uma conta vizinha não citada em cada (`04.5` com `R` na BA-013; `03.3` com `D` na BA-014) → **passa** | BA-013 sem `044`; BA-014 sem `032`; qualquer conta retirada ou acrescentada |
| 4 | `test_ba_010_cada_campo_das_classificacoes` | Os 7 campos da A-31 por literal (`Funcional`, `Programa`, `Medida`, `FonteFinanciamento`, `Economica`, `Atividade`, `Projeto`): registo `01` com esse campo vazio (o XSD do BA aceita vazio nos 7: `([0-9]{3})?`, `([A-Z0-9]{3})?`, `([A-Z0-9]{5})?`, `([A-Z0-9]{10})?`) → **falha** (aviso) | BA-010 sem `Projeto`; qualquer campo retirado |
| 5 | `test_ba_008_e_023_so_a_conta_citada_e_as_subcontas` | BA-008: `81.1` com BA04 `5.00`/`0.00` → **passa**; `81.8.1` com o mesmo → **falha**. BA-023: `24.3.2` com BA04 `0.00`/`3.00` → **passa**; `24.3.1.1` → **falha** | BA-008 com `81`; BA-023 com `243` (mesma causa, 1.2) |
| 6 | `test_ba_011_cada_par_conta_tipo` | Os 4 pares por literal (`07.1` `R`, `07.9.1` `R`, `07.2` `D`, `07.9.2` `D`; A-32): registo com a conta e o tipo **oposto** → **falha** | BA-011 sem `07.9.1`; qualquer par retirado ou com o tipo trocado |
| 7 | `test_dppi_001_cada_parcela_do_previsto` | Os 6 campos por literal (`MontantePrevistoAnoN`, `…AnoNmais1` a `…AnoNmais4`, `…AnosSeguintes`): um registo com esse campo `2.00` e `MontantePrevistoTotal` `2.00` → **passa**. E um registo com `MontanteExecutadoAnoN` `5.00` e tudo o resto a `0.00` → **passa** (nada de fora entra nas parcelas) | DPPI-001 sem `AnosSeguintes`; qualquer parcela retirada ou acrescentada |
| 8 | `test_dppi_003_cada_par_do_resumo` | Os 15 pares por literal (F2_plano 7.1; os 5 de fontes com `TotalFonteDeFinanciamentoNaoDefinida` ↔ `FontedeFinanciamentoNaoDefinida`, e os 10 de montantes): registo `P1` com o campo do registo `1.00` e resumo `P1` com o campo do resumo `1.00` → **passa**; resumo `P1` sem esse valor (`0.00`) → **falha** | DPPI-003 com menos pares, na constante ou no registo |
| 9 | `tests/test_cobertura_regras.py::test_cada_regra_consulta_so_a_tabela_do_catalogo` | Para cada código de `REGISTOS["NT2017"]`: corre o verificador (`casos.direto`) sobre o construtor do tipo com os valores por omissão (`getattr(construtores, tipo.lower())("011")`; nas VG, o DTAS), com `monkeypatch.setattr` de `app.validacao.regras.verificadores.tabela_rubricas` e `…valores_tabela_pequena` por espiões que guardam o nome da tabela e chamam a função original. Afirma: o conjunto dos nomes consultados = `{regra.tabela_fonte}` se o catálogo o tiver, e `set()` se não tiver | EC-003 com a tabela do DPPI (mutante equivalente pelo comportamento, 1.1); qualquer regra que consulte outra tabela, ou uma tabela sem o catálogo o dizer |

Se o teste 9 falhar numa regra (consulta uma tabela que o catálogo não indica, ou nenhuma quando indica): **para e relata** com o código; é o catálogo ou o registo a rever pelo planeador, não se ajusta o teste.

**Teste 9 revisto pelo E-103** (`docs/planos/E-101_correcao.md`, 2.3 e 6.1): espia também `plano_contas_central`, que passa a receber o nome da tabela; compara com `set(regra.tabela_fonte)` (o catálogo admite uma lista: CPLC-008 e VG-009); e, antes de espiar, afirma que as funções de `app.normas.tabelas` presentes em `verificadores` são exatamente as três espiadas e que `nt2017` não importa nenhuma. A hipótese desta linha, de que cada regra consulta no máximo uma tabela e de que só duas funções leem tabelas, não se verificou na CPLC-008.

### 7.2 E-097 — comparação pelo tipo do XSD (`app/validacao/regras/nt2017.py`, `app/validacao/tabelas_fonte.py`, `tests/test_tabelas_fonte.py`)

1. `PEQUENAS_POR_TIPO`: cada entrada passa a triplo (tabela, elemento, conversão), com a conversão `_inteiro` (já existe, l. 52) quando o elemento é `xs:integer` e `None` quando é texto: `"DOREC": ((T_TIPO_RECEITA_DESPESA, "TipoReceitaDespesa", _inteiro),)`, `"DODES": (… _inteiro)`, `"CPLC": ((T_TIPOS_CONTAS_CPLC, "TipoConta", None),)`. Comentário: "conversão = o tipo do campo no XSD (F2-T12; E-097)". As chaves não mudam (o E-092 usa-as).
2. `rubricas_nas_tabelas`: o parâmetro `pequenas_por_tipo` passa a `Mapping[str, tuple[tuple[str, str, Callable[[str], object] | None], ...]]`. Com conversão: `validos = {conversao(v) for v in valores_tabela_pequena(...)}` (um valor da tabela que não converta levanta exceção → F2-T6); para cada elemento, `valor = (el.text or "").strip()`; se `conversao(valor)` levantar `ValueError` ou o resultado não estiver em `validos`, é achado (elemento, **valor como está**, el). Sem conversão: como hoje. Docstring com a F2-T12.
3. Testes novos (`tests/test_tabelas_fonte.py`):
   - `test_app_tab_01_compara_o_tipo_receita_despesa_como_inteiro`: DOREC e DODES do construtor com `TipoReceitaDespesa` `01` no registo e no resumo (`registos=[{"TipoReceitaDespesa": "01"}]`, `resumo={"01": {}}`) → sem ocorrências nos níveis 1 e 2; linha `APP-TAB-01` `passou`, nenhuma ocorrência `APP-TAB-01`; DOREC-023 (DODES-036) `passou`. O mesmo com `+2`. O caso que já existe com `3` continua a dar `APP-TAB-01` com «3».
   - `test_a_conversao_de_cada_tabela_pequena_segue_o_tipo_do_xsd`: para cada (tipo, entradas) de `PEQUENAS_POR_TIPO` e cada (tabela, elemento, conversão): os `type` de todos os `xs:element name=elemento` do XSD de trabalho do tipo (`NT2017.pasta_xsd / NT2017.xsd_por_tipo[tipo]`) são `{"xs:integer"}` se `conversao is not None`, e não contêm `xs:integer` se for `None`. E, para os tipos de `TABELAS_POR_TIPO` e `SALDOS_POR_TIPO`, o tipo de cada `Rubrica`, `RubricaAgregadora`, `MacroRubrica` e `SaldosEMovimentos` desses XSD é um `simpleType` de `NT2017n1_01_TiposDadosRubricas.xsd` com `restriction base="xs:normalizedString"` (o fundamento da comparação como texto).
4. Mata: retirar `_inteiro` de uma das entradas (o teste com `01` falha); pôr uma conversão inteira no `TipoConta` (o segundo teste falha).

### 7.3 E-098 — parte não verificada nas parciais que falham (`app/web/main.py`, `app/web/templates/relatorio.html`, `tests/test_web.py`)

1. `_GRUPOS_REGRAS` mantém a forma. Em `_vista_regras`, cada grupo passa a (título, linhas, mostra o motivo, chave, título da coluna): mostra o motivo = a marca de `_GRUPOS_REGRAS` **ou** (chave em `erro`/`aviso` e alguma linha com motivo); título da coluna = "Parte não verificada pela aplicação" em `erro`, `aviso` e `passou_parcial`, "Motivo" nos outros.
2. `relatorio.html`: a macro `tabela_regras(linhas, com_motivo, titulo_motivo)` escreve `<th>{{ titulo_motivo }}</th>`; o ciclo dos grupos desempacota os cinco elementos. O bloco "Verificações da aplicação" (E-092) não muda.
3. Teste novo `test_parcial_que_falha_diz_o_que_ficou_por_verificar`: BA de `011` (`5034501892026011MBA.xml`) com os registos `{"ContaLocal": "02.1", "TipoEconomica": "R"}` (BA-013, erro), `{"ContaLocal": "31", "BA04": ("5.00", "0.00")}` (BA-003, erro) e `{"ContaLocal": "01", "Economica": ""}` (BA-010, aviso). No relatório: a secção "Com erro" (do `<h3>Com erro` ao `<h3>` ou `<details>` seguinte) tem `<th>Parte não verificada pela aplicação</th>`; a linha `<tr id="regra-BA-013">…</tr>` contém o `parte_nao_verificada` da BA-013 lido do catálogo; a linha `regra-BA-003` não contém nenhum dos três `parte_nao_verificada` (BA-010, 013, 014); a secção "Com aviso" tem o título da coluna e a linha `regra-BA-010` contém o da BA-010. E com o DTAS de `_revalidavel` (só DTAS-001 em erro, que não é parcial): a secção "Com erro" não tem "Parte não verificada pela aplicação".
4. Nenhum teste existente afirma os títulos das colunas (procura do planeador por `Motivo` e `Passou, em parte` em `tests/`): nenhum muda.

### 7.4 E-099 — DPPI por projeto e rubrica (`app/validacao/regras/verificadores.py`, `app/validacao/regras/nt2017.py`, `tests/test_regras_lote2.py`)

1. `igualdade_de_somas(caminho, esquerda, direita, rotulos, chave: tuple[str, ...] | None = None)`: com `chave` `None`, exatamente como hoje (DPPI-007 e as suas mensagens não mudam). Com chave: agrupa com `_agrupar` e compara Σ esquerda com Σ direita em cada grupo; mensagem como a de `menor_ou_igual_por_chave` com chave: "Soma de <rótulo 0> = X; soma de <rótulo 1> = Y por (<chave>); diferença Z. Registos (n): <IDs>.", `caminho`/`linha` do primeiro registo, `id_registo` = `_ids(lista)`. Docstring com a A-36.
2. `nt2017.py`: `CHAVE_DPPI = ("NumeroDoProjeto", "RubricaOrcamental")  # DPPI-001 e 002: "por Projeto e, dentro deste, por rubrica orçamental" (A-36)`. DPPI-001 = `igualdade_de_somas(_REGISTOS, _PREVISTO, ("MontantePrevistoTotal",), ("MontantePrevistoAnoN + AnoNmais1 a AnoNmais4 + AnosSeguintes", "MontantePrevistoTotal"), chave=CHAVE_DPPI)`; DPPI-002 = `igualdade_de_somas(_REGISTOS, ("MontanteExecutadoAnosAnteriores", "MontanteExecutadoAnoN"), ("MontanteExecutadoTotal",), ("MontanteExecutadoAnosAnteriores + MontanteExecutadoAnoN", "MontanteExecutadoTotal"), chave=CHAVE_DPPI)`. DPPI-007 e DPPI-008 **não mudam**; comentário em cada: "por registo: PRESSUPOSTO da P-47 (D-66; E-099)".
3. Testes novos:
   - `test_dppi_001_e_002_somam_por_projeto_e_rubrica` (A-36): DPPI-001 com dois registos `P1`/`D1`, o 1.º com `MontantePrevistoAnoN` `4.00` e `MontantePrevistoTotal` `3.00`, o 2.º com `MontantePrevistoTotal` `1.00` → **passa** (por registo falharia nos dois); os mesmos valores com o 2.º em `P1`/`D2` → **falha**; e com o 2.º em `P2`/`D1` → **falha** (a chave tem os dois campos, por literal). A mensagem da falha tem "NumeroDoProjeto=P1, RubricaOrcamental=D1" e os IDs. O mesmo padrão na DPPI-002 (`MontanteExecutadoAnoN` `4.00`/total `3.00` e total `1.00`).
   - `test_dppi_007_e_008_comparam_por_registo_pressuposto_p_47`: DPPI-008 com dois registos `P1`/`D1`, o 1.º com executado `5.00` e previsto `4.00`, o 2.º com executado `0.00` e previsto `1.00` → **falha** (por registo); DPPI-007 com dois registos `P1`/`D1` que se compensam (o 1.º com `ReceitasGerais` `3.00` e `MontantePrevistoTotal` `2.00`, o 2.º com `MontantePrevistoTotal` `1.00`) → **falha**. Comentário: "PRESSUPOSTO da P-47 (D-66): se a resposta for outra, estas afirmações invertem-se".
4. Os casos que já existem da DPPI-001 e 002 (um registo) não mudam e continuam a passar.

### 7.5 E-100 — guarda da revalidação (`app/core/modelos.py`, `app/rececao/leitura.py`, `app/web/main.py`, `app/web/templates/relatorio.html`, `tests/test_web.py`)

1. `modelos.py`, a seguir aos estados: `ESTADOS_DE_VALIDACAO = frozenset({RECEBIDO, COM_ERROS, COM_AVISOS, VALIDO})`, com o comentário "estados que a validação dá (F2-T4); a revalidação a pedido só se faz neles (F2-T8; E-100). As fases que criam os outros estados decidem se a alargam, com teste".
2. `leitura.py::_revalidar`: logo depois da verificação de existência (404) e antes de identificar o nome e ler o arquivo, `if ficheiro.estado not in ESTADOS_DE_VALIDACAO: raise ErroRevalidacao(...)` com a mensagem da secção 5.2 (409). Docstring de `revalidar` e de `_gravar_relatorio`: uma frase sobre a guarda.
3. `main.py::relatorio`: contexto `"pode_revalidar": ficheiro.estado in ESTADOS_DE_VALIDACAO`; `relatorio.html`: o formulário do botão só com `e_a_ultima and pode_revalidar`.
4. Testes novos em `tests/test_web.py`:
   - `test_revalidar_recusa_os_estados_depois_da_validacao`, parametrizado pela lista **escrita no teste**: `CONVERTIDO`, `CORRIGIDO`, `PRONTO`, `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO`, `VALIDADO_PARA_TDC` (MEGA_PROMPT §7.4). Com `_revalidavel`, põe o estado diretamente na base; guarda (código, resultado, motivo) das `ResultadoRegra` e (id, código, tipo, mensagem) das `ResultadoValidacao`; `POST …/revalidar` → 409, "Não foi possível revalidar", "estado <X>", "Nada foi alterado", "Envio: simulado"; depois: o estado é o mesmo, as linhas iguais, nenhuma auditoria `revalidacao`; `GET` do relatório sem "Revalidar com o catálogo atual".
   - `test_revalidar_aceita_os_estados_da_validacao`, parametrizado por `RECEBIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO` (literais): com `_revalidavel` e o estado posto na base, `POST` → 303 e uma linha de auditoria `revalidacao`.
5. Os testes de revalidação que já existem (`test_web.py` l. 416–479) não mudam (o DTAS de `_revalidavel` fica `COM_ERROS`).

### 7.6 `docs/DECISOES.md`

- **F2-T8:** o texto novo do F2_plano 4.2 (com a guarda; E-100).
- **F2-T12 (nova):** o texto do F2_plano 4.2 (E-097), "assumida, à espera de aprovação".
- **I-39:** acrescentar "Corrigida pelo E-099: DPPI-001 e DPPI-002 passam a `igualdade_de_somas` com chave (`NumeroDoProjeto`, `RubricaOrcamental`) (A-36); DPPI-007 e DPPI-008 ficam por registo, PRESSUPOSTO da P-47 (D-66)."
- **I-42:** acrescentar "O `TipoReceitaDespesa` compara-se como inteiro (F2-T12; E-097)."
- **I-43:** acrescentar "Só nos estados de `ESTADOS_DE_VALIDACAO`; fora deles, 409 sem alterar nada (E-100)."

### 7.7 Verificação (o criador corre; o validador repete)

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_regras_lote2.py tests\test_cobertura_regras.py tests\test_tabelas_fonte.py tests\test_web.py -q
& .\.venv\Scripts\python.exe -m pytest -q          # todos; com tests\fixtures_reais\ presente, 0 saltados
& .\.venv\Scripts\python.exe scripts\validar_reais.py   # resumo sem valores: igual ao de antes (nenhuma combinação nova nem desaparecida; nenhum "ERRO INTERNO")
git status --porcelain --untracked-files=all
```

**Mutações (o validador, numa cópia do projeto fora do repositório; nunca no projeto):** cada linha, aplicada sozinha, faz falhar pelo menos o teste indicado; desfeita, tudo passa.

| Mutação | Teste que falha |
|---|---|
| `CHAVE_DODES` sem `Medida` | 7.1 #1 |
| `CHAVE_DOREC` sem `Economica` | 7.1 #1 |
| `CHAVE_DODES` com `FonteFinanciamento` | 7.1 #2 |
| `CONTAS_BA_013` sem `044` | 7.1 #3 |
| `CONTAS_BA_014` sem `032` | 7.1 #3 |
| `CAMPOS_BA_010` sem `Projeto` | 7.1 #4 |
| `CONTAS_BA_008` = `("81",)` | 7.1 #5 |
| `CONTAS_BA_023` = `("243",)` | 7.1 #5 |
| `CONTAS_BA_011` sem `("07.9.1", "R")` | 7.1 #6 |
| `_PREVISTO` sem `AnosSeguintes` | 7.1 #7 |
| DPPI-003 no registo com `PARES_DPPI[:5]` | 7.1 #8 |
| EC-003 no registo com `T_DPPI` | 7.1 #9 |
| `PEQUENAS_POR_TIPO["DOREC"]` sem `_inteiro` | 7.2 `test_app_tab_01_compara_o_tipo_receita_despesa_como_inteiro` |
| `CHAVE_DPPI` sem `RubricaOrcamental` | 7.4 `test_dppi_001_e_002_somam_por_projeto_e_rubrica` |
| DPPI-008 com `chave=CHAVE_DPPI` | 7.4 `test_dppi_007_e_008_comparam_por_registo_pressuposto_p_47` |
| `ESTADOS_DE_VALIDACAO` com `PRONTO` | 7.5 `test_revalidar_recusa_os_estados_depois_da_validacao` |
| Em `_vista_regras`, sem a condição de `erro`/`aviso` | 7.3 `test_parcial_que_falha_diz_o_que_ficou_por_verificar` |

E, por leitura do código: nenhuma lista de parâmetros dos testes 7.1 #1 a #8 e 7.5 é lida de `nt2017.py` ou de `modelos.py` (são literais); a `DPPI-007` continua a chamar `igualdade_de_somas` sem `chave`.

### 7.8 Condições de paragem

- Um teste do E-092 falha antes de começar: para e relata (6).
- Um teste existente falha depois destas mudanças: S2 do F2_plano (para e relata; não altera o teste). Nenhum teste existente muda por este plano (F2_plano 6.8).
- O teste 7.1 #9 falha numa regra: para e relata (7.1).
- O resumo de `scripts/validar_reais.py` muda: para e relata, sem valores (pelas contagens da secção 4.1 e 2.1, nenhuma regra muda de resultado nos reais).

## 8. Documentos (aplicado pelo planeador)

- `docs/planos/F2_plano.md`: cabeçalho; 4.2 (F2-T8 com a guarda; F2-T12 nova); 5.8 (parciais que falham); 6.6 (parâmetros explícitos); 6.8 (nota: nenhum teste existente muda pelos E-096 a E-100); 7.1 (`APP-TAB-01`; DPPI-001, 002, 007, 008; revalidação); 12 (pontos 3, 5 e 7).
- `docs/DUVIDAS.md`: cabeçalho; "Resumo" (45 abertas, 66 dúvidas; 47 perguntas; 36 pressupostos); D-66 (nova, secção L); P-47 (tabela e corpo); A-36 (lista de pressupostos e título); notas a seguir à tabela das perguntas; introdução das perguntas.
- `docs/PLANO.md`: cabeçalho e l. 4 (D-01 a D-66, P-01 a P-47, A-01 a A-36); Fase 2, "Pressupostos" (D-66, A-36) e "Perguntas" (P-47); Fases 3, 4 e 5, linha nova "Revalidação a pedido (E-100)"; §8, "Atualização (2026-11-29, correções E-096 a E-100)".

**Verificação dos documentos:**

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### D-66 ').Count                                    # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^### P-47 ').Count                                    # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| P-47 \|').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -Pattern '^\| A-36 \|').Count                                   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| aberta | 45 |').Count                  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '| **Total** | **66** |').Count           # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'Perguntas para a pessoa: 47 (P-01 a P-47)').Count   # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'pressupostos para aceitação: 36 (A-01 a A-36)').Count  # 1
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern '### Pressupostos para aceitação (A-01 a A-36)').Count  # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'D-01 a D-66; perguntas P-01 a P-47').Count  # 1
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'Revalidação a pedido (E-100)').Count        # 3
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern '| F2-T12 |').Count               # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'Parâmetros explícitos (E-096)').Count   # 1
(Select-String -LiteralPath docs\planos\F2_plano.md -SimpleMatch -Pattern 'PRESSUPOSTO da P-47').Count      # 2
```

E os factos citados, repetíveis só com leitura (contagens; nenhum valor real):

```powershell
function Get-Rubricas($f) { [xml]$t = [IO.File]::ReadAllText((Resolve-Path $f)); @($t.SelectNodes('/TabelaRubricas/Rubricas/Rubrica/Rubrica') | % { $_.InnerText.Trim() }) }
$ec = Get-Rubricas app\normas\nt2017\tabelas\NT2017n1_RubricasEC_2019.xml; $dp = Get-Rubricas app\normas\nt2017\tabelas\NT2017n1_RubricasDPPI_2019.xml
"$($ec.Count) $($dp.Count) $(@($ec | ? { $dp -notcontains $_ }).Count) $(@($dp | ? { $ec -notcontains $_ }).Count)"   # 35 35 0 0
Select-String -Path app\normas\nt2017\xsd_trabalho\* -Pattern 'type="xs:integer"' | % { "$($_.Filename):$($_.LineNumber): $($_.Line.Trim())" }   # só TipoReceitaDespesa (DOREC, DODES) entre os campos comparados com tabelas
```

## 9. Pressupostos, dúvidas e perguntas novos

- **A-36** (aceitação): DPPI-001 e DPPI-002, "por Projeto e, dentro deste, por rubrica orçamental" = soma dos registos com o mesmo (`NumeroDoProjeto`, `RubricaOrcamental`). Se for recusado: por registo.
- **D-66** (aberta → **P-47**): DPPI-007 e DPPI-008 não dizem o nível. PRESSUPOSTO: por registo.
- **P-47**: a que nível se comparam a DPPI-007 e a DPPI-008. Não bloqueia nada nos reais (todas as leituras dão o mesmo resultado); o envio do DPPI é facultativo pelo pressuposto da D-36.
- Nenhum outro. A F2-T12 (E-097) e a guarda da F2-T8 (E-100) são decisões técnicas, que o criador regista em `docs/DECISOES.md`.

## 10. O que não se conseguiu ler ou confirmar

- A RV p. 18 não se abriu como imagem (falta o `pdftoppm`); o texto das DPPI é o da transcrição do catálogo, conferido com as notas L2 e L4.
- As mutações não foram corridas pelo planeador (não executa código); a tabela 7.7 diz porque cada teste as mata, e o validador confirma-o.
- O layout do mapa DPPI (requisitos de 2017) não foi relido para saber se cada linha do mapa é um par projeto e rubrica; não muda a decisão (o texto das DPPI-001 e 002 diz o nível, e o das 007 e 008 vai à P-47).
- Se o S3CP aceita `TipoReceitaDespesa` com zeros à esquerda não se sabe por nenhuma fonte lida; a decisão da F2-T12 segue o XSD, que o aceita.
