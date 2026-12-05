# Plano de correção — E-191 (a consulta que falha perde o corpo da resposta) e E-192 (correção direta, teste do arranque)

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes lidas: `docs/ERROS.md` (linhas E-191 e E-192); `app/envio/cliente.py` (`FalhaComunicacao`, `Cliente._pedir`, `consultar`, `consultar_com_resposta`); `app/envio/contrato.py` (`ErroDoServico`, `RespostaIlegivel`, `_corpo`, `ler_consulta`); `app/envio/servico.py` (`_consultar`, `fechar_submissoes_interrompidas`); `app/core/modelos.py` (coluna `resposta_bruta`, `Text`, nula); `docs/DECISOES.md` (I-96, I-120, I-121; F5-T7 e F5-T10 estão em `docs/planos/F5_plano.md`, secção 4.2); `docs/planos/E-173_correcao.md`; `docs/planos/F5_plano.md` (5.3 e 9.4); `tests/test_envio_consulta.py`; `tests/test_envio_cliente.py`; `tests/test_envio_servico.py` (`Amb`).
> Âmbito: `app/envio/contrato.py`, `app/envio/cliente.py`, `app/envio/servico.py`, `tests/test_envio_cliente.py`, `tests/test_envio_consulta.py`, `docs/DECISOES.md`. **Nenhuma coluna nova, nenhuma rota, nenhum template.** Localiza-se tudo pelo nome da função, não pela linha (há outros lotes a mexer nestes ficheiros).
> Nenhum teste contacta a pré-produção nem a produção, nem lê a credencial real: só `httpx.MockTransport`, o `Simulador` e a credencial fictícia (`LeitorFalso`, `SENHA_SENTINELA`). A salvaguarda de rede do `tests/conftest.py` continua ativa.

## 1. Confirmação

Confirmado por leitura do código (não corri sondas; a do validador, `resposta_bruta guardada: False` nos três casos, bate com o que se lê):

- **DataSet com outra forma** (e resposta vazia): `ler_consulta` levanta `RespostaIlegivel`; `consultar_com_resposta` converte-a em `FalhaComunicacao(falha)` só com o texto; o `dados` fica como variável local e perde-se.
- **HTTP diferente de 200**: a mesma `FalhaComunicacao(falha)`, só com texto.
- **SOAP Fault**: `ler_consulta` levanta `ErroDoServico(texto, codigo)`, sem o corpo; atravessa `consultar_com_resposta` sem ser apanhada.
- Em `_consultar`, só o ramo `falha is None` faz `envio.resposta_bruta = bruta.decode(...)`; nos outros a mensagem fica em `envio.mensagem` e o corpo desaparece. O `log` também não o recebe (só o tipo de uma exceção inesperada).
- Falha sem resposta (ligação, TLS, tempo esgotado, credencial em falta): não há corpo. Esse caso não é o erro.

## 2. Causa

O E-173 pôs a regra "a exceção nunca guarda o pedido nem a senha" e a implementação fechou-a por omissão: a `FalhaComunicacao` e o `ErroDoServico` só levam texto. A regra não exige isso: proíbe o **pedido** (e os objetos do `httpx` que o guardam), não a resposta. O `Cliente` já tem os bytes da resposta (`dados`), e é o único sítio onde existem; falta só um caminho para eles chegarem ao `_consultar`.

Afeta o mesmo noutros sítios:

- **`submeter`** (fora do âmbito deste erro): `Submeter_Ficheiro` com resposta ilegível ou HTTP ≠ 200 também perde o corpo (o texto vai na mensagem, o corpo não). A coluna `resposta_bruta` é, pelo plano 5.3, "corpo da última resposta de **consulta**". Ver a decisão D2 (secção 8).
- O ramo `except Exception` de `_consultar` (erro nosso, não da resposta): não há corpo a guardar.

## 3. Desenho

### 3.1 Como o corpo chega ao `_consultar` sem violar a E-173

Um atributo `corpo: bytes | None` **só com `bytes`**, em `FalhaComunicacao` e em `ErroDoServico`, preenchido pelo `consultar_com_resposta` com os bytes da resposta (limitados, 3.2). Nunca o `httpx.Response`, nunca o pedido, nunca `str` copiada de outro objeto. Sem alterar `_pedir` (que continua a não ler a credencial fora da expressão do envelope, I-96).

- `FalhaComunicacao.__init__(self, *args, corpo: bytes | None = None)`: `super().__init__(*args)` e `self.corpo = corpo`. **Só por palavra-chave**: os casos de `args` de `_CASOS_APANHADOS` (`FalhaComunicacao("m", origem)`) continuam a pôr o segundo argumento em `args`, e a mutação D1 do E-173 continua a ser apanhada.
- `ErroDoServico.__init__(self, mensagem, codigo=None, *, corpo=None)`.
- `consultar_com_resposta`: tudo o que levanta, levanta **fora** de `except` (como já faz para a `FalhaComunicacao`), para não encadear exceções nem arrastar frames do `lxml`. Forma:

```python
estado, dados = self._pedir(...)
falha = servico = None
try:
    linha = ler_consulta(dados)
except ErroDoServico as exc:
    servico = (exc.mensagem, exc.codigo)
except RespostaIlegivel as exc:
    falha = f"resposta ilegível (HTTP {estado}): {exc}"
if servico is not None:
    raise ErroDoServico(*servico, corpo=limitar_corpo(dados))
if falha is None and estado != 200:
    falha = f"resposta HTTP {estado} inesperada"
if falha is not None:
    raise FalhaComunicacao(falha, corpo=limitar_corpo(dados))
return linha, dados
```

Em êxito devolve-se `dados` inteiro, como hoje (a resposta de êxito já era gravada sem limite; não se muda).

**O que a E-173 garante e confirmação.** O `_fugas` desce em `vars(exceção)` e acha um `bytes` que contenha a senha (UTF-8 ou UTF-16-LE), um `httpx.Response`, `Request` ou `HTTPError`. O novo atributo é `bytes` da resposta: o `_fugas` passa se a resposta não tiver a senha, e o simulador e os `Response` dos testes não a têm (a mensagem do Fault do simulador é "simulado: autenticação recusada"; confirmado em `app/envio/simulador.py`). A frame `consultar_com_resposta` do traceback já era percorrida (locais `dados`, `estado`, `self`); não muda a garantia. Os testes novos (passo 5) confirmam que o percurso `_fugas` dos testes da E-173 continua a passar e **fixam** que um `corpo` com o envelope do pedido seria apanhado.

**Limite assumido (a escrever na I-125).** Se um servidor devolvesse a senha no corpo (eco do pedido), ela ficaria na `resposta_bruta` e o `_fugas` falharia no teste que a pusesse lá. Não se redige por valor: seria preciso ter a senha numa variável do `Cliente`, o que a I-96 proíbe. Um Fault de ASMX leva `faultstring` e, com erros detalhados, a pilha; não leva o pedido. A pré-produção (lote 6) é onde se confirma. Se aparecer um eco, é erro novo, com plano.

### 3.2 Limite de tamanho

Há. `LIMITE_CORPO_BYTES = 262_144` (256 KiB), em `cliente.py`, e `limitar_corpo(dados: bytes) -> bytes`: se `len(dados) <= LIMITE`, devolve `dados`; senão, `dados[:LIMITE] + b"\n[truncado: %d bytes no total]" % len(dados)`. Só nas falhas (o corpo vive na exceção, que não deve guardar megabytes de uma página de erro; os 43 relatórios reais do S3CP têm cerca de 1 KB). 256 KiB é suposição, não matéria contabilística: cabe qualquer Fault ou página de erro de ASMX, e deixa de fora um corpo anormal. Corta-se em bytes; um carácter UTF-8 cortado ao meio passa a U+FFFD na descodificação (3.3). Sem limite adicional no êxito.

### 3.3 O que se grava na `resposta_bruta`

**Passa a guardar a última resposta recebida, mesmo ilegível**, em qualquer consulta que tenha recebido uma resposta (êxito, DataSet noutra forma, HTTP ≠ 200, Fault, corpo vazio). Regras:

- Há resposta (`corpo is not None`, incluindo `b""`): `envio.resposta_bruta = texto(corpo)`, **antes** de decidir entre êxito e falha, na mesma transação da mensagem e do `n_consultas`. A resposta anterior é substituída (já era assim: "corpo da última resposta lida").
- Não houve resposta (ligação, TLS, tempo esgotado, credencial em falta, erro inesperado): `resposta_bruta` **não se toca** (fica a última recebida, ou `None`).
- Corpo vazio guarda-se como `""` (distingue "recebi vazio" de "nunca recebi").
- `texto(corpo)` = `corpo.decode("utf-8", "replace")` com cada `\x00` trocado por `�` (a base é "compatível com PostgreSQL", que recusa NUL em texto). Aplica-se também ao êxito.
- A `mensagem` do envio mantém-se como está (texto curto, "consulta N sem resposta: …"); o corpo vai só na `resposta_bruta`. Nunca o pedido nem o envelope.
- O estado do envio e a decisão de continuar a consultar não mudam (F5-T10: falha → continua no intervalo seguinte). Em particular, um corpo legível com HTTP ≠ 200 **não** se interpreta como relatório: fica `ENVIADO`/`EM_VALIDACAO_S3CP`, só com o corpo guardado.
- **Log:** o corpo não vai para o log (pode ser grande e tem dados da entidade; a base já o guarda, e sobrevive a um reinício). Ver D1 na secção 8.

## 4. Passos (criador)

1. **`app/envio/contrato.py`**: `ErroDoServico` com `corpo` só por palavra-chave (3.1); docstring: "`corpo`: bytes da resposta recebida, só nas consultas, nunca o pedido". O resto do ficheiro igual.
   *Verificação:* passos 4 e 5.
2. **`app/envio/cliente.py`**: `LIMITE_CORPO_BYTES`, `limitar_corpo`, `FalhaComunicacao(*args, corpo=None)` e a nova `consultar_com_resposta` (3.1 e 3.2). Atualizar as docstrings de `FalhaComunicacao`, `consultar` e `consultar_com_resposta` ("a exceção leva o corpo da resposta, nunca o pedido") e a do módulo, se citar a regra. `_pedir` e `submeter` não mudam.
   *Verificação:* passo 4.
3. **`app/envio/servico.py`**, `_consultar`: apanhar `CredencialEmFalta` à parte de `FalhaComunicacao` (a primeira sem corpo); `except FalhaComunicacao as erro: falha = str(erro); bruta = erro.corpo`; `except ErroDoServico as erro: falha = …; bruta = erro.corpo`. Na segunda sessão, antes do `if falha is not None`:

```python
if bruta is not None:
    envio.resposta_bruta = _texto_da_resposta(bruta)
```

   e retirar a atribuição do ramo de êxito. `_texto_da_resposta(bruta: bytes) -> str` conforme 3.3. Não escrever o corpo no `log`.
   *Verificação:* passo 5.
4. **`tests/test_envio_cliente.py`** (secção do E-173, junto de `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha`):
   - `test_a_falha_de_comunicacao_e_o_erro_do_servico_levam_o_corpo_da_resposta`: parametrizado com quatro respostas (cada uma uma `tratar(pedido)` que começa por `assert SENHA_SENTINELA.encode("utf-8") in pedido.content`): `http_503` (503, `<html>Service Unavailable</html>`), `corpo_vazio` (200, `b""`), `dataset_outra_forma` (200, envelope SOAP válido cujo `Body` só tem `<Obter_RelatorioDoFicheiroSubmetidoResponse xmlns="http://unileotempuri.org/"><Obter_RelatorioDoFicheiroSubmetidoResult><Outro/></Obter_RelatorioDoFicheiroSubmetidoResult></Obter_RelatorioDoFicheiroSubmetidoResponse>`) e `fault_500` (500, Fault com `faultcode` `soap:Server` e `faultstring` `Erro interno (teste)`). Espera: `cliente.consultar("x")` levanta `FalhaComunicacao` (as três primeiras) ou `ErroDoServico` (a última), com `e.value.corpo == <os bytes enviados>` e `isinstance(e.value.corpo, bytes)`; `_fugas(e.value) == []`; `e.value.__cause__ is None and e.value.__context__ is None`. Para o Fault, `e.value.mensagem == "Erro interno (teste)"` e `codigo == "soap:Server"` (a mensagem não muda).
   - `test_sem_resposta_nao_ha_corpo`: com `_origem_connect`, `_origem_timeout` e `_origem_certificado` (já definidas), `e.value.corpo is None`.
   - `test_limitar_corpo_nos_limites`: `LIMITE-1`, `LIMITE` e `LIMITE+1` bytes: os dois primeiros iguais; o terceiro é `dados[:LIMITE]` seguido de `b"\n[truncado: N bytes no total]"` com N = `LIMITE+1`.
   - `test_o_corpo_grande_vai_limitado_na_falha_e_inteiro_no_exito`: resposta 503 de `LIMITE + 1000` bytes → `len(e.value.corpo)` = `LIMITE` + o comprimento do marcador; uma consulta bem-sucedida (`Simulador`) devolve `consultar_com_resposta(...)[1]` igual ao corpo do simulador, sem marcador.
   - `test_os_argumentos_da_falha_continuam_a_ser_args`: `FalhaComunicacao("m", "x", corpo=b"y").args == ("m", "x")` e `ErroDoServico("m", "c", corpo=b"y").args == ("m",)`.
   - Em `_CASOS_APANHADOS`: `corpo_com_o_envelope` → `FalhaComunicacao("m", corpo=pedido.content)` (apanhado: `bytes` com a senha) e `erro_do_servico_com_o_envelope` → `ErroDoServico("m", "c", corpo=pedido.content)`. Em `_CASOS_NAO_APANHADOS`: `falha_com_corpo` → `FalhaComunicacao("m", corpo=b"<html/>")` e `erro_do_servico_com_corpo` → `ErroDoServico("m", "c", corpo=b"<f/>")`.
   - Os existentes mantêm-se sem alteração: `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha`, `test_senha_sentinela_nao_aparece_em_logs_nem_excecoes` e `test_o_percurso_*` têm de passar tal como estão, com o `app/` novo (é a confirmação de que o percurso `_fugas` da E-173 continua a passar).
   *Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_envio_cliente.py` passa.
5. **`tests/test_envio_consulta.py`** (secção 44; `amb.cliente(httpx.MockTransport(...))` aceita o transporte; um helper `_resposta(amb, estado_http, corpo)` que devolve o cliente de uma resposta fixa):
   - `test_a_consulta_que_falha_guarda_a_resposta_recebida`, parametrizado com os quatro casos do passo 4 mais `dataset_legivel_com_http_202` (202 com o corpo de um relatório bom, tirado do `Simulador("aceite", 0, …)` depois de o relatório existir). Em cada: `amb.enviar()`, uma consulta, e `envio.resposta_bruta == corpo.decode()` (para o vazio, `== ""` e não `None`); o estado continua `ENVIADO`; `n_consultas == 1`; `mensagem` começa por `consulta 1 sem resposta: resposta ilegível (HTTP 200)` / `…(HTTP 503)` / `resposta HTTP 202 inesperada`, e para o Fault por `o S3CP recusou a consulta: Erro interno (teste)`; no caso 202, `relatorio_xml is None` e `estado_s3cp is None` (o corpo legível não se interpreta); `proxima_consulta_em == T0 + 30 s`.
   - `test_a_resposta_anterior_fica_se_a_consulta_seguinte_nao_recebe_nada`: `Simulador("aceite", 100_000, relogio)`; a primeira consulta dá `EM_VALIDACAO_S3CP` com `resposta_bruta` A; a segunda, com `ConnectError`, deixa A e a mensagem "consulta 2 sem resposta: falha na ligação…"; a terceira, 503, troca A pelo corpo do 503; a quarta, bem-sucedida, troca-o pelo novo corpo. Também a credencial em falta deixa a anterior.
   - `test_o_corpo_grande_fica_truncado_e_o_que_nao_e_utf8_fica_legivel`: 503 com `LIMITE_CORPO_BYTES + 1000` bytes → `len(resposta_bruta.encode("utf-8")) == LIMITE + len(marcador)` e termina com `[truncado: N bytes no total]`; 503 com `b"abc\x00\xff<x/>"` → `resposta_bruta == "abc��<x/>"` e sem `\x00`.
   - `test_a_senha_e_o_corpo_na_consulta_que_falha` (junto do `test_senha_sentinela_nao_fica_da_consulta`, partilhando um helper `_sem_senha_na_base(amb)` extraído dele para a verificação das tabelas): `caplog` em `DEBUG`; uma 503 com o corpo `CORPO-DE-TESTE-503` e uma 500 com Fault, ambas com `tratar` que afirma `SENHA_SENTINELA.encode("utf-8") in pedido.content`; depois de cada consulta, `SENHA_SENTINELA not in caplog.text`, **`CORPO-DE-TESTE-503 not in caplog.text`** (fixa a decisão de o corpo não ir para o log) e a verificação das tabelas (a senha nunca está em nenhuma linha; o corpo está só em `envio.resposta_bruta`). (O texto "Service Unavailable" não serve de marca: o `httpx` regista a frase de estado.)
   - **Alterações a testes existentes** (só acrescentar asserções): em `test_credencial_em_falta_ou_soap_fault_numa_consulta_continuam_pendentes`, a seguir à primeira consulta `assert envio.resposta_bruta is None` e a seguir à segunda `assert "autenticação recusada" in envio.resposta_bruta`; em `test_falha_de_rede_numa_consulta_continua_pendente_sem_submeter`, `assert envio.resposta_bruta is None` na primeira consulta. O teste 38 e `tests/test_web_origem.py` não mudam.
   *Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_envio_consulta.py` passa.
6. **`docs/DECISOES.md`** (o `criador` regista como "assumida, à espera de aprovação"): nova **I-125** (o número livre a seguir à I-124; confirmar) com o desenho de 3.1 a 3.3, o limite de 256 KiB, o limite do eco da senha (3.1) e "o corpo não vai para o log"; **I-120**: trocar "`resposta_bruta` = o corpo da última resposta lida (UTF-8, carateres inválidos substituídos), nunca o pedido" por "o corpo da última resposta **recebida** numa consulta, mesmo ilegível, de erro ou de HTTP ≠ 200 (as falhas sem resposta deixam a anterior), limitado a 256 KiB nas falhas, UTF-8 com carateres inválidos e NUL substituídos, nunca o pedido (E-191, I-125)"; **I-96**: acrescentar "A exceção leva o `corpo` (só `bytes`) da resposta recebida na consulta, nunca o pedido nem o `httpx.Response` (E-191)".
   *Verificação:* o validador lê as três linhas.
7. **E-192 (correção direta, junto deste plano).** Em `tests/test_envio_consulta.py`, junto de `test_a_submeter_no_arranque_passa_a_falha_comunicacao_sem_submeter`: `test_a_submeter_de_pre_producao_no_arranque_de_uma_aplicacao_simulada_tambem_se_fecha`. Uma linha `_inserir_envio(amb, estado=A_SUBMETER, identificador=None, modo="pre_producao")` e outra `modo="simulado"`; a aplicação é a do `amb` (`modo_envio="simulado"`), arranque por `_arrancar_e_parar(amb.config, simulador)` com `Simulador("aceite", 0, RelogioFalso())`. Espera: as duas passam a `FALHA_COMUNICACAO` com `MENSAGEM_SUBMISSAO_INTERROMPIDA`; duas auditorias `envio_interrompido`, a do envio de pré-produção com "modo pre_producao" no detalhe; `simulador.pedidos == 0`. Fecha a I-121 ("de qualquer modo") e mata a mutação M16 (fecho só do modo `simulado`: `where(Envio.modo == "simulado")` ou `config.modo_envio` em `fechar_submissoes_interrompidas`/`lifespan`), porque o envio de pré-produção ficaria `A_SUBMETER`.
   *Verificação:* o teste passa; com a M16 numa cópia (secção 6) falha.
8. `pytest` completo: o total anterior (1265 mais o que o lote 5 acrescentou) mais os novos, 0 falhados, 0 saltados a mais.

## 5. Os testes que mudam

- Mudam (só acrescentam asserções): `test_credencial_em_falta_ou_soap_fault_numa_consulta_continuam_pendentes`, `test_falha_de_rede_numa_consulta_continua_pendente_sem_submeter`, e `test_senha_sentinela_nao_fica_da_consulta` (extração do helper `_sem_senha_na_base`, sem mudar o que verifica).
- Não mudam, e têm de continuar a passar: todos os de `tests/test_envio_cliente.py` já existentes (em especial os do E-173: `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha`, `test_o_percurso_apanha_…`, `test_o_percurso_nao_apanha_…`, `test_senha_sentinela_nao_aparece_em_logs_nem_excecoes`), o teste 38 e `tests/test_web_origem.py`.
- Novos: os do passo 4 (cliente), os do passo 5 (serviço) e o do passo 7 (E-192).

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais os novos, 0 falhados. Em especial `tests\test_envio_cliente.py` completo, com os testes do E-173 sem alteração (o percurso `_fugas` continua a passar).
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, só com os dois ficheiros de testes de envio na cópia; nenhuma gera tráfego para fora do PC nem lê credenciais reais.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| V0 | nenhuma (controlo) | nada |
| V1 | `_consultar`: `resposta_bruta` só no ramo de êxito (como hoje) | `test_a_consulta_que_falha_guarda_a_resposta_recebida` (todos os casos) |
| V2a | `consultar_com_resposta`: `corpo=limitar_corpo(dados) if estado == 200 else None` na `FalhaComunicacao` | `http_503` e `dataset_legivel_com_http_202` (cliente e serviço) |
| V2b | idem com `if estado != 200 else None` | `corpo_vazio` e `dataset_outra_forma` |
| V3 | o Fault levanta-se sem `corpo` | `fault_500` (cliente e serviço) |
| V4 | `limitar_corpo` devolve `dados` sem cortar | `test_limitar_corpo_nos_limites`, `test_o_corpo_grande_…` |
| V5 | `limitar_corpo` com `dados[:LIMITE - 1]`, ou com `<` em vez de `<=` | `test_limitar_corpo_nos_limites` |
| V6 | `FalhaComunicacao(falha, corpo=envelope_consultar(*self._credencial(), identificador))` | `test_a_falha_de_comunicacao_e_o_erro_do_servico_levam_o_corpo…` (o `_fugas`) e `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha` |
| V7 | `ErroDoServico(..., corpo=resposta)` com o `httpx.Response` (guardado em `_pedir` num atributo temporário) | o `_fugas` do mesmo teste |
| V8 | `_consultar`: `envio.resposta_bruta = None` no ramo `falha is not None` | `test_a_resposta_anterior_fica_…` |
| V9 | `if bruta:` em vez de `if bruta is not None:` | caso `corpo_vazio` (espera `""`) |
| V10 | `_texto_da_resposta` sem a troca do NUL | `test_o_corpo_grande_fica_truncado_e_o_que_nao_e_utf8_fica_legivel` |
| V11 | `log.warning("…%s", bruta)` na falha | `test_a_senha_e_o_corpo_na_consulta_que_falha` (`CORPO-DE-TESTE-503` no `caplog`) |
| V12 | `FalhaComunicacao.__init__(self, mensagem, corpo=None)` (posicional) | `test_os_argumentos_da_falha_continuam_a_ser_args` |
| V13 | `_pedir` ou `consultar_com_resposta` com a senha guardada num atributo ou no `corpo` | os do E-173 (`_fugas`) |
| M16 | `fechar_submissoes_interrompidas` só dos envios `modo == "simulado"` | o teste do passo 7 (E-192) |

3. Leitura: nenhum teste novo chama `criar_cliente` em `pre_producao` nem lê credenciais; a I-125 diz o que se garante e o limite do eco da senha.

## 7. Plano original

`docs/planos/F5_plano.md`, 5.3, diz da `resposta_bruta`: "corpo da última resposta de consulta; nunca o pedido". Está certo mas incompleto para o lote 6 (9.4: "a `resposta_bruta` (copiada para `tests/fixtures_reais/ppr/`)"): devia dizer "mesmo ilegível ou de erro". Corrigida a frase em 5.3 (E-191, 2026-12-05). A secção 9.3 não tinha teste das falhas com corpo (os testes 38 a 44 só liam o êxito): ficam os do passo 5.

## 8. Escolhas que merecem decisão da pessoa

- **D1. O corpo no log.** (a) **Não** (recomendada): só na base; o log fica como está. (b) Também no log, num registo `WARNING` por falha, limitado a 2 KiB: mais cómodo para quem lê o servidor, mas põe dados da entidade e páginas de erro inteiras num ficheiro de log que não tem o tratamento da base. O plano segue (a).
- **D2. A resposta da submissão.** Este plano só trata a consulta (é o que o E-191 e a 5.3 dizem). `Submeter_Ficheiro` com resposta ilegível ou HTTP ≠ 200 também perde o corpo, e a primeira vez que se vê a resposta real da pré-produção (lote 6) é uma submissão. (a) Deixar assim e ler a resposta da submissão pelo `Erro: …`/mensagem que já se guarda. (b) **Recomendada, como plano à parte antes do lote 6:** pôr o `corpo` também em `ResultadoSubmissao` e gravá-lo na `resposta_bruta` do envio nas falhas (hoje a coluna só recebe consultas). Mexe em `submeter_envio` e na F5-T9 (a gravação da resposta); não se faz aqui sem indicação. **Decidida em 2026-12-05 pela sessão principal: opção (b); plano em `docs/planos/F5_D2_corpo_submissao_plano.md`.**
- **D3. Limite de 256 KiB.** Suposição minha (3.2), não pedida pela pessoa; muda-se numa constante.

## 9. Condições de paragem

- O `_fugas` dá achados no `app/` novo (testes do E-173 ou os novos): pára e relata o caminho do achado, sem afrouxar o percurso nem acrescentar exceções.
- Para fechar o E-191 parecer preciso ler a credencial fora da expressão do envelope, guardar o pedido ou o `httpx.Response`, ou redigir a senha do corpo: pára (viola a I-96/E-173); relata.
- Um teste existente, fora dos listados na secção 5, falha: pára e relata (não o ajustes).
- Algum teste faz um pedido real ou lê a credencial real (a salvaguarda de rede do `conftest.py` salta): pára.
- O `_fugas` acha a senha no corpo de uma resposta do simulador ou de um dos `Response` dos testes: pára e relata de onde vem (não se redige o corpo).
- A mesma verificação falha depois de duas correções: bloqueio, relata à pessoa.
