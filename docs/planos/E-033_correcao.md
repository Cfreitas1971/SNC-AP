# E-033 — Plano de correção: `.env` noutra codificação e porta fora do intervalo

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E5). Gravidade indicada: menor.
> Executa: **criador** (`app/core/config.py`, `tests/test_config.py`). Verifica: validador.
> Aplicar depois do E-030 e antes do E-031 (mesmo ficheiro).

## 1. Confirmação

**Confirmado.** Ensaio do planeador em 2026-11-29: `carregar_config` com `raiz` numa pasta temporária, corrido de fora do projeto.

| Entrada | Resultado atual |
|---|---|
| `.env` gravado em UTF-16 (o que o `>` do PowerShell 5.1 faz) | `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0` (não tratado) |
| `.env` gravado em ANSI (cp1252, o que o `Set-Content` do PowerShell 5.1 faz) com um carácter acentuado | `UnicodeDecodeError … byte 0xe7 …` (não tratado); caso não relatado pelo validador, com a mesma causa |
| `SNCAP_PORTA=70000` | aceite (`porta == 70000`) |
| `SNCAP_PORTA=65535` | aceite |
| `SNCAP_PORTA=0` | `ConfiguracaoInvalida` (mínimo 1) |

Com a porta 70000, o arranque só falha no `bind` do `uvicorn`, com uma mensagem técnica em inglês.

## 2. Causa

- `ler_ficheiro_env` (`app/core/config.py` l. 42) lê com `encoding="utf-8-sig"` e não trata o erro de descodificação. A F1-D1 (`docs/planos/F1_plano.md` l. 73) define o formato das linhas, mas não diz em que codificação está o ficheiro nem o que fazer se não estiver.
- `_inteiro` (l. 53–60) só tem mínimo. A T1.2 (l. 220) não dá o intervalo da porta.
- Erro do plano nos dois casos; o código seguiu o plano.

Outros sítios:

| Onde | Situação | Ação |
|---|---|---|
| Outros leitores de ficheiros de texto escritos por pessoas | Não há: o `.env` é o único. Os XML leem-se em bytes e o `lxml` trata a codificação; `scripts/copiar_fixtures_reais.py` lê bytes | Nenhuma |
| `SNCAP_INTERVALO_LEITURA_S` (também por `_inteiro`) | Só tem mínimo (0). Não há um máximo nas fontes nem no plano, e o erro não o aponta | Nenhuma |
| `arrancar.py` (lote B) | Uma `ConfiguracaoInvalida` sai como exceção não tratada: a mensagem em português aparece na última linha do traceback | Nenhuma neste erro (o arranque já mostra a mensagem) |

## 3. Passos

**Passo 1 — `ler_ficheiro_env`.** Envolver a leitura:

```python
try:
    texto = caminho.read_text(encoding="utf-8-sig")
except UnicodeDecodeError as exc:
    raise ConfiguracaoInvalida(
        f"O ficheiro {caminho} não está em UTF-8. Grave-o em UTF-8 "
        "(no PowerShell 5.1: Out-File -Encoding utf8; o '>' grava em UTF-16)."
    ) from exc
```

e iterar sobre `texto.splitlines()`. Continua a aceitar UTF-8 com e sem BOM (o `Out-File -Encoding utf8` do PowerShell 5.1 escreve com BOM). Não se tenta adivinhar outra codificação: só UTF-8, como hoje, e com uma mensagem clara.

**Passo 2 — `_inteiro`.** Acrescentar o parâmetro `maximo: int | None = None`. Se `maximo` não for `None` e `valor > maximo`, levantar `ConfiguracaoInvalida(f"{nome} tem de ser no máximo {maximo} (recebido: {valor}).")`. Na chamada da porta (l. 125): `_inteiro("SNCAP_PORTA", …, 1, 65535)`. O intervalo fica sem máximo.

**Passo 3 — `tests/test_config.py`.** Testes novos:

1. `test_env_utf16_recusado`: `.env` escrito com `encoding="utf-16"` (`SNCAP_PORTA=9000`) → `ConfiguracaoInvalida` cuja mensagem contém `UTF-8`.
2. `test_env_ansi_com_acentos_recusado`: `.env` com os bytes de `"SNCAP_PASTA_ENTRADA=C:\\Temp\\pasta_ção\n".encode("cp1252")` → `ConfiguracaoInvalida`.
3. `test_env_utf8_com_bom_aceite`: `.env` escrito com `encoding="utf-8-sig"` (`SNCAP_PORTA=9000`) → `porta == 9000`.
4. `test_porta_fora_do_intervalo`: `SNCAP_PORTA="70000"` e `"65536"` → `ConfiguracaoInvalida`; `"65535"` → 65535; `"0"` → `ConfiguracaoInvalida` (como hoje).

Antes da correção, os testes 1 e 2 falham com `UnicodeDecodeError` e o 4 falha nos casos 70000 e 65536; o 3 já passa e fica como guarda contra uma regressão.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_config.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: todos passam.

## 5. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`:

- F1-D1 (l. 73), coluna "Decisão": a seguir a "sem aspas nem expansão)", acrescentar "; o `.env` está em UTF-8, com ou sem BOM, e outra codificação dá `ConfiguracaoInvalida` (E-033)".
- T1.2, tabela de variáveis, linha `SNCAP_PORTA` (l. 220), coluna "Notas": "1 a 65535 (E-033)".
- T1.2, lista de testes (l. 229–239), acrescentar: "13. `.env` em UTF-16 ou em ANSI com acentos → `ConfiguracaoInvalida`; UTF-8 com BOM aceite; `SNCAP_PORTA` 70000 → `ConfiguracaoInvalida` (E-033)".
