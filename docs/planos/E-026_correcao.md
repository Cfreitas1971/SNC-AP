# E-026 — Plano de correção: ficheiro `scratch_ignore.txt` na raiz do projeto

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo gestor (o próprio). Gravidade: menor.
> Executa: **criador** (o gestor não tem ferramenta para apagar ficheiros; o planeador não apaga ficheiros fora dos seus documentos). Verifica: validador. Tem de estar feito **antes do primeiro commit** (`docs/planos/F1_plano.md`, secção 7).

## 1. Confirmação

**Confirmado** (planeador, só leitura, 2026-11-29):

| Verificação | Resultado |
|---|---|
| `Get-Item C:\Dev\EDIA\SNC-AP_Report\scratch_ignore.txt` | existe; 1 byte; criado e modificado em 29/11/2026 11:21:03 |
| Conteúdo | `x` |
| `git status --porcelain --untracked-files=normal` | `?? scratch_ignore.txt` (não ignorado: entraria no primeiro commit) |
| `git log` | o ramo `master` ainda não tem commits |

Não faz parte de nenhum entregável: não aparece na estrutura do `F1_plano.md` (secção 4) nem no MEGA_PROMPT §7.2. Nenhum documento o cita além do `ERROS.md` e deste plano.

## 2. Causa

Criação por engano pelo gestor, fora do fluxo das tarefas (o nome sugere um teste de `git check-ignore`; o `.gitignore` foi criado um minuto depois, às 11:22:17). Não há regra que impeça um ficheiro solto na raiz de entrar no primeiro commit: o `F1_plano.md` (secção 9, ponto 3) manda procurar valores reais no que o `git status` mostra, mas não manda conferir a lista de entradas da raiz.

Outros sítios (listagem da raiz com `Get-ChildItem -Force`, 2026-11-29): nenhum outro ficheiro solto. Entradas da raiz: `.claude\`, `.git\`, `.pytest_cache\` (ignorada), `.venv\` (ignorada), `app\`, `dados\`, `docs\`, `scripts\`, `tests\`, `.gitattributes`, `.gitignore`, `CLAUDE.md`, `MEGA_PROMPT.md`, `pytest.ini`, `requirements.txt` e `scratch_ignore.txt`.

**Fora do âmbito deste erro, relatado ao gestor:** `.claude\` aparece no `git status` como não ignorada. Hoje tem `settings.json` e `agents\*.md` (sem `settings.local.json`). Nenhum plano diz se entra no git; se um dia aparecer `.claude\settings.local.json`, entraria no commit. Decisão do gestor com a pessoa; este plano não a toma.

## 3. Passos (criador)

1. Confirmar que é o mesmo ficheiro (se alguma condição falhar, parar e relatar ao gestor sem apagar):
   ```
   $f = Get-Item -LiteralPath "C:\Dev\EDIA\SNC-AP_Report\scratch_ignore.txt"; $f.Length; [IO.File]::ReadAllText($f.FullName)
   ```
   Esperado: `1` e `x`.
2. Apagar só esse ficheiro:
   ```
   Remove-Item -LiteralPath "C:\Dev\EDIA\SNC-AP_Report\scratch_ignore.txt" -Confirm:$false
   ```
3. Não acrescentar `scratch_ignore.txt` ao `.gitignore` (o ficheiro deixa de existir; uma regra para ele seria configuração sem uso).

## 4. Verificação (validador)

1. `Test-Path -LiteralPath "C:\Dev\EDIA\SNC-AP_Report\scratch_ignore.txt"` devolve `False`.
2. `git -C C:\Dev\EDIA\SNC-AP_Report status --porcelain --untracked-files=all` não tem nenhuma linha com `scratch_ignore`.
3. `Get-ChildItem -Force C:\Dev\EDIA\SNC-AP_Report -File` lista só ficheiros previstos para a raiz: `.gitattributes`, `.gitignore`, `CLAUDE.md`, `MEGA_PROMPT.md`, `pytest.ini`, `requirements.txt` e, depois do lote B, `arrancar.py` (`F1_plano.md`, secção 4). Qualquer outro ficheiro relata-se antes do primeiro commit.
4. Nada mais mudou na raiz (as restantes entradas da secção 2 continuam lá).
