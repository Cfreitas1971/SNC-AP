# Plano de correção — E-131 (pedidos vindos de outros sítios), E-132 (teste "nenhum elemento de 2026") e E-133 (datas de geração no E-008)

> Planeador, 2026-11-30. Executa: `criador` (E-131: código e testes; E-132: um teste) e planeador (documentos, já aplicado: secção 5). Verifica: `validador`.
> Origem: `docs/ERROS.md`, E-131, E-132 e E-133 (validador, fim do lote 1 da E6a).
> Fontes, lidas pelo planeador nesta data: `app/web/main.py` (`criar_app`, `pagina_de_erro`, `ler_agora` l. 353–356, `revalidar_ficheiro` l. 450–460); `app/web/correcao.py` (`enviar_formulario` l. 315–338, `calcular_formulario` l. 340–359); `app/web/static/formulario.js` (l. 61–81); `app/web/templates/lista.html` l. 11, `relatorio.html` l. 49 e 112, `formulario.html` l. 28, `erro.html`; `app/core/config.py` (`anfitriao`, `porta`); `arrancar.py`; `tests/test_web.py`, `tests/test_web_formulario.py`, `tests/test_correcao_reais.py` (l. 174–180), `tests/test_correcao_xml.py` (teste 15, l. 132–159); os XSD de trabalho do DTAS dos dois perfis; `requirements.txt` (Starlette 1.10.0, FastAPI 0.165.0); o script do validador `…\scratchpad\scripts_val\csrf.py`; `docs/DUVIDAS.md` P-27; `docs/planos/E-008_correcao.md`, `F2_plano.md` l. 11 e 746, `F4a_plano.md` (secção 0, 5.1, 5.7, 7.7 a 7.9, 10); MEGA_PROMPT §1 (ponto 5) e §6.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais** (as contagens da secção 2 vêm dos XSD de trabalho, que são publicados).

## 0. Resumo

| Erro | Causa | Correção | Quem |
|---|---|---|---|
| E-131 | **Erro do plano** (5.7 e os planos das Fases 1 e 2): nenhum plano tratou pedidos que o navegador da pessoa faz a mando de outra página; a aplicação aceita qualquer `POST` | Uma verificação única, para todos os pedidos que não sejam `GET`, `HEAD` ou `OPTIONS`, pelos cabeçalhos `Sec-Fetch-Site` e `Origin` que o navegador põe e que uma página não consegue falsificar (decisão nova **F4a-T13**); recusa com 403 antes de a rota correr. Sem dependências, sem token, sem mudar templates nem JavaScript | criador |
| E-132 | **Erro de execução** (a 7.8, teste 34, dizia "nenhum elemento de 2026"; o teste procura só duas palavras) e redação do plano pouco precisa | O teste 34 passa a comparar conjuntos de nomes, como o teste 15; a 7.8 passa a dizer como | criador (teste); planeador (7.8, aplicado) |
| E-133 | **Não é erro** face à resposta da pessoa à P-27 (opção (b): o `docs/` fora das leituras entra no git "como está"). O que está errado é a redação do `F4a_plano.md` (regra 9 da secção 0 e 10.7), mais larga do que a P-27 e impossível de cumprir à letra | O `E-008_correcao.md` não muda; a regra 9 e a 10.7 do `F4a_plano.md` passam a dizer o que a P-27 manda (aplicado) | planeador |

Nenhuma dúvida, pergunta ou pressuposto novo. Uma decisão técnica nova, F4a-T13, que o criador regista em `docs/DECISOES.md` ("assumida, à espera de aprovação").

---

## 1. E-131 — pedidos vindos de outros sítios

### 1.1 Confirmação

Reproduzido pelo planeador com o `.venv` do projeto e o script do validador (`csrf.py`), numa pasta temporária do scratchpad, só com o DTAS sintético do construtor, sem escrever caches no projeto (`PYTHONDONTWRITEBYTECODE=1`):

```
estado HTTP: 303 | versoes: [(1, 'SAP', <conta Windows>), (2, 'CORRECAO', <conta Windows>)] | alteracoes: 9
```

Um `POST` com `Origin: https://malicioso.example` e `Sec-Fetch-Site: cross-site` grava uma versão `CORRECAO` atribuída à conta Windows de quem tem o servidor aberto. Confirmado também (protótipo, 1.9) que `/ler-entrada`, `/ficheiros/{id}/revalidar` e `/ficheiros/{id}/formulario/calcular` aceitam o mesmo pedido; o `/calcular` aceita até um corpo JSON enviado como `text/plain` (`await request.json()` não confere o tipo), que é o que uma página de outro sítio consegue mandar sem pedido prévio do navegador.

**Porque é que "só escuta em 127.0.0.1" não chega:** quem faz o pedido é o navegador da pessoa, que está no mesmo PC. Qualquer página aberta nesse navegador (um sítio na Internet, um anexo HTML aberto do disco, outra aplicação local noutra porta) pode submeter um formulário para `http://127.0.0.1:8000/...`. A página atacante não lê a resposta, mas o efeito (gravar, ler a entrada, revalidar) acontece.

### 1.2 Causa

**Erro do plano.** Nenhum plano tratou o tema: o `F4a_plano.md` 5.7 define as rotas `POST` sem dizer de onde podem vir; as rotas `POST /ler-entrada` (Fase 1) e `POST /ficheiros/{id}/revalidar` (Fase 2, F2-T8) têm a mesma falta desde que existem. A aplicação não tem nenhuma verificação: nenhum middleware, nenhum token, nenhum cabeçalho conferido (`app/web/main.py`, `criar_app`; procura de `Origin`, `Sec-Fetch`, `csrf` em `app/`: nada).

**A mesma causa noutros sítios.** As quatro rotas `POST` de hoje (`main.py` l. 353 e 450; `correcao.py` l. 315 e 340) e **todas as que vierem**. A mais grave é futura: o envio ao S3CP (Fase 5) será um `POST` e, em modo real, uma submissão é uma entrega oficial (MEGA_PROMPT §6, restrição 1; §1, ponto 5, "sempre com confirmação humana"). Uma confirmação humana feita com um botão não vale nada se outra página puder carregar no botão. Por isso a correção é **um mecanismo único para todos os pedidos que mudam estado**, não uma verificação rota a rota.

### 1.3 Alternativas

| # | Mecanismo | Avaliação |
|---|---|---|
| (a) | **Conferir `Sec-Fetch-Site` e, na falta dele, `Origin` contra o `Host`**, num middleware da aplicação, para todos os métodos que não sejam `GET`, `HEAD` ou `OPTIONS` | **Escolhida.** Os dois cabeçalhos são postos pelo navegador e uma página não os consegue mudar. Funciona sem JavaScript (o `<form method="post">` de mesma origem leva `Sec-Fetch-Site: same-origin`) e no `fetch` do `formulario.js` (idem), sem mudar templates nem JavaScript. Os clientes que não são navegadores (o `TestClient`, um script local) não mandam nenhum dos dois e continuam a funcionar: os testes existentes não mudam (protótipo, 1.9). Sem dependências e sem estado |
| (b) | Token secreto por processo, num campo escondido de cada formulário e num cabeçalho do `fetch` | Recusada: muda três templates e o JavaScript, obriga os cerca de 24 `POST` dos testes a ir buscar o token; um reinício do servidor invalida as páginas abertas, e a equipa perderia a edição em curso no formulário (o `Gravar` daria 403). Não protege mais do que (a) nos navegadores atuais |
| (c) | Cookie de duplo envio | Recusada: os cookies não se separam por porta, por isso outra aplicação local noutra porta de `127.0.0.1` lê-os e escreve-os; mais código e o mesmo custo nos testes que (b) |
| (d) | Exigir um cabeçalho próprio (`X-Requested-With`) ou só JSON | Recusada: o caminho sem JavaScript (`<form>`, F4a-T3) deixava de funcionar |

Referência de desenho (conhecimento geral do planeador, **não verificado em fonte nesta sessão**): a especificação "Fetch Metadata Request Headers" do W3C e a proteção `CrossOriginProtection` do pacote `net/http` do Go 1.25, que usa esta mesma ordem (primeiro `Sec-Fetch-Site`, depois `Origin` contra `Host`, e deixa passar pedidos sem nenhum dos dois). O comportamento foi verificado aqui só com cabeçalhos simulados no `TestClient` (1.9), não com um navegador real: ver 1.8 e 10.9 do `F4a_plano.md`.

### 1.4 Decisão F4a-T13 (o criador regista-a em `docs/DECISOES.md`, "assumida, à espera de aprovação")

**F4a-T13 — Pedidos de outros sítios.** Todos os pedidos cujo método não seja `GET`, `HEAD` ou `OPTIONS` passam, antes de qualquer rota, por esta regra, pela ordem:

| # | Situação do pedido | Resultado |
|---|---|---|
| 1 | Método `GET`, `HEAD` ou `OPTIONS` | Aceite, sem olhar para os cabeçalhos (um link de outro sítio, por exemplo num email ou no Teams, continua a abrir a página) |
| 2 | Tem `Sec-Fetch-Site` | Aceite só se o valor (sem espaços nas pontas, em minúsculas) for `same-origin` ou `none`; `same-site`, `cross-site` ou qualquer outro valor: **recusado** |
| 3 | Não tem `Sec-Fetch-Site`, tem `Origin` | Aceite só se `Origin` for igual, sem distinguir maiúsculas, a `<esquema do pedido>://<cabeçalho Host>`; `null`, outro esquema, outro anfitrião, outra porta ou falta do `Host`: **recusado** |
| 4 | Não tem nenhum dos dois | Aceite (não é um navegador atual: o `TestClient`, um script no próprio PC) |

Recusa: página de erro com o estado **403**, título "Pedido recusado", o cabeçalho comum ("Envio: simulado") e a mensagem da 1.5; a rota não corre, o corpo não é lido, nada se grava; uma linha `WARNING` no registo do servidor com o método, o caminho e o motivo (o valor de `Sec-Fetch-Site` ou de `Origin`; nunca o corpo).

**Porquê:** E-131; MEGA_PROMPT §6, restrição 1, e §1, ponto 5 (a confirmação humana do envio da Fase 5 só vale se outra página não puder fazer o pedido); o mínimo que cobre todas as rotas, as de hoje e as futuras, sem dependências nem mudanças nas páginas. `same-site` recusa-se porque, para o navegador, `http://127.0.0.1:8001` é o mesmo "sítio" que `http://127.0.0.1:8000` (o sítio ignora a porta), e outra aplicação local não deve poder gravar aqui. O ponto 4 aceita-se porque um processo no próprio PC já tem acesso direto à base e às pastas: a proteção é contra páginas abertas no navegador, não contra programas locais.

### 1.5 Correção (criador)

1. **Módulo novo `app/web/origem.py`** (só a regra, sem FastAPI, para se testar sozinha):

   ```python
   METODOS_SEGUROS = frozenset({"GET", "HEAD", "OPTIONS"})
   SITIOS_ACEITES = frozenset({"same-origin", "none"})

   def motivo_de_recusa(metodo: str, cabecalhos: Mapping[str, str], esquema: str) -> str | None:
       """None se o pedido se aceita; senão, o motivo da recusa (para o registo), pela tabela da F4a-T13."""
   ```

   `cabecalhos` lê-se pelas chaves em minúsculas (`sec-fetch-site`, `origin`, `host`), como em `starlette.datastructures.Headers`. O método compara-se em maiúsculas. Docstring do módulo: cita o E-131 e a F4a-T13.

2. **`app/web/main.py`, `criar_app`:** depois de definir `pagina_de_erro`, um só middleware `@app.middleware("http")` (função `recusar_pedidos_de_outros_sitios`):

   ```python
   motivo = motivo_de_recusa(request.method, request.headers, request.url.scheme)
   if motivo is not None:
       log.warning("Pedido %s %s recusado (de outro sítio): %s", request.method, request.url.path, motivo)
       return pagina_de_erro(request, 403, "Pedido recusado", MENSAGEM_PEDIDO_DE_OUTRO_SITIO)
   return await seguinte(request)
   ```

   com a constante, no módulo `origem.py`:

   > "Este pedido veio de uma página que não é desta aplicação (um sítio na Internet, outra aplicação neste PC ou um ficheiro aberto do disco) e foi recusado. Nada foi gravado, lido nem enviado. Para fazer esta operação, use os botões das páginas da aplicação."

   A página `erro.html` já tem a ligação "Voltar à lista de ficheiros"; não leva `ligacao`.

3. **Não mudam:** `app/web/correcao.py`, os templates, o `formulario.js` (o navegador põe os cabeçalhos sozinho), o `requirements.txt`, a configuração. Nenhuma rota leva verificação própria: uma rota `POST` nova fica protegida sem fazer nada.

4. **Regra de desenho para o futuro** (fica também no `F4a_plano.md` 5.7): nenhuma página da aplicação define `Referrer-Policy: no-referrer` nem `<meta name="referrer" content="no-referrer">` (com essa política, um navegador sem `Sec-Fetch-Site` manda `Origin: null` também nos pedidos da própria aplicação e a regra 3 recusava-os); nenhuma rota que mude estado aceita `GET`.

### 1.6 Testes novos (criador): `tests/test_web_origem.py` (testes 35 a 38 do `F4a_plano.md`, 7.7)

Só `TestClient` sobre `criar_app(config_temporaria(tmp_path))`, com o DTAS sintético do construtor (como o `Ambiente` de `tests/test_web_formulario.py`); a origem "certa" no `TestClient` é `http://testserver`. Abreviaturas: `DE_FORA = {"Origin": "https://malicioso.example", "Sec-Fetch-Site": "cross-site"}`; `DE_DENTRO = {"Origin": "http://testserver", "Sec-Fetch-Site": "same-origin"}`; `CORPO_MINIMO = "versao_base=1&acao=gravar&justificacao=x&v%3ADTAS111%3AA=123.00"` (o do validador). O "instantâneo" é o do `Ambiente` (versões, alterações, auditoria, estado, impressões da `entrada`) mais o número de `Ficheiro`, de `ResultadoRegra` e de ficheiros em `pasta_arquivo`.

35. **A regra, sozinha** (`motivo_de_recusa`, parametrizado, com `starlette.datastructures.Headers`; `esquema="http"` e `host: testserver` salvo indicação):

    | Método | Cabeçalhos | Esperado |
    |---|---|---|
    | `GET`, `HEAD`, `OPTIONS` | `DE_FORA` | aceite |
    | `POST` | `Sec-Fetch-Site: cross-site` sem `Origin` | recusado |
    | `POST` | `Sec-Fetch-Site: same-site` | recusado |
    | `POST` | `Sec-Fetch-Site: qualquer` | recusado |
    | `POST` | `Sec-Fetch-Site: same-origin` | aceite |
    | `POST` | `Sec-Fetch-Site: none` | aceite |
    | `POST` | `Sec-Fetch-Site: Same-Origin` | aceite |
    | `POST` | só `Origin: https://malicioso.example` | recusado |
    | `POST` | só `Origin: null` | recusado |
    | `POST` | só `Origin: http://testserver:8001` | recusado |
    | `POST` | só `Origin: http://testserver.malicioso.example` | recusado |
    | `POST` | só `Origin: https://testserver` | recusado |
    | `POST` | só `Origin: http://testserver` | aceite |
    | `POST` | só `Origin: HTTP://TESTSERVER` | aceite |
    | `POST` | só `Origin: http://testserver`, sem `Host` | recusado |
    | `POST` | nenhum dos dois | aceite |
    | `PUT`, `PATCH`, `DELETE` | `DE_FORA` | recusado |
    | `post` (minúsculas) | `DE_FORA` | recusado |

36. **Recusa e nada muda, nas quatro rotas de hoje:**
    - `POST /ficheiros/{id}/formulario` com `CORPO_MINIMO` e `DE_FORA` → 403, "Pedido recusado" e "Envio: simulado" no texto, `text/html`; instantâneo igual (nenhuma `Versao` nem `Alteracao` nova; é o pedido do validador). O mesmo com só `Origin: https://malicioso.example`, com só `Origin: null` e com `Sec-Fetch-Site: same-site` e `Origin: http://testserver:8001`.
    - `POST /ler-entrada` com `DE_FORA` **antes** de qualquer leitura → 403; `app.state.ultima_leitura` continua `None`; zero `Ficheiro`.
    - Depois de uma leitura sem cabeçalhos: `POST /ficheiros/{id}/revalidar` com `DE_FORA` → 403, instantâneo igual (sem auditoria `revalidacao` nova).
    - `POST /ficheiros/{id}/formulario/calcular` com o corpo JSON `{"versao_base": 1, "valores": {}}`, `Content-Type: text/plain` e `DE_FORA` → 403.
    - `GET /` e `GET /ficheiros/{id}` com `DE_FORA` → 200 (um link de fora continua a abrir a página).
37. **O caminho legítimo continua a funcionar:**
    - `POST /ficheiros/{id}/formulario` com `acao=gravar`, o corpo completo da página (como `Ambiente.corpo`) e `DE_DENTRO` → 303 e versão 2 `CORRECAO` (o caminho sem JavaScript de um navegador);
    - `POST …/formulario/calcular` com JSON e `DE_DENTRO` → 200 com `celulas` (o `fetch` do `formulario.js`);
    - `POST /ler-entrada` com só `Origin: http://testserver` → 303 (navegador sem `Sec-Fetch-Site`); com `Sec-Fetch-Site: none` → 303.
38. **Percurso de todas as rotas `POST`** (como o teste E-045/E-130 das rotas `GET`, `tests/test_web.py` l. 106): para cada `Route` de `app.routes` com `POST` nos métodos, substituir `{ficheiro_id}` pelo id do DTAS (um parâmetro sem valor → `pytest.fail("rota …: parâmetro sem valor de teste; acrescente-o ao teste")`), fazer `POST` com `CORPO_MINIMO`, `Content-Type: application/x-www-form-urlencoded` e `DE_FORA`, e afirmar 403, "Pedido recusado" e "Envio: simulado"; no fim, instantâneo igual ao do início e `percorridas >= 4`. Uma rota `POST` futura (por exemplo a do envio, Fase 5) entra sozinha neste teste.

Sem marca `p40` (nenhum destes testes afirma valores de colunas calculadas: o 303 e a versão `CORRECAO` do teste 37 não dependem de [E] nem de [H]).

### 1.7 Testes existentes: nenhum muda

Os testes existentes fazem `POST` pelo `TestClient`, que não manda `Origin` nem `Sec-Fetch-Site` (regra 4). Prova no protótipo (1.9): o `pytest` completo com o middleware injetado passa igual. Se algum teste existente falhar com a correção, é condição S1 do `F4a_plano.md`.

### 1.8 O que muda para a pessoa

- **No uso normal, nada.** Os botões "Ler a pasta de entrada", "Revalidar", "Recalcular", "Gravar nova versão" e o recálculo em tempo real são pedidos da própria aplicação (mesma origem) e continuam a funcionar. Os links para páginas da aplicação vindos de fora (email, Teams, marcadores) continuam a abrir, porque são `GET`.
- **Deixa de funcionar** (passa a "Pedido recusado", 403, sem efeito): qualquer coisa fora das páginas da aplicação que, **num navegador**, faça um `POST` para ela: uma página de outro sítio, um ficheiro HTML aberto do disco com um formulário que aponte para `127.0.0.1:8000`, outra aplicação local noutra porta, um bookmarklet corrido enquanto se está noutra página que não a da aplicação. Um bookmarklet corrido numa página da própria aplicação continua a funcionar (mesma origem). Não se conhece nenhum uso destes, mas o gestor deve perguntar à pessoa se usa algum.
- **Continua a funcionar sem proteção, de propósito:** um script no próprio PC (PowerShell `Invoke-WebRequest`, `curl`, Python) que faça `POST` sem esses cabeçalhos. Quem corre um programa no PC já chega à base e às pastas sem passar pela aplicação.
- **Limite:** a proteção depende de o navegador mandar `Sec-Fetch-Site` ou `Origin` nos `POST`; os navegadores atuais (Edge, Chrome, Firefox) mandam. O Internet Explorer não manda e não fica protegido; não existe no Windows 11. Não foi experimentado num navegador real (1.3): confirma-se quando a pessoa usar o formulário depois de reiniciar.
- **O servidor que a pessoa tem aberto em `127.0.0.1:8000` só fica protegido depois de ela o reiniciar** com o código corrigido. O criador e o validador não lhe tocam; o gestor diz-lho na paragem. Até lá, convém não ter páginas de outros sítios abertas no mesmo navegador enquanto o servidor corre.

### 1.9 Protótipo do planeador (2026-11-30, scratchpad, fora do projeto, só ficheiros sintéticos)

A regra da F4a-T13 escrita num módulo do scratchpad e injetada como middleware substituindo `app.web.main.criar_app` (plugin do `pytest` carregado com `-p`), sem tocar no projeto:

| Pedido | Estado | Base depois (ficheiros, versões, alterações) |
|---|---|---|
| `POST …/formulario` gravar, `cross-site` + `Origin` estranho | 403 | igual (1, 1, 0) |
| idem, `same-site` + `Origin` noutra porta | 403 | igual |
| idem, só `Origin` estranho / só `Origin: null` / só `Origin` noutra porta | 403 | igual |
| idem, `same-origin` + `Origin` igual | 303 | (1, 2, 9) |
| idem, só `Origin` igual / `Sec-Fetch-Site: none` / sem cabeçalhos | 303 | (1, 2, 9) |
| `POST /ler-entrada` `cross-site` | 403 | (0, 0, 0): nada lido |
| `POST /ficheiros/1/revalidar` `cross-site` | 403 | — |
| `POST …/calcular`, JSON como `text/plain`, `cross-site` | 403 | — |
| `GET /ficheiros/1` `cross-site` | 200 | — |
| `POST` `cross-site` a uma rota inexistente | 403 | — |

`pytest` completo com o middleware injetado: **1005 passados**, igual ao `pytest` sem ele (1005 passados), sem mudar nenhum teste; um teste de controlo no scratchpad confirmou que o middleware estava ativo nessa execução.

### 1.10 Verificação (validador)

1. `pytest` completo passa, com `tests/fixtures_reais/` presente e 0 saltados; os testes 35 a 38 existem e correm; **nenhum teste existente mudou** (comparação com o estado anterior; os únicos ficheiros de `tests/` alterados são o novo `tests/test_web_origem.py` e o `tests/test_correcao_reais.py` do E-132).
2. **O pedido do validador:** o `csrf.py` volta a correr → 403 e nenhuma versão nova.
3. **Leitura do código:** um só ponto de verificação (o middleware em `criar_app`), sem verificações por rota; `origem.py` sem FastAPI; a recusa acontece antes de `seguinte(request)` e sem ler o corpo; `requirements.txt`, templates e `formulario.js` sem mudanças; o `WARNING` não escreve o corpo.
4. **Mutações** (numa cópia fora do repositório, uma de cada vez; cada uma tem de fazer falhar pelo menos um teste):
   1. tirar o middleware (ou devolver sempre `await seguinte(request)`) → falham 36 e 38;
   2. aceitar `same-site` → falha 35 (e 36, caso `same-site`);
   3. olhar só para `Origin`, ignorando `Sec-Fetch-Site` → falha 35 (`cross-site` sem `Origin`);
   4. olhar só para `Sec-Fetch-Site`, aceitando quando falta → falham 35 e 36 (casos só com `Origin`);
   5. comparar `Origin` com `startswith` em vez de igualdade → falha 35 (`http://testserver:8001`, `http://testserver.malicioso.example`);
   6. aceitar `Origin: null` → falha 35 e 36;
   7. comparar `Origin` com `http://{config.anfitriao}:{config.porta}` em vez do `Host` → falha 37 (e a pessoa que abre por `localhost` ficaria bloqueada);
   8. proteger só `POST …/formulario` (verificação dentro da rota, sem middleware) → falham 36 e 38 nas outras rotas;
   9. verificar também os `GET` → falha 35 e 36 (`GET` de fora → 200);
   10. recusar também quando não há nenhum dos dois cabeçalhos → falham 35 e centenas de testes existentes;
   11. chamar `seguinte(request)` primeiro e só depois trocar a resposta por 403 → falham 36 e 38 (o instantâneo muda);
   12. comparar `Sec-Fetch-Site` sem passar a minúsculas → falha 35 (`Same-Origin`).
5. **Isolamento:** os testes novos só escrevem em `tmp_path`; procura no diff por `carregar_config(`, `criar_app()`, `LOCALAPPDATA` e pelas pastas de trabalho do projeto, sem ocorrências novas; nenhum pedido a `127.0.0.1:8000`.
6. `docs/DECISOES.md` tem a F4a-T13 "assumida, à espera de aprovação", com o texto da 1.4.

### 1.11 Fora do âmbito: o mesmo tipo de risco por outro caminho (para o gestor decidir)

**Religação de DNS ("DNS rebinding").** Uma página de um sítio cujo nome passa a apontar para `127.0.0.1` fica, para o navegador, com a mesma origem que a aplicação (`Sec-Fetch-Site: same-origin`, `Origin` igual ao `Host`); a F4a-T13 não a trava, e essa página pode também **ler** as páginas da aplicação (valores dos ficheiros reais). A defesa é recusar pedidos cujo `Host` não seja o endereço em que o servidor escuta (por exemplo `127.0.0.1:<porta>` e `localhost:<porta>`), com o `TrustedHostMiddleware` que já vem no Starlette (sem dependência nova). Não se planeia aqui porque não é o erro registado, muda o que a pessoa escreve na barra de endereço (só os nomes aceites funcionariam) e obriga a mudar os 8 `TestClient(...)` dos testes (o `Host` deles é `testserver`). **Recomendação do planeador:** tratá-lo antes do envio real (Fase 5), no plano dessa fase ou num plano próprio, com a lista de nomes aceites tirada da configuração. Os navegadores atuais estão a juntar proteções próprias contra pedidos de páginas públicas a endereços locais, mas isso não foi verificado nesta sessão e não se conta com elas.

---

## 2. E-132 — "nenhum elemento de 2026" no teste 34

### 2.1 Confirmação

`tests/test_correcao_reais.py` l. 180: `assert not any("Passivo" in e.tag or "Maior90" in e.tag for e in raiz.iter())`. Os nomes de elementos que estão no XSD de trabalho do DTAS do NT2026 e não no do NT2017 são **10** (lidos dos dois XSD de trabalho, nomes dos `xs:element`, pelo planeador nesta data): `Passivo`, `TotalPassivo`, e os quatro intervalos novos com e sem `Total` (`IntervalosAntiguidadeDividaVencidaMenorOuIgual30Dias`, `…De30a60Dias`, `…De60a90Dias`, `…Maior90Dias`). A l. 180 apanha 4 (`Passivo`, `TotalPassivo`, `…Maior90Dias`, `Total…Maior90Dias`) e deixa passar 6. O XSD do NT2017 não tem nenhum nome que o do NT2026 não tenha. Confirmado.

### 2.2 Causa

Erro de execução: a 7.8 (teste 34) dizia "nenhum elemento de 2026" e o teste 15 (`tests/test_correcao_xml.py` l. 153–158) já o fazia bem, por conjuntos tirados dos XSD; o teste 34 escreveu à mão duas palavras. Contribuição do plano: a 7.8 não dizia como se verifica (corrigido, secção 5). A mesma causa noutros sítios: procurada em `tests/` (`"Passivo" in`, `Maior90`): só a l. 180 e a l. 159 do teste 15, que é redundante com a comparação de conjuntos que a precede e fica.

Nota: no teste 34 a verificação contra o XSD de trabalho do NT2017 (l. 169) já recusaria um elemento a mais; a asserção da l. 180 é a que diz, pelo nome, o que o plano quer provar, e tem de o provar sozinha.

### 2.3 Correção (criador): só `tests/test_correcao_reais.py`

1. Função auxiliar no módulo, igual à do teste 15 (não importar de outro módulo de testes):

   ```python
   def _nomes_de_elementos(perfil) -> set[str]:
       xsd = etree.parse(str(perfil.pasta_xsd / perfil.xsd_por_tipo["DTAS"])).getroot()
       return {e.get("name") for e in xsd.iter("{http://www.w3.org/2001/XMLSchema}element")}
   ```

2. A l. 180 passa a:

   ```python
   do_perfil = _nomes_de_elementos(PERFIL)
   so_da_nt2026 = _nomes_de_elementos(PERFIS["NT2026"]) - do_perfil
   assert so_da_nt2026  # há elementos que só existem na outra norma
   usados = {e.tag for e in raiz.iter(tag=etree.Element)}
   assert usados <= do_perfil and not usados & so_da_nt2026
   ```

   (`iter(tag=etree.Element)`: só elementos; um comentário num real não pode fazer falhar a asserção por engano. Verificado pelo planeador, só leitura, nos 10 DTAS de `tests/fixtures_reais/2026_plana/`: os nomes usados são um subconjunto dos do NT2017 e não intersetam os 10.)
3. O comentário da l. 174 passa a "os quatro intervalos antigos presentes e nenhum elemento que só exista no XSD do NT2026". O resto do teste, a marca `p40` e a docstring ficam.

### 2.4 Verificação (validador)

1. `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_reais.py -v` com os reais presentes: os 2 testes correm e passam.
2. Leitura: a l. 180 antiga desapareceu; a comparação é por conjuntos tirados dos dois XSD de trabalho, como no teste 15; nenhum valor real escrito.
3. **Mutação** (numa cópia, uma de cada vez): imediatamente antes da nova asserção, acrescentar a `raiz.find("Registos/Registo")` um elemento com cada um dos 6 nomes que a l. 180 antiga não apanhava (`IntervalosAntiguidadeDividaVencidaMenorOuIgual30Dias`, `…De30a60Dias`, `…De60a90Dias`, `TotalIntervalosAntiguidadeDividaVencidaMenorOuIgual30Dias`, `Total…De30a60Dias`, `Total…De60a90Dias`) → o teste falha nos 6; com a l. 180 antiga, a mesma mutação passava.

---

## 3. E-133 — datas de geração de reportes reais no `E-008_correcao.md`

### 3.1 Confirmação

`docs/planos/E-008_correcao.md` l. 26 tem a data e hora de geração (`Cabecalho/Data`) de dois reportes reais, e a l. 35 tem dias de geração de três. A mesma espécie de dado (metadados de reportes ou de relatórios reais, não valores contabilísticos) está também, procurada em `docs/` fora de `docs/leituras/` pelo padrão de data e hora e por `DataDeValidacao`: `docs/planos/E-008_correcao.md` secção 1 (datas de validação dos relatórios do S3CP, por período); `docs/DUVIDAS.md` D-01 (l. 29) e D-10 (l. 132), com a data e hora de validação de dois relatórios; `docs/planos/F0_revisao_CLAUDE.md` l. 143 (a mesma da D-01); o `PLANO.md` 2.7 e a D-09 com datas de validação. Confirmado que estão lá.

### 3.2 Decisão: não é erro

- **A pessoa decidiu esta matéria.** P-27, resposta de 2026-11-29 (`docs/DUVIDAS.md` l. 1064): "opção (b) — fica fora do git só `docs/leituras/`; o resto de `docs/` entra como está". E o "Estado" da P-27 (l. 1065): os valores citados nas dúvidas e perguntas "ficam como estão". A opção (c), que tiraria os valores reais do `PLANO.md`, do `DUVIDAS.md` e de `docs/planos/`, foi-lhe proposta e não a escolheu. Já hoje entram no git, com o acordo dela, valores monetários reais em `docs/` (por exemplo as diferenças da correção ao DDORC na T4.3 do `PLANO.md` e no `docs/planos/E-017_correcao.md`), muito mais sensíveis do que uma data de geração.
- O que a resposta à P-27 proíbe é escrever valores reais nos **testes** (e, pelo mesmo princípio, em `app/` e `scripts/`); o `E-008_correcao.md` não é nada disso.
- **Onde está o erro:** no `F4a_plano.md`. A regra 9 da secção 0 dizia "nenhum ficheiro de `app/`, `tests/` (fora de `tests/fixtures_reais/`), `scripts/` ou `docs/` contém valores tirados dos ficheiros reais", e a 10.7 mandava procurar os valores da P-27 em `docs/planos/`. As duas são mais largas do que a P-27 e, à letra, impossíveis de cumprir (a procura da 10.7 encontra o `E-017_correcao.md`). Foi essa redação que levou ao registo. Corrigidas pelo planeador (secção 5): a regra vale para `app/`, `tests/`, `scripts/` e para os documentos que a própria etapa escreve (os planos com a declaração "Este ficheiro entra no git: não contém valores dos ficheiros reais"); o resto de `docs/` segue a P-27 (b).
- A mesma redação larga está no `docs/planos/F2_plano.md` l. 746 (verificação da Fase 2, já feita). Não se edita um plano de uma fase fechada; fica registado aqui.

**Não é matéria nova para a pessoa:** se ela quiser tirar do git estes metadados (ou todos os valores reais de `docs/`), é a opção (c) da P-27, que pode escolher a qualquer momento antes do primeiro commit; nesse caso o planeador escreve um plano para os substituir (o que o "PRESSUPOSTO (histórico)" da P-27 já prevê). O gestor pode lembrá-lo na paragem, sem pergunta nova.

---

## 4. Ordem e interação

- **E-131 e E-132 são independentes** (ficheiros diferentes: `app/web/origem.py`, `app/web/main.py`, `tests/test_web_origem.py`; e `tests/test_correcao_reais.py`). Sugerido: os dois e um só `pytest` completo no fim.
- **Com o E-130:** o teste 38 percorre as rotas `POST` como o teste do E-130 percorre as `GET`; não mexe em `tests/test_web.py`.
- **Com o E-124 (P-40):** os testes 35 a 38 não levam a marca `p40`; o teste 34 continua com ela, e a mudança do E-132 não depende de [E] nem de [H]. Na verificação da E-124 2.5.2 (três variantes do YAML, `pytest -m "not p40"`), os testes 35 a 38 têm de passar nas três.
- **Na paragem do lote 1** (`F4a_plano.md` 10.9), o gestor acrescenta o que está na 1.8: o servidor da pessoa só fica protegido depois de reiniciado, e o que deixa de funcionar.
- **`CLAUDE.md`:** a linha "todos os pedidos que mudam estado passam pela verificação de origem (F4a-T13)" nas "Armadilhas" ou na "Arquitetura" é do gestor, no fim do lote.

## 5. Documentos do planeador alterados (aplicado em 2026-11-30)

| Documento | O quê |
|---|---|
| `docs/planos/F4a_plano.md` | Cabeçalho: nota das correções E-131 a E-133. Secção 0, regra 9: o alcance da P-27 (E-133). 4.2: F4a-T13. 5.1: `app/web/origem.py`, `app/web/main.py` (middleware) e `tests/test_web_origem.py`. 5.7: parágrafo "Pedidos de outros sítios". 7.7: testes 35 a 38. 7.8, teste 34: como se verifica "nenhum elemento de 2026" (E-132). 7.9: linha do E-132 e regra para rotas `POST` novas. 10.7: a procura de valores reais com o alcance da P-27. 10.8 e 10.9: a verificação de origem e o que se diz à pessoa. 10.10 e 12: F4a-T1 a F4a-T13 no `docs/DECISOES.md` |

Não tocados: `MEGA_PROMPT.md`, `CLAUDE.md`, `docs/ERROS.md`, `docs/DECISOES.md` (a F4a-T13 regista-a o criador), `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/E-008_correcao.md`, `docs/planos/F2_plano.md`, `app/`, `tests/`, `scripts/`. Nenhuma dúvida, pergunta ou pressuposto novo.
