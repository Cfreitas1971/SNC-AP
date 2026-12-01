# E-009 — Plano de correção: "os 10 DTAS de 2026" (e "os 10 DFC de 2026")

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador.

## 1. Confirmação

**Confirmado.** Listagem da pasta real (PowerShell, só leitura, `Get-ChildItem -Recurse` com hash SHA-256):

- **DTAS (10 ficheiros):** `01 janeiro\5034501892025012MDTAS.xml` (2025) e `5034501892026002MDTAS.xml` a `…010MDTAS.xml` (9 de 2026, de 002 a 010). Não há DTAS de 2026 do período 001.
- A D-42 (`DUVIDAS.md` l. 409) diz "os 10 DTAS de 2026 foram editados fora do SAP". São 9 de 2026 mais o de 012 de 2025; a assinatura "editado" vale para os 10 (L6 2.1.3: "Os 10 DTAS (todos os períodos)").

## 2. Causa

A contagem "10" da L6 é de ficheiros do tipo na pasta (inclui os de 2025 e os repetidos); ao transcrevê-la, o planeador acrescentou "de 2026" sem conferir a listagem.

## 3. Outros sítios afetados pela mesma causa

| Onde | Texto | Situação | Ação |
|---|---|---|---|
| `DUVIDAS.md` l. 409 (D-42) | "os 10 DTAS de 2026" | 9 de 2026 + 1 de 2025 | Passo 1 |
| `DUVIDAS.md` l. 326 (D-33) | "nos 10 DFC de 2026" | **Mesma causa.** DFC na pasta: 001, 002, 003, 004 (duas cópias iguais, em `04 abril` e `05 maio`, mesmo SHA-256), 006 a 010: 9 distintos, todos de 2026; não há DFC de 005 nem de 2025. A L6 2.9 n.º 4 diz "DFC (10 ficheiros)" contando a cópia repetida | Passo 2 |
| `PLANO.md` l. 241 (2.7) | "**os 10 DTAS** e os DDORC de 001, 002 e 010 foram editados fora do SAP" | Certo: são os 10 DTAS da pasta, sem "de 2026" | Nenhuma |
| `DUVIDAS.md` l. 307 (D-31), l. 638 (P-10), l. 644 e 747 (P-11, mapa §11), l. 687 (P-17) | "todos os DTAS de 2026", "todos os DTAS", "todos os DFC de 2026" | Certo: vale para todos os ficheiros desses tipos | Nenhuma |
| `docs/leituras/L6…` 2.9 n.º 3 e n.º 4 | "DTAS (10 ficheiros)", "DFC (10 ficheiros)" | Contagens de ficheiros, não de períodos de 2026 | Não se edita (nota de leitura) |

## 4. Regras para o criador

- Ferramenta Edit; os dois textos atuais são fragmentos de linha únicos: substituir só o fragmento.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — D-42

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
os 10 DTAS de 2026 foram editados fora do SAP (assinatura B, L6 2.1.3).
```

- **Texto novo exato:**

```text
os 9 DTAS de 2026 da pasta (002 a 010; não há DTAS de 2026 do período 001), tal como o DTAS de 012 de 2025, foram editados fora do SAP (assinatura B, L6 2.1.3; síntese: listagem da pasta real).
```

### Passo 2 — D-33

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
nos 10 DFC de 2026, as quatro ocorrências
```

- **Texto novo exato:**

```text
nos 9 DFC de 2026 da pasta (001 a 004 e 006 a 010; não há DFC de 005; o de 004 está repetido, igual, em `05 maio`), as quatro ocorrências
```

## 6. Verificação (validador)

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md -SimpleMatch -Pattern '10 DTAS de 2026'` e `-Pattern '10 DFC de 2026'` não devolvem nada.
2. `-Pattern 'os 9 DTAS de 2026 da pasta'` e `-Pattern 'nos 9 DFC de 2026 da pasta'` devolvem 1 linha cada.
3. Repetir a listagem (só leitura):

```powershell
$d = 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'
Get-ChildItem -LiteralPath $d -Recurse -File | Where-Object { $_.Name -match 'M(DTAS|DFC)\.(xml|XML)$' } | ForEach-Object { "{0}`t{1}`t{2}" -f $_.Directory.Name, $_.Name, (Get-FileHash -LiteralPath $_.FullName).Hash.Substring(0,12) } | Sort-Object { $_.Split("`t")[1] }
```

Esperado: 10 DTAS (um de 2025, nove de 2026 de 002 a 010) e 10 ficheiros DFC (nove períodos de 2026; os dois de 004 com o mesmo hash).

## 7. Ordem

Independente. O E-006 acrescenta "Interpretações" à D-33 e à D-42 ancorado nas linhas "Bloqueia" (e "Estado", na D-42); este plano muda as linhas "Real" (D-33) e "Fonte" (D-42). Sem texto em comum.
