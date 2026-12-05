# Plano de correção — E-184 a E-188 (Fase 5, lote 4: resposta não gravada, confirmação reutilizada, testes em falta, comentário da fila)

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linhas do E-184 ao E-188; `docs/planos/F5_plano.md` 4.2 (F5-T8, F5-T9, F5-T11, F5-T13), 5, 9.2 e 9.3; `docs/DECISOES.md`, I-110 a I-116; `docs/PLANO.md` 2.5 (Tabela 2); MEGA_PROMPT §4.5 e §8.6; o código em 2026-12-05: `app/envio/servico.py`, `app/envio/fila.py`, `app/web/envio.py`, `app/web/main.py` (`tratar_excecao`), `app/web/templates/envio_confirmar.html`, `app/web/templates/envio_fila.html`, `app/core/config.py` (`_feriados`), `app/core/modelos.py` (`criar_motor`, `fabrica_sessoes`, `ResultadoRegra`); os testes `tests/test_envio_servico.py`, `tests/test_web_envio.py`, `tests/test_config.py`; a sonda do validador `val_l4_sonda.py` (scratchpad).
> Âmbito do criador: `app/envio/servico.py`, `app/envio/fila.py` (só comentário e docstring), `app/web/envio.py`, `app/web/templates/envio_confirmar.html`, `app/web/templates/envio_fila.html` (só uma frase), `tests/test_envio_servico.py`, `tests/test_web_envio.py`, `tests/test_config.py`, e o registo em `docs/DECISOES.md` (secção 8). **Fora:** `app/web/main.py` (o tratador genérico fica como está: secção 2.3), `app/web/templates/relatorio.html`, `app/rececao/`, `app/core/`.
> Fins de linha: todos os ficheiros de `app/` e `tests/` deste âmbito estão em LF (contado byte a byte em 2026-12-05); `docs/DECISOES.md` está em CRLF (`git ls-files --eol`: `w/crlf`). Manter (E-153).
> Este ficheiro entra no git: não tem valores dos reais nem a senha.

## 1. Confirmação

O planeador correu a sonda do validador e uma sonda própria (`sonda_plano.py`) numa cópia de `app/`, `tests/` (sem `fixtures_reais`), `docs/webservice/` e `pytest.ini` no scratchpad, com o Python do `.venv` e `-B` (sem `__pycache__`); nada correu na árvore real.

- **E-184 confirmado.** Com o `commit` que grava a resposta a falhar (`OperationalError: database is locked`): `HTTP 500`; 1 submissão recebida pelo simulador, com identificador; a página diz «Ocorreu um erro interno na aplicação. […] nada foi enviado ao S3CP.»; na base, `envio [('A_SUBMETER', None)]`; no log, só o traceback com `[SQL: UPDATE envio]`, sem o identificador. A auditoria `envio` também não se grava (a exceção sai antes dela).
- **E-185 confirmado.** Duplo clique concorrente com `falha_depois_de_receber`: respostas `[303, 303]`, 2 submissões, envios `['FALHA_COMUNICACAO', 'FALHA_COMUNICACAO']`. Repetição sequencial do mesmo formulário: `303 303`, 2 submissões. Na sonda do planeador, com o primeiro pedido parado dentro da chamada ao simulador, o segundo fica à espera do `BLOQUEIO_ENVIOS` (confirmado) e, quando o primeiro acaba em `FALHA_COMUNICACAO`, passa as guardas e submete: 2 submissões.
- **E-186 e E-187:** aceito a evidência do validador (mutações que sobrevivem). Verifiquei à parte, no Python 3.12 do `.venv`: `date.fromisoformat` aceita `20260622`, `2026-W26-1`, `2026W261` e `2026W26` (todos dão 2026-06-22) e recusa `2026-06-22x`, `2026-06-22T00`, `2026-6-22`; `"٢٠٢٦".isdigit()` é `True`, `.isascii()` é `False` e `int("٢٠٢٦") == 2026` (também lido do XML pelo `lxml`).
- **E-188 confirmado.** As linhas da Tabela 2 (`docs/PLANO.md` 2.5) estão pela ordem CPLC, BA, DDORC, DOREC, DODES, DTAS, DR, BLC, DAPL, DFC, EC, DPPI, AI, AFT, PI; `ORDEM_TABELA_2` em `app/envio/fila.py` é a lista da F5-T13 (CPLC, BA, DDORC, DOREC, DTAS, DR, EC, DODES, BLC, DFC, DAPL, AI, AFT, PI, DPPI). As duas ordens respeitam as dependências (cada tipo vem depois daqueles de que depende); só a da F5-T13 é a do código.

Meios de teste confirmados na sonda do planeador, com o `app/` de hoje (secções 4 e 5 usam-nos):

- um ouvinte `before_flush` ligado à fábrica de sessões (`event.listen(fabrica, "before_flush", …)`), que levanta `OperationalError` quando a sessão tem um `Envio` alterado com estado diferente de `A_SUBMETER`, faz falhar **só** a gravação da resposta: a linha `A_SUBMETER` grava-se, a submissão faz-se, e o `commit` da resposta levanta;
- um bloqueio espião (um `threading.Lock` verdadeiro embrulhado, que assinala quando alguém entra com ele já tomado) posto em `servico.BLOQUEIO_ENVIOS`: com o primeiro pedido parado dentro da chamada, o espião assinala que o segundo ficou à espera; dentro da chamada, `locked()` é `True`.

## 2. Causa

### 2.1 E-184

O F5-T9 diz que a resposta se grava «numa transação própria […] antes da auditoria e da página», mas o plano não diz o que fazer se essa transação falhar. O código não a protege: a exceção sai de `_submeter` e chega ao tratador genérico, cujo texto («nada foi enviado ao S3CP») é verdadeiro em todas as rotas menos nesta, depois da chamada. **Falha do plano original** (F5-T9, secção 9 deste plano).

A mesma causa afeta:

1. **O ramo `nada_enviado`** de `_submeter` (credencial em falta ou período proibido): se o `delete` ou a auditoria `envio_nao_feito` falharem, a exceção também chega ao tratador genérico e a linha fica `A_SUBMETER`. Aqui «nada foi enviado» é verdade (o cliente recusou antes de montar o pedido). Fica coberto pela guarda da rota (passo 1.3, texto prudente) e, no arranque, pelo lote 5 (secção 2.4). Não se acrescenta mais nada.
2. **O registo (log) é só a consola do servidor.** Não há `FileHandler` nem `basicConfig` em `app/` nem no `arrancar.py`: o log vai para a janela do `arrancar.py`. Se a janela se fechar, o que lá está perde-se. Por isso o identificador vai para três sítios: a página, a auditoria `envio` (quando esta se grava) e o log. Não se cria um ficheiro de log, porque nenhuma fonte o pede.

### 2.2 E-185

A F5-T8 diz que «um envio novo é sempre uma confirmação nova, que mostra as tentativas anteriores», mas o formulário de confirmação leva só `versao_id`, `sha256` e `confirmo`. Nada liga o `POST` às tentativas que a página mostrou. A guarda do envio em curso (`ESTADOS_EM_CURSO`) só cobre `A_SUBMETER`, `ENVIADO` e `EM_VALIDACAO_S3CP`; depois de uma `FALHA_COMUNICACAO` ou de um `ERRO_SUBMISSAO`, o mesmo formulário volta a passar. **Falha do plano original** (F5-T8 e F5-T11 não dizem como se prova que a confirmação é nova; secção 9). `FALHA_COMUNICACAO` **não** passa a contar como «em curso»: isso proibiria o reenvio que a F5-T8 admite depois de uma confirmação nova.

### 2.3 Porque é que o tratador genérico de `app/web/main.py` não muda

O texto «nada foi enviado ao S3CP» é verdadeiro em todas as outras rotas (nenhuma submete; a consulta do lote 5 também não submete). A correção põe a guarda na rota que submete (passo 1.3), onde se sabe que a chamada pode ter acontecido. `app/web/main.py` fica fora.

### 2.4 Encontro com o lote 5

No lote 5, ao arrancar, um `envio` `A_SUBMETER` passa a `FALHA_COMUNICACAO` com a mensagem «a aplicação parou durante a submissão» (F5-T9; teste 41). Depois desta correção, uma linha `A_SUBMETER` pode também ser uma resposta que não se gravou, e então a mensagem estaria errada. O plano da Fase 5 muda essa mensagem (secção 9). O lote 5 não mexe no que este plano cria.

### 2.5 E-186, E-187

Os testes do lote 4 (F5_plano 9.2, testes 28 a 37) não pedem casos para a guarda dos parâmetros (D-45), para o bloqueio, para a exclusão das regras `APP-` na contagem da confirmação, nem para formatos ISO que o `date.fromisoformat` aceita. Falha do plano (lista de testes da 9.2): acrescentados na secção 9.

### 2.6 E-188

A F5-T13 do plano da Fase 5 escreveu «pela ordem da Tabela 2», mas a lista que deu não é a das linhas da Tabela 2: é uma ordem que respeita as dependências. O código copiou a frase. **Falha do plano original**: corrigida na secção 9; no código é só texto (passo 6).

## 3. Decisões técnicas deste plano (o criador regista-as em `docs/DECISOES.md` como I-117 e I-118, «assumida, à espera de aprovação»)

| # | Decisão | Porquê |
|---|---|---|
| I-117 (E-184) | A resposta do serviço grava-se até 3 vezes: uma logo, e as outras depois de pausas de 1 s e 3 s (`PAUSAS_GRAVACAO_RESPOSTA_S = (1, 3)`). Cada tentativa usa uma sessão nova e muda a linha pelo ORM, como hoje. Se nenhuma gravar: a linha fica `A_SUBMETER`; o log recebe um `ERROR` com o número do envio, o estado, o identificador e a mensagem; a auditoria `envio` tenta-se na mesma e o seu texto diz que a resposta não se gravou; `submeter_envio` **devolve** (não levanta) um `ResultadoEnvio` com `resposta_gravada=False`; a rota responde 500 com uma página própria, que mostra o estado, o identificador, a mensagem e se a auditoria se gravou, e que não diz «nada foi enviado». Na rota `POST /ficheiros/{id}/enviar`, qualquer exceção inesperada (que não seja `ErroEnvio`) dá uma página 500 que diz que não se sabe se o ficheiro chegou ao S3CP e que se confirme no portal | F5-T9 («guarda o `Id_Ficheiro` de imediato»); restrição 5. O SQLite já espera 5 s por um bloqueio (omissão do `pysqlite`): se ao fim desse tempo ainda há `database is locked`, é porque outra escrita, por exemplo a leitura periódica da `entrada`, demorou mais. Uma pausa curta e outra tentativa resolvem esse caso. Uma escrita noutro sítio (ficheiro próprio) seria uma estrutura nova que nenhuma fonte pede |
| I-118 (E-185) | O formulário de confirmação leva `ultima_tentativa`: o `id` do `envio` mais recente **deste ficheiro**, de qualquer modo e de qualquer versão (o primeiro da lista «Tentativas anteriores deste ficheiro»), ou `0` se não houver nenhum. O campo é obrigatório no `POST` (sem ele, ou mal formado, 422). Dentro do `BLOQUEIO_ENVIOS`, depois das guardas de hoje e antes de criar a linha `A_SUBMETER`, o serviço lê o `id` mais recente desse ficheiro; se não for igual a `ultima_tentativa`, responde 409 sem enviar, com o número e o estado da tentativa que a página não mostrava, e pede que se abra de novo a confirmação | F5-T8 («um envio novo é sempre uma confirmação nova, que mostra as tentativas anteriores»). O conjunto de tentativas a comparar é o que a página mostra (`confirmacao`, `tentativas`), para que «mostrou» e «comparou» sejam a mesma coisa. Com o bloqueio, um duplo clique é sempre sequencial: o segundo vê a linha do primeiro |

Nenhuma destas decisões muda o que se envia ao S3CP, nem quando se envia: a E-184 só grava localmente, e a E-185 só recusa mais (impede um envio duplicado). **Não há escolha a pedir à pessoa.** A reenvio depois de uma `FALHA_COMUNICACAO` continua a ser o da F5-T8, que ela ainda não aprovou: confirmação nova, com o aviso «o S3CP pode ter recebido o ficheiro: confirme no portal antes de voltar a enviar».

Limite conhecido da I-118: as linhas que se apagam (ramo `nada_enviado`) são só as criadas e apagadas dentro do mesmo pedido, debaixo do bloqueio. Uma página de confirmação nunca as mostra, porque enquanto estão `A_SUBMETER` a confirmação recusa por «em curso» no mesmo modo. Por isso, reutilizar o `id` de uma linha apagada (o SQLite pode fazê-lo sem `AUTOINCREMENT`) não faz passar um formulário antigo. Não se protege o caso de dois servidores em modos diferentes sobre a mesma base, que nenhum posto usa.

## 4. Passos (criador)

### Passo 1 — E-184 (`app/envio/servico.py`, `app/web/envio.py`)

**1.1 `app/envio/servico.py`.**

- `import time`; constante a seguir a `AVISO_FALHA_COMUNICACAO`:

  ```python
  # E-184 (I-117): pausas antes da segunda e da terceira tentativa de gravar a resposta do S3CP (o SQLite já espera 5 s
  # por um bloqueio em cada tentativa).
  PAUSAS_GRAVACAO_RESPOSTA_S = (1, 3)
  ```

- Função nova, antes de `submeter_envio`:

  ```python
  def _gravar_resposta(fabrica_sessoes, envio_id: int, resultado: ResultadoSubmissao) -> bool:
      """F5-T9, E-184: grava a resposta do serviço na linha do envio; se falhar, tenta de novo depois de cada pausa.
      Devolve se gravou. Se nenhuma tentativa gravar, o estado, o identificador e a mensagem vão para o log."""
      for tentativa, pausa in enumerate((0, *PAUSAS_GRAVACAO_RESPOSTA_S), start=1):
          if pausa:
              time.sleep(pausa)
          try:
              with fabrica_sessoes() as sessao:
                  envio = sessao.get(Envio, envio_id)
                  envio.estado = resultado.estado
                  envio.identificador = resultado.identificador
                  envio.mensagem = resultado.mensagem
                  sessao.commit()
              return True
          except Exception as erro:  # só o tipo: a mensagem de um erro da base pode trazer o SQL
              log.warning("A resposta do envio %s não se gravou (tentativa %d: %s)", envio_id, tentativa, type(erro).__name__)
      log.error(
          "A resposta do envio %s não se gravou na base: estado %s, identificador %s, mensagem %s. A linha ficou %s; "
          "%s.",
          envio_id, resultado.estado, resultado.identificador, resultado.mensagem, A_SUBMETER, AVISO_FALHA_COMUNICACAO,
      )
      return False
  ```

- Em `_submeter`, o bloco `with fabrica_sessoes() as sessao:  # F5-T9: a resposta grava-se …` (as 6 linhas que gravam a resposta) passa a `resposta_gravada = _gravar_resposta(fabrica_sessoes, envio_id, resultado)  # F5-T9, E-184`.
- No texto da auditoria `envio`, depois de `f"resultado {resultado.estado}, {desfecho}"`, acrescentar `+ ("" if resposta_gravada else f"; a resposta não se gravou na linha do envio (ficou {A_SUBMETER})")`.
- `ResultadoEnvio` ganha o campo `resposta_gravada: bool` (a seguir a `auditoria_gravada`); o `return` final passa-o.
- Docstring do módulo: acrescentar à frase do F5-T9 «; se a resposta não se gravar depois de três tentativas, fica no log, na auditoria e na página (E-184)».

**1.2 `app/web/envio.py`, rota `enviar_ficheiro`.** Depois do `try/except ErroEnvio/finally` e antes do `destino = …`:

```python
        if not resultado.resposta_gravada:  # E-184: a página é o único sítio garantido do identificador
            detalhes = [f"Envio {resultado.envio_id}; estado devolvido: {resultado.estado}."]
            if resultado.identificador:
                detalhes.append(f"Identificador devolvido pelo S3CP: {resultado.identificador}")
            if resultado.mensagem:
                detalhes.append(f"Mensagem: {resultado.mensagem}")
            detalhes.append(
                "A linha de auditoria do envio guardou estes dados." if resultado.auditoria_gravada
                else "A linha de auditoria do envio também não se gravou: estes dados estão só nesta página e no "
                "registo (log) do servidor."
            )
            return pagina_de_erro(
                request, 500, "A resposta do S3CP não ficou gravada",
                f"O pedido chegou ao fim, mas a base de dados não gravou a resposta: anote o que está abaixo. O envio "
                f"{resultado.envio_id} ficou no estado A_SUBMETER e, enquanto lá estiver, esta versão não se volta a "
                f"enviar neste modo. {AVISO_FALHA_COMUNICACAO[0].upper()}{AVISO_FALHA_COMUNICACAO[1:]}.",
                detalhes=tuple(detalhes), ligacao=("/envio", "Ver a fila de envio"),
            )
```

**1.3 A mesma rota, exceção inesperada.** No `try` à volta de `asyncio.to_thread(submeter_envio, …)`, a seguir ao `except ErroEnvio`:

```python
        except Exception:  # E-184: depois do pedido não se sabe se a chamada se fez; nunca dizer «nada foi enviado»
            log.exception("Erro interno no envio do ficheiro %s", ficheiro_id)
            return pagina_de_erro(
                request, 500, "Erro interno durante o envio",
                "Ocorreu um erro interno na aplicação durante o envio; o pormenor ficou no registo (log) do servidor. "
                f"Não se sabe se o ficheiro chegou ao S3CP: {AVISO_FALHA_COMUNICACAO}.",
                ligacao=(f"/ficheiros/{ficheiro_id}", "Ver o ficheiro"),
            )
```

com `import logging` e `log = logging.getLogger(__name__)` no topo do módulo. O `finally: cliente.fechar()` fica.

*Verificação:* testes da secção 5.1.

### Passo 2 — E-185 (`app/envio/servico.py`, `app/web/envio.py`, `envio_confirmar.html`)

**2.1 Serviço.**

- `Confirmacao` ganha `ultima_tentativa: int`, a seguir a `tentativas` (antes dos campos com omissão); em `confirmacao`, `ultima_tentativa=tentativas[0].id if tentativas else 0`.
- `submeter_envio(config, fabrica_sessoes, cliente, ficheiro_id, versao_id, sha256, autor=None, *, ultima_tentativa: int)`: argumento **só por nome e sem omissão**; passa-o a `_submeter`. Docstring: «`ultima_tentativa` é o `id` da tentativa mais recente que a página de confirmação mostrou (0 se nenhuma): se houver outra mais recente, recusa (F5-T8, E-185)».
- Em `_submeter`, logo a seguir ao `raise ErroEnvio("A versão ou o SHA-256 confirmados …")` e antes de `dados = pronto.dados`:

  ```python
          ultima = sessao.scalars(
              select(Envio).where(Envio.ficheiro_id == ficheiro.id).order_by(Envio.id.desc())
          ).first()
          if (ultima.id if ultima is not None else 0) != ultima_tentativa:  # F5-T8, E-185: confirmação nova
              if ultima is not None and ultima.id > ultima_tentativa:
                  motivo = (
                      f"Houve uma tentativa de envio deste ficheiro que a página de confirmação não mostrava (envio "
                      f"{ultima.id}, estado {ultima.estado})."
                  )
              else:
                  motivo = "A página de confirmação não corresponde às tentativas de envio deste ficheiro."
              raise ErroEnvio(
                  f"{motivo} Nada foi enviado: abra de novo a confirmação, que mostra as tentativas anteriores."
              )
  ```

**2.2 Rota.** `_ler_corpo_do_envio` devolve `(versao_id, sha, ultima_tentativa, confirmado)`. Depois do `sha256`, lê `ultima_tentativa`: só dígitos ASCII, no máximo 10, `0 <= n <= id_maximo`; senão `PedidoInvalido("Falta a última tentativa mostrada na confirmação (ultima_tentativa) ou não é um número válido.")`. O `enviar_ficheiro` passa `ultima_tentativa=…` ao `asyncio.to_thread(submeter_envio, …)` (o `to_thread` aceita argumentos por nome).

**2.3 `envio_confirmar.html`.** No formulário, a seguir ao campo `sha256`, exatamente nesta forma (os testes leem os campos ocultos com `<input type="hidden" name="(\w+)" value="([^"]*)">`):

```html
    <input type="hidden" name="ultima_tentativa" value="{{ c.ultima_tentativa }}">
```

*Verificação:* testes da secção 5.2. Os testes existentes do passo 5 mudam neste mesmo passo (sem eles, falham por faltar `ultima_tentativa`).

### Passo 3 — E-186 (só testes)

Os testes da secção 5.3. Passam já com o `app/` de hoje. Nada muda em `app/`.

### Passo 4 — E-187 (só testes)

Os testes da secção 5.4 (o 6 é do passo 2; o 15 e os feriados passam já com o `app/` de hoje). Nada muda em `app/`.

### Passo 5 — testes existentes que mudam (só estes)

`tests/test_envio_servico.py`:

- `Amb.enviar(self, ficheiro_id=None, versao_id=None, sha256=None, cliente=None, ultima_tentativa=None)`: com `None`, usa o `id` do `envio` mais recente do ficheiro, ou 0 (consulta própria, `select(func.max(Envio.id)).where(Envio.ficheiro_id == ficheiro_id)`), como faria uma confirmação aberta nesse momento; passa `ultima_tentativa=` a `submeter_envio`.
- `test_ficheiro_inexistente`, `test_cliente_de_outro_modo_recusado` e `test_um_pronto_do_periodo_014_nunca_chega_ao_cliente` (a chamada com `SemGuarda`): acrescentar `ultima_tentativa=0` às chamadas diretas a `submeter_envio`. O resto não muda.

`tests/test_web_envio.py`:

- `test_a_confirmacao_mostra_o_que_se_envia`: o dicionário esperado de `_confirmar` ganha `"ultima_tentativa": "0"`.
- `test_sem_confirmo_ou_com_versao_antiga_da_409_e_nada_se_envia`, `test_um_ficheiro_que_nao_esta_pronto_nao_abre_a_confirmacao`, `test_inexistente_da_404` e `test_um_pronto_do_014_e_recusado_pela_rota`: nos corpos escritos à mão com `confirmo=sim`, acrescentar `&ultima_tentativa=0` (sem ele, 422 antes da guarda que cada teste verifica).
- `test_pedido_de_envio_invalido_da_422`: três casos novos na lista, cada um com `versao_id=1&sha256=<64 a>&confirmo=sim` válidos e: sem `ultima_tentativa`; `ultima_tentativa=abc`; `ultima_tentativa=` seguido de 11 noves.

`tests/test_config.py`:

- `test_feriados_invalidos_recusados`: quatro valores novos na lista: `"20260622"`, `"2026-W26-1"`, `"2026W261"`, `"2026W26"`.

Nenhum outro teste existente muda. Se algum outro falhar, pára (secção 7).

### Passo 6 — E-188 (correção direta, só texto)

- `app/envio/fila.py`, comentário por cima de `ORDEM_TABELA_2`: «# Ordem da F5-T13 (`docs/planos/F5_plano.md` 4.2): cada tipo depois daqueles de que depende na Tabela 2 dos requisitos (2026 p. 8; 2017 p. 10). Não é a ordem das linhas da Tabela 2 (`docs/PLANO.md` 2.5). Sem os semanais, que a EDIA não envia.»
- A mesma causa no mesmo ficheiro: na docstring do módulo (l. 1), «pela ordem da Tabela 2» passa a «pela ordem da F5-T13 (as dependências da Tabela 2)».
- `app/web/templates/envio_fila.html` (l. 22), a frase visível «pela ordem da Tabela 2 dos requisitos» passa a «por uma ordem em que cada tipo vem depois daqueles de que depende (Tabela 2 dos requisitos)». É só o texto da página: a ordem não muda.
- O nome `ORDEM_TABELA_2` fica: mudá-lo tocaria `tests/test_envio_fila.py`, que está fora do âmbito, e não muda nada no comportamento.

*Verificação:* `pytest tests\test_envio_fila.py tests\test_web_envio.py` passa sem mudanças nesses testes por causa deste passo; procurar «ordem da Tabela 2» em `app/` dá 0 resultados.

### Passo 7 — `pytest` completo

O total anterior mais os testes novos da secção 5: **33 casos novos**, contados assim: 5.1 (servico 4, web 2), 5.2 (servico 6, web 1), 5.3 (12), 5.4 (servico 1), mais 3 casos na parametrização 422 e 4 na dos feriados. O criador relata a contagem exata e explica qualquer diferença. 0 falhados, 0 saltados a mais.

## 5. Testes novos

Apoio comum, em cada um dos dois ficheiros que o usam (`tests/test_envio_servico.py` e `tests/test_web_envio.py`; os ficheiros de teste do envio não partilham apoios):

```python
from sqlalchemy import event
from sqlalchemy.exc import OperationalError


def _falhar_a_gravacao_da_resposta(fabrica, vezes: int | None = None) -> dict:
    """E-184: faz falhar o `commit` que grava a resposta do serviço (um `Envio` alterado com estado diferente de
    A_SUBMETER), `vezes` vezes ou sempre. A linha A_SUBMETER e a auditoria gravam-se. Desligar com `event.remove`."""
    contagem = {"falhas": 0}

    def falhar(sessao, contexto, instancias):
        if any(isinstance(o, Envio) and o.estado != "A_SUBMETER" for o in sessao.dirty):
            if vezes is None or contagem["falhas"] < vezes:
                contagem["falhas"] += 1
                raise OperationalError("UPDATE envio", {}, Exception("database is locked (teste)"))

    event.listen(fabrica, "before_flush", falhar)
    contagem["desligar"] = lambda: event.remove(fabrica, "before_flush", falhar)
    return contagem
```

Cada teste que o usa desliga-o no fim (`try/finally`) e põe `monkeypatch.setattr(servico, "PAUSAS_GRAVACAO_RESPOSTA_S", (0, 0))` (na web: `"app.envio.servico.PAUSAS_GRAVACAO_RESPOSTA_S"`). Se o serviço deixar de gravar a resposta pelo ORM (por exemplo, com `update()` do Core), o ouvinte não dispara e o teste falha às claras: não se adapta o teste (secção 7).

### 5.1 E-184

`tests/test_envio_servico.py`, secção nova `# 33a (E-184) resposta que não se grava`:

1. `test_a_resposta_que_falha_uma_vez_grava_se_na_tentativa_seguinte(amb, monkeypatch, caplog)`: o ouvinte com `vezes=1`; `r = amb.enviar()`. Afirmar: `contagem["falhas"] == 1`; `r.resposta_gravada is True`; a única linha `envio` tem `ENVIADO` e o identificador de `amb.simulador.submissoes[0]`; 1 submissão; no `caplog`, um aviso com `f"envio {r.envio_id}"` e «tentativa 1».
2. `test_a_resposta_que_nunca_se_grava_fica_no_resultado_no_log_e_na_auditoria(tmp_path, monkeypatch, caplog, cenario)`, parametrizado com `cenario` em `aceite`, `erro_submissao` e `falha_depois_de_receber`: `Amb(tmp_path, cenario=cenario)` preparado; o ouvinte sem limite; `r = a.enviar()` **não levanta**. Afirmar: `contagem["falhas"] == 1 + len(servico.PAUSAS_GRAVACAO_RESPOSTA_S)`; `r.resposta_gravada is False`; a linha `envio` continua `(A_SUBMETER, None)`; 1 submissão no simulador e `a.simulador.pedidos == 1` (nenhum reenvio); `not servico.BLOQUEIO_ENVIOS.locked()`; o registo `ERROR` do `caplog` tem `f"envio {r.envio_id}"`, o estado de `r` e, com `aceite`, `r.identificador` (que é o de `submissoes[0]`), e nos outros dois `r.mensagem`; a auditoria `envio` existe, com `r.identificador` (com `aceite`) e «a resposta não se gravou na linha do envio».

`tests/test_web_envio.py`, a seguir a `test_auditoria_que_falha_e_dita_na_pagina`:

3. `test_resposta_nao_gravada_a_pagina_mostra_o_identificador_e_nao_diz_que_nada_foi_enviado(pronto, monkeypatch)`: o ouvinte sem limite em `pronto.app.state.fabrica`; `POST` com os campos de `_confirmar` e `confirmo=sim`. Afirmar: `status_code == 500`; o texto tem `pronto.simulador.submissoes[0].identificador`, «A resposta do S3CP não ficou gravada», «A_SUBMETER», «confirme no portal antes de voltar a enviar», «A linha de auditoria do envio guardou estes dados.» e «Envio: simulado»; `"nada foi enviado" not in r.text.casefold()`; 1 submissão.
4. `test_erro_inesperado_no_envio_nao_diz_que_nada_foi_enviado(pronto, monkeypatch, caplog)`: `monkeypatch.setattr("app.web.envio.submeter_envio", <função que levanta RuntimeError("inesperado (teste)")>)`; `POST` com os campos de `_confirmar` e `confirmo=sim`. Afirmar: 500; «Erro interno durante o envio» e «confirme no portal antes de voltar a enviar» no texto; `"nada foi enviado" not in r.text.casefold()`; «RuntimeError» no `caplog.text`.

### 5.2 E-185

`tests/test_envio_servico.py`, secção nova `# 34a (E-185) confirmação nova depois de uma tentativa`:

5. `test_o_mesmo_formulario_depois_de_uma_tentativa_e_recusado(tmp_path, cenario)`, parametrizado com `cenario` em `falha_depois_de_receber`, `falha_rede` e `erro_submissao`: `a.enviar(ultima_tentativa=0)`; `[primeiro] = a.envios()`; `pytest.raises(ErroEnvio)` em `a.enviar(ultima_tentativa=0)`, com `codigo_http == 409` e a mensagem com `f"envio {primeiro.id}"`, `primeiro.estado`, «Nada foi enviado» e «abra de novo a confirmação»; `a.simulador.pedidos == 1` e uma só linha `envio`. Depois, `vista = confirmacao(a.config, a.fabrica, a.id_de(), date(2026, 2, 1))`; `vista.ultima_tentativa == primeiro.id`; `a.enviar(ultima_tentativa=vista.ultima_tentativa)` faz-se (`a.simulador.pedidos == 2`, duas linhas).
6. `test_duplo_clique_concorrente_submete_uma_so_vez(tmp_path, monkeypatch)`. Mata também a V01 (5.4). Cenário `falha_depois_de_receber`; `ESPERA_S = 5`; o bloqueio espião:

   ```python
   class _BloqueioEspiao:
       """Um Lock verdadeiro no lugar de servico.BLOQUEIO_ENVIOS, que assinala quando alguém o pede já tomado."""

       def __init__(self):
           self._real = threading.Lock()
           self.segundo_a_espera = threading.Event()

       def locked(self):
           return self._real.locked()

       def __enter__(self):
           if self._real.locked():
               self.segundo_a_espera.set()
           self._real.acquire()
           return self

       def __exit__(self, *exc):
           self._real.release()
   ```

   `monkeypatch.setattr(servico, "BLOQUEIO_ENVIOS", espiao)`; `servico._verificar` embrulhado (monkeypatch) para registar `espiao.locked()` em `verificacoes` antes de chamar o original; um transporte `tratar(pedido)` que regista `espiao.locked()` em `na_chamada`, assinala `dentro`, espera `libertar.wait(ESPERA_S)` e devolve `a.simulador.tratar(pedido)`. O primeiro clique numa `threading.Thread` com `a.enviar(ultima_tentativa=0, cliente=a.cliente(httpx.MockTransport(tratar)))`; depois de `dentro.wait(ESPERA_S)`, o segundo clique noutra `Thread` com `a.enviar(ultima_tentativa=0)`; `assert espiao.segundo_a_espera.wait(ESPERA_S)`; num `finally`, `libertar.set()` e `join(ESPERA_S)` das duas. Cada `Thread` guarda o resultado ou o `ErroEnvio` num dicionário. Afirmar: o primeiro deu `FALHA_COMUNICACAO`; o segundo deu `ErroEnvio` com «abra de novo a confirmação»; 1 submissão; uma linha `envio`; `na_chamada == [True]`; `verificacoes == [True, True]`; `not espiao.locked()`.

   **Porque não é instável:** com o código certo, o resultado não depende da ordem das `Thread`s. O bloqueio põe os dois pedidos em série, e o segundo encontra sempre a linha do primeiro. As esperas só se esgotam quando o código está errado; não há `sleep`. **Limite:** o teste prova que o bloqueio está seguro quando se verificam as guardas e durante a chamada, e que um segundo pedido espera por ele. Não prova que é a mesma aquisição de uma ponta à outra: uma mutação que largasse o bloqueio e o voltasse a tomar entre a verificação e o `commit` da linha `A_SUBMETER` sobreviveria. Não se testa isso, porque obrigaria a parar uma `Thread` a meio de `_submeter`.
7. `test_ultima_tentativa_que_nao_e_a_mais_recente_e_recusada(amb)`: sem envios, `ultima_tentativa=7` → `ErroEnvio` com «não corresponde às tentativas»; depois de um envio aceite à mão (`ENVIADO` posto a `ACEITE`, como em `test_segunda_versao_do_cplc_…`), `ultima_tentativa=0` → `ErroEnvio` com `f"envio {id}"`; `ultima_tentativa=id + 1` → `ErroEnvio` com «não corresponde às tentativas». `amb.simulador.pedidos == 1` no fim.
8. `test_a_ultima_tentativa_conta_as_de_todos_os_modos(amb)`: um `Envio` posto à mão no modo `pre_producao`, `FALHA_COMUNICACAO`, da versão pronta (como em `test_noutro_modo_o_envio_em_curso_nao_impede`); `confirmacao(...).ultima_tentativa == <esse id>`; `amb.enviar(ultima_tentativa=0)` → `ErroEnvio`; `amb.enviar(ultima_tentativa=<esse id>)` faz-se.

`tests/test_web_envio.py`, a seguir a `test_falha_de_rede_e_a_segunda_confirmacao_mostra_a_tentativa`:

9. `test_o_mesmo_formulario_depois_de_uma_falha_e_recusado_e_uma_confirmacao_nova_envia(amb)`: preparar; `simulador, _ = _injetar_simulador(amb.app, cenario="falha_depois_de_receber")`; `campos = _confirmar(amb)` com `campos["ultima_tentativa"] == "0"`; `POST` → 303; `[primeiro] = _envios(amb.app)`; o mesmo corpo outra vez → 409, com `f"envio {primeiro.id}"`, «FALHA_COMUNICACAO» e «abra de novo a confirmação» no texto; 1 submissão, 1 linha; `novos = _confirmar(amb)` com `novos["ultima_tentativa"] == str(primeiro.id)`; `POST` com `novos` → 303; 2 submissões.

### 5.3 E-186 (V12), em `tests/test_envio_servico.py`, secção nova `# D-45 parâmetros lidos do documento (E-186)`

`from types import SimpleNamespace`; `from app.envio.servico import Parametros, parametros_do_documento`; `FICHEIRO = SimpleNamespace(ano=2026, tipo="DTAS", periodo="001")`. O `construtor.dtas()` traz `<Ano>2026</Ano>` e `<Periodo>001</Periodo>` no cabeçalho (`tests/construtores.py` l. 44–45); a declaração é `encoding="utf-8"` (`tests/construtores.py` l. 51): os textos novos codificam-se em UTF-8.

10. `test_parametros_lidos_do_cabecalho_e_do_elemento_raiz`: `parametros_do_documento(construtor.dtas(), FICHEIRO, NOME) == Parametros(2026, "DTAS", "001", NOME)`.
11. `test_documento_ilegivel_e_recusado(dados)`, com `b"isto nao e XML"` e `b""`: `ErroEnvio` com «não é XML legível».
12. `test_ano_ou_periodo_mal_formados_sao_recusados(troca)`, com 5 trocas sobre `construtor.dtas()`: `<Ano>2026</Ano>` → `<Ano>٢٠٢٦</Ano>` (algarismos árabe-índicos, que `int` aceita); `<Periodo>001</Periodo>` → `<Periodo>01</Periodo>`; → `<Periodo>0001</Periodo>`; → `<Periodo>٠٠١</Periodo>`; `<Ano>2026</Ano>` → nada (sem `Ano`). Cada um: `ErroEnvio` com «não tem um Ano e um Periodo de 3 dígitos» (a mensagem certa, não só `ErroEnvio`).
13. `test_documento_de_outro_ficheiro_e_recusado(ficheiro)`, com `SimpleNamespace` de ano 2025, de tipo `DOREC` e de período `002` (um de cada vez; o resto igual a `FICHEIRO`): `ErroEnvio` com «não corresponde ao ficheiro».
14. `test_a_submissao_recusa_um_documento_de_outro_periodo_sem_enviar(amb)`: escrever em `validados\<NOME>` o `construtor.dtas(periodo="002")`, e pôr à mão o SHA-256 desses bytes em `Versao.sha256` da última versão e em `Preparacao.sha256` da última preparação (o `ler_pronto` confere os dois e o ficheiro). Afirmar: `confirmacao(...)` levanta `ErroEnvio` com «não corresponde ao ficheiro»; `amb.enviar()` também; `amb.simulador.pedidos == 0` e `amb.envios() == []`.

### 5.4 E-187

- **V01:** o teste 6.
- **V31**, em `tests/test_envio_servico.py`: 15. `test_as_nao_verificadas_da_confirmacao_nao_contam_as_regras_app(amb)`: `n0 = confirmacao(...).n_nao_verificadas`, e afirmar que é igual à contagem feita no próprio teste (as `ResultadoRegra` da versão pronta com `resultado == "nao_verificada"` e um `codigo` que não começa por `APP-`, filtrado em Python); acrescentar à mão `ResultadoRegra(versao_id=…, codigo="APP-TESTE-01", resultado="nao_verificada", motivo=None, catalogo="0" * 64)` → `n_nao_verificadas == n0`; acrescentar `codigo="TESTE-NV-01"`, igual no resto → `n0 + 1`.
- **V30/V32:** os 4 valores novos de `test_feriados_invalidos_recusados` (passo 5). Se a V32 for trocar `re.fullmatch` por `re.match`, é uma **mutação equivalente**: o texto já vem sem espaços nas pontas, e o `date.fromisoformat` recusa qualquer texto que comece por `AAAA-MM-DD` e tenha mais carateres (confirmado: `2026-06-22x`, `2026-06-22T00`). O validador regista-a como equivalente, e não como sobrevivente.

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais 33 (passo 7), 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, mantendo os fins de linha (LF), correndo os três ficheiros de teste deste plano na cópia.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M1 | `_gravar_resposta`: `(0, *PAUSAS_GRAVACAO_RESPOSTA_S)` → `(0,)` (uma só tentativa) | 1 |
| M2 | `_submeter`: voltar ao bloco de hoje (gravar a resposta sem `try`, exceção para fora) | 1, 2, 3 |
| M3 | `_gravar_resposta`: no `log.error`, `resultado.identificador` → `None` e `resultado.mensagem` → `None` | 2 |
| M4 | `_gravar_resposta`: `return False` final → `return True` | 2, 3 |
| M5 | auditoria: tirar o acréscimo «a resposta não se gravou na linha do envio» | 2 |
| M6 | rota: tirar o bloco `if not resultado.resposta_gravada:` | 3 (303 em vez de 500) |
| M7 | rota: tirar o `except Exception` do passo 1.3 | 4 (o tratador genérico diz «nada foi enviado») |
| M8 | `_submeter`: tirar o bloco da `ultima_tentativa` (passo 2.1) | 5, 6, 7, 8, 9 |
| M9 | esse bloco: `!=` → `<` (`(ultima.id if … else 0) < ultima_tentativa`) | 5, 6, 7, 8, 9 |
| M10 | esse bloco: filtrar também por `Envio.modo == config.modo_envio` | 8 |
| M11 | `confirmacao`: `ultima_tentativa=0` sempre | 5, 8, 9 |
| M12 | `envio_confirmar.html`: tirar o campo oculto `ultima_tentativa` | `test_a_confirmacao_mostra_o_que_se_envia`, 9 |
| M13 | rota: `ultima_tentativa` em falta aceite como 0 | `test_pedido_de_envio_invalido_da_422` (o caso sem o campo) |
| V01 | `submeter_envio`: sem `with BLOQUEIO_ENVIOS:` (o `return _submeter(…)` sem bloqueio) | 6 (`segundo_a_espera` não chega; `na_chamada == [False]`). Gasta até `ESPERA_S` |
| V12a | `parametros_do_documento`: `if not (ano.isascii() and …):` → `if False:` | 12 (o caso árabe-índico passa sem erro; os outros dão outra mensagem ou outra exceção) |
| V12b | `parametros_do_documento`: `if (int(ano), tipo, periodo) != (…):` → `if False:` | 13, 14 |
| V12c | `parametros_do_documento`: `except etree.XMLSyntaxError:` → `except ValueError:` | 11 |
| V12d | `_verificar`: trocar a chamada a `parametros_do_documento` por `Parametros(ficheiro.ano, ficheiro.tipo, ficheiro.periodo, pronto.versao.nome)` | 14 |
| V30 | `_feriados`: tirar as duas linhas do `re.fullmatch` | `test_feriados_invalidos_recusados` (os 4 valores novos) |
| V31 | `confirmacao`: tirar `~ResultadoRegra.codigo.startswith("APP-")` | 15 |
| V32 | `_feriados`: `re.fullmatch` → `re.match` | equivalente (5.4): não conta como sobrevivente |

M1 a M13 e V12d **não foram experimentadas pelo planeador**: o código da correção ainda não existe. V01 e o meio do teste 6 foram experimentados sobre o código de hoje (secção 1); V30 e V12a foram conferidos pelo comportamento do Python. Se alguma sobreviver, relata-se; não se adapta o teste.

3. Leitura:
   - nenhum teste novo usa `time.sleep`;
   - o teste 6 só espera com `Event.wait(ESPERA_S)`;
   - nenhuma página nova nem mensagem de log tem a senha (o teste 37 continua a passar);
   - o bloco da `ultima_tentativa` está dentro do `BLOQUEIO_ENVIOS` e antes da linha `A_SUBMETER`;
   - `ESTADOS_EM_CURSO` não mudou;
   - `app/web/main.py` não mudou;
   - `PAUSAS_GRAVACAO_RESPOSTA_S` vale `(1, 3)` no código.
4. Sonda do validador (`val_l4_sonda.py`), corrida numa cópia com a correção, tem de dar:
   - duplo clique: uma submissão, respostas 303 e 409 (o formulário da sonda tem de levar `ultima_tentativa=0`);
   - repetição sequencial: 303 e 409;
   - base que falha: HTTP 500, o identificador na página e no log, e nenhum «nada foi enviado».

## 7. Condições de paragem

- Algum teste existente fora da lista do passo 5 precisa de mudar: pára e relata.
- O teste 6 falha com o código corrigido (mesmo uma vez, em várias corridas): pára e relata. Não se acrescentam `sleep` nem se alargam as esperas.
- Para os testes passarem seria preciso:
  - pôr `FALHA_COMUNICACAO` ou `ERRO_SUBMISSAO` em `ESTADOS_EM_CURSO`;
  - mudar o texto do tratador genérico em `app/web/main.py`;
  - reenviar automaticamente.

  Pára: são mudanças à F5-T8 ou a outras rotas, que este plano não faz.
- Os ouvintes `before_flush` não disparam (por exemplo, porque a gravação passou a `update()` do Core): pára. Não se troca o meio de teste sem o planeador.
- O lote 5 já começou e mexe em `_submeter`, em `ResultadoEnvio` ou na passagem de `A_SUBMETER` a `FALHA_COMUNICACAO`: pára e coordena com a sessão principal antes de juntar.
- A mesma falha depois de duas correções: bloqueio (`CLAUDE.md`, «Forma de trabalhar»).

## 8. Registo em `docs/DECISOES.md` (criador; ficheiro em CRLF)

- I-117 e I-118, com o texto da secção 3, «assumida, à espera de aprovação».
- As linhas F5-T8, F5-T9, F5-T11 e F5-T13 passam a ter o texto de `docs/planos/F5_plano.md` 4.2 alterado em 2026-12-05 (secção 9), com «(alterada em 2026-12-05: E-184, E-185, E-188)» no fim.

## 9. Plano original (aplicado pelo planeador em 2026-12-05, `docs/planos/F5_plano.md`)

- **F5-T8:** acrescentado que a confirmação leva a última tentativa mostrada e que o serviço recusa se houver uma mais recente (E-185).
- **F5-T9:** acrescentado o que se faz quando a gravação da resposta falha (I-117), e mudada a mensagem da passagem de `A_SUBMETER` a `FALHA_COMUNICACAO` no arranque (lote 5): «a resposta da submissão não ficou gravada: a aplicação parou durante a submissão ou a base de dados não a gravou; veja a auditoria do envio e o registo do servidor» (E-184).
- **F5-T11:** campo `ultima_tentativa` no `POST`.
- **F5-T13:** «pela ordem da Tabela 2» → «por uma ordem em que cada tipo vem depois daqueles de que depende (Tabela 2; não é a ordem das linhas da Tabela 2, `docs/PLANO.md` 2.5)» (E-188).
- **9.2:** lista de testes do lote 4 com remissão para este plano (secções 5.1 a 5.4).
- **9.3, teste 41:** a mensagem nova.

O `docs/PLANO.md` (linha T5.4, «ordem da Tabela 2 com CPLC primeiro») não muda: lida como ordem de dependências, está certa. Se a sessão principal a quiser mais explícita, é uma correção direta de texto.
