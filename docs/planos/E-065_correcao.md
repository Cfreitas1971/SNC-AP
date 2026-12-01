# E-065 — Plano de correção: `.env` em UTF-16 sem BOM lido em silêncio, com as omissões

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-5). Gravidade indicada: menor.
> Executa: **criador** (`app/core/config.py`, `tests/test_config.py`, `docs/DECISOES.md`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`): aplicadas nesta data (secção 5).
> **Ordem:** depois do E-064 (mesmo ficheiro de teste) e do E-059 (mesma linha F1-D1 do `DECISOES.md`).

## 1. Confirmação

**Confirmado.** Ensaio do planeador (`.venv\Scripts\python.exe -B -I`, raiz temporária no scratchpad, fora do projeto), `.env` com `SNCAP_PORTA=9000` e `SNCAP_ANFITRIAO=0.0.0.0`:

| Codificação do `.env` | Resultado |
|---|---|
| UTF-16 com BOM (`encoding="utf-16"`) | `ConfiguracaoInvalida` (E-033) |
| UTF-16-LE sem BOM | aceite: porta 8000, anfitrião `127.0.0.1` (as omissões) |
| UTF-16-BE sem BOM | aceite, as omissões |
| UTF-32-LE sem BOM | aceite, as omissões |
| UTF-8 com um byte nulo no fim de um valor | `ConfiguracaoInvalida` pela porta ("tem de ser um número inteiro (recebido: '9000\x00')") |

Sem BOM, um texto ASCII em UTF-16 ou UTF-32 é UTF-8 válido (cada carácter vira o carácter mais bytes `00`). `ler_ficheiro_env` (`app/core/config.py`) descodifica sem erro, as chaves ficam com carateres nulos (`S\x00N\x00…`), nenhuma é reconhecida e valem as omissões, sem aviso. Neste caso as omissões são as seguras (`127.0.0.1`), mas a pessoa julga ter configurado o que escreveu.

## 2. Causa

Resíduo do E-033: o plano tratou a codificação só pelo erro de descodificação (`UnicodeDecodeError`), que apanha o UTF-16 com BOM (o `FF FE` não é UTF-8) e o ANSI com acentos, mas não as codificações de largura fixa sem BOM, que descodificam sem erro.

**Outros sítios:** `ler_ficheiro_env` é o único leitor de texto escrito por pessoas (os XML leem-se em bytes e o `lxml` trata a codificação; `scripts/copiar_fixtures_reais.py` lê bytes). As variáveis de ambiente do Windows não podem conter o carácter nulo.

## 3. Passos (criador)

**Passo 1 — `app/core/config.py`, `ler_ficheiro_env`.** Depois do `try`/`except` da leitura e antes do ciclo das linhas:

```python
if "\x00" in texto:
    # Um .env em UTF-16 ou UTF-32 sem BOM lê-se como UTF-8 sem erro, mas com bytes nulos (E-065).
    raise ConfiguracaoInvalida(
        f"O ficheiro {caminho} tem bytes nulos: parece gravado em UTF-16 ou UTF-32 sem BOM. "
        "Grave-o em UTF-8 (no PowerShell 5.1: Out-File -Encoding utf8)."
    )
```

A docstring passa a "Lê linhas `CHAVE=valor`; `#` comenta; sem aspas nem expansão; só UTF-8, com ou sem BOM."

**Passo 2 — `tests/test_config.py`**, na secção "E-033: codificação do .env e intervalo da porta" (a seguir a `test_env_utf8_com_bom_aceite`):

1. `test_env_sem_bom_com_bytes_nulos_recusado`, parametrizado com `"utf-16-le"`, `"utf-16-be"`, `"utf-32-le"`: `.env` com `"SNCAP_PORTA=9000\n".encode(codificacao)` → `pytest.raises(ConfiguracaoInvalida, match="UTF-8")`. Antes do passo 1 falha (aceite, porta 8000).
2. `test_env_utf8_com_byte_nulo_recusado`: `.env` com `b"SNCAP_ANFITRIAO=127.0.0.1\x00\n"` → `ConfiguracaoInvalida` com "UTF-8" na mensagem. Antes do passo 1 falha: a configuração é aceite com o anfitrião `'127.0.0.1\x00'` à letra (o `strip` não retira o carácter nulo, e só a porta e o intervalo se convertem em número).

**Passo 3 — `docs/DECISOES.md`, linha F1-D1.** Depois de "outra codificação dá `ConfiguracaoInvalida`", acrescentar ", tal como um `.env` com bytes nulos (UTF-16 ou UTF-32 sem BOM) (E-065)".

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_config.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa, incluindo os testes do E-033. O validador confirma que os testes do passo 2 falham com o passo 1 desfeito e repete o ensaio da secção 1: todas as linhas sem BOM passam a `ConfiguracaoInvalida`.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`: F1-D1 (bytes nulos, E-065); T1.2, teste 13; cabeça.
