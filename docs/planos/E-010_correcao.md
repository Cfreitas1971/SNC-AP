# E-010 — Plano de correção: conjunto do teste de fidelidade da T4.1

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador.

## 1. Confirmação

**Confirmado.** `PLANO.md` l. 535 (T4.1, verificação): "teste de fidelidade: sobre reportes do SAP sem edição (DDORC de 003 a 009; DFC de 001 a 010; DTAS), o recálculo reproduz todos os totais e resumos do ficheiro (…)".

- **DTAS:** os 10 DTAS da pasta têm a assinatura "editado" (L6 2.1.3; o próprio PLANO 2.7, l. 241). Não há nenhum DTAS "do SAP sem edição".
- **Período 005:** listagem da pasta real (PowerShell, só leitura): DDORC de 2026 em 001, 002, 003, 004 (duas cópias iguais, `04 abril` e `05 maio`), 006 a 010 e o `…010MDDORC_ant.xml`; DFC em 001 a 004 (004 com duas cópias iguais) e 006 a 010. Não há DDORC nem DFC de 005.
- Além disso, a frase "reproduz todos os totais e resumos" não pode valer para as agregadoras do DFC sem fórmula na tabela (`DFCX06`, `DFCX08`, `DFCX09`, `DFCX11`, `DFCX12`, editáveis segundo o próprio PLANO 2.10 e a L5 B.2).

## 2. Causa

O conjunto foi escrito por intervalos de períodos ("003 a 009", "001 a 010") e por tipo ("DTAS"), de memória, sem o confrontar com o inventário da pasta (L6 2.1.2) nem com a secção 2.7 do próprio PLANO. A L6 2.5.1 n.º 8 usa a mesma forma ("Os DDORC de 003 a 009 (assinatura A) fecham todos"), que esconde a falta do 005.

Há ainda uma premissa que não se verifica: "do SAP sem edição" não se prova pela assinatura "SAP". O BA de 010 foi editado à mão e manteve a assinatura de uma linha (L6 2.5.2: "edição manual cirúrgica no ficheiro de uma linha").

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` l. 535 (T4.1) | Conjunto e premissa | Passo 1 |
| `PLANO.md` l. 241 (2.7), l. 508 (riscos da Fase 2), l. 598 (R-12) | Citam "DDORC de 001, 002 e 010" (editados): certo | Nenhuma |
| `PLANO.md` l. 537 (T4.3) | Usa o `_ant` de 010, que existe | Nenhuma (o E-013 acrescenta outra coisa a esta linha) |
| `docs/leituras/L6…` 2.5.1 n.º 8 | "003 a 009" sem dizer que não há 005 | Não se edita (nota de leitura) |

## 4. Regras para o criador

- Ferramenta Edit; o texto atual é um fragmento único da linha da T4.1: substituir só o fragmento, sem mexer no resto da linha nem nas barras `|` da tabela.
- Se não aparecer exatamente uma vez, parar e relatar.

## 5. Passo

### Passo 1 — T4.1, teste de fidelidade

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
teste de fidelidade: sobre reportes do SAP sem edição (DDORC de 003 a 009; DFC de 001 a 010; DTAS), o recálculo reproduz todos os totais e resumos do ficheiro (por exemplo `DFCX04` = 10833383.02 no DFC de 010)
```

- **Texto novo exato:**

```text
teste de fidelidade: sobre os reportes reais com a assinatura "SAP" (L6 2.1.3) — DDORC de 003, 004, 006, 007, 008 e 009 e DFC de 001 a 004 e de 006 a 010 (não há DDORC nem DFC de 005; os de 004 repetidos em `05 maio` são iguais aos de `04 abril`) —, o recálculo reproduz os totais e resumos que têm fórmula na tabela do perfil, comparados com os valores que o próprio ficheiro traz (por exemplo `DFCX04` no DFC de 010); os DTAS ficam de fora, porque os 10 da pasta têm a assinatura "editado" (2.7); a assinatura "SAP" não prova que não houve edição (o BA de 010 foi editado à mão sem a perder, L6 2.5.2): um total que não se reproduza lista-se e analisa-se com a pessoa (D-17), não se força
```

Nota: o valor de `DFCX04` deixa de estar escrito na T4.1; o teste lê-o do ficheiro. Isto também vai no sentido do E-013 (valores reais fora do que entra no git) e não depende da resposta a P-27.

## 6. Verificação (validador)

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern 'DDORC de 003 a 009'` e `-Pattern 'DFC de 001 a 010'` não devolvem nada.
2. `-Pattern 'DDORC de 003, 004, 006, 007, 008 e 009'` devolve 1 linha, a da T4.1, e essa linha não contém `DTAS)`.
3. A linha da T4.1 continua a ser uma linha de tabela com 3 células (`| T4.1 | … | … |`).
4. Listagem da pasta real (só leitura) confirma que não há `…2026005MDDORC.xml` nem `…2026005MDFC.xml`:

```powershell
Get-ChildItem -LiteralPath 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026' -Recurse -File | Where-Object { $_.Name -match '^5034501892026\d{3}M(DDORC|DFC)' } | ForEach-Object Name | Sort-Object -Unique
```

5. Na Fase 4: o teste de fidelidade corre sobre exatamente estes 15 ficheiros (6 DDORC e 9 DFC) e não contém valores escritos à mão.

## 7. Ordem

Independente. O E-011 muda a linha seguinte (T4.2) e o E-013 a T4.3: linhas diferentes da mesma tabela, sem texto em comum.
