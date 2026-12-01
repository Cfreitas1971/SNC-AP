# E-064 — Plano de correção: sequências de escape inválidas em `tests/test_config.py`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-4). Gravidade indicada: menor.
> Executa: **criador** (`tests/test_config.py`, `tests/test_esqueleto.py`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`): aplicadas nesta data (secção 5).
> **Ordem:** antes do E-065 e do E-062, que acrescentam testes ao mesmo ficheiro.

## 1. Confirmação

**Confirmado.** `tests/test_config.py` l. 133, `test_env_ansi_com_acentos_recusado`:

```python
(tmp_path / ".env").write_bytes("SNCAP_PASTA_ENTRADA=C:\Temp\pasta_ção\n".encode("cp1252"))
```

`\T` e `\p` não são sequências de escape do Python. Ensaio do planeador (script no scratchpad, fora do projeto): `compile` de todos os 30 `.py` de `app/`, `tests/`, `scripts/` e `arrancar.py`, com os avisos registados: **1 aviso**, `tests\test_config.py 133 SyntaxWarning invalid escape sequence '\T'`; nenhum outro ficheiro. O Python 3.12 deixa a barra no texto (o teste passa hoje), mas o aviso só aparece quando o ficheiro é compilado sem `__pycache__`, e uma versão futura do Python fá-lo-á erro.

## 2. Causa

Cópia do plano: o `docs/planos/E-033_correcao.md` (passo 3, teste 2) escreve `"SNCAP_PASTA_ENTRADA=C:\\Temp\\pasta_ção\n"` (barras duplicadas); no código ficou com barras simples. Nada na suite apanha avisos de compilação: o `pytest` compila uma vez e guarda em `__pycache__`, e não está configurado para os tratar como erro.

**Outros sítios:** o ensaio acima percorreu todos os `.py` do projeto: só este.

## 3. Passos (criador)

**Passo 1 — `tests/test_config.py` l. 133.** Escrever as barras duplicadas, como no plano E-033:

```python
(tmp_path / ".env").write_bytes("SNCAP_PASTA_ENTRADA=C:\\Temp\\pasta_ção\n".encode("cp1252"))
```

Os bytes gravados ficam iguais aos de hoje (o Python 3.12 já guardava a barra); o teste continua a testar o mesmo.

**Passo 2 — `tests/test_esqueleto.py`**, teste novo `test_codigo_compila_sem_avisos`: para cada `.py` de `RAIZ/"app"`, `RAIZ/"tests"` (sem `tests/fixtures_reais`) e `RAIZ/"scripts"`, e para `RAIZ/"arrancar.py"`:

```python
with warnings.catch_warnings():
    warnings.simplefilter("error")
    compile(caminho.read_bytes(), str(caminho), "exec")
```

Juntar as falhas (`SyntaxError` levantado pelo aviso, com o caminho relativo e a linha) e verificar que a lista está vazia. Compila a partir dos bytes, por isso não depende do `__pycache__`.

Antes do passo 1, este teste falha e nomeia `tests\test_config.py`, linha 133; depois, passa.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_esqueleto.py tests\test_config.py
& .\.venv\Scripts\python.exe -B -W error::SyntaxWarning -c "import pathlib; compile(pathlib.Path('tests/test_config.py').read_bytes(), 'tests/test_config.py', 'exec')"
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa; o segundo comando termina sem erro. O validador confirma que o teste do passo 2 falha com o passo 1 desfeito.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`: T1.1, lista de testes do `tests/test_esqueleto.py` ("todos os `.py` … compilam sem nenhum aviso"); cabeça.
