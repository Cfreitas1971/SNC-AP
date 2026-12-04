# Plano de correção — E-166: a salvaguarda de rede aceita como locais nomes com espaços

> Planeador, 2026-12-04. Executa: `criador`, **depois do lote 1 da Fase 5**. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-166; `tests/conftest.py`, função `_anfitriao_local` e constante `_LOCAIS`; `tests/test_salvaguarda_rede.py`; `docs/planos/E-162_correcao.md` (secções 3.3, 5 e 6); `docs/DECISOES.md`, I-88 e I-90.
> Âmbito: só `tests/`. Nada muda em `app/`. O plano não cita números de linha: o lote 1 pode mexer no `tests/conftest.py`; localiza-se tudo pelo nome da função.

## 1. Confirmação

Confirmado pelo planeador em 2026-12-04, chamando só a função (sem rede), com o `tests/conftest.py` de hoje: `_anfitriao_local` devolve `True` para `"127.0.0.1 "`, `"127.0.0.1\t"`, `" localhost"`, `" ::1"`, `b"127.0.0.1 "` e `"LOCALHOST"`. Na mesma sonda, `ipaddress.ip_address("127.0.0.1 ")` e `ipaddress.ip_address(" ::1")` dão `ValueError`: sem o `strip`, estes textos não passam pela normalização de IP e não estão em `_LOCAIS`.

## 2. Causa

A função normaliza o texto (`.strip().lower()`) antes de comparar, e o resolvedor não faz essa normalização: `"127.0.0.1 "` não é um IP numérico para o `getaddrinfo` nem para o C de `connect`, que o trata como nome e pode perguntá-lo ao DNS. A salvaguarda está a declarar local um texto que o sistema não trata como local.

A mesma causa no `.lower()`: `"LOCALHOST"` passa por `"localhost"`. Não se verificou (nem se consegue verificar sem risco de tráfego) se o Windows responde a `"LOCALHOST"` sem consultar o DNS. Trata-se junto.

Não é a mesma causa: a normalização com `ipaddress` (I-88). Só aceita formas numéricas (por exemplo `0:0:0:0:0:0:0:1`), que o resolvedor também trata como numéricas; mantém-se.

## 3. Escolha: comparação exata (tirar `strip` e `lower`)

| Opção | Avaliação |
|---|---|
| **(a) Comparação exata**: o texto compara-se tal como chega (depois da descodificação de `bytes` e da normalização com `ipaddress`, que já recusa espaços) | Escolhida. Lista de permissão pura: só passa o que está escrito como em `_LOCAIS` ou um IP numérico que normaliza para lá. Retira código em vez de o acrescentar. Só pode recusar mais, nunca aceitar mais; se recusar algo que um teste usa, o teste falha alto (condição de paragem, secção 7) |
| (b) Manter o `strip` e recusar explicitamente qualquer espaço | Recusada. `strip` mais recusa de espaços dá o mesmo resultado que não fazer `strip` (o `str.strip()` só tira carateres para os quais `isspace()` é verdadeiro), com mais uma regra e uma lista de recusa a manter. Não trata o `lower` |

Nada em `app/`, `tests/` ou `scripts/` usa `localhost` noutra grafia nem com espaços (pesquisa de 2026-12-04; só o `tests/conftest.py` o escreve, em minúsculas).

## 4. Passos (criador)

1. **`tests/conftest.py`, função `_anfitriao_local`:** a linha que faz `str(anfitriao).strip().lower()` passa a `str(anfitriao)`. Nada mais muda na função (o ramo `None`, a descodificação de `bytes` e o `try` com `ipaddress` ficam). Um comentário de uma linha na função: comparação exata, sem `strip` nem `lower`, porque o resolvedor trata `"127.0.0.1 "` como nome (E-166). Ficheiro com os fins de linha que tem.
   *Verificação:* nenhuma ocorrência de `.strip()` nem de `.lower()` dentro de `_anfitriao_local`; `pytest tests\test_salvaguarda_rede.py` passa.
2. **`tests/test_salvaguarda_rede.py`:** os três testes da secção 5, no fim do ficheiro. A função importa-se com `from conftest import _anfitriao_local` (o ficheiro já importa de `conftest`). Ficheiro em LF.
   *Verificação:* secção 5, um a um.
3. **`docs/DECISOES.md`, I-88:** acrescentar no fim da coluna da justificação "Sem `strip` nem `lower`: comparação exata (E-166, `docs/planos/E-166_correcao.md`)", sem apagar texto.
   *Verificação:* o validador lê a linha.
4. `pytest` completo: o total anterior mais os novos, 0 falhados.

## 5. Testes novos (`tests/test_salvaguarda_rede.py`)

Nenhum faz tráfego, nem com a salvaguarda mutada: os dois primeiros só chamam a função; o terceiro só chama `sys.audit` e, depois de a pré-condição passar, um `getaddrinfo` com `AI_NUMERICHOST` (sem consulta mesmo que a salvaguarda falhe).

| # | Teste | Espera |
|---|---|---|
| T17 | `test_anfitriao_com_espacos_ou_outra_grafia_nao_e_local`, parametrizado: `"127.0.0.1 "`, `"127.0.0.1\t"`, `" localhost"`, `"localhost\n"`, `" ::1"`, `" 127.0.0.1"`, `b"127.0.0.1 "`, `"LOCALHOST"`, `"Localhost"` | `_anfitriao_local(x) is False` |
| T18 | `test_anfitriao_local_escrito_exatamente_continua_local`, parametrizado: `"127.0.0.1"`, `"::1"`, `"localhost"`, `b"127.0.0.1"`, `b"localhost"`, `"0:0:0:0:0:0:0:1"`, `None` | `_anfitriao_local(x) is True` (protege contra apertar de mais, incluindo a normalização numérica da I-88) |
| T19 | `test_resolucao_de_nome_com_espaco_falha_pela_salvaguarda` | (1) `sys.audit("socket.getaddrinfo", "127.0.0.1 ", 80, 0, 0, 0)` → `RuntimeError` com "salvaguarda de rede"; (2) `sys.audit("socket.gethostbyname", " localhost")` → idem; (3) `sys.audit("socket.connect", None, ("127.0.0.1\t", 80))` → idem; (4) só depois, `socket.getaddrinfo("127.0.0.1 ", 80, flags=socket.AI_NUMERICHOST)` → `RuntimeError` com a mensagem. Os passos 1 a 3 são `pytest.raises` simples: se o gancho não recusar, o teste falha ali e o passo 4 não corre |

Não se faz `connect` real para `"127.0.0.1 "`: o C resolveria o nome antes do evento de auditoria (`E-162_correcao.md`, secção 1), e com a salvaguarda mutada haveria consulta DNS. O passo (3) cobre o ramo do gancho sem essa chamada; o envolvimento de `socket.socket.connect` usa a mesma `_anfitriao_local`, já coberta por T17.

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais os novos, 0 falhados.
2. Mutações, **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, no `tests/conftest.py` da cópia, correndo só `tests\test_salvaguarda_rede.py`:

| Mutação em `_anfitriao_local` | Tem de falhar |
|---|---|
| repor `.strip()` | T17 (casos com espaço, tabulação, mudança de linha e ` `), T19 |
| repor `.lower()` | T17 (`"LOCALHOST"`, `"Localhost"`) |
| repor `.strip().lower()` (o código de antes) | T17 (todos os casos), T19 |
| tirar o `try` com `ipaddress` | T18 (`"0:0:0:0:0:0:0:1"`) |
| tirar a descodificação de `bytes` | T18 (`b"127.0.0.1"`, `b"localhost"`) |

   Todas sem tráfego para fora do PC: os testes novos não fazem chamadas reais com nomes (secção 5), e os da E-162 usam só `127.0.0.1`/`127.0.0.2` e nomes com `AI_NUMERICHOST` ou depois da pré-condição.
3. Leitura: `_anfitriao_local` sem `strip` nem `lower`; T19 não faz nenhuma chamada real antes de os três `sys.audit` recusarem; nenhum teste novo faz `connect`, `sendto` nem resolução real com um nome que não seja numérico ou com `AI_NUMERICHOST`.

## 7. Condições de paragem

- Depois do lote 1, `_anfitriao_local` já não existe com esse nome ou já não tem a linha com `.strip().lower()`: pára e relata o que encontrou, sem adaptar o plano por conta própria.
- Um teste que já passava deixa de passar por a salvaguarda recusar um anfitrião que ele usa: pára e relata o anfitrião e o caminho (não repor o `strip` nem o `lower`).
