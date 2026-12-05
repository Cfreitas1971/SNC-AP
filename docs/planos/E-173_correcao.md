# Plano de correção — E-173 (a `FalhaComunicacao` pode guardar o pedido do `httpx` sem que nenhum teste o veja)

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-173; `docs/DECISOES.md`, I-96; `app/envio/cliente.py` (`FalhaComunicacao`, `Cliente._pedir`, `Cliente.consultar`, `Cliente.submeter`); `app/envio/contrato.py` (`ErroDoServico`, `envelope_consultar`); `tests/test_envio_cliente.py` (secção 18, `_textos_da_excecao`, `test_senha_sentinela_nao_aparece_em_logs_nem_excecoes`, `_cliente_com`, `test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx`); `tests/conftest.py` (`SENHA_SENTINELA`, `UTILIZADOR_TESTE`, `LeitorFalso`, `cliente_simulado`); `docs/planos/F5_plano.md`, secção 8, teste 18; `docs/planos/E-170_E-172_correcao.md`, secção 5.3 e tabela 6 (M6, M6b).
> Âmbito: só `tests/test_envio_cliente.py` e o texto da I-96 em `docs/DECISOES.md`. **Nada muda em `app/`.** Não tocar em `app/envio/validados.py`, `app/web/` nem `app/core/` (há um `criador` no lote 3 a trabalhar neles). Localiza-se tudo pelo nome da função, não pela linha.
> Nenhum teste novo faz pedidos para fora do PC nem lê a credencial real: todos os clientes usam `httpx.MockTransport` (`_cliente_com`, `cliente_simulado`) e a credencial fictícia (`UTILIZADOR_TESTE`, `SENHA_SENTINELA`); a salvaguarda de rede do `tests/conftest.py` continua ativa.

## 1. Confirmação

Confirmado em 2026-12-04 por leitura e por sondas só de leitura no scratchpad (`python -B`, sem escrever no projeto; o `_pedir` mutado foi compilado em memória com `exec`, nunca gravado):

- `test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx` só afirma `__cause__ is None` e `__context__ is None`.
- O teste 18 (`test_senha_sentinela_nao_aparece_em_logs_nem_excecoes`) procura a sentinela em `traceback.format_exception`, `str`, `repr` e `repr(vars(...))` da exceção e das causas. Com `erro.origem = exc` (M6d), `repr(vars(erro))` dá `{'origem': ConnectError('x')}`: o `repr` da exceção do `httpx` não mostra o pedido, logo a sentinela não aparece e o teste passa.
- O pedido guardado na exceção do `httpx` leva a senha em claro: `SENHA_SENTINELA.encode() in envelope_consultar("u", SENHA_SENTINELA, "x")` é verdadeiro (a sentinela não tem carateres que o XML escape).
- O código de hoje está certo: `_pedir` levanta a `FalhaComunicacao` fora do `except`, só com a mensagem; a variável `exc` é apagada no fim do `except`.

## 2. Causa

O teste 18 do `docs/planos/F5_plano.md` (secção 8) pede que a sentinela não apareça "em nenhuma exceção", e a implementação leu isso como **texto** da exceção. Mas a fuga possível não é texto: é um **objeto** (`httpx.Request`, ou a exceção do `httpx` que o guarda em `.request`) alcançável a partir da `FalhaComunicacao`. Qualquer código que serialize esse objeto mais tarde (um registo com `exc_info`, um relatório de erros, `pytest --showlocals`, um `pickle`) leva a senha. A secção 5.3 do `E-170_E-172_correcao.md` fechou só duas vias (`__cause__` e `__context__`), não as outras: atributos, `args`, notas, contentores dentro deles e as variáveis locais dos frames do traceback.

A mesma causa afeta: (1) o caminho do `consultar` em que a `FalhaComunicacao` nasce de um HTTP inesperado ou de um corpo ilegível (não há exceção do `httpx`, mas o `consultar` tem `self` e pode copiar a credencial para `args`); (2) o `ResultadoSubmissao` que o `submeter` devolve em falha; (3) o `ErroDoServico` do teste 18. Os três entram na verificação da secção 4.

## 3. Escolha: como o teste inspeciona a exceção

### 3.1 Percurso do grafo alcançável (escolhido)

Uma função de teste `_fugas(raiz, frame_da_app=_frame_da_app) -> list[str]` percorre, sem chamar código nenhum, os objetos alcançáveis a partir de `raiz` e devolve a lista dos achados, cada um com o caminho (por exemplo `FalhaComunicacao.__dict__['origem']: httpx.ConnectError`). Lista vazia = nada a apontar.

**Achado** (não se desce mais nesse objeto):

| O quê | Porquê |
|---|---|
| instância de `httpx.HTTPError`, `httpx.Request` ou `httpx.Response` | são os objetos que guardam o pedido (`.request`), e o pedido guarda o envelope com a senha |
| `str` que contém `SENHA_SENTINELA` | senha copiada como texto |
| `bytes`, `bytearray` ou `memoryview` que contém a sentinela em UTF-8 ou em UTF-16-LE | o envelope é UTF-8; o Gestor de Credenciais guarda a senha em UTF-16-LE (`ler_credencial`) |
| frame do traceback cujo ficheiro está dentro da pasta do pacote `httpx` ou do `httpcore` (`Path(httpx.__file__).parent`, idem `httpcore`) | um traceback com frames do `httpx` (`with_traceback(exc.__traceback__)`) leva os frames onde o pedido é variável local |
| mais de 20 000 objetos visitados | o teste falha em vez de passar sem ter visto tudo |

**Onde se desce** (com um conjunto de `id` já visitados, para não repetir nem entrar em ciclos; com uma pilha, sem recursão):

| Objeto | Desce em |
|---|---|
| `BaseException` | `args`, `vars(exc)` (que inclui `__notes__`), `__cause__`, `__context__`, `__traceback__` |
| traceback | cada frame da cadeia `tb_next`: se `frame_da_app(frame)`, desce nos valores de `frame.f_locals`; se for do `httpx`/`httpcore`, achado; os outros (testes, pytest, biblioteca padrão) ignoram-se |
| `dict` (e subclasses) | chaves e valores |
| `list`, `tuple`, `set`, `frozenset` (e subclasses) | elementos |
| outro objeto | `vars(obj)` se tiver `__dict__`, e os atributos de `__slots__` de cada classe da `__mro__` |

**Onde não se desce:** `None`, `bool`, `int`, `float`, `complex`, `Decimal`; funções, métodos, funções embutidas, módulos, classes, código e frames fora de tracebacks; objetos cujo tipo vem dos módulos `httpx`, `httpcore`, `ssl`, `_ssl`, `h11`, `anyio`, `sniffio` ou `certifi` (exceto os três tipos de achado, que se testam antes). Isto é necessário: o `Cliente` guarda legitimamente um `httpx.Client` (`self._http`), alcançável pelo `self` do frame do `_pedir`; não é achado e não se percorre.

`_frame_da_app(frame)`: verdadeiro se `Path(frame.f_code.co_filename).resolve()` estiver dentro de `(RAIZ / "app").resolve()` (`relative_to` sem erro; as comparações de `pathlib` no Windows não distinguem maiúsculas). Resolver os dois lados é obrigatório: o projeto está numa partilha de rede, e um lado em letra de unidade com o outro em UNC daria sempre falso, e o teste passaria sem ver os frames. Por isso o teste principal afirma também que há pelo menos um frame da app no traceback (secção 4, passo 2).

O parâmetro `frame_da_app` existe só para o teste do próprio percurso (secção 4, passo 3) poder marcar como "da app" um frame de uma função auxiliar do ficheiro de testes; os testes da aplicação usam sempre a omissão.

Sondas de 2026-12-04 (scratchpad, código igual ao descrito): com o código de hoje, `_fugas` dá `[]` para a `FalhaComunicacao` e para o `ResultadoSubmissao` nas cinco origens da secção 4, para a `FalhaComunicacao` e o `ErroDoServico` do teste 18 e para os `ResultadoSubmissao` dos cenários `falha_rede`, `falha_depois_de_receber` e `erro_submissao`; o traceback da `FalhaComunicacao` tem os frames `consultar` e `_pedir` de `app\envio\cliente.py`, reconhecidos como da app; e todas as mutações M6d a M6r da secção 5 dão achados (as de atributo também com o traceback retirado, isto é, pelo atributo e não só pelo frame).

### 3.2 Alternativas recusadas

- **Só texto** (`repr`, `str`, `format_exception`, como o teste 18 já faz): não vê o pedido dentro da exceção do `httpx`. É a causa do E-173.
- **Lista branca da forma da exceção** (`e.args == (mensagem,)`, `vars(e) == {}`): mais simples, mas prende o teste à forma em vez da propriedade (qualquer atributo inofensivo no futuro parte o teste), não serve o `ErroDoServico` (tem `mensagem` e `codigo`) nem o `ResultadoSubmissao`, e não vê os frames do traceback.
- **Procurar nos nomes de atributos conhecidos** (`origem`, `pedido`): a mutação com outro nome passa.
- **`gc.get_referrers` ou procurar a senha na memória do processo:** não determinístico; o `httpx` e o próprio teste guardam a senha legitimamente noutros objetos.
- **Mudar `app/`** (por exemplo, `__slots__ = ()` na `FalhaComunicacao`): o código está certo; o problema é o teste. Fora do âmbito.

### 3.3 Limites (a escrever na docstring de `_fugas` e na I-96)

O percurso **não** apanha:

1. o que fica fora do grafo da exceção: variáveis globais de módulo, atributos de classe (`FalhaComunicacao.ultima = exc`), registos, caches;
2. o que fica dentro de funções (fechos, valores por omissão, `functools.partial`) ou de objetos sem `__dict__` nem `__slots__` em Python, como os elementos do `lxml` (sonda: `erro.envelope = etree.fromstring(envelope)` dá `[]`);
3. a senha transformada (base64, cortada, invertida, cifrada, com entidades XML) — só o texto literal em UTF-8 e UTF-16-LE (sonda: o envelope em base64 em `args` dá `[]`);
4. os objetos do `httpx` e afins que não são os três tipos de achado (não se percorrem);
5. os frames do traceback que não são da app nem do `httpx`/`httpcore` (não se percorrem);
6. os caminhos que os testes não exercitam: só `consultar` e `submeter` com as cinco origens da secção 4, e as exceções do teste 18.

A garantia é sobre o que um registo, um relatório de erros ou um depurador conseguem serializar a partir da exceção, não sobre a memória do processo.

## 4. Passos (criador)

Todos em `tests/test_envio_cliente.py` (com os fins de linha que o ficheiro tem; E-153), salvo o passo 5.

1. **Percurso.** Na secção 18, a seguir a `_textos_da_excecao`: `_frame_da_app(frame) -> bool` e `_fugas(raiz, frame_da_app=_frame_da_app) -> list[str]`, como na secção 3.1, com os limites da secção 3.3 na docstring. Os imports novos que forem precisos (`os`, `types`, `httpcore`, `decimal.Decimal`, `envelope_consultar`) vão para o topo; `httpcore` já está instalado (dependência do `httpx`).
   *Verificação:* o passo 3.
2. **Teste principal.** `test_falha_de_comunicacao_nao_guarda_o_pedido_nem_a_senha`, parametrizado com cinco origens, cada uma um `tratar(pedido)` para `_cliente_com`:
   - `ConnectError`: `raise httpx.ConnectError("x", request=pedido)`;
   - `ReadTimeout`: `raise httpx.ReadTimeout("x", request=pedido)`;
   - `certificado`: a mesma construção de `test_erro_de_certificado_…` (`ConnectError` a partir de `ssl.SSLCertVerificationError`);
   - `http_503`: `httpx.Response(503, content=b"<html>Service Unavailable</html>")`;
   - `corpo_vazio`: `httpx.Response(200, content=b"")`.

   Cada `tratar` começa por `assert SENHA_SENTINELA.encode("utf-8") in pedido.content` (prova de que o pedido, e portanto a exceção que o guarda, leva a senha). Espera:
   - `with pytest.raises(FalhaComunicacao) as e: cliente.consultar("x")`; `_fugas(e.value) == []`;
   - pelo menos um frame do traceback de `e.value` com `_frame_da_app(frame)` verdadeiro (garante que a regra dos frames não é vazia);
   - num cliente novo com o mesmo `tratar`, `resultado = cliente.submeter(*PARAMETROS)`: `resultado.estado == FALHA_COMUNICACAO` e `_fugas(resultado) == []`.

   `test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx` fica como está.
   *Verificação:* `pytest tests\test_envio_cliente.py` passa com o `app/` de hoje.
3. **Teste do percurso.** Dois testes parametrizados, sem pedidos (os objetos constroem-se à mão; o único pedido é por `MockTransport`, no caso do traceback do `httpx`). Preparação comum: `pedido = httpx.Request("POST", ENDERECO_PPR, content=envelope_consultar(UTILIZADOR_TESTE, SENHA_SENTINELA, "x"))` e `origem = httpx.ConnectError("x", request=pedido)`.

   `test_o_percurso_apanha_o_que_guarda_o_pedido_ou_a_senha` — cada caso dá `_fugas(...) != []`:

   | Caso | Construção |
   |---|---|
   | atributo | `erro = FalhaComunicacao("m"); erro.origem = origem` |
   | atributo com outro nome | `setattr(erro, "_dados_internos", origem)` |
   | lista | `erro.causas = [origem]` |
   | dicionário (valor) | `erro.detalhe = {"excecao": origem}` |
   | dicionário (chave) | `erro.detalhe = {origem: "x"}` |
   | objeto qualquer | `erro.detalhe = types.SimpleNamespace(cadeia=(origem,))` |
   | só o pedido | `erro.pedido = pedido` |
   | só a resposta | `erro.resposta = httpx.Response(500, request=pedido)` |
   | exceção em `args` | `FalhaComunicacao("m", origem)` |
   | senha em `args` | `FalhaComunicacao("m", SENHA_SENTINELA)` |
   | envelope em `args` | `FalhaComunicacao("m", pedido.content)` |
   | senha em UTF-16-LE | `erro.b = SENHA_SENTINELA.encode("utf-16-le")` |
   | nota | `erro.add_note(pedido.content.decode("utf-8"))` |
   | `__cause__` | `FalhaComunicacao` levantada com `from origem` e apanhada |
   | `__context__` | `FalhaComunicacao` levantada dentro de `except` de `origem` e apanhada |
   | frame da app | uma função auxiliar do módulo de testes `def _falha_com_local(origem): raise FalhaComunicacao("m")` (o parâmetro `origem` é a variável local), chamada com `origem` e apanhada; `_fugas(e, frame_da_app=lambda f: f.f_code.co_name == "_falha_com_local")` |
   | frames do `httpx` | `ConnectError` levantada por um `httpx.Client(transport=httpx.MockTransport(tratar)).post(...)` e apanhada; `FalhaComunicacao("m").with_traceback(exc.__traceback__)` |

   `test_o_percurso_nao_apanha_o_que_nao_guarda_o_pedido` — cada caso dá `_fugas(...) == []`: `FalhaComunicacao("falha na ligação (ConnectError: x)")`; `ErroDoServico("m", "c")`; `ResultadoSubmissao(FALHA_COMUNICACAO, mensagem="m")` (importar de `app.envio.cliente`); um `_cliente_com(...)` (o `httpx.Client` dentro dele não é achado); a mesma `_falha_com_local(origem)` com a omissão de `frame_da_app` (o frame é dos testes, não se percorre).
   *Verificação:* os dois testes passam; secção 5, mutações D1 a D4.
4. **Teste 18.** Em `test_senha_sentinela_nao_aparece_em_logs_nem_excecoes`, acrescentar (sem tirar nada): `assert _fugas(e.value) == []` a seguir a cada uma das duas chamadas de `_textos_da_excecao(e.value)`, e `assert _fugas(resultado) == []` para cada `falhado.submeter(*PARAMETROS)` do ciclo de falhas (guardar o resultado numa variável antes do `repr`).
   *Verificação:* o teste passa com o `app/` de hoje.
5. **`docs/DECISOES.md`, I-96:** a seguir a "sem encadear a exceção do `httpx` (que guarda o pedido, com a senha)", acrescentar: "nem a guardar em atributos, `args`, notas ou variáveis locais; um teste percorre o que é alcançável a partir da `FalhaComunicacao`, do `ErroDoServico` e do `ResultadoSubmissao` e falha se encontrar um pedido, uma resposta ou uma exceção do `httpx` ou a senha, com os limites da secção 3.3 de `docs/planos/E-173_correcao.md` (E-173)".
   *Verificação:* o validador lê a linha.
6. `pytest` completo: o total anterior mais os novos, 0 falhados, 0 saltados a mais.

## 5. Verificação pelo validador

1. `pytest` completo: o total anterior mais os novos, 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, correndo só `tests\test_envio_cliente.py` na cópia. Nenhuma gera tráfego para fora do PC nem lê credenciais reais: os testes afetados usam `_cliente_com` ou `cliente_simulado` (`MockTransport`) e a credencial fictícia.

**Forma base das mutações de atributo** (em `Cliente._pedir` da cópia; o resto da função igual):

```python
        falha = erro = None
        try:
            ...  # igual
        except httpx.HTTPError as exc:
            falha = _descrever_falha(exc)
            erro = FalhaComunicacao(falha)
            <LINHA>
        if erro is not None:
            raise erro
        return estado, dados
```

A exceção só fica dentro da `FalhaComunicacao` (o `erro` local é a própria raiz): o achado vem do atributo, não do frame.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M6 | em `_pedir`, `raise FalhaComunicacao(_descrever_falha(exc)) from exc` dentro do `except` | `test_falha_de_comunicacao_nao_encadeia_…` e `test_falha_de_comunicacao_nao_guarda_…` (origens `ConnectError`, `ReadTimeout`, `certificado`) |
| M6b | em `_pedir`, `raise FalhaComunicacao(_descrever_falha(exc))` dentro do `except` | os mesmos |
| M6d | forma base, `<LINHA>` = `erro.origem = exc` | `test_falha_de_comunicacao_nao_guarda_…` (as três origens do `httpx`) e o teste 18 |
| M6e | forma base, `setattr(erro, "_dados_internos", exc)` | os mesmos |
| M6f | forma base, `erro.causas = [exc]` | os mesmos |
| M6g | forma base, `erro.detalhe = {"excecao": exc}` | os mesmos |
| M6h | forma base, `erro.detalhe = {exc: "origem"}` | os mesmos |
| M6i | forma base, `erro.pedido = exc.request` | os mesmos |
| M6j | forma base, `erro.add_note(exc.request.content.decode("utf-8"))` | os mesmos |
| M6k | forma base, `erro.detalhe = types.SimpleNamespace(cadeia=(exc,))` (com `import types`) | os mesmos |
| M6l | forma base, `erro.args = (falha, exc)` | os mesmos |
| M6m | forma base, `erro.args = (falha, exc.request.content)` | os mesmos |
| M6n | em `_pedir`, a última linha do `if falha is not None:` passa a `raise FalhaComunicacao(falha, self._credencial()[1])` (senha copiada para `args`) | `test_falha_de_comunicacao_nao_guarda_…` (as três origens do `httpx`) |
| M6o | em `consultar`, `raise FalhaComunicacao(falha)` passa a `raise FalhaComunicacao(falha, self._credencial())` | `test_falha_de_comunicacao_nao_guarda_…` (origens `http_503` e `corpo_vazio`) |
| M6p | em `_pedir`, no `except`, `guardada = exc` (o resto igual) | `test_falha_de_comunicacao_nao_guarda_…` (frame do `_pedir`) |
| M6q | em `_pedir`, no `except`, `self._ultima_falha = exc` (o resto igual) | o mesmo (pelo `self` do frame) |
| M6r | em `_pedir`, no `except`, `tb = exc.__traceback__`; fora dele, `raise FalhaComunicacao(falha).with_traceback(tb)` (com `tb = None` no início) | o mesmo (frames do `httpx`) |
| D1 | no `_fugas` da cópia, deixar de descer em `args` | `test_o_percurso_apanha_…` (casos de `args`) |
| D2 | no `_fugas` da cópia, deixar de descer em `dict` | `test_o_percurso_apanha_…` (dicionário, atributos) |
| D3 | no `_fugas` da cópia, deixar de olhar para o traceback | `test_o_percurso_apanha_…` (frame da app, frames do `httpx`) |
| D4 | no `_fugas` da cópia, procurar só a marca UTF-8 | `test_o_percurso_apanha_…` (UTF-16-LE) |
| D5 | no `_frame_da_app` da cópia, trocar `RAIZ / "app"` por `RAIZ / "appx"` (a regra dos frames fica vazia) | `test_falha_de_comunicacao_nao_guarda_…` (a afirmação de que há um frame da app) |

3. **Limites (devem sobreviver; confirmar que a secção 3.3 os declara):** L1, em `_pedir`, `global _ULTIMA_FALHA; _ULTIMA_FALHA = exc` no `except`; L2, forma base com `erro.ler = (lambda e: lambda: e)(exc)` (a exceção num fecho); L3, forma base com `erro.envelope = etree.fromstring(exc.request.content)` (com `from lxml import etree`); L4, forma base com `erro.args = (falha, base64.b64encode(exc.request.content))`. Se alguma falhar, não é erro: é o percurso a ver mais do que o declarado; relatar.
4. Leitura: os testes novos não chamam `criar_cliente` no `pre_producao`, não leem credenciais e só usam `MockTransport`; a I-96 diz o que o teste garante e remete para os limites.

## 6. Plano original

O teste 18 do `docs/planos/F5_plano.md` (secção 8) diz "não deixa a sentinela no log nem em nenhuma exceção", o que se leu como texto. Devia acrescentar: "e nada alcançável a partir da `FalhaComunicacao`, do `ErroDoServico` e do `ResultadoSubmissao` (argumentos, atributos, notas, causa, contexto, variáveis locais dos frames de `app/` no traceback) é um pedido, uma resposta ou uma exceção do `httpx`, nem contém a sentinela (E-173; `docs/planos/E-173_correcao.md`)". Este plano não editou o `F5_plano.md` (âmbito pedido pela sessão principal: só este plano e a linha do erro); fica para o planeador, com indicação da sessão principal.

## 7. Condições de paragem

- Com o `app/` de hoje, `_fugas` dá achados em algum dos testes da secção 4 (passos 2 e 4): pára e relata o caminho do achado, sem afrouxar o percurso nem acrescentar exceções por conta própria.
- O traceback da `FalhaComunicacao` não tem nenhum frame que `_frame_da_app` reconheça (por exemplo, por o projeto correr de um caminho UNC e os `co_filename` virem noutra forma): pára e relata os `co_filename` e a `RAIZ` resolvida.
- O percurso passa de 20 000 objetos num teste com o `app/` de hoje: pára e relata (algum tipo devia estar na lista dos que não se percorrem).
