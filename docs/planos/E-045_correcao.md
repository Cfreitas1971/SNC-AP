# E-045 — Plano de correção: `/docs`, `/redoc` e `/openapi.json` servidos pela aplicação

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote B, B1). Gravidade indicada: corrigir antes de fechar.
> Executa: **criador** (`app/web/main.py`, `tests/test_web.py`, `docs/DECISOES.md`). Verifica: validador.
> Ordem: depois do E-034 (o criador está a retirar o ramo do fuso de `_data_local` no mesmo ficheiro) e antes do E-049 (que acrescenta os tratadores de erro em `criar_app` e usa o teste deste plano). Referências por função, não por linha.

## 1. Confirmação

**Confirmado.** Ensaio do planeador em 2026-11-29 (`fastapi` 0.165.0, `starlette` 1.10.0, `.venv` do projeto, corrido do scratchpad com `-B -I`, nada escrito no projeto), com uma app `FastAPI()` mínima, como a de `criar_app`:

| Pedido | Resposta |
|---|---|
| `GET /docs` | 200, `text/html`, página do Swagger |
| `GET /redoc` | 200, `text/html`, "FastAPI - ReDoc" |
| `GET /openapi.json` | 200, `application/json` |
| `app.routes` | inclui 4 `starlette.routing.Route` (não `APIRoute`): `/openapi.json`, `/docs`, `/docs/oauth2-redirect`, `/redoc` |

Com `FastAPI(docs_url=None, redoc_url=None, openapi_url=None)`, as quatro rotas desaparecem de `app.routes` e os pedidos dão 404.

Contraria o `CLAUDE.md` ("Envio" sempre visível; a aplicação corre sem Internet, sem ligações para fora) e o PLANO T1.9 ("simulado" em todas as páginas). O teste 3 da T1.9 só pede 4 URL escritos no teste, e o teste 4 só lê os ficheiros dos templates e do CSS, por isso nenhum teste passava pelas páginas que o FastAPI acrescenta sozinho.

## 2. Causa

- **Erro do plano:** a T1.9 do `docs/planos/F1_plano.md` descreve `criar_app` sem dizer que o FastAPI acrescenta, por omissão, rotas de documentação, e os testes 3 e 4 verificam uma lista de páginas escrita à mão em vez das rotas que a aplicação tem.
- **Código:** `criar_app` (`app/web/main.py`) chama `FastAPI(title=…, lifespan=…)` sem desligar as três.

Outros sítios: `arrancar.py` usa `criar_app`; não há outra instância de `FastAPI`. As páginas de erro do FastAPI (JSON em inglês) são o E-049, com a mesma causa de fundo (páginas que a aplicação serve sem passar pelos templates).

## 3. Passos

**Passo 1 — `app/web/main.py`, `criar_app`.** Na construção da aplicação, acrescentar `docs_url=None, redoc_url=None, openapi_url=None`. Nada mais muda.

**Passo 2 — `tests/test_web.py`.** Teste novo `test_todas_as_rotas_get_tem_simulado_e_nada_externo(app_e_cliente)` (usa a fixture existente, que põe o BA e o DTAS sintéticos na `entrada`):

1. `cliente.post("/ler-entrada")`; `ids = _ids(app)`.
2. Valores de teste para parâmetros de caminho, num dicionário no teste: `{"ficheiro_id": str(ids["BA"])}`.
3. Para cada `rota` em `app.routes` que seja `starlette.routing.Route` (inclui `APIRoute`) e tenha `"GET"` em `rota.methods`:
   - substituir cada `{nome}` de `rota.path` pelo valor do dicionário; se faltar um valor, `pytest.fail(f"rota {rota.path}: parâmetro sem valor de teste; acrescente-o ao teste")`;
   - `r = cliente.get(caminho)`; `r.status_code == 200`; `r.headers["content-type"].startswith("text/html")`; `"Envio: simulado" in r.text`; `not re.search(r"https?://", r.text)`; cada asserção com o caminho na mensagem.
   - Os `Mount` (o `/static`) não entram: os estáticos já são verificados pelo teste 4 da T1.9.
4. `{"/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"}` não está em `{getattr(r, "path", None) for r in app.routes}`.
5. Para cada um desses quatro caminhos, `cliente.get(...)`: `status_code == 404`. (O conteúdo da página de 404 é do E-049.)

Antes do passo 1, o teste falha no ponto 3 (`/openapi.json` dá `application/json`; `/docs` não tem "Envio: simulado" e tem `https://`) e no ponto 4. Depois, passa.

O teste percorre `app.routes` e não uma lista: uma rota `GET` nova sem "Envio: simulado", ou com uma ligação externa, faz falhar o teste sem ninguém ter de se lembrar de a acrescentar.

**Passo 3 — `docs/DECISOES.md`.** Próximo `I-` livre: "A aplicação web não serve `/docs`, `/redoc` nem `/openapi.json` (`docs_url`, `redoc_url` e `openapi_url` a `None`). | E-045: são páginas em inglês, carregam recursos de fora e não mostram 'Envio: simulado'."

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_web.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa. O validador confirma também que o teste novo falha com o passo 1 desfeito numa cópia de trabalho, e repete o arranque real da T1.9: `Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/docs` dá 404.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md` T1.9: `criar_app` com `docs_url`, `redoc_url` e `openapi_url` a `None`; teste 7 (todas as rotas `GET`, percorridas em `app.routes`).
