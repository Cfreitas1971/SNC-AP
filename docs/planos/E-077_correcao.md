# E-077 — Plano de correção: docstring de `tests/construtores.py` aponta para um ficheiro de teste que não existe

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 2, lote 1, erro 2). Gravidade: menor.
> Executa: `criador` (o ficheiro é de `tests/`). Verifica: `validador`.

## 1. Confirmação

**Confirmado.** `tests/construtores.py`, docstring do módulo, l. 6–7:

```
Os nomes dos elementos escrevem-se aqui por extenso (de propósito, sem importar `nt2017.py`) e conferem-se
contra o XSD em `tests/test_construtores.py`.
```

- `tests/test_construtores.py` não existe (lista de `tests/test_*.py` em 2026-11-29: `test_perfis`, `test_modelos`, `test_nomenclatura`, `test_esqueleto`, `test_config`, `test_rececao`, `test_xsd_trabalho`, `test_tabelas`, `test_catalogo_nt2017`, `test_validacao_xsd`, `test_regras_lote1`, `test_regras_vg`, `test_cobertura_regras`, `test_motor`, `test_web`, `test_reais_fase2`).
- A conferência existe em `tests/test_regras_lote1.py`, l. 291, `test_construtores_usam_so_campos_do_xsd`: para cada tipo de `REGRAS_POR_TIPO`, valida o XML do construtor e exige que não haja ocorrências do nível 2 (XSD).

## 2. Causa

Texto do criador escrito antes de decidir onde ficava o teste. O plano não é a causa: o F2_plano, 6.6, pede o teste ("cada construtor, com os valores por omissão, valida sem ocorrências nos níveis 1 e 2") sem fixar o ficheiro, e nunca cita `tests/test_construtores.py`.

**Mesma causa noutros sítios.** Procura de `test_\w+\.py` em `app/`, `tests/` e `scripts/` (`.py`, `.yaml`, `.md`, `.html`), 2026-11-29: as outras referências (`app/validacao/regras/nt2017.py` l. 4: `test_regras_lote1.py`, `test_cobertura_regras.py`; `tests/test_esqueleto.py` l. 56: `test_config.py`) apontam para ficheiros que existem. Só esta está errada.

## 3. Correção (criador)

Em `tests/construtores.py`, docstring do módulo, substituir a referência `tests/test_construtores.py` por `tests/test_regras_lote1.py` (`test_construtores_usam_so_campos_do_xsd`). Texto proposto para as l. 6–7:

```
Os nomes dos elementos escrevem-se aqui por extenso (de propósito, sem importar `nt2017.py`) e conferem-se
contra o XSD em `tests/test_regras_lote1.py` (`test_construtores_usam_so_campos_do_xsd`).
```

Mais nada muda: nem código, nem testes, nem o nome do teste. Se, ao aplicar, o criador tiver mudado o teste de sítio (correções E-074 a E-076 em curso), a referência aponta para onde o teste estiver, com o ficheiro e o nome da função.

## 4. Verificação

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
(Select-String -LiteralPath tests\construtores.py -SimpleMatch -Pattern 'tests/test_construtores.py').Count        # 0
(Select-String -LiteralPath tests\construtores.py -SimpleMatch -Pattern 'test_construtores_usam_so_campos_do_xsd').Count   # 1
Test-Path tests\test_construtores.py                                                                                 # False
(Select-String -LiteralPath tests\test_regras_lote1.py -Pattern '^def test_construtores_usam_so_campos_do_xsd\(').Count   # 1
& .\.venv\Scripts\python.exe -m pytest "tests\test_regras_lote1.py::test_construtores_usam_so_campos_do_xsd" -q      # 1 passed
```

E, para a mesma causa: cada `test_*.py` citado em `app/`, `tests/` e `scripts/` existe em `tests/`:

```powershell
Get-ChildItem -Recurse -File -Include *.py,*.yaml,*.md,*.html app,tests,scripts | Select-String -Pattern 'test_\w+\.py' -AllMatches | ForEach-Object { $_.Matches.Value } | Sort-Object -Unique | Where-Object { -not (Test-Path ("tests\" + $_)) }   # nada
```

O `pytest` completo continua com o mesmo número de testes e sem falhas (a alteração é só de texto).
