# E-035 — Plano de correção: o `pytest` só encontra o pacote `app` com `python -m` na raiz

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E7). Gravidade indicada: menor.
> Executa: **criador** (`pytest.ini`, `tests/test_esqueleto.py`). Verifica: validador.

## 1. Confirmação

**Confirmado, e também na raiz.** Ensaios do planeador em 2026-11-29 (`pytest` 9.2.0; `-p no:cacheprovider` e `PYTHONDONTWRITEBYTECODE=1`, para não escrever no projeto):

| Comando | Diretório corrente | Resultado |
|---|---|---|
| `& C:\Dev\EDIA\SNC-AP_Report\.venv\Scripts\python.exe -B -m pytest C:\Dev\EDIA\SNC-AP_Report\tests\test_config.py` | scratchpad (fora do projeto) | `ImportError while loading conftest … ModuleNotFoundError: No module named 'app'`, `EXIT=4` |
| idem com `-o pythonpath=.` | scratchpad | `10 passed`, `EXIT=0` |
| `& .\.venv\Scripts\pytest.exe tests\test_config.py` | **raiz do projeto** | `ModuleNotFoundError: No module named 'app'`, `EXIT=4` |
| idem com `-o pythonpath=.` | raiz | `10 passed`, `EXIT=0` |

Ou seja, a suite só corre com `python -m pytest` **e** com a raiz como diretório corrente. O executável `pytest.exe` do `.venv` falha mesmo na raiz.

## 2. Causa

- O `python -m` põe o diretório corrente no `sys.path`. O `pytest` só acrescenta a pasta do `conftest.py` (`tests/`), porque `tests/` não tem `__init__.py` (modo de importação `prepend`). A raiz, onde está `app/`, só entra no `sys.path` por acaso: quando é o diretório corrente e se usa `-m`.
- **Erro do plano:** o `pytest.ini` da T1.1 (`docs/planos/F1_plano.md` l. 146–151) não tem `pythonpath`. O criador copiou-o tal como estava.

Outros sítios com a mesma causa:

| Onde | Situação | Ação |
|---|---|---|
| `tests/test_web.py` l. 110 (lote B): `sys.path.insert(0, str(RAIZ))` antes de `import arrancar` | Contorna a mesma causa para importar o `arrancar.py` da raiz. Com o passo 1 fica redundante, mas é inofensivo | Nenhuma (fora do mínimo) |
| `tests/test_xsd_trabalho.py` l. 14 e `tests/test_esqueleto.py` l. 6: `from conftest import RAIZ` | Funciona porque o `pytest` põe `tests/` no `sys.path`; o passo 1 não muda isso | Nenhuma |
| `arrancar.py` | O Python põe a pasta do script no `sys.path`; funciona de qualquer diretório (F1-D7) | Nenhuma |
| `scripts/gerar_xsd_trabalho.py` l. 21–23 | Acrescenta a `RAIZ` ao `sys.path`; funciona de qualquer diretório | Nenhuma |
| `scripts/copiar_fixtures_reais.py` | Não importa `app`; o `git check-ignore` corre com `cwd=RAIZ` (l. 28–29) | Nenhuma |

## 3. Passos

**Passo 1 — `pytest.ini`.** Acrescentar a linha `pythonpath = .`:

```
[pytest]
testpaths = tests
pythonpath = .
addopts = -rs
```

O `pythonpath` do `pytest.ini` conta a partir da pasta do `pytest.ini` (a raiz), não do diretório corrente.

**Passo 2 — `tests/test_esqueleto.py`.** Teste novo `test_pytest_corre_fora_da_raiz(tmp_path)`:

```python
resultado = subprocess.run(
    [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
     str(RAIZ / "tests" / "test_config.py") + "::test_raiz_do_modulo_contem_app"],
    cwd=tmp_path, capture_output=True, text=True, timeout=120,
)
assert resultado.returncode == 0, resultado.stdout + resultado.stderr
```

Corre um só teste, rápido e sem ficheiros reais, num `pytest` filho com o diretório corrente numa pasta temporária. Não há recursão: o filho só corre `test_config.py`. Antes do passo 1 falha (código 4, `No module named 'app'`); depois passa.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_esqueleto.py
& .\.venv\Scripts\python.exe -m pytest
```

E, fora da raiz (o validador corre a partir do scratchpad):

```
& C:\Dev\EDIA\SNC-AP_Report\.venv\Scripts\python.exe -m pytest C:\Dev\EDIA\SNC-AP_Report\tests -q
& C:\Dev\EDIA\SNC-AP_Report\.venv\Scripts\pytest.exe C:\Dev\EDIA\SNC-AP_Report\tests -q
```

Esperado: tudo passa nos quatro comandos. Fora da raiz, o `rootdir` continua a ser a raiz do projeto, por causa do `pytest.ini`, e a cache vai para `<raiz>\.pytest_cache`, que está no `.gitignore`.

## 5. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`, T1.1, bloco do `pytest.ini` (l. 146–151): acrescentar a linha `pythonpath = .` a seguir a `testpaths = tests`. Na nota da l. 152, acrescentar: "`pythonpath = .` põe a raiz no caminho de importação, para o `pytest` correr a partir de qualquer diretório e também pelo `pytest.exe` (E-035)." Nos testes da T1.1 (l. 155), acrescentar: "um `pytest` filho, com o diretório corrente fora da raiz, corre um teste de `test_config.py` sem erro de importação".

Nenhuma alteração ao `docs/PLANO.md`.
