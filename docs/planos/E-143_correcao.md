# Plano de correção — E-143 (revalidar ficheiros sem resultados de regras) e E-144 (dígitos Unicode)

> Planeador, 2026-11-30. Executa: `criador`. Verifica: `validador`. Erros em `docs/ERROS.md` (E-143: coordenador, uso pela pessoa; E-144: validador, observação O-2 da reverificação do E-142). A 1.1 e a 1.4, ponto 1, foram corrigidas pelo E-145 (`docs/planos/E-145_correcao.md` §1); as linhas de `relatorio.html` da 1.1 e da 1.2, pelo E-148 (`docs/planos/E-147_correcao.md` §2).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**.
> Pode executar-se antes, durante ou depois dos lotes 2 e 3 da E6a (`docs/planos/F4a_lotes2e3_plano.md`): não toca em `app/correcao/` fora de `grelha.py` (secção 2.3), nem nos mesmos testes, menos `tests/test_correcao_grelha.py` (um teste novo, sem mudar os existentes). Se correr a par do lote 2, o criador faz primeiro este plano.
> Regras: as da secção 0 do `docs/planos/F4a_plano.md` (sem commits; o servidor da pessoa não se toca; isolamento dos testes; nenhum valor real).

## 1. E-143 — ficheiros recebidos antes do catálogo não mostram «Revalidar com o catálogo atual»

### 1.1 Confirmação

Confirmado pela leitura do código (não executei: a base da pessoa não se abre, e o caso reproduz-se no teste da 1.4):

- `app/web/main.py` l. 423: `"regras": _vista_regras(...) if resultados else None`. Uma versão sem linhas `ResultadoRegra` dá `regras = None`.
- `app/web/templates/relatorio.html` l. 106–115 (linhas de antes da correção, aqui e nas do outro botão; o botão saiu dali, 1.3): o botão «Revalidar com o catálogo atual» está dentro de `{% if regras %}` (só aparece com resultados de regras); o outro botão (l. 47–52) só aparece em `CORRIGIDO`.
- As versões recebidas na Fase 1, antes de haver catálogo, foram validadas só nos níveis 1 e 2 e ficaram `RECEBIDO`, sem `ResultadoRegra` nem ocorrências (`ResultadoValidacao`) de nível 3 (E-145). A revalidação aceita-as (`ESTADOS_REVALIDAVEIS` inclui `RECEBIDO`; `app/rececao/leitura.py` l. 353), mas a página não oferece o botão.
- A releitura da pasta não as revalida: `_registar_ficheiro` (`leitura.py` l. 237–238) compara o SHA-256 com a última versão SAP e devolve `sem_alteracao` sem validar. É o desenho da F2-T8 (revalidação só a pedido; `docs/planos/F4a_plano.md` 6.5 já o dizia à pessoa).

### 1.2 Causa

A condição de mostrar o botão usa "há resultados de regras" como substituto de "esta versão pode revalidar-se". As duas coincidiam para tudo o que foi recebido depois da Fase 2 (a validação grava sempre os resultados, mesmo quando pára no nível 2: as regras ficam "não verificada", `tests/test_web.py::test_verificacoes_da_aplicacao_aparecem_num_bloco_a_parte`), mas não para o que entrou antes. A condição certa já existe no contexto da página: `e_a_ultima and pode_revalidar` (`pode_revalidar` = estado em `ESTADOS_REVALIDAVEIS`, `main.py` l. 415).

**A mesma causa noutros sítios (procura em `relatorio.html`, `lista.html` e `main.py`):** `{% if regras %}` também condiciona a frase "N regras não verificadas pela aplicação" (l. 39) e o cartão das regras (l. 108), que estão certos (sem resultados não há o que mostrar); a l. 181 mostra "Estrutura válida; regras de conteúdo não verificadas pela aplicação" quando não há regras, o que é verdade para estas versões; a lista mostra "—" na coluna das não verificadas (`lista.html` l. 35). «Corrigir no formulário» usa `pode_corrigir`, que não depende de resultados de regras. Só o botão de revalidar está mal condicionado. (Linhas de `relatorio.html` depois desta correção; antes dela, o cartão das regras estava na l. 106 e a frase "Estrutura válida; …" na l. 185: E-148.)

### 1.3 Correção escolhida

**(a) Mostrar o botão sempre que a revalidação é possível, num só sítio.** Em `relatorio.html`, o formulário `POST /ficheiros/{id}/revalidar` passa a estar no cartão do topo, com a condição `e_a_ultima and pode_revalidar`; em `CORRIGIDO`, com o aviso "Versão gravada; revalidação por fazer." antes dele (como hoje). O botão de dentro do cartão das regras sai. Resultado: um só botão, em qualquer estado revalidável, com ou sem resultados de regras.

**Não se escolhe (b), revalidar na leitura da pasta quando o catálogo mudou.** Razões:

1. A F2-T8 fixou a revalidação a pedido, com autor e auditoria de quem a pede; uma revalidação disparada pela leitura periódica (a cada `SNCAP_INTERVALO_LEITURA_S` segundos) mudaria estados sem pedido de ninguém, com o autor da conta que corre o servidor.
2. Só cobriria os ficheiros que ainda estão na `entrada`; os que a equipa já tirou de lá ficariam como estão: o mesmo catálogo daria resultados diferentes conforme o sítio do ficheiro.
3. Depois de um reinício com catálogo novo, a primeira leitura revalidaria em massa (99 reportes na pasta da pessoa), dentro do bloqueio da leitura, e muitos estados podiam mudar de uma vez, sem a pessoa ter pedido nem ver porquê.
4. Nos estados depois de `PRONTO` não se revalida (E-100); a leitura teria de os saltar, e a regra ficaria em dois sítios.
5. O problema relatado é a falta de um caminho na interface; a (a) dá-o sem mudar o ciclo de vida nem a auditoria.

O caso de muitos ficheiros a revalidar (todos os `RECEBIDO` de antes do catálogo) faz-se um a um com o botão. Um botão "Revalidar todos" seria uma funcionalidade nova, não pedida: fica como sugestão ao gestor, para a pessoa decidir.

### 1.4 Testes (`tests/test_web.py`)

1. **Novo** `test_revalidar_oferece_se_sem_resultados_de_regras`: com o `_revalidavel(tmp_path)` existente, apagar na base temporária as linhas `ResultadoRegra` da versão **e as `ResultadoValidacao` de nível 3 da versão**, e pôr o estado `RECEBIDO` (simula uma versão recebida antes do catálogo, que só foi validada nos níveis 1 e 2 e não tem nenhuma linha de nível 3). As duas são precisas: a frase "Estrutura válida; …" só aparece com `sem_erros and not regras` (`relatorio.html` l. 181), e `sem_erros` conta todas as ocorrências da versão (`main.py` l. 421), incluindo a DTAS-001 de nível 3 do `_revalidavel` (correção E-145). O `GET /ficheiros/{id}` tem `action="/ficheiros/{id}/revalidar"` exatamente uma vez, "Estrutura válida; regras de conteúdo não verificadas pela aplicação" e não tem o cartão das regras ("Regras de conteúdo (nível 3)"); o `POST` dá 303; depois, há linhas `ResultadoRegra` para a versão, o estado é o que a validação dá (`COM_ERROS`, pela DTAS-001 do `_revalidavel`), há uma auditoria `revalidacao`, o arquivo não mudou, e a página tem o cartão das regras e o botão uma só vez.
2. **Novo** `test_o_botao_de_revalidar_aparece_uma_so_vez`: parametrizado em `RECEBIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO` e `CORRIGIDO` (com resultados de regras): `texto.count('action="/ficheiros/{id}/revalidar"') == 1`; em `CORRIGIDO`, com o aviso "Versão gravada; revalidação por fazer.".
3. **Existentes, sem mudanças** (têm de continuar a passar): `test_revalidar_muda_o_resultado_regista_na_auditoria_e_nao_toca_no_original`, `test_revalidar_so_se_oferece_na_ultima_versao`, `test_revalidar_recusa_os_estados_depois_da_validacao` (o botão não aparece), `test_revalidar_aceita_os_estados_da_validacao`; `tests/test_web_formulario.py` l. 437 e l. 459 (`count(...) == 1` em `CORRIGIDO`); `tests/test_web_origem.py` (a rota é a mesma).

### 1.5 Verificação

- `& .\.venv\Scripts\python.exe -m pytest tests\test_web.py tests\test_web_formulario.py tests\test_web_origem.py` e o `pytest` completo, sem outros testes mudados.
- Mutações (numa cópia, uma de cada vez; cada uma faz falhar pelo menos um teste novo): voltar a pôr o botão dentro de `{% if regras %}` (teste 1); deixar os dois botões (teste 2); trocar `pode_revalidar` por `True` (o teste existente dos estados depois da validação).
- Nota para o gestor dizer à pessoa: depois de reiniciar o servidor com o código corrigido, cada ficheiro `RECEBIDO` de antes do catálogo mostra o botão; a releitura da pasta continua a não revalidar (1.3).

## 2. E-144 — `\d` aceita dígitos Unicode

### 2.1 Confirmação (executado pelo planeador, 2026-11-30, `python -I -c …` com o `.venv`, só leitura)

- `app.rececao.nomes.identificar` com o nome de um BA escrito com dígitos árabe-índicos (U+0660–U+0669) devolve `IdentificacaoNome` com `ano` = 2026 (o `int()` converte esses dígitos) e um `nif` que não é ASCII; o mesmo com dígitos de largura total (U+FF10–U+FF19). Um ficheiro assim na `entrada` seria recebido e arquivado como reporte (`arquivo\<ano>\<período com dígitos não ASCII>\…`), e só o nível 1 o daria por errado (o NIF não confere).
- `app.correcao.grelha.ler_entrada` aceita `"١٢٣,٤٥"` e `"１２"` e converte-os para `123.45` e `12.00` (o `Decimal` também aceita esses dígitos): um valor escrito no formulário com outros dígitos é aceite e gravado como ASCII, sem aviso.
- `"²".isdigit()` e `"١".isdigit()` dão `True`; `re.fullmatch(r"[0-9]", "١")` não coincide.

### 2.2 Causa

Com padrões `str`, o `re` do Python faz `\d` = qualquer dígito decimal Unicode (categoria Nd), salvo com `re.ASCII`; `str.isdigit()` aceita ainda mais (Nd e outros, como os expoentes). A norma (nome oficial: "NIF+AAAA+PPP+…", requisitos 2026 e 2017; `docs/PLANO.md` T1.6) e a F4a-T8 ("dígitos") querem os dígitos 0–9.

**A mesma causa noutros sítios de `app/`** (procura de `\d`, `isdigit`, `isdecimal`, `isnumeric` nos `.py`):

| Sítio | O que valida | Entrada | Corrige-se aqui |
|---|---|---|---|
| `app/rececao/nomes.py` l. 12 e 16 (`PADRAO`, `PADRAO_CPLC_DATA`) | nome dos ficheiros da `entrada` | de fora | **sim** |
| `app/correcao/grelha.py` l. 222 (`_ENTRADA`) | valores escritos no formulário | da equipa | **sim** |
| `app/normas/catalogo.py` l. 100 e 183 (`isdigit`) | períodos do `regras.yaml` | mantido à mão | **sim** (a mensagem promete "3 dígitos") |
| `app/normas/tabelas.py` l. 173 (`isdigit`) | períodos da tabela `Periodo` do perfil | tabela oficial | **sim** (mesma razão) |
| `app/validacao/nomenclatura.py` l. 82 (`line (\d+), column (\d+)`) | lê a mensagem de erro do `lxml` | da biblioteca | não: não valida dados; o `lxml` escreve ASCII |
| `app/correcao/xml.py` l. 20–21 | padrões `bytes` | — | não: em padrões `bytes`, `\s` e `\d` são só ASCII |
| `app/correcao/definicao.py` l. 90–91, 129 (`\s`) | fórmulas do `formularios.yaml` | mantido à mão | não: espaços, não dígitos; sem efeito |

Fora de `app/`, só para registo: `scripts/gerar_xsd_trabalho.py` l. 143–147 tem `\d` dentro dos textos dos `xs:pattern` dos XSD (correção P3, que só tira `^` e `$`). Em XML Schema, `\d` também é qualquer dígito Unicode; os XSD são os oficiais e as correções estão limitadas às P1 a P7 (MEGA_PROMPT §4.1), por isso não se mexe neles. O efeito prático é pequeno: o `Entidade` com outros dígitos falha o nível 1 (o NIF não confere).

### 2.3 Correção

1. `app/rececao/nomes.py`: `\d` → `[0-9]` nos dois padrões (mesmas quantidades: `{9}`, `{4}`, `{3}`, `{2}`).
2. `app/correcao/grelha.py`: `_ENTRADA = re.compile(r"[+-]?[0-9]+(?:[.,][0-9]{1,2})?")`.
3. `app/normas/catalogo.py` (as duas) e `app/normas/tabelas.py`: `x.isdigit()` → `x.isascii() and x.isdigit()`.

Nada mais muda (nenhuma mensagem, nenhum comportamento com dígitos 0–9).

### 2.4 Testes

1. `tests/test_nomenclatura.py` (ou `tests/test_rececao.py`, onde estiverem os testes de `identificar`), **novo** `test_nome_com_digitos_nao_ascii_e_ignorado`, parametrizado: o nome de um BA com os 16 dígitos em árabe-índico, o mesmo em largura total, um só dígito trocado (o último do período) e o CPLC na forma com mês e dia com um dígito trocado → `Ignorado` com `MOTIVO_NOME`. Os nomes escrevem-se no teste com escapes `٠`… (nada de valores reais: o NIF da EDIA é público e já está nos testes).
2. `tests/test_rececao.py`, **novo** `test_ficheiro_com_digitos_nao_ascii_na_entrada_nao_e_recebido`: numa `entrada` temporária, um ficheiro com esse nome e conteúdo de um BA sintético → `ler_entrada` lista-o nos ignorados com o motivo, não cria `Ficheiro` nem `Versao` e não escreve no arquivo.
3. `tests/test_correcao_grelha.py`, **novo** `test_entrada_com_digitos_nao_ascii_e_recusada`: `ler_entrada` levanta `ErroEntrada` com `"١٢٣"`, `"１２,５０"` e `"1٢"`; `"123,45"` continua a dar `123.45`.
4. `tests/test_catalogo_nt2017.py::test_carregador_recusa`: **caso novo na parametrização** (teste existente que muda: só ganha um caso) `("  nivel: D\n", "  nivel: D\n  periodos: ['٠١١']\n", "periodos")`; e um teste novo para o `_data` (`datas.desde` com período `"٠١١"` → `ValueError` com "3 dígitos").
5. `tests/test_tabelas.py`, **novo** `test_tabela_de_periodos_recusa_digitos_nao_ascii`: com `monkeypatch`, `tabelas._raiz` devolve uma árvore com um `Periodos` de `Periodo` `"٠١١"` e `tabelas._CACHE_PERIODOS` é trocada por um dicionário vazio (o `monkeypatch` repõe os dois) → `tabela_periodos(PERFIS["NT2017"])` levanta `ValueError`. Depois do teste, a cache real não guardou nada do falso (o `monkeypatch.setattr` da cache garante-o; o teste confere com `tabela_periodos` a dar outra vez os 439 pares reais da T2.1).

### 2.5 Verificação

- `pytest` completo; só muda o teste existente do ponto 4 (um caso a mais).
- Mutações (numa cópia, uma de cada vez): voltar a `\d` em `nomes.py` (testes 1 e 2); voltar a `\d` em `_ENTRADA` (teste 3); voltar a `isdigit()` só, em cada um dos três sítios das `normas` (testes 4 e 5).
- Procura final: nenhum `\d` em padrões `str` de `app/` que validem dados de fora ou da equipa; os que ficam são os da tabela da 2.2, linha "não".

## 3. Para o gestor (`docs/ERROS.md`)

- E-143: correção em `docs/planos/E-143_correcao.md` §1 (o botão passa a depender só de a revalidação ser possível; sem revalidação automática na leitura, com as razões da 1.3).
- E-144: correção no mesmo ficheiro, §2, com a mesma causa em `app/correcao/grelha.py` (valores do formulário) e em `app/normas/catalogo.py` e `tabelas.py`.
- Nenhum plano anterior tinha estes erros: a T1.6 do `docs/PLANO.md` e a F4a-T8 já diziam "dígitos"; foi a implementação que usou `\d` e `isdigit`. O plano original não muda.
- E-145 (erro deste plano): a 1.4, ponto 1, mandava apagar só as `ResultadoRegra`; corrigida para apagar também as `ResultadoValidacao` de nível 3, como o criador fez em `tests/test_web.py::test_revalidar_oferece_se_sem_resultados_de_regras`. O código e o teste não mudam (`docs/planos/E-145_correcao.md` §1).
- E-148 (erro deste plano): a 1.2 citava linhas de `relatorio.html` de antes da correção; corrigida para as de hoje (l. 108 e 181), e a 1.1 diz que as suas são de antes (`docs/planos/E-147_correcao.md` §2). O código não muda; a docstring do teste muda (mesmo sítio, §2.2).
