# E-049 — Plano de correção: páginas de erro em JSON, em inglês e sem "Envio: simulado"

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote B, B6). Gravidade indicada: menor.
> Executa: **criador** (`app/web/main.py`, `app/web/templates/erro.html` (novo), `tests/test_web.py`, `docs/DECISOES.md`). Verifica: validador.
> Ordem: depois do E-034 e do E-045 (mesmo ficheiro e mesma função `criar_app`). Referências por função, não por linha.

## 1. Confirmação

**Confirmado.** Ensaio do planeador em 2026-11-29 (`fastapi` 0.165.0, `starlette` 1.10.0, app mínima no scratchpad, `-B -I`):

| Pedido | Hoje |
|---|---|
| `GET /nao-existe` | 404, `application/json`, `{"detail":"Not Found"}` |
| `GET` a uma rota só `POST` (como `/ler-entrada`) | 405, `application/json`, `{"detail":"Method Not Allowed"}` |
| `GET /ficheiros/abc` (parâmetro inteiro) | 422, `application/json`, `{"detail":[{"type":"int_parsing", … "msg":"Input should be …"}]}` |
| Exceção numa rota | 500, texto `Internal Server Error` (resposta do `ServerErrorMiddleware`) |

Com tratadores registados na aplicação para `starlette.exceptions.HTTPException`, `fastapi.exceptions.RequestValidationError` e `Exception`, os quatro casos dão `text/html` com o código certo (o 405 mantém o cabeçalho `Allow`), e o `/static` (um `Mount`) passa pelos mesmos tratadores.

Só o 404 de `/ficheiros/{id}` inexistente é página em português: é a rota que o devolve, não um tratador.

## 2. Causa

- **Erro do plano.** A T1.9 do `docs/planos/F1_plano.md` só pede a página 404 de `/ficheiros/{id}`; não diz que o FastAPI responde aos outros erros em JSON e em inglês, sem passar pelos templates. O `CLAUDE.md` pede o modo de envio "sempre visível no ecrã" e a interface em português.
- **Código.** `criar_app` não regista tratadores de erro.

Outros sítios: os de E-045 (`/docs`, `/redoc`, `/openapi.json`), com a mesma causa de fundo; nenhum outro.

## 3. Passos

**Passo 1 — `app/web/templates/erro.html` (novo).** Estende `base.html` (o cabeçalho de todas as páginas, com o utilizador e "Envio: simulado"); bloco `titulo` = `{{ titulo }}`; conteúdo: uma `section.cartao` com `<h1>{{ titulo }}</h1>`, `<p class="aviso">{{ mensagem }}</p>` e a ligação "Voltar à lista de ficheiros" (`/`). Sem `http://` nem `https://`.

**Passo 2 — `app/web/main.py`, `criar_app`.**

- `pagina(...)` aceita um argumento opcional `cabecalhos: dict | None = None`, passado a `TemplateResponse(..., headers=cabecalhos)`.
- Tratador de `starlette.exceptions.HTTPException` (assíncrono, registado com `app.exception_handler`): página `erro.html` com o `status_code` da exceção e os `exc.headers` (o 405 traz `Allow`). Textos:
  - 404: título "Página não encontrada"; mensagem "A página pedida não existe: <caminho do pedido>."
  - 405: título "Pedido não permitido"; mensagem "Esta página não aceita pedidos <método>." (por exemplo, para ler a pasta de entrada use o botão na lista de ficheiros).
  - outros: título "Pedido não atendido"; mensagem "O pedido não pôde ser atendido (código <n>)."
- Tratador de `fastapi.exceptions.RequestValidationError`: 422, título "Pedido inválido"; mensagem "O pedido tem um valor inválido em: <nomes>." com os nomes tirados do último elemento de `loc` de cada erro de `exc.errors()` (por exemplo `ficheiro_id`). Não se mostra o `msg` em inglês.
- Tratador de `Exception`: 500, título "Erro interno"; mensagem "Ocorreu um erro interno na aplicação. O pormenor ficou no registo (log) do servidor; nada foi enviado ao S3CP." Regista a exceção com `log.exception(...)` antes de responder.
- O 404 de `/ficheiros/{id}` (rota `relatorio`) mantém-se como está.

**Passo 3 — `tests/test_web.py`.** Teste novo `test_paginas_de_erro_em_portugues_com_simulado(tmp_path, monkeypatch)`:

1. `config = config_temporaria(tmp_path)`; `monkeypatch.setattr("app.web.main.ler_entrada", <função que levanta RuntimeError("falha simulada")>)`; `TestClient(criar_app(config), raise_server_exceptions=False, follow_redirects=False)`.
2. Casos `(método, caminho, código)`: `("get", "/nao-existe", 404)`, `("get", "/ler-entrada", 405)`, `("get", "/ficheiros/abc", 422)`, `("post", "/ler-entrada", 500)`, `("get", "/static/nao-existe.css", 404)`.
3. Para cada um: `status_code` igual; `content-type` começa por `text/html`; `"Envio: simulado" in r.text`; `"detail"` não está no texto; nenhuma de `Not Found`, `Method Not Allowed`, `Internal Server Error`, `Input should` está no texto; sem `https?://`. No 405, `r.headers["allow"]` contém `POST`. No 422, o texto contém `ficheiro_id`.

Antes do passo 2 falha em todos os casos (JSON ou texto). Com o E-045 aplicado, o ponto 5 do teste do E-045 (`/docs` → 404) passa a dar também a página em português.

**Passo 4 — `docs/DECISOES.md`.** Próximo `I-` livre: "As respostas de erro da aplicação web (404 de rota inexistente, 405, 422, 500) são a página `erro.html`, em português, com o cabeçalho de todas as páginas e 'Envio: simulado'; o 500 regista a exceção no log. | E-049: o FastAPI responde em JSON e em inglês, sem o modo de envio visível."

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_web.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa. O validador repete, no arranque real da T1.9, `Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/nao-existe` (o PowerShell 5.1 levanta exceção num 404: ler o corpo pela `Response` da exceção) e confirma "Envio: simulado" e o texto em português.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md` T1.9: as respostas de erro são páginas em português com "Envio: simulado"; teste 8.
