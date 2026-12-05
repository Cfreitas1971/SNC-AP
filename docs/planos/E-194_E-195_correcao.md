# Plano de correção: E-194 e E-195 (defesa do `Host`, lote 7 da Fase 5)

Origem: `docs/ERROS.md` l. 211 e 212 (validador, verificação do lote 7 e da D2). Gravidade: menor, as duas. Decisões em causa: I-126 e I-127 (`docs/DECISOES.md`), `docs/planos/E-131_correcao.md` 1.11, `CLAUDE.md` («Arquitetura», parágrafo da religação de DNS).

## 0. Ordem de execução (obrigatória)

Ao mesmo tempo, outro `criador` trabalha em `app/envio/cliente.py` e `app/core/config.py` (fixação do certificado do servidor, `docs/planos/F5_certificado_servidor_plano.md`; esse ficheiro não existia quando este plano foi escrito). **A execução deste plano só começa depois de esse trabalho estar feito e verificado.** Em `app/core/config.py` mexe-se só na validação do `SNCAP_ANFITRIAO` (passo 3: uma função nova e a linha do `anfitriao=` em `carregar_config`); nada mais. Em `app/envio/` não se mexe.

## 1. Confirmação do que está no código (lido nesta data)

- `app/web/main.py` l. 219–224: `anfitrioes_aceites(config)` devolve `["127.0.0.1", "localhost", config.anfitriao]` sem duplicados. L. 306: `app.add_middleware(TrustedHostMiddleware, allowed_hosts=anfitrioes_aceites(config))`. L. 23: importa-o.
- `starlette/middleware/trustedhost.py` do `.venv` (lido): se `"*"` está na lista, deixa passar tudo (`allow_any`); um padrão `*.x` casa com qualquer anfitrião que termine em `.x`; um `*` fora do início falha num `assert` do `__init__` (`ENFORCE_DOMAIN_WILDCARD`, em inglês); a recusa é `PlainTextResponse("Invalid host header", status_code=400)` construída dentro de `__call__`, sem ponto de extensão para o texto.
- `app/core/config.py` l. 296: `anfitriao=obter("SNCAP_ANFITRIAO", "127.0.0.1")`, sem validação. `obter` já devolve o valor sem espaços nas pontas e trata vazio como ausente (l. 201–207). Os erros de configuração são `ConfiguracaoInvalida` com mensagem em português (`_modo_envio`, `_inteiro`).
- Os testes da defesa assumem o texto em inglês: `tests/test_web_anfitriao.py` l. 35 (`assert "Invalid host header" in r.text`). Fora disso, o texto só aparece em `CLAUDE.md` (l. 97), `docs/DECISOES.md` (l. 313), `docs/planos/E-131_correcao.md` (l. 195) e `docs/planos/F5_plano.md` (l. 251), que são documentos.
- Não consegui reproduzir a sonda do validador (não executo código aplicacional; só inspeciono). A causa de E-195 confirma-se pela leitura do código do Starlette acima: `*` → `allow_any`, que dá 200 a `evil.example`, `rebind.example.com` e `192.168.1.10`.

## 2. Causa comum

Usou-se o `TrustedHostMiddleware` tal como vem. Dele vêm as duas falhas: o texto da recusa é fixo e em inglês (E-194), e a lista aceita padrões com `*`, que a configuração deixa passar sem validar (E-195). A aplicação só precisa de igualdade exata com três nomes; os padrões e o redirecionamento `www.` do Starlette não são pedidos por ninguém. Outros sítios afetados: nenhum (o `TrustedHostMiddleware` só é usado em `app/web/main.py` l. 306).

## 3. E-194: mensagem em português

### Opções

- **(A) Página HTML completa**, por `pagina_de_erro` (como na E-049 e no 403 do middleware da F4a-T13). Contra: a página inclui o cabeçalho de todas as páginas com o autor (o utilizador do Windows) e o modo de envio (`pagina` em `app/web/main.py` l. 275–284). Quem recebe este 400 é, por definição, um pedido com `Host` não aceite, ou seja, exatamente o caso da religação de DNS, em que a página de fora lê a resposta como se fosse da mesma origem. A página completa entregava-lhe esses dados. Também depende do motor de modelos e da base num caminho que se quer o mais simples possível.
- **(B) Texto simples em português**, fixo, sem modelo, sem eco do `Host` recebido e sem dados da aplicação. Perde-se o cabeçalho das páginas, que a E-049 queria, mas por uma razão de segurança que a E-049 não tinha de considerar.
- (C) Manter o middleware do Starlette e embrulhar o `send` para trocar o corpo: mais código e frágil (não se distingue o 400 do middleware de um 400 de uma rota). Rejeitada.

**Recomendação: (B).** Implementa-se com uma função de middleware `@app.middleware("http")`, no estilo do que já existe em `criar_app` (l. 295–301), no lugar do `app.add_middleware(TrustedHostMiddleware, …)`. Mantém a ordem: tem de ficar definida **depois** do middleware da origem (fica por fora e corre primeiro). Não cobre WebSocket (a aplicação não tem rotas WebSocket; o `BaseHTTPMiddleware` deixa passar o que não é HTTP).

### Passo 3.1: `app/web/main.py`

1. Tirar o `import` de `TrustedHostMiddleware` (l. 23).
2. Junto de `anfitrioes_aceites`, acrescentar a função pura `anfitriao_aceite(cabecalho_host: str | None, aceites: Sequence[str]) -> bool`:
   - `None`, vazio ou que não case com o padrão estrito → `False`. Padrão sobre o texto em minúsculas, `re.fullmatch`: nome `[^\s@/\\?#:\[\]]+` ou IPv6 entre parênteses retos `\[[0-9a-f:.]+\]`, seguido de porta facultativa `:[0-9]{1,5}`. Tira-se a porta e, no IPv6, os parênteses retos.
   - `True` só se o nome for **igual** (sem distinguir maiúsculas) a um dos `aceites`. Nenhum `*` tem significado: é um carácter como outro qualquer, por isso não casa com nada.
   - Não usar `urllib.parse.urlsplit` nem o `parse_host_header` do Starlette (privado): o `urlsplit` tira o utilizador de `x\@127.0.0.1` e devolveria `127.0.0.1`.
3. Em `criar_app`, depois do middleware da origem (l. 301), no lugar da l. 306:
   ```python
   aceites = anfitrioes_aceites(config)
   @app.middleware("http")
   async def recusar_anfitriao_desconhecido(request: Request, seguinte):
       if not anfitriao_aceite(request.headers.get("host"), aceites):
           return PlainTextResponse(MENSAGEM_ANFITRIAO_RECUSADO, status_code=400)
       return await seguinte(request)
   ```
   `MENSAGEM_ANFITRIAO_RECUSADO` (constante do módulo, texto exato, sem eco do `Host`): «Pedido recusado: o anfitrião (cabeçalho Host) não é um dos que esta aplicação aceita. Abra-a por 127.0.0.1, por localhost ou pelo anfitrião configurado em SNCAP_ANFITRIAO.» Atualizar o comentário das l. 303–305 (já não é o `TrustedHostMiddleware`). `PlainTextResponse` já vem de `starlette.responses` (importar se faltar).
4. O comportamento dos valores válidos não muda: `127.0.0.1`, `localhost` e o `SNCAP_ANFITRIAO` configurado, com ou sem porta e sem distinguir maiúsculas, continuam a passar; o 400 mantém-se; a ordem (anfitrião antes da origem) mantém-se. **Única diferença:** deixa de haver o redirecionamento 307 do Starlette de `x` para `www.x` quando o anfitrião configurado é `www.x`. Ninguém o pediu; fica registado aqui, sem dúvida a abrir.

### Verificação (E-194), em `tests/test_web_anfitriao.py`

- `_afirmar_recusa` (l. 33–35): em vez de `"Invalid host header" in r.text`, `r.status_code == 400`, `MENSAGEM_ANFITRIAO_RECUSADO in r.text`, `"Invalid host header" not in r.text` e `r.headers["content-type"]` começa por `text/plain`. Todos os testes existentes que a usam passam a provar a mensagem em português.
- `test_a_recusa_nao_mostra_dados_da_aplicacao`: GET `/` com `Host: exemplo.invalid`; o corpo não contém `<html`, o nome do utilizador (`autor_atual()`), `simulado` nem o `Host` enviado.
- `test_anfitriao_aceite` (parametrizado, função pura, `aceites=["127.0.0.1", "localhost"]`): verdadeiros `127.0.0.1`, `127.0.0.1:8000`, `LOCALHOST:8000`; falsos `None`, `""`, `evil.example`, `rebind.example.com`, `192.168.1.10`, `127.0.0.1.evil.example`, `localhost.invalid`, `127.0.0.1@evil.example`, `evil.example\@127.0.0.1`, `127.0.0.1:porta`, `127.0.0.1 evil.example`, `*`. Com `aceites=["::1"]`: verdadeiro `[::1]:8000`. Com `aceites=["posto-sncap.local"]`: verdadeiro `posto-sncap.local:8000`, falso `www.posto-sncap.local` e `outro-posto.local`.
- Os testes existentes `test_os_anfitrioes_locais_sao_aceites` e `test_o_anfitriao_configurado_e_aceite_e_outro_nao` têm de continuar a passar sem alteração (provam que os valores válidos de hoje não mudaram).

## 4. E-195: validar o `SNCAP_ANFITRIAO` na configuração

### Passo 4.1: `app/core/config.py`

Acrescentar, junto de `_modo_envio` (l. 108), a função `_anfitriao(texto: str) -> str`:
- se `*` está no texto → `ConfiguracaoInvalida`: «SNCAP_ANFITRIAO não pode conter '*' (recebido: {texto!r}): o anfitrião tem de ser um nome ou um endereço concreto, por exemplo 127.0.0.1 ou posto-sncap.local. Um '*' deixava a aplicação aberta a qualquer anfitrião (defesa contra a religação de DNS, P-52).»
- caso contrário devolve o texto tal como está.

Em `carregar_config`, na l. 296: `anfitriao=_anfitriao(obter("SNCAP_ANFITRIAO", "127.0.0.1"))`. Mais nada neste ficheiro. A omissão `127.0.0.1`, `localhost`, `0.0.0.0`, `::1`, nomes de posto e qualquer outro valor sem `*` continuam aceites, tal como hoje (os testes `test_omissoes`, `test_anfitriao_vazio_usa_omissao` e o do `.env` têm de continuar a passar). Não se valida mais nada (espaços no meio, vírgulas, porta): não foi pedido e o `uvicorn` já falha ao ligar nesses casos.

Defesa em profundidade: mesmo uma `Config` construída à mão com `anfitriao="*"` (como `replace(config, anfitriao=…)` nos testes, que não passa pela configuração) deixa de abrir a defesa, porque o passo 3.1 trata o `*` como carácter literal.

### Verificação (E-195)

- `tests/test_config.py`, `test_anfitriao_com_asterisco_e_recusado` (parametrizado: `*`, `*.exemplo.invalid`, `a*b`, `posto*`; por `_cfg(tmp_path, SNCAP_ANFITRIAO=valor)`): `pytest.raises(ConfiguracaoInvalida, match="SNCAP_ANFITRIAO não pode conter")`. Um caso pelo `.env` (`SNCAP_ANFITRIAO=*`, gravado em UTF-8) com o mesmo resultado.
- `tests/test_config.py`, `test_anfitriao_valido_continua_aceite` (parametrizado: `127.0.0.1`, `localhost`, `0.0.0.0`, `::1`, `posto-sncap.local`): `_cfg(...).anfitriao == valor`.
- `tests/test_web_anfitriao.py`, `test_asterisco_na_config_nao_abre_a_defesa` (a `Config` à mão, `replace(config_temporaria(tmp_path), anfitriao="*")`): GET `/` com `Host` `evil.example`, `rebind.example.com` e `192.168.1.10` → 400 com a mensagem em português; com `Host: 127.0.0.1` → 200. Repetir com `anfitriao="*.exemplo.invalid"` e `Host: a.exemplo.invalid` → 400, e com `anfitriao="a*b"` e `Host: axb` → 400 (sem `AssertionError`).
- Repetir, em `test_anfitrioes_aceites`, a asserção de `anfitrioes_aceites` que já existe (l. 38–43): a lista continua `["127.0.0.1", "localhost", "posto-sncap.local"]`.

## 5. Documentos (não é código)

- `CLAUDE.md`, «Arquitetura», parágrafo da religação de DNS: trocar «o `TrustedHostMiddleware` do Starlette … responde 400 («Invalid host header»)» por «um middleware próprio (`anfitriao_aceite`, `app/web/main.py`) … responde 400 em texto simples e em português (`MENSAGEM_ANFITRIAO_RECUSADO`, sem dados da aplicação, de propósito: quem a lê é a página religada)», e acrescentar que `SNCAP_ANFITRIAO` não aceita `*` (recusado ao arrancar). Quem mantém o `CLAUDE.md` é a sessão principal.
- `docs/DECISOES.md`: nota de decisão nova (o primeiro número livre a seguir à I-128 e aos que o trabalho do certificado ocupar; o criador confirma-o em `docs/DECISOES.md` antes de escrever): texto simples em vez de página HTML por causa dos dados que a página mostraria; igualdade exata sem padrões; perda do redirecionamento `www.`.
- `docs/ERROS.md`: a sessão principal atualiza a coluna do plano e fecha o E-194 e o E-195 só quando o `validador` os confirmar.

## 6. Verificação final

1. `pytest tests\test_web_anfitriao.py tests\test_config.py tests\test_web_origem.py tests\test_salvaguarda_rede.py`, depois o `pytest` completo (a contagem do último verde mais os testes novos; nenhum teste existente enfraquecido, só o `_afirmar_recusa`).
2. O `validador` repete a sonda com `evil.example`, `rebind.example.com` e `192.168.1.10` (config `*` à mão: 400 em português; `SNCAP_ANFITRIAO=*` pela configuração: recusado ao arrancar) e confere que `127.0.0.1`, `localhost` e o anfitrião configurado continuam a abrir.
3. Mutação, numa cópia no scratchpad (E-156): trocar a igualdade por `endswith` ou aceitar `*`; os testes do passo 3.1 e 4.1 têm de falhar.
4. `Grep` final de `Invalid host header` e `TrustedHost` em `app/` e `tests/`: sem resultados (restam só menções históricas em `docs/`).

## 7. Não incluído

Validar outros defeitos do `SNCAP_ANFITRIAO` (espaços, vírgulas, porta); suporte WebSocket; redirecionamento `www.`; configuração de uma lista de anfitriões (continua a ser um só valor, P-52).
