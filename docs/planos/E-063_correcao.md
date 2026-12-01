# E-063 — Plano de correção: identificador de ficheiro fora do intervalo dá 500 em vez de 404

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-3). Gravidade indicada: menor.
> Executa: **criador** (`app/web/main.py`, `tests/test_web.py`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`): aplicadas nesta data (secção 5).

## 1. Confirmação

**Confirmado.** Ensaio do planeador (`.venv\Scripts\python.exe -B -I`, `TestClient` com `raise_server_exceptions=False`, base e pastas no scratchpad, fora do projeto):

| Pedido | Resposta |
|---|---|
| `/ficheiros/99999999999999999999999999` | 500 "Erro interno" |
| `/ficheiros/9223372036854775808` (2^63) | 500 |
| `/ficheiros/-9223372036854775809` (−2^63 − 1) | 500 |
| `/ficheiros/9223372036854775807` (2^63 − 1) | 404 |
| `/ficheiros/0`, `/ficheiros/-1`, `/ficheiros/99999` | 404 |
| `/ficheiros/1?versao=99999999999999999999999999` | 404 (o `versao` compara-se em Python, não vai à base) |

Causa imediata: na rota `relatorio` (`app/web/main.py`), `ficheiro_id: int` aceita qualquer inteiro do Python, e `sessao.get(Ficheiro, ficheiro_id)` passa-o ao `sqlite3`, que recusa inteiros fora de 64 bits com `OverflowError`; o tratador de `Exception` (E-049) dá a página 500.

## 2. Causa

A rota confia que um `int` válido para o FastAPI é um valor que a base aceita. Não é: o SQLite guarda inteiros de 64 bits e, no modelo, `Ficheiro.id` é `Integer`, que em PostgreSQL (MEGA_PROMPT §7.1: modelo compatível com PostgreSQL) é de 32 bits — lá, um `id` acima de 2 147 483 647 daria outro erro da base (também 500).

**Outros sítios (procura feita):** as rotas da aplicação, percorridas em `app.routes`: `GET /`, `POST /ler-entrada`, `GET /ficheiros/{ficheiro_id}` e `/static`. Só a última tem parâmetros inteiros: `ficheiro_id` (vai à base: é este erro) e `versao` (só se compara em Python com `Versao.numero`: dá 404, como deve). Na configuração, `SNCAP_PORTA` tem intervalo (E-033) e `SNCAP_INTERVALO_LEITURA_S` sem máximo não falha (`asyncio.sleep` de 10^20 segundos aceite; ensaio do planeador).

## 3. Passos (criador)

**Passo 1 — `app/web/main.py`.**

1. Constante de módulo:
   ```python
   # Maior valor de uma coluna Integer em PostgreSQL (no SQLite vai até 2**63 - 1): um id fora de
   # 1..ID_MAXIMO não existe e não chega à base (E-063).
   ID_MAXIMO = 2**31 - 1
   ```
2. Rota `relatorio`: antes do `with fabrica() as sessao:`, se `not 1 <= ficheiro_id <= ID_MAXIMO`, devolver a mesma página 404 que já se dá a um ficheiro que não existe: `pagina(request, "relatorio.html", {"ficheiro": None, "mensagem": f"Não existe o ficheiro {ficheiro_id}."}, 404)`.

Não se usa `Path(ge=…, le=…)` do FastAPI: daria 422 ("pedido inválido"), e o identificador está bem formado, só não existe. O parâmetro `versao` não muda.

**Passo 2 — `tests/test_web.py`**, a seguir a `test_404_em_portugues`:

`test_id_fora_do_intervalo_da_404(tmp_path)` (parametrizado com `"0"`, `"-1"`, `"2147483648"`, `"9223372036854775808"`, `"-9223372036854775809"`, `"99999999999999999999999999"`): `config = config_temporaria(tmp_path)` (pastas e base temporárias, `intervalo_leitura_s=0`) e `with TestClient(criar_app(config), raise_server_exceptions=False) as cliente:` (sem o `raise_server_exceptions=False`, o `OverflowError` sairia no próprio teste, como na fixture `app_e_cliente`); `GET /ficheiros/<id>` → 404, "Não existe o ficheiro" e "Envio: simulado" no texto, "Erro interno" não.

Antes do passo 1 falham os casos `9223372036854775808`, `-9223372036854775809` e `99999999999999999999999999` (500); `2147483648`, `0` e `-1` já dão 404 com SQLite e ficam como guarda do limite portável.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_web.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa. O validador confirma que os três casos acima falham com o passo 1 desfeito e repete o ensaio da secção 1 (nenhum 500).

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`: T1.9, linha `GET /ficheiros/{id}` (404 para um `id` fora de 1 a 2 147 483 647, sem ir à base) e teste 2; cabeça. Não há decisão nova para o `DECISOES.md`: o 404 é o que a T1.9 já pedia; o limite fica no comentário da constante e no plano.
