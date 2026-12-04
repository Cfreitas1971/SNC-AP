# Plano de correção — E-162: a salvaguarda de rede dos testes não fecha todos os caminhos de saída

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-162; `tests/conftest.py` (l. 16–78, fixture `salvaguarda_de_rede`); `tests/test_salvaguarda_rede.py`; `docs/planos/F5_plano.md` §0.2, §5.1, §6 (lote 0), §8 (lote 2: cliente `httpx`, simulador por `MockTransport`), §10.2; `docs/PLANO.md` §4, DT-11 (l. 465); `docs/DECISOES.md` I-88 (l. 224); `CLAUDE.md`, restrição 1; stdlib do Python 3.12.10 do posto (`Lib\asyncio\windows_events.py` l. 530–536 e 576–605; `Lib\asyncio\proactor_events.py` l. 485–539); versões instaladas: `httpx` 0.29.0, `httpcore` 1.0.9, `anyio` 4.16.0, `starlette` 1.10.0, `pytest` 9.2.0.
> Âmbito: só a salvaguarda dos testes (`tests/`). Nada muda em `app/`.

## 1. Confirmação do erro

Confirmado pelo planeador em 2026-12-04, com duas sondas no scratchpad (fora do projeto), que só usam `127.0.0.1` e `127.0.0.2` (loopback) e endereços numéricos, com um gancho de auditoria (`sys.addaudithook`) que regista e recusa:

| Caminho | Resultado | O que se aprende |
|---|---|---|
| `asyncio.open_connection("127.0.0.2", p)` com o laço por omissão (`ProactorEventLoop`) | liga; nenhum evento `socket.connect` para `127.0.0.2` (só o do `socketpair` interno, para `127.0.0.1`) | o `ConnectEx` do `_overlapped` não passa por `socket.socket.connect` nem levanta evento de auditoria |
| `create_datagram_endpoint(remote_addr=…)`, `transport.sendto(…, addr)` e `loop.sock_sendto` no Proactor | passam; nenhum evento | o mesmo para `WSAConnect` e `WSASendTo` (`windows_events.py` l. 580, 534) |
| `_socket.socket().connect` e `connect_ex` | evento `socket.connect` | o gancho de auditoria apanha-os; um *monkeypatch* não, porque `_socket.socket` é um tipo imutável |
| `socket.socket().sendto` (UDP) | evento `socket.sendto` | idem |
| `gethostbyname`, `gethostbyname_ex` | evento `socket.gethostbyname` | idem |
| `gethostbyaddr`, `getnameinfo`, `getaddrinfo` | eventos `socket.gethostbyaddr`, `socket.getnameinfo`, `socket.getaddrinfo` | idem |

Ordem entre o evento e a leitura do argumento (segunda sonda; porta `99999`, família `999` e o endereço passivo `""`, que não saem do PC):

| Chamada | Primeiro | Consequência |
|---|---|---|
| `connect`, `connect_ex`, `sendto` com porta `99999` | `OverflowError` (leitura do endereço) | o C lê o endereço **antes** do evento: um nome de anfitrião nesse endereço é resolvido antes de o gancho o ver |
| `getaddrinfo("127.0.0.2", 80, 999)` | o gancho | evento antes da consulta |
| `getnameinfo(("127.0.0.2", 99999), 0)` | o gancho | evento antes da consulta |
| `gethostbyaddr("")` (o endereço passivo dá aqui `0.0.0.0` e `::`, o que faria falhar a leitura com "wildcard resolved to multiple address") | o gancho | evento antes da leitura e da consulta |

A recolha: a fixture é `scope="session", autouse=True` (l. 49–50); corre antes do primeiro teste, mas depois de o pytest importar os módulos de teste e o próprio `conftest.py` (l. 10–11 importam `app` antes de haver salvaguarda).

## 2. Causa

1. **No plano, não só no código.** O `F5_plano.md` §6 ("Criar") manda substituir exatamente `socket.socket.connect`, `connect_ex`, `socket.create_connection` e `socket.getaddrinfo` por uma fixture `autouse`. O criador fez isso (I-88). A lista não cumpre o próprio §0.2 ("faz falhar qualquer ligação ou resolução de nome"): é um erro do planeador.
2. **Mecanismo errado para o objetivo.** Substituir atributos Python só apanha quem passa por eles. Ficam de fora: (a) o que é C por baixo (`_socket.socket`, tipo imutável, e as funções `gethostby*`/`getnameinfo`, que o plano não listou); (b) o Proactor do `asyncio` no Windows, que liga e envia pelo `_overlapped` sem tocar em `socket.socket.connect`; (c) tudo o que corre antes de a fixture começar.
3. **A mesma causa noutros sítios.** (a) O teste 1 do `F5_plano.md` §6 usa `192.0.2.1:443` e `exemplo.invalid`: se a salvaguarda falhar, o teste manda um SYN para a rede ou uma consulta DNS para fora do PC; um teste de salvaguarda tem de falhar sem tráfego. (b) A DT-11 (`docs/PLANO.md` l. 465) e o §5.1 do `F5_plano.md` dizem "`autouse`", que fixa a forma errada. (c) A I-88 (`docs/DECISOES.md` l. 224) descreve a forma errada. Correções na secção 9.

## 3. Escolhas

### 3.1 Mecanismo: gancho de auditoria + três envolvimentos Python + o Proactor

| Peça | Cobre | Porquê esta e não outra |
|---|---|---|
| **Gancho de auditoria** (`sys.addaudithook`) com os eventos `socket.connect`, `socket.sendto`, `socket.getaddrinfo`, `socket.gethostbyname`, `socket.gethostbyaddr`, `socket.getnameinfo` | toda a chamada ao módulo C `_socket`, venha de onde vier: `_socket.socket` direto, referências guardadas antes da instalação (`from socket import getaddrinfo`), `gethostbyname_ex` (levanta `socket.gethostbyname`), UDP, `create_connection` (passa por `getaddrinfo` e `connect`) | é o único ponto comum a todos estes caminhos. Alternativas recusadas: substituir função a função (não chega ao `_socket.socket`, que é imutável); trocar `_socket.socket` no módulo (frágil: o `socket.socket` já herdou dele); `pytest-socket` (dependência nova, contra a regra 9 do `F5_plano.md` §0) |
| **Envolvimento Python** de `socket.socket.connect`, `connect_ex` e `sendto` | o nome de anfitrião num endereço de `socket.socket`, que o C resolve antes do evento (secção 1, porta `99999`) | sem isto, `s.connect(("nome", 443))` faria a consulta DNS antes de o gancho recusar a ligação. Já existe para `connect` e `connect_ex`; acrescenta-se `sendto` (o endereço é sempre o último argumento posicional) |
| **Envolvimento de `asyncio.windows_events.IocpProactor.connect` e `.sendto`** (só em `win32`) | `ConnectEx` (TCP), `WSAConnect` (UDP com `remote_addr`), `WSASendTo` (UDP `sendto` e `sock_sendto`) do laço por omissão no Windows, e com eles o `httpx.AsyncClient` e o `anyio` | são os dois únicos pontos Python antes do `_overlapped` (`windows_events.py` l. 530–536, 576–605), que não levanta eventos. Alternativa recusada: impor o `SelectorEventLoop` nos testes (muda o laço do `TestClient` e deixa o caminho aberto a quem crie um `ProactorEventLoop` explícito) |

Deixam de existir: a fixture `salvaguarda_de_rede`, o `pytest.MonkeyPatch.context()` e os envolvimentos de `socket.create_connection` e `socket.getaddrinfo` (o gancho cobre-os, com o evento antes da consulta, secção 1). Mantêm-se tal como estão `_LOCAIS`, `_anfitriao_local`, `_recusar` (a mensagem "salvaguarda de rede: …" e o `RuntimeError`) e `_verificar_endereco`.

Não se verificam (não são saída): `bind`, `listen`, `accept`, `recv*`, `send` num socket já ligado (a ligação já foi verificada), `gethostname`.

### 3.2 Quando atua: ao carregar o `tests/conftest.py`, antes de qualquer import de `app`

- A instalação é uma função `_instalar_salvaguarda_de_rede()` chamada **no corpo do módulo** `tests/conftest.py`, antes das linhas `from app.core.config import Config` e `from app.core.modelos import …`. O pytest carrega este `conftest.py` como *conftest inicial* (o `pytest.ini` tem `testpaths = tests`), antes de recolher e importar qualquer módulo de teste; corre também quando se pede um só teste.
- Não num hook `pytest_configure`: chega no mesmo momento ou depois e não acrescenta nada. Não numa fixture: é o que falhava.
- É permanente no processo (um gancho de auditoria não se retira) e é isso que se quer: nenhum teste pode precisar de rede real.
- Idempotente: marca `socket._salvaguarda_sncap = True` e não instala segunda vez (o módulo é o mesmo `conftest` que os testes importam com `from conftest import …`; a marca evita duplicar envolvimentos se um dia for carregado com outro nome).

### 3.3 O que o gancho verifica em cada evento

| Evento | Argumentos (verificados nas sondas) | Regra |
|---|---|---|
| `socket.connect`, `socket.sendto` | `(socket, endereço)` | `_verificar_endereco(args[1])` |
| `socket.getaddrinfo` | `(anfitrião, porta, família, tipo, protocolo)` | `_anfitriao_local(args[0])`, senão `_recusar` |
| `socket.gethostbyname`, `socket.gethostbyaddr` | `(nome_ou_ip,)` | `_anfitriao_local(args[0])`, senão `_recusar` |
| `socket.getnameinfo` | `(sockaddr,)` | `_verificar_endereco(args[0])` |
| qualquer outro | — | volta logo (primeira linha: `if not evento.startswith("socket."): return`) |

O gancho não pode chamar nada que levante eventos `socket.*` (não chama). `ipaddress.ip_address` não levanta eventos.

## 4. Passos (criador)

1. **`tests/conftest.py`:** acrescentar `import sys`; pôr o bloco da salvaguarda (helpers existentes, `_gancho_de_rede`, os envolvimentos da 3.1 e `_instalar_salvaguarda_de_rede()`, chamada logo a seguir) **antes** dos imports de `app`; apagar a fixture `salvaguarda_de_rede`. Os envolvimentos atribuem-se diretamente à classe (sem `MonkeyPatch`), guardando o original numa variável do fecho. O comentário do bloco diz o que cobre e remete para este plano e para a secção 8 (limites). Ficheiro com os fins de linha que tem.
   *Verificação:* `pytest tests\test_salvaguarda_rede.py` passa; nenhuma ocorrência de `salvaguarda_de_rede` nem de `MonkeyPatch` em `tests/conftest.py`.
2. **`tests/test_salvaguarda_rede.py`:** os testes da secção 5 (alterar os 3 primeiros, manter o 4.º, acrescentar os novos). Ficheiro em LF.
   *Verificação:* secção 5, um a um.
3. **`docs/DECISOES.md`:** a decisão de implementação com o próximo número livre (hoje I-90), "assumida, à espera de aprovação", que remete para este plano: gancho de auditoria mais os envolvimentos da 3.1, instalados ao carregar o `conftest.py`; e na I-88 uma nota "forma substituída pela I-90 (E-162)", sem apagar o texto.
   *Verificação:* o validador lê as duas linhas.
4. `pytest` completo: o número de testes anterior mais os novos, 0 falhados; registar a duração antes e depois (só para informação: o gancho é chamado em todos os eventos de auditoria do processo).

## 5. Testes (`tests/test_salvaguarda_rede.py`)

**Regra de desenho:** nenhum teste toca num endereço que não seja `127.0.0.1` ou `127.0.0.2`, nem resolve um nome sem antes provar que o gancho o recusa. Onde se espera recusa, há do outro lado um socket à escuta (ou um recetor UDP) em `127.0.0.2`: se a salvaguarda falhar, a ligação ou o datagrama ficam no PC e o teste falha por não ter havido `RuntimeError`. Fixtures locais ao ficheiro: `ouvinte` (TCP em `127.0.0.2`, porta 0, `listen`) e `recetor` (UDP em `127.0.0.2`, porta 0); depois da recusa, `accept()`/`recvfrom()` com `settimeout(0.2)` dão `TimeoutError` (nada chegou). Uma função `_tem_salvaguarda(exc)` procura a mensagem "salvaguarda de rede" na exceção, no `__cause__`, no `__context__` e nos `.exceptions` de um `ExceptionGroup` (o `anyio` agrupa as exceções das tentativas de ligação).

Os laços do `asyncio` parametrizam-se com `asyncio.Runner(loop_factory=…)`: `asyncio.SelectorEventLoop` e, só em `win32`, `asyncio.ProactorEventLoop`.

| # | Teste | Espera | Sem tráfego porque |
|---|---|---|---|
| T1 | `test_ligar_fora_da_lista_falha_pela_salvaguarda` (substitui `test_ligar_a_um_endereco_externo_…`) | `socket.socket().connect`, `connect_ex` e `socket.create_connection` para o `ouvinte` → `RuntimeError`; nada aceite | alvo `127.0.0.2` |
| T2 | `test_resolver_um_nome_fora_da_lista_falha_pela_salvaguarda` (altera o atual) | `socket.getaddrinfo("exemplo.invalid", 443, flags=socket.AI_NUMERICHOST)` → `RuntimeError` | com `AI_NUMERICHOST` não há consulta; sem salvaguarda dá `gaierror` local |
| T3 | `test_um_pedido_httpx_a_um_nome_externo_falha_pela_salvaguarda` (mantém o nome) | primeiro a pré-condição de T2 (falha o teste se não houver `RuntimeError`); depois `httpx.get("https://exemplo.invalid/", timeout=1)` → `RuntimeError` | a pré-condição impede a chamada real se o gancho não recusar o nome |
| T4 | `test_ligacao_a_127_0_0_1_passa` (sem mudança) | passa | — |
| T5 | `test_salvaguarda_ativa_na_recolha` | no corpo do módulo (corre na recolha, antes de qualquer fixture) guarda-se o resultado de `socket.getaddrinfo("127.0.0.2", 80)`; o teste, sem fixtures, afirma que foi `RuntimeError` com a mensagem | numérico |
| T6 | `test_socket_de_baixo_nivel_falha_pela_salvaguarda` | `_socket.socket(AF_INET, SOCK_STREAM)`: `connect` e `connect_ex` para o `ouvinte` → `RuntimeError`; nada aceite | alvo `127.0.0.2` |
| T7 | `test_o_endereco_e_verificado_antes_de_o_python_o_ler` | `socket.socket().connect(("127.0.0.2", 99999))`, `connect_ex` idem e `socket.socket(SOCK_DGRAM).sendto(b"x", ("127.0.0.2", 99999))` → `RuntimeError` (não `OverflowError`) | a porta inválida faz falhar a leitura no C antes de qualquer envio; prova, sem resolver nomes, que a verificação vem antes da leitura do endereço |
| T8 | `test_udp_fora_da_lista_falha_e_para_127_0_0_1_passa` | `sendto` para o `recetor` → `RuntimeError` e nada recebido; `sendto` para um recetor em `127.0.0.1` → o datagrama chega | alvo `127.0.0.2` |
| T9 | `test_resolucoes_fora_da_lista_falham` (parametrizado: `gethostbyname`, `gethostbyname_ex`, `gethostbyaddr`, `getnameinfo` com `NI_NUMERICHOST \| NI_NUMERICSERV`, `getaddrinfo`; tudo com `"127.0.0.2"`) | primeiro `sys.audit(<evento>, <args da tabela 3.3>)` → `RuntimeError` (pré-condição: o gancho recusa); depois a função real → `RuntimeError` (o Python levanta o evento) | numérico; a pré-condição impede a chamada real se o gancho não recusar (importa para `gethostbyaddr`, que faria uma consulta inversa) |
| T10 | `test_resolucoes_de_127_0_0_1_passam` | `gethostbyname("127.0.0.1") == "127.0.0.1"`; `getnameinfo(("127.0.0.1", 80), NI_NUMERICHOST \| NI_NUMERICSERV) == ("127.0.0.1", "80")`; `getaddrinfo("127.0.0.1", 80)` não vazio | numérico |
| T11 | `test_asyncio_tcp_fora_da_lista_falha` (por laço) | `asyncio.open_connection("127.0.0.2", <porta do ouvinte>)` → `RuntimeError`; nada aceite | alvo `127.0.0.2` |
| T12 | `test_asyncio_tcp_para_127_0_0_1_passa` (por laço) | `open_connection` para um ouvinte em `127.0.0.1` liga e fecha | — |
| T13 | `test_asyncio_udp_fora_da_lista_falha` (por laço) | `create_datagram_endpoint(asyncio.DatagramProtocol, remote_addr=<recetor>)` → `RuntimeError`; `loop.sock_sendto(<socket UDP não bloqueante em 127.0.0.1:0>, b"x", <recetor>)` → `RuntimeError`; nada recebido | alvo `127.0.0.2` |
| T14 | `test_httpx_assincrono_com_ip_fora_da_lista_falha` | `asyncio.run` de `httpx.AsyncClient(timeout=2).get(f"http://127.0.0.2:{porta}/")` (com o `ouvinte`) → exceção em que `_tem_salvaguarda` é verdadeiro | alvo `127.0.0.2`; se a salvaguarda falhar, o pedido fica no `ouvinte` e termina por tempo esgotado, sem a mensagem |
| T15 | `test_simulador_por_mocktransport_nao_e_afetado` | `httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, text="ok")), base_url="https://simulador.invalid").get("/")` → 200, `"ok"` (a forma do cliente do lote 2 no modo `simulado`, `F5_plano.md` §8) | o `MockTransport` não abre sockets nem resolve nomes |
| T16 | `test_testclient_com_lifespan_nao_e_afetado` | `with TestClient(criar_app(config_temporaria(tmp_path))) as c:` → `c.get("/").status_code == 200` (o portal do `anyio` corre um laço próprio, que no Windows é Proactor e usa o `socketpair` em `127.0.0.1`) | sem rede |

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais os novos, 0 falhados; duração antes e depois.
2. Mutações, **numa cópia do projeto no scratchpad** (`CLAUDE.md`, "Forma de trabalhar"; E-156), uma de cada vez, correndo só `tests\test_salvaguarda_rede.py`:

| Mutação em `tests/conftest.py` da cópia | Tem de falhar |
|---|---|
| tirar o `sys.addaudithook` | T2, T3, T5, T6, T9 |
| tirar um ramo do gancho de cada vez (`connect`/`sendto`; `getaddrinfo`; `gethostbyname`; `gethostbyaddr`; `getnameinfo`) | o teste desse ramo (T6; T2, T3, T5, T9; T9; T9; T9) |
| tirar o envolvimento de `socket.socket.connect`, `connect_ex` ou `sendto` | T7 (o caso desse método) |
| tirar o envolvimento de `IocpProactor.connect` | T11, T13 (Proactor) e T14 |
| tirar o envolvimento de `IocpProactor.sendto` | T13 (Proactor, `sock_sendto`) |
| pôr a instalação de volta numa fixture de sessão `autouse` | T5 |
| acrescentar `"127.0.0.2"` a `_LOCAIS` | T1, T5 a T9, T11, T13, T14 |

   Todas as mutações ficam sem tráfego para fora do PC pelo desenho da secção 5 (alvos `127.0.0.2`, nomes só com `AI_NUMERICHOST` ou depois da pré-condição).
3. Leitura: nenhum teste do ficheiro usa um endereço fora de `127.0.0.1`/`127.0.0.2` nem resolve um nome sem `AI_NUMERICHOST` ou sem a pré-condição; `tests/conftest.py` instala a salvaguarda antes de importar `app`.
4. O `F5_plano.md` §10.2 (`httpx.get("https://exemplo.invalid")` numa cópia falha pela salvaguarda) continua válido.

## 7. O `TestClient` e o simulador previsto

- O `TestClient` usa um transporte em processo (sem sockets) e, com `with`, um portal do `anyio` com laço próprio, cujo `socketpair` liga a `127.0.0.1` (permitido). T16 e os testes de `tests/test_web*.py` provam que continua a funcionar.
- O simulador do lote 2 é uma função para `httpx.MockTransport`, com URL `.invalid` (`F5_plano.md` §8): não abre sockets nem resolve nomes. T15 prova-o na forma que o lote 2 vai usar.
- `tests/test_xsd_trabalho.py` (servidor `HTTPServer` em `127.0.0.1`, que chama `getfqdn` → `gethostbyaddr("127.0.0.1")`) e `tests/test_esqueleto.py::test_pytest_corre_fora_da_raiz` (outro pytest num subprocesso, que carrega o mesmo `conftest.py` e por isso tem a mesma salvaguarda) continuam a passar.

## 8. Limites declarados

1. **`_socket.socket` com um nome no endereço.** O C resolve o nome antes do evento (secção 1). A ligação é recusada, mas pode sair uma consulta DNS. Cobrir isto obrigaria a substituir o `_socket.socket`, que é imutável. Nem `app/` nem as bibliotecas em uso (`httpx`, `httpcore`, `anyio`, `asyncio`) usam `_socket.socket` diretamente com nomes.
2. **Código nativo com rede própria.** O `libxml2` do `lxml` (pedidos HTTP/FTP de `xs:include` e DTD), chamadas `ctypes` ao `ws2_32` ou ao WinHTTP e outras extensões em C não levantam eventos nem passam por Python. Para o `lxml` já existe a defesa da aplicação (E-032, teste (m) com servidor em `127.0.0.1`); `app/` só usa `ctypes` para o `CredReadW` (F5-T2); o `F5_plano.md` §0.4 tem o teste estático do TLS.
3. **Processos filhos.** O gancho fica no processo do pytest. O único filho de hoje é outro pytest, que carrega o mesmo `conftest.py`. Outros filhos (PowerShell, `curl`) não ficam cobertos; nenhum teste os lança.
4. **Antes do `conftest.py`.** O arranque do pytest e os plugins carregados por ponto de entrada ou `-p` correm antes da instalação. Nenhum código do projeto corre aí.
5. **Ordem em `gethostbyname` e `gethostbyname_ex`.** Que o evento vem antes da consulta está verificado para `getaddrinfo`, `getnameinfo` e `gethostbyaddr` (secção 1), não para estes dois: sem tráfego não se consegue provocar uma falha local que distinga. Assume-se pela PEP 578 e pela analogia com o `gethostbyaddr`. Os testes usam `127.0.0.2` numérico com pré-condição, por isso não geram tráfego em nenhum caso.
6. **Dependência de nomes internos do `asyncio` 3.12** (`IocpProactor.connect`, `IocpProactor.sendto`). Se uma versão do Python os mudar, T11, T13 e T14 falham, no PC, em vez de passarem em silêncio. Os *named pipes* (`connect_pipe`, que podem apontar para `\\servidor\pipe\…`) e os caminhos UNC do sistema de ficheiros (o próprio projeto está numa partilha de rede) ficam fora da DT-11, que é sobre sockets e HTTP.
7. **Consulta inversa dos endereços permitidos.** `gethostbyaddr("127.0.0.1")` (o `getfqdn` do `HTTPServer` de `tests/test_xsd_trabalho.py`) passa, como hoje. Não se verificou na rede se o Windows responde sem perguntar ao servidor DNS.
8. **`sendmsg`** não existe no Windows (`hasattr(socket.socket, "sendmsg")` é `False` no Python do posto). Fica de fora.
9. **Rede de segurança contra enganos, não contra código que a contorne de propósito** (por exemplo, por `ctypes`). E não se desliga dentro do processo do pytest, de propósito.

## 9. Correções a outros documentos (por aplicar; fora deste passo)

Este passo só escreve este plano e a coluna do plano na linha do E-162. Ficam por aplicar, quando a sessão principal o indicar:

- `docs/planos/F5_plano.md` (planeador): §5.1, a linha do `tests/conftest.py` passa a "salvaguarda de rede instalada ao carregar o `conftest.py` (lote 0; E-162)"; §6 "Criar", a primeira frase passa a remeter para este plano em vez de listar as quatro funções; §6, teste 1, alvo `127.0.0.2` com socket à escuta em vez de `192.0.2.1:443`, e `getaddrinfo` com `AI_NUMERICHOST`.
- `docs/PLANO.md` §4, DT-11 (planeador ou sessão principal): "Os testes têm uma salvaguarda, instalada ao carregar o `tests/conftest.py`, que falha qualquer ligação, envio UDP ou resolução de nome fora de `127.0.0.1`, `::1` e `localhost`", com nota do E-162.
- `docs/DECISOES.md`: a I-88 e a I-90, pelo criador, no passo 3.

## 10. Condições de paragem

- Um teste que já existia deixa de passar por causa da salvaguarda (fora dos três que este plano altera): pára e relata, com o caminho de rede que o teste usa.
- Um caminho da secção 5 que não se consiga testar sem tráfego para fora do PC: pára e relata, sem correr o teste.
- O `bind` a `127.0.0.2` falha no posto: pára e relata (não trocar por um endereço externo).
