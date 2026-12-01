# E-073 — Plano de correção: nome da conta Windows em caminhos temporários citados nos planos da Fase 0

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 1, reverificação de E-068 a E-072, N-1). Gravidade: menor (corrigir antes do primeiro commit).
> Executa: planeador (os ficheiros afetados são todos do planeador; a correção já foi aplicada).

## 1. Confirmação

**Confirmado.** Três planos de correção da Fase 0 citavam, como sítio do texto extraído dos PDF pelo validador, o caminho absoluto da pasta temporária da sessão, que começa por `C:\Users\<nome da conta Windows>\AppData\Local\Temp\claude\<sessão>\scratchpad\V2\`:

| Ficheiro | Linha | Contexto |
|---|---|---|
| `docs/planos/E-015_correcao.md` | 8 | §1, fonte do texto literal das regras de 2026 (`rv2026.txt`) |
| `docs/planos/E-015_correcao.md` | 85 | §4, verificação: atribuição `$t = '…\rv2026.txt'` |
| `docs/planos/E-016_correcao.md` | 8 | §1, pasta de `rv2017.txt`, `rv2026.txt` e `rq2026.txt` |
| `docs/planos/E-019_correcao.md` | 8 | §1, pasta de `rv2026.txt` e `rq2026.txt` |

Não é credencial nem dado real, mas é um dado pessoal que entraria no primeiro commit.

## 2. Causa

Ao citar a evidência do validador, o planeador copiou o caminho absoluto em vez de um marcador. Os ficheiros de texto citados nunca foram do repositório (estão numa pasta temporária que pode desaparecer); o que dá sentido à evidência é o nome do ficheiro e a convenção de páginas (`=== PAGINA N ===`), não o caminho completo.

**Âmbito.** Procurou-se o nome da conta Windows (sem distinguir maiúsculas) em todos os ficheiros versionáveis, isto é, os 211 ficheiros (212 com este plano) que `git status --porcelain --untracked-files=all` lista fora de `dados/` (inclui `docs/`, `.claude/`, `app/`, `tests/`, `scripts/`, `CLAUDE.md`, `MEGA_PROMPT.md`). As únicas ocorrências eram as quatro da tabela acima. Procurou-se também `AppData`, `Users\`, `Local\Temp` e os identificadores da sessão temporária: as restantes ocorrências são genéricas (`%LOCALAPPDATA%`, `$env:LOCALAPPDATA`, e `C:\Users\teste\…` em `tests/test_config.py`, que é um valor de teste fictício). Não há ocorrências fora dos documentos do planeador.

## 3. Correção (aplicada)

Em cada uma das quatro linhas, o caminho absoluto foi substituído pelo marcador `%TEMP%\claude\<sessão>\scratchpad\V2\` (na linha 85 do E-015, que é um comando PowerShell, por `"$env:TEMP\claude\<sessão>\scratchpad\V2\rv2026.txt"`), com a indicação de que é a pasta temporária da sessão do validador, fora do repositório. Mantêm-se os nomes dos ficheiros (`rv2017.txt`, `rv2026.txt`, `rq2026.txt`) e a convenção de páginas, que é o que a evidência precisa.

Regra para o futuro (já é o critério do E-070 §6): nos documentos versionáveis, caminhos do perfil do utilizador escrevem-se com variáveis de ambiente (`%TEMP%`, `%LOCALAPPDATA%`) ou marcadores (`<sessão>`), nunca com o nome da conta.

Não há alterações em `docs/PLANO.md` nem em `docs/DUVIDAS.md` (não tinham ocorrências).

## 4. Verificação

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
$f = git status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3).Trim('"') } | Where-Object { $_ -notlike 'dados/*' }
$nome = $env:USERNAME
($f | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | ForEach-Object { Select-String -LiteralPath $_ -SimpleMatch -Pattern $nome }).Count   # 0
($f | Where-Object { (Test-Path -LiteralPath $_ -PathType Leaf) -and $_ -ne 'docs/planos/E-073_correcao.md' } | ForEach-Object { Select-String -LiteralPath $_ -Pattern 'Local\\Temp' }).Count        # 0 (este plano descreve o padrão e fica de fora)
(Select-String -LiteralPath docs\planos\E-015_correcao.md,docs\planos\E-016_correcao.md,docs\planos\E-019_correcao.md -SimpleMatch -Pattern '%TEMP%\claude\<sessão>\scratchpad\V2\').Count   # 3 (E-015 l. 8, E-016 l. 8, E-019 l. 8)
(Select-String -LiteralPath docs\planos\E-015_correcao.md -SimpleMatch -Pattern '$env:TEMP\claude\<sessão>\scratchpad\V2\rv2026.txt').Count   # 1 (l. 85)
```

O nome da conta obtém-se de `$env:USERNAME` para não ter de o escrever no plano. A verificação deve ser corrida na conta em causa.
