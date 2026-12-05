# Plano — D2 do E-191, opção (b): o corpo da resposta de `Submeter_Ficheiro` não se perde

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal (que adotou a opção (b) da D2, `docs/planos/E-191_correcao.md`, secção 8).
> Fontes lidas: `docs/planos/E-191_correcao.md` (modelo, e a D2); `app/envio/cliente.py` (`submeter`, `_pedir`, `ResultadoSubmissao`, `limitar_corpo`, `FalhaComunicacao`); `app/envio/contrato.py` (`ler_submissao`, `_corpo`, `ErroDoServico`, `RespostaIlegivel`); `app/envio/servico.py` (`_submeter`, `_gravar_resposta`, `_texto_da_resposta`, `_consultar`, `fechar_submissoes_interrompidas`); `app/envio/simulador.py` (resposta de `Submeter_Ficheiro`, cenários `erro_submissao` e `falha_depois_de_receber`); `app/core/modelos.py` (`Envio`, `resposta_bruta`, `create_all`); `docs/DECISOES.md` (I-96, I-117, I-120, I-122, I-125); `docs/planos/F5_plano.md` (5.3, 9.4); `tests/test_envio_cliente.py`; `tests/test_envio_servico.py`; `tests/test_envio_consulta.py` (helpers `_resposta`, `_onde_esta`, `_sem_senha_na_base`).
> Âmbito: `app/envio/cliente.py`, `app/envio/servico.py`, `tests/test_envio_cliente.py`, `tests/test_envio_servico.py`, `docs/DECISOES.md`, `docs/planos/F5_plano.md` (uma frase em 5.3). **Nenhuma coluna nova, nenhuma rota, nenhum template, nenhuma mudança em `app/envio/contrato.py`, `app/core/modelos.py`, `app/web/` nem `tests/conftest.py`.**
> Há um `criador` a fazer o lote 7 em paralelo (`app/web/main.py`, `tests/conftest.py`, e os `TestClient` de todos os testes). Localiza-se tudo pelo nome da função, não pela linha; reler cada ficheiro de teste imediatamente antes de o editar; não tocar nos `TestClient` nem no `conftest.py`.
> Nenhum teste contacta a pré-produção nem a produção, nem lê a credencial real: só `httpx.MockTransport`, o `Simulador` e a credencial fictícia (`LeitorFalso`, `SENHA_SENTINELA`). A salvaguarda de rede do `tests/conftest.py` continua ativa.
> **Prioridade:** tem de estar aplicado e verificado antes de a pessoa testar a pré-produção (lote 6): a primeira resposta real que se vê é a de uma submissão.

## 1. Confirmação

Confirmado por leitura do código (não corri sondas):

- `Cliente.submeter` tem `estado, dados = self._pedir(...)`. Nos quatro desfechos com resposta, `dados` perde-se: `ErroDoServico` (SOAP Fault, ou texto "Erro…") → `ResultadoSubmissao(ERRO_SUBMISSAO, mensagem=exc.mensagem)`; `RespostaIlegivel` (vazia, sem `Submeter_FicheiroResult`, não XML) → `FALHA_COMUNICACAO` com `resposta ilegível (HTTP n): …`; HTTP ≠ 200 com identificador legível → `FALHA_COMUNICACAO` com `resposta HTTP n inesperada` (o identificador também se deita fora, F5-T8); só o êxito (`ENVIADO`) guarda o identificador.
- `ResultadoSubmissao` tem três campos (`estado`, `identificador`, `mensagem`), sem corpo. `_gravar_resposta` grava só esses três na linha do `envio`. A coluna `resposta_bruta` só se escreve em `_consultar`.
- Falha sem resposta (ligação, TLS, tempo esgotado, `falha_depois_de_receber` do simulador): `_pedir` levanta `FalhaComunicacao` sem corpo. Esse caso não tem nada a guardar.
- O E-173 já cobre `submeter`: `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha` aplica o `_fugas` ao `ResultadoSubmissao`.

## 2. Causa e alcance

Igual à do E-191: a regra do E-173 proíbe o **pedido** (e os objetos do `httpx`), não a resposta; a implementação fechou-a por omissão, e o corpo morre numa variável local de `submeter`. Para a consulta o E-191 já o corrigiu; falta o mesmo na submissão.

Mesma causa noutros sítios: nenhum. `_pedir` só devolve `(estado, dados)`; o ramo `except Exception` de `_submeter` (erro nosso) não tem corpo; as falhas sem resposta também não.

## 3. Desenho

### 3.1 Onde se grava: a `resposta_bruta` do envio, sem coluna nova

**Escolha: a `resposta_bruta` da linha do `envio`, que passa a ser "o corpo da última resposta do S3CP recebida pelo envio, na consulta ou numa submissão que falhou". Justificação:**

1. **Uma coluna nova não chega às bases que já existem.** `app/core/modelos.py::criar_motor` usa `Base.metadata.create_all`, que cria tabelas em falta mas não acrescenta colunas a uma tabela que já existe, e não há mecanismo de migração em `app/`. A tabela `envio` existe na base local da pessoa desde o lote 3 (a aplicação arrancou no modo `simulado`): uma coluna `resposta_submissao` daria `no such column` no primeiro envio de pré-produção, ou obrigava a um mecanismo de migração que ninguém pediu. A `resposta_bruta` já existe, é `Text` e nula.
2. **Não há conflito de significado.** Um envio cuja submissão falha termina em `ERRO_SUBMISSAO` ou `FALHA_COMUNICACAO`, que não estão em `ESTADOS_A_CONSULTAR` (`ENVIADO`, `EM_VALIDACAO_S3CP`): nunca se consulta (`motivo_sem_consulta`), por isso nenhuma consulta escreve por cima do corpo da submissão. Um envio `ENVIADO` começa com `resposta_bruta` nula e é a consulta que a preenche. A operação a que o corpo pertence deduz-se do estado e do `n_consultas` (0 e sem `identificador` = submissão).
3. É a leitura que o plano do lote 6 já faz (`docs/planos/F5_plano.md`, 9.4: "a `resposta_bruta` (copiada para `tests/fixtures_reais/ppr/`)"): um só sítio onde a sessão principal vai buscar a resposta real, qualquer que seja o desfecho.
4. Corpo e `mensagem` ficam separados, como na consulta: a `mensagem` mantém o texto curto de hoje; o corpo vai só na `resposta_bruta`.

**O êxito (`ENVIADO`) não grava corpo.** O identificador já tem coluna; a primeira consulta (até 15 s depois) substituiria o corpo da submissão; e guardá-lo exigiria coluna própria (ponto 1). Fica como dúvida D-a (secção 8): se a pessoa quiser ver o corpo cru da submissão com êxito para confirmar a D-46 (forma do identificador), é decisão separada com coluna e migração.

### 3.2 Como o corpo chega ao `_gravar_resposta` sem violar a E-173

`ResultadoSubmissao` ganha um quarto campo **depois dos três existentes**, só `bytes`:

```python
corpo: bytes | None = field(default=None, repr=False)
```

(`from dataclasses import dataclass, field`.) Só `bytes` da resposta recebida; nunca o `httpx.Response`, o pedido nem o envelope. `repr=False`: um corpo de até 256 KiB não entra em `repr(resultado)`, `log` por engano ou mensagem de teste. Os três primeiros campos mantêm a ordem e o nome (todos os usos em `app/` e nos testes são por palavra-chave a partir do segundo; `ResultadoSubmissao("e", "i", "m")` continua a significar o mesmo).

`Cliente.submeter` (o resto igual): nos desfechos com resposta, `corpo=limitar_corpo(dados)`:

- `except ErroDoServico as exc: return ResultadoSubmissao(ERRO_SUBMISSAO, mensagem=exc.mensagem, corpo=limitar_corpo(dados))`;
- `except RespostaIlegivel as exc: return ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=f"resposta ilegível (HTTP {estado}): {exc}", corpo=limitar_corpo(dados))`;
- `estado != 200`: `ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=f"resposta HTTP {estado} inesperada", corpo=limitar_corpo(dados))`;
- `FalhaComunicacao` de `_pedir` (sem resposta): `ResultadoSubmissao(FALHA_COMUNICACAO, mensagem=str(exc))`, **sem corpo** (a `FalhaComunicacao` de `_pedir` tem `corpo=None`; não se usa `exc.corpo`);
- `ENVIADO`: sem corpo.

Os `return` dentro do `except` já existem e não encadeiam nada (não há `raise`), e a exceção não fica no resultado. Não se muda `_pedir`, `contrato.py` nem `ler_submissao`.

**Garantia da E-173 (e o seu limite).** O `_fugas` desce em `vars(resultado)`, acha um `bytes` com a senha (UTF-8 ou UTF-16-LE) e passa se a resposta não a tiver; as respostas do simulador e dos `Response` dos testes não a têm. Os testes novos confirmam que o percurso `_fugas` dos testes da E-173 continua a passar e **fixam** que um `corpo` com o envelope do pedido seria apanhado. Limite igual ao da I-125: se um servidor devolvesse a senha no corpo (eco do pedido), ficaria na `resposta_bruta`; não se redige por valor (seria preciso ter a senha numa variável do `Cliente`, o que a I-96 proíbe). Confirma-se na pré-produção; um eco seria erro novo, com plano.

### 3.3 Gravação em `_gravar_resposta` (F5-T9, E-184, I-117)

Na mesma sessão e `commit` que o `estado`, o `identificador` e a `mensagem`, portanto dentro das três tentativas:

```python
if resultado.corpo is not None:
    envio.resposta_bruta = _texto_da_resposta(resultado.corpo)
```

- `_texto_da_resposta` (já existe, definida mais abaixo no módulo; chama-se em tempo de execução, não precisa de mudar de sítio): UTF-8 com `replace` e cada NUL trocado por U+FFFD.
- `corpo is not None`, não `if resultado.corpo:`: corpo vazio (HTTP 200 vazio) grava-se como `""` (distingue "recebi vazio" de "nunca recebi").
- Sem resposta ou êxito: `resposta_bruta` fica `None` (a linha é nova).
- **Log: o corpo não vai para o log**, nem no `WARNING` de cada tentativa nem no `ERROR` final do `_gravar_resposta` (como a escolha D1 (a) da I-125). Consequência assumida: se as três tentativas de gravar falharem, a linha fica `A_SUBMETER` e o corpo perde-se (o `ERROR` já guarda o estado, o identificador e a mensagem). Evento raro (E-184); não se acrescenta um segundo sítio de escrita.
- Não muda: o estado do envio, o `ResultadoEnvio`, a auditoria `envio`, a mensagem, a página. A `resposta_bruta` continua a não aparecer nas páginas (I-122: o teste das rotas `GET` não admite `http://`); lê-se da base.

## 4. Passos (criador)

1. **`app/envio/cliente.py`**: `from dataclasses import dataclass, field`; o campo `corpo` em `ResultadoSubmissao` (3.2) com docstring "`corpo`: bytes da resposta recebida, limitados por `limitar_corpo`, só nas falhas da submissão com resposta; nunca o pedido (E-191, I-128)"; `submeter` conforme 3.2. Atualizar a docstring do módulo (a linha "Na consulta que falha com resposta…" passa a dizer "Na consulta e na submissão que falham com resposta, …") e a de `submeter`.
   *Verificação:* passo 3.
2. **`app/envio/servico.py`**, `_gravar_resposta`: o `if resultado.corpo is not None:` de 3.3, antes de `sessao.commit()`; docstring: "a resposta do serviço (estado, identificador, mensagem e, nas falhas com resposta, o corpo)". Nenhuma outra mudança; o corpo não entra em nenhum `log.*`.
   *Verificação:* passo 4.
3. **`tests/test_envio_cliente.py`** (secção E-191, a seguir a `test_os_argumentos_da_falha_continuam_a_ser_args`). Reutilizar `RESPOSTAS_COM_CORPO`, `CORPO_DATASET_OUTRA_FORMA`, `CORPO_FAULT`, `_resposta_fixa`, `_cliente_com`, `PARAMETROS`, `_fugas`, `_origem_*`:
   - `test_a_submissao_que_falha_com_resposta_leva_o_corpo`, parametrizado com seis casos; em cada, `tratar(pedido)` afirma `SENHA_SENTINELA.encode("utf-8") in pedido.content`:
     - `http_503` → (503, `<html>Service Unavailable</html>`): `FALHA_COMUNICACAO`, `mensagem` começa por `resposta ilegível (HTTP 503)`;
     - `corpo_vazio` → (200, `b""`): `FALHA_COMUNICACAO`, `corpo == b""` e `is not None`;
     - `sem_resultado` → (200, `CORPO_DATASET_OUTRA_FORMA`, é um envelope válido sem `Submeter_FicheiroResult`): `FALHA_COMUNICACAO`, `mensagem` começa por `resposta ilegível (HTTP 200)`;
     - `fault_500` → (500, `CORPO_FAULT`): `ERRO_SUBMISSAO`, `mensagem == "Erro interno (teste)"`;
     - `erro_no_texto` → a resposta de `Simulador("erro_submissao").tratar(pedido)` (200, "Erro: ficheiro recusado na submissão (simulado)."): `ERRO_SUBMISSAO`, `mensagem` começa por `Erro:`;
     - `identificador_com_http_202` → a resposta de `Simulador("aceite").tratar(pedido)` com HTTP 202: `FALHA_COMUNICACAO`, `identificador is None`, `mensagem == "resposta HTTP 202 inesperada"`, e o `corpo` contém o `SIMULADO-aceite-` (o identificador recebido fica visível no corpo mesmo não contando como enviado).
     Para todos: `isinstance(resultado.corpo, bytes)`, `resultado.corpo ==` os bytes que o transporte devolveu, `_fugas(resultado) == []`.
   - `test_a_submissao_sem_resposta_ou_com_exito_nao_leva_corpo`: com `_origem_connect`, `_origem_timeout`, `_origem_certificado`: `FALHA_COMUNICACAO` e `corpo is None`; com `Simulador("aceite")`: `ENVIADO`, `corpo is None`; com `Simulador("falha_depois_de_receber")`: `FALHA_COMUNICACAO`, `corpo is None`.
   - `test_o_corpo_grande_da_submissao_vai_limitado`: 503 de `LIMITE_CORPO_BYTES + 1000` bytes → `len(corpo) == LIMITE + len(marcador)` e `corpo.endswith(marcador)`, com `marcador = b"\n[truncado: %d bytes no total]" % len(grande)`.
   - `test_o_resultado_da_submissao_tem_o_corpo_por_ultimo_e_fora_do_repr`: `[f.name for f in dataclasses.fields(ResultadoSubmissao)] == ["estado", "identificador", "mensagem", "corpo"]`; `ResultadoSubmissao("e", "i", "m").corpo is None`; `"CORPO-NO-REPR" not in repr(ResultadoSubmissao("e", corpo=b"CORPO-NO-REPR"))`.
   - Em `_CASOS_APANHADOS`: `resultado_com_o_envelope` → `lambda pedido, origem: (ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m", corpo=pedido.content), None)` (apanhado: `bytes` com a senha). Em `_CASOS_NAO_APANHADOS`: `resultado_com_corpo` → `lambda origem: ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m", corpo=b"<html/>")`.
   - **Existentes que não mudam e têm de passar tal como estão** (é a confirmação de que o percurso `_fugas` da E-173 continua a passar): `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha` (que já aplica o `_fugas` ao `ResultadoSubmissao` de 503 e de corpo vazio, agora com `corpo`), `test_senha_sentinela_nao_aparece_em_logs_nem_excecoes` (o `repr(resultado_falhado)` do `erro_submissao` já não traz o corpo, por `repr=False`; o `_fugas` do mesmo resultado agora desce no `corpo`), `test_o_percurso_*`, `test_resposta_http_inesperada_da_falha_de_comunicacao`, `test_identificador_com_http_diferente_de_200_nao_conta_como_enviado`.
   *Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_envio_cliente.py` passa.
4. **`tests/test_envio_servico.py`** (a seguir ao `test_erro_na_submissao_fica_erro_submissao_com_o_texto`; usar `Amb`, `amb.cliente(httpx.MockTransport(...))`, `amb.enviar(cliente=...)`, `amb.envios()`; `Amb(tmp_path, cenario=...)` + `a.preparar()` para os cenários do simulador):
   - `test_a_submissao_que_falha_com_resposta_grava_o_corpo_na_resposta_bruta`, parametrizado com os mesmos seis casos do passo 3 (corpos fixos com um `tratar` que afirma que o pedido leva a senha): `[envio] = amb.envios()`; `envio.estado ==` o esperado; `envio.resposta_bruta == corpo.decode("utf-8")` (para o vazio `== ""` e `is not None`); `envio.mensagem == resultado.mensagem` e **sem** o corpo; `envio.identificador is None`; `envio.n_consultas == 0`; `envio.relatorio_xml is None`; o `ResultadoEnvio.estado` coincide.
   - `test_a_submissao_sem_resposta_ou_com_exito_deixa_a_resposta_bruta_vazia`: `falha_rede`, `falha_depois_de_receber`, `aceite` (cada um com `Amb(tmp_path, cenario=...)`), mais um transporte que levanta `ZeroDivisionError` (erro inesperado): `envio.resposta_bruta is None`. Para `aceite`, o envio fica `ENVIADO` com identificador.
   - `test_o_corpo_da_submissao_trata_nul_e_utf8_invalido_e_vai_limitado`: 503 com `b"abc\x00\xff<x/>"` → `resposta_bruta == "abc��<x/>"` e sem `\x00`; noutro `Amb` (ou o mesmo `amb` com o ficheiro já `FALHA_COMUNICACAO`: prefira dois `Amb` para não depender do estado) 503 de `LIMITE_CORPO_BYTES + 1000` bytes → `len(resposta_bruta.encode("utf-8")) == LIMITE + len(marcador)` e termina em `[truncado: N bytes no total]`. Importar `LIMITE_CORPO_BYTES` de `app.envio.cliente`.
   - `test_a_resposta_da_submissao_e_o_corpo_nas_tentativas_de_gravar` (junto dos testes 33a): `monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))`; (i) com `_falhar_a_gravacao_da_resposta(amb.fabrica, vezes=1)` e um 503 com a marca `CORPO-DE-TESTE-SUBMISSAO`: `resposta_gravada is True` e o envio tem o estado e o corpo (`resposta_bruta` contém a marca), o `tratar` do transporte contou um só pedido (nenhum reenvio); (ii) com `vezes=None` (nunca grava), noutro `Amb`: `[(e.estado, e.resposta_bruta) for e in a.envios()] == [(A_SUBMETER, None)]` (o estado e o corpo gravam-se juntos: nada de corpo sem estado) e a marca **não** está em `caplog.text` (o `ERROR` final não leva o corpo).
   - `test_o_corpo_da_submissao_nao_vai_para_o_log_nem_a_senha_para_a_base`: `caplog.set_level(logging.DEBUG)`; 503 com `CORPO-DE-TESTE-SUBMISSAO` e depois, noutro `Amb`, um 500 com `CORPO_FAULT`; em ambos: `SENHA_SENTINELA not in caplog.text` e `marca not in caplog.text`; nenhuma coluna de `envio` (exceto `resposta_bruta`) nem o `detalhe` de nenhuma `Auditoria` contém a marca; nenhuma coluna de `envio`, `Auditoria.detalhe` nem `resposta_bruta` contém a senha. (Aqui o `_onde_esta` de `tests/test_envio_consulta.py` seria o varrimento completo da base; não se importa de outro ficheiro de testes. Se o criador o quiser, move-o para `tests/construtores.py`, sem mexer no `conftest.py`.)
   - **Alterações a testes existentes** (só acrescentam asserções): em `test_erro_na_submissao_fica_erro_submissao_com_o_texto`, `assert "Erro: ficheiro recusado" in envio.resposta_bruta`; em `test_falha_de_rede_fica_falha_comunicacao_sem_repetir`, `assert envio.resposta_bruta is None` (os dois cenários não têm resposta); em `test_o_original_do_sap_segue_byte_a_byte`, nada (o êxito é coberto pelo teste novo). Os testes de 33a (`test_a_resposta_que_falha_uma_vez…`, `test_a_resposta_que_nunca_se_grava…`) não mudam e têm de passar.
   *Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_envio_servico.py` passa.
5. **`docs/DECISOES.md`** (o `criador` regista como "assumida, à espera de aprovação"; confirmar o número livre a seguir à I-125, aqui I-126; ficou I-128, porque o lote 7 ocupou a I-126 e a I-127): **I-128** com o desenho de 3.1 a 3.3 (a coluna, porquê não há coluna nova, o êxito sem corpo, `repr=False`, o corpo fora do log, o corpo perdido se as três tentativas de gravar falharem, o limite do eco da senha). **I-125**: trocar a frase "A resposta da submissão continua sem corpo guardado (D2 fora deste plano)." por "A resposta da submissão tem o mesmo tratamento nas falhas com resposta (I-128)." **I-120**: no fim da frase da `resposta_bruta`, acrescentar "; numa submissão que falha com resposta, o corpo dessa resposta (I-128)". **I-96**: acrescentar "`ResultadoSubmissao.corpo` (só `bytes`, `repr=False`) leva a resposta recebida na submissão que falha, nunca o pedido (I-128)."
   *Verificação:* o validador lê as quatro linhas.
6. **`docs/planos/F5_plano.md`, 5.3** (uma frase): na descrição de `resposta_bruta`, onde diz "corpo da última resposta recebida numa consulta, mesmo ilegível, de erro ou de HTTP ≠ 200", acrescentar "ou, numa submissão que falha com resposta, o corpo dessa resposta (nenhuma consulta se segue)"; remete para este plano.
   *Verificação:* o validador lê a frase.
7. `pytest` completo: o total anterior mais os novos, 0 falhados, 0 saltados a mais. Depois do lote 7 do outro `criador`, ou em paralelo se os ficheiros não colidirem; o validador corre-o sobre a árvore final.

## 5. Os testes que mudam

- Mudam (só acrescentam asserções): `test_erro_na_submissao_fica_erro_submissao_com_o_texto` e `test_falha_de_rede_fica_falha_comunicacao_sem_repetir` (`tests/test_envio_servico.py`); `_CASOS_APANHADOS` e `_CASOS_NAO_APANHADOS` (um caso novo cada, `tests/test_envio_cliente.py`).
- Não mudam e têm de continuar a passar: todos os outros de `tests/test_envio_cliente.py` (em especial os da E-173 e os da E-191), `tests/test_envio_servico.py` (33a em particular), `tests/test_envio_consulta.py`, `tests/test_web_envio.py`, `tests/test_web.py`, `tests/test_web_origem.py` (o `instantaneo` conta a `resposta_bruta` dos envios, mas só há envios postos à mão na base ou feitos pelo simulador no êxito, que não grava corpo).
- Novos: os do passo 3 (cliente) e os do passo 4 (serviço).

## 6. Verificação pelo validador

1. `pytest` completo: total anterior mais os novos, 0 falhados. Em especial `tests\test_envio_cliente.py` completo com os testes da E-173 e da E-191 sem alteração.
2. Mutações **numa cópia do projeto no scratchpad** (E-156, caminhos absolutos), uma de cada vez, só com os três ficheiros de testes de envio na cópia; nenhuma gera tráfego para fora do PC nem lê credenciais reais.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| W0 | nenhuma (controlo) | nada |
| W1 | `submeter` sem `corpo` em nenhum dos retornos | todos os casos do cliente e do serviço do passo 3 e 4 |
| W2 | sem `corpo` só no ramo `except ErroDoServico` | `fault_500`, `erro_no_texto` |
| W3 | sem `corpo` só no ramo `except RespostaIlegivel` | `http_503`, `corpo_vazio`, `sem_resultado` |
| W4 | sem `corpo` só no ramo `estado != 200` | `identificador_com_http_202` |
| W5 | `corpo=dados` em vez de `limitar_corpo(dados)` | `test_o_corpo_grande_da_submissao_vai_limitado` (cliente) e o do serviço |
| W6 | o êxito leva corpo (`ResultadoSubmissao(ENVIADO, identificador=…, corpo=dados)`) | `test_a_submissao_sem_resposta_ou_com_exito_nao_leva_corpo` e o do serviço (`aceite`) |
| W7 | `_gravar_resposta` sem a linha da `resposta_bruta` | `test_a_submissao_que_falha_com_resposta_grava…` (todos) |
| W8 | `if resultado.corpo:` em vez de `is not None` | caso `corpo_vazio` (espera `""`) |
| W9 | o corpo grava-se numa sessão e `commit` à parte, antes do estado | `test_a_resposta_da_submissao_e_o_corpo_nas_tentativas_de_gravar` (ii): `(A_SUBMETER, None)` |
| W10 | `_texto_da_resposta` sem a troca do NUL | `test_o_corpo_da_submissao_trata_nul…` |
| W11 | `log.warning("…%s", resultado.corpo)` (no `WARNING` de cada tentativa) ou `log.error("…%s", resultado.corpo)` (no `ERROR` final) | `test_o_corpo_da_submissao_nao_vai_para_o_log…` e (ii) do teste das tentativas |
| W12 | `corpo: bytes | None = None` sem `repr=False` | `test_o_resultado_da_submissao_tem_o_corpo_por_ultimo_e_fora_do_repr` |
| W13 | `corpo=envelope_submeter(*self._credencial(), ano, tipo, periodo, designacao, documento)` num dos retornos | o `_fugas` do passo 3 e o teste da senha na base (serviço) |
| W14 | `corpo=resposta` com o `httpx.Response` guardado em `_pedir` num atributo temporário | o `_fugas` do passo 3 |
| W15 | `_gravar_resposta` grava `""` quando não há corpo (`_texto_da_resposta(resultado.corpo or b"")`) | `test_a_submissao_sem_resposta_ou_com_exito_deixa_a_resposta_bruta_vazia` |
| W16 | `FalhaComunicacao` de `_pedir` com corpo (a mutação põe `corpo=b"x"` nesse retorno) | `test_a_submissao_sem_resposta_ou_com_exito_nao_leva_corpo` |
| W17 | `dataclasses.field` com o `corpo` antes de `mensagem` | `test_o_resultado_da_submissao_tem_o_corpo_por_ultimo…` |

3. Leitura: nenhum teste novo chama `criar_cliente` em `pre_producao` nem lê credenciais; nenhum `app/` novo tem endereço do S3CP; a I-128 diz o que se garante e o limite do eco da senha.

## 7. Plano original e consulta

- `docs/planos/F5_plano.md` 5.3 e 9.4: corrige-se a frase (passo 6). Não há mais nada no plano geral que dependa.
- `docs/planos/E-191_correcao.md`, D2: fica marcada como decidida (opção (b)) com a ligação para este plano. A consulta não muda.

## 8. Dúvidas e escolhas

- **D-a (para a sessão principal, sem urgência).** O corpo da submissão **com êxito** não se guarda (3.1, "O êxito (`ENVIADO`) não grava corpo"): o identificador tem coluna e a primeira consulta substituiria o corpo. Para o lote 6 isto significa que, no êxito, a forma crua da resposta de `Submeter_Ficheiro` não fica na base; só o identificador já extraído (`ler_submissao` tira os espaços das pontas). Se a pessoa quiser o corpo cru no êxito para confirmar a D-45/D-46, é preciso uma coluna nova (`resposta_submissao`) e, por isso, um passo de migração da base existente (por exemplo `ALTER TABLE envio ADD COLUMN`, que `create_all` não faz): decisão e plano separados. Recomendo não o fazer já.
- **D-b.** O corpo perde-se se as três tentativas de gravar a resposta falharem (3.3). Assumido: a causa é rara (E-184) e o corpo não vai para o log (decisão D1 da I-125).
- **D-c.** A `resposta_bruta` não se mostra na página do envio (I-122); no lote 6 lê-se da base SQLite. Não se muda aqui.
- Nada disto toca matéria contabilística nem a norma: nada vai para `docs/DUVIDAS.md`.

## 9. Condições de paragem

- O `_fugas` dá achados no `app/` novo (testes da E-173, da E-191 ou os novos): pára e relata o caminho do achado, sem afrouxar o percurso nem acrescentar exceções.
- Para fechar o plano parecer preciso ler a credencial fora da expressão do envelope, guardar o pedido ou o `httpx.Response`, ou redigir a senha do corpo: pára (viola a I-96/E-173); relata.
- Parecer preciso uma coluna nova, uma migração ou mexer em `app/core/modelos.py`, `contrato.py`, `app/web/` ou no `conftest.py`: pára e relata (ver D-a).
- Um teste existente, fora dos listados na secção 5, falha: pára e relata (não o ajustes).
- Algum teste faz um pedido real ou lê a credencial real (a salvaguarda de rede do `conftest.py` salta): pára.
- O `_fugas` acha a senha no corpo de uma resposta do simulador ou de um dos `Response` dos testes: pára e relata de onde vem (não se redige o corpo).
- Os ficheiros de testes de envio aparecem alterados pelo lote 7 de forma que o passo não se aplique (conflito de edição): pára e relata, não sobrescrevas o trabalho do outro `criador`.
- A mesma verificação falha depois de duas correções: bloqueio, relata à pessoa.
