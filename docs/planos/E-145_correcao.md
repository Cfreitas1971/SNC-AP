# Plano de correção — E-145 (simulação do teste do E-143) e E-146 (`int()` sobre a `versao_base` de um pedido)

> Planeador, 2026-11-30. Executa: `criador` (só o §2; o §1 já está feito no plano). Verifica: `validador`. Erros em `docs/ERROS.md` (E-145 e E-146: validador, reverificação de E-143 e E-144, observações O-1 e O-2).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**.
> Não toca nos lotes 2 e 3 da E6a (`docs/planos/F4a_lotes2e3_plano.md`) nem em `app/correcao/`: muda uma função de `app/web/correcao.py` e acrescenta um teste a `tests/test_web_formulario.py`, sem mudar os testes existentes.
> Regras: as da secção 0 do `docs/planos/F4a_plano.md` (sem commits; o servidor da pessoa não se toca; isolamento dos testes; nenhum valor real).

## 1. E-145 — o plano do E-143 descrevia mal a simulação de um ficheiro recebido antes do catálogo

### 1.1 Confirmação (leitura do código e do teste; não é preciso executar)

- `docs/planos/E-143_correcao.md` 1.4, ponto 1 (antes desta correção): "apagar na base temporária as linhas `ResultadoRegra` da versão e pôr o estado `RECEBIDO`", e depois esperar na página "Estrutura válida; regras de conteúdo não verificadas pela aplicação".
- `app/web/main.py` l. 421: `"sem_erros": not any(o.tipo == "erro" for o in ocorrencias)`, sobre **todas** as `ResultadoValidacao` da versão (l. 391–395), de todos os níveis.
- `app/web/templates/relatorio.html` l. 181–182: a frase só aparece com `sem_erros and not regras`.
- O `_revalidavel` de `tests/test_web.py` dá um DTAS com a DTAS-001 em erro (o próprio plano o diz: "`COM_ERROS`, pela DTAS-001"); essa ocorrência é uma `ResultadoValidacao` de nível 3. Apagando só as `ResultadoRegra`, `sem_erros` fica `False` e a frase não aparece: o teste, como estava descrito, não podia passar.
- `tests/test_web.py` l. 619–652 (`test_revalidar_oferece_se_sem_resultados_de_regras`): o criador apagou também as `ResultadoValidacao` de nível 3 da versão (l. 631–634) e declarou-o; o validador confirmou que é a simulação fiel.

### 1.2 Causa

Erro do plano, não do código: ao descrever uma versão "recebida antes do catálogo", o plano só pensou nos resultados por regra. Uma versão validada na Fase 1 (só níveis 1 e 2) não tinha **nenhuma** linha de nível 3, nem `ResultadoRegra` nem `ResultadoValidacao` (as ocorrências das regras e as `APP-…`). A mesma omissão está em 1.1, terceiro ponto, do mesmo plano ("sem `ResultadoRegra`"). Os outros pontos da 1.4 (testes 2 e 3) e a 1.5 não dependem disto.

### 1.3 Correção (feita pelo planeador em `docs/planos/E-143_correcao.md`; nada para o criador)

- Cabeçalho (l. 3): acrescenta a referência ao E-145.
- 1.1, terceiro ponto (l. 16): "sem `ResultadoRegra`" passa a "sem `ResultadoRegra` nem ocorrências (`ResultadoValidacao`) de nível 3".
- 1.4, ponto 1 (l. 41): manda apagar as `ResultadoRegra` **e** as `ResultadoValidacao` de nível 3 da versão, explica porquê (`main.py` l. 421, `relatorio.html` l. 181) e acrescenta o que o teste confere e já conferia (a página sem o cartão das regras antes de revalidar).
- §3 (l. 104): uma linha a dizer que a 1.4 foi corrigida pelo E-145 e que o código e o teste não mudam.

### 1.4 Verificação

- O texto novo da 1.4, ponto 1, descreve o que `tests/test_web.py` l. 627–641 faz, passo a passo.
- `tests/test_web.py::test_revalidar_oferece_se_sem_resultados_de_regras` continua a passar sem mudanças (corre no `pytest` do §2.5).

## 2. E-146 — `_inteiro` aceita dígitos Unicode, espaços e `_` na `versao_base`

### 2.1 Confirmação (executado pelo planeador, 2026-11-30, com o `.venv`, só leitura, sem base nem servidor)

`app.web.correcao._inteiro(v, "versao_base")` devolve:

| `v` | resultado |
|---|---|
| `"١"` (árabe-índico), `"１"` (largura total) | `1` |
| `"1_0"` | `10` |
| `" 1 "`, `"\t2\n"` | `1`, `2` |
| `"+1"`, `"-1"`, `"01"` | `1`, `-1`, `1` |
| `"²"`, `"1.0"`, `""` | `PedidoInvalido` |

`_inteiro` (`app/web/correcao.py` l. 84–90) é usado só na `versao_base`: corpo do formulário (l. 115; no `application/x-www-form-urlencoded` o `+` chega como espaço) e JSON do cálculo (l. 129). O número só se compara com o da última versão (`app/correcao/gravacao.py` l. 318, 354 e 386); não se grava nem vai à base. Efeito: `"١"` é aceite como a versão 1 (o pedido segue como se fosse `1`); `"1_0"` ou `"-1"` dão 409 ("desatualizado") em vez de 422. A página e o `formulario.js` mandam sempre dígitos ASCII (`formulario.html` l. 31, `value="{{ vista.versao_base }}"`; `formulario.js` l. 67, `Number(...)`).

### 2.2 Causa

A mesma do E-144: `int()` sobre texto aceita qualquer dígito decimal Unicode (categoria Nd), espaços à volta, `_` entre dígitos e sinal. A procura do E-144 (`docs/planos/E-143_correcao.md` 2.2) procurou `\d`, `isdigit`, `isdecimal` e `isnumeric`, não `int(`.

**Procura de `int(` e de conversões de inteiros sobre valores de pedidos HTTP em `app/web/`** (Grep de `int\(`, `float\(`, `Decimal\(`, `: int`, `query_params`, `request.form`, `await request.`):

| Sítio | Valor | Fica? |
|---|---|---|
| `app/web/correcao.py` l. 88 (`_inteiro`) | `versao_base` do corpo (formulário e JSON) | **corrige-se** (2.3) |
| `app/web/main.py` l. 370 (`ficheiro_id`, `versao`), l. 462; `app/web/correcao.py` l. 307, 316, 341 (`ficheiro_id`) | caminho e parâmetro `versao` do URL, convertidos pelo FastAPI (pydantic), não por `int(` | **fica**; ver abaixo |
| `app/web/main.py` l. 429–430 (`/catalogo`) | `perfil`, `ficheiro`, `nivel`, `implementacao` são `str` comparados com listas fechadas | fica: não há conversão |
| `app/web/origem.py` | cabeçalhos `Sec-Fetch-Site`, `Origin`, `Host` | fica: só comparação de texto |

**Parâmetros do URL (FastAPI 0.165.0, pydantic 2.14.4; verificado numa aplicação mínima em memória com o `TestClient`, sem a aplicação nem a base):** `/f/١` (`%D9%A1`) e `?versao=１` dão 422 (o pydantic recusa os dígitos Unicode); `/f/1_0` → 10, `/f/1.0` → 1, `/f/%201` → 1, `/f/+1` → 1, `?versao=%20%32` → 2 são aceites. Proposta: **não se corrige**. (1) A causa do E-146, dígitos que não são 0–9, já é recusada; o que passa são outras grafias do mesmo inteiro ASCII. (2) O número só escolhe um registo (`sessao.get`, comparação com `ID_MAXIMO` e com o número da versão); não se grava como texto, nem aparece num nome de ficheiro ou no arquivo; o `POST /ficheiros/1_0/revalidar` faz o mesmo que o `POST /ficheiros/10/revalidar`, que já passa pelo middleware da F4a-T13. (3) Mudá-lo obrigaria a trocar o tipo dos parâmetros por `str` com análise própria em cinco rotas, o que é mais do que o erro pede. Se o gestor ou a pessoa quiserem os URL estritos, é um plano à parte.

**`app/core/config.py` l. 68 (`_inteiro` de `SNCAP_PORTA` e `SNCAP_INTERVALO_LEITURA_S`, l. 188–189): fica.** O valor vem da configuração que a pessoa escreve (variável de ambiente ou `.env`), não de um pedido; o resultado é limitado a um intervalo (1–65535 na porta) e um `"٨٠٠٠"` dá a mesma porta 8000 que a pessoa quis; a mensagem de erro mostra o texto recebido. Não há risco a fechar.

**Fora de `app/web/`, só para registo (não analisado a fundo, fora do pedido):** os `int(` de `app/validacao/` leem valores do XML. `nomenclatura.py` l. 145 já filtra o `Ano` com `[0-9]+` antes do `int(` e o `niveis.py` l. 64 só corre com perfil, que depende dessa filtragem; `regras/nt2017.py` l. 59–60 e `tabelas_fonte.py` l. 100 correm sobre valores que o XSD já validou (nível 2). Não confirmei, campo a campo, o tipo do XSD de cada valor que lá chega.

### 2.3 Correção (`app/web/correcao.py`, só a função `_inteiro`)

Um texto só é aceite se for feito só de dígitos ASCII, como na correção do E-144 em `app/normas/catalogo.py` e `tabelas.py`:

```python
def _inteiro(valor: Any, onde: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.")
    if isinstance(valor, str) and not (valor.isascii() and valor.isdigit()):
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.")
    try:
        return int(valor)
    except ValueError:  # mais de 4300 dígitos (limite do Python)
        raise PedidoInvalido(f"{onde}: tem de ser um número inteiro.") from None
```

- A mensagem não muda. Um número JSON (`int`) continua aceite como está (o `formulario.js` manda um número); `true` e `1.0` continuam recusados.
- Muda o código de resposta de `"-1"`, `"1_0"`, `" 1"` e semelhantes, em texto: de 409 (ou 200) para 422. Nenhum teste existente usa estes valores (Grep de `versao_base` em `tests/`).
- Nada mais muda.

### 2.4 Teste (`tests/test_web_formulario.py`, novo, sem mudar os existentes)

`test_versao_base_so_aceita_digitos_ascii`, com o `amb` existente, parametrizado nos dois caminhos:

1. Formulário (`amb.enviar`, ação `recalcular`, para que o valor errado dê 200 ou 409 hoje e 422 depois): corpos `versao_base=%D9%A1&acao=recalcular`, `versao_base=%EF%BC%91&acao=recalcular`, `versao_base=1_0&acao=recalcular`, `versao_base=%201&acao=recalcular`, `versao_base=+1&acao=recalcular` (chega como `" 1"`), `versao_base=-1&acao=recalcular` → 422, `"versao_base"` no texto e `amb.instantaneo()` igual ao de antes.
2. JSON (`POST /ficheiros/{id}/formulario/calcular`, `"valores": {}`): `versao_base` `"١"`, `"１"`, `"1_0"`, `" 1"`, `"1 "`, `"+1"`, `"-1"` → 422 e `r.json()["erro"]` com `"versao_base"`.
3. Controlos que continuam a passar (no mesmo teste ou em casos da mesma parametrização): JSON `"1"` (texto) e `1` (número) → 200; formulário `versao_base=1&acao=recalcular` → 200.

Os textos escrevem-se com escapes `\u…` ou `%..` no teste (nada de valores reais).

### 2.5 Verificação

- `& .\.venv\Scripts\python.exe -m pytest tests\test_web_formulario.py tests\test_web_origem.py` e o `pytest` completo, sem outros testes mudados.
- Mutações (numa cópia, uma de cada vez; cada uma faz falhar o teste novo): (a) tirar a linha `if isinstance(valor, str) and not (...)` (casos dos pontos 1 e 2); (b) trocar `valor.isascii() and valor.isdigit()` por `valor.isdigit()` (casos `١` e `１`); (c) trocar a condição por `isinstance(valor, str)`, isto é, recusar qualquer texto (controlos JSON `"1"` e formulário `versao_base=1`).
- Procura final: em `app/web/` não há `int(` sobre texto de um pedido sem a verificação de dígitos ASCII (só fica o de `_inteiro`, depois dela).

## 3. Para o gestor (`docs/ERROS.md`)

- E-145: plano do E-143 corrigido pelo planeador (`docs/planos/E-143_correcao.md` l. 3, 16, 41 e 104); código e teste não mudam. Pode fechar-se depois de o validador conferir o texto com `tests/test_web.py` l. 619–652.
- E-146: correção em `docs/planos/E-145_correcao.md` §2. A mesma causa não aparece noutro `int(` de `app/web/`; os parâmetros do URL convertidos pelo FastAPI aceitam `_`, espaços, `+` e `.0` mas recusam dígitos Unicode, e ficam como estão (2.2), salvo decisão em contrário; o `config.py` l. 68 fica.
- O plano original da F4a não muda: a F4a-T8 e a T1.6 já falavam de dígitos; foi a implementação que usou `int()` sem filtro.
