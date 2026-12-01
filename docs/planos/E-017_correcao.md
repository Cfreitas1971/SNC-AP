# E-017 — Plano de correção: "as três diferenças da correção de outubro ao DDORC" em D-39 e P-14 (P-27)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação, N-3). Gravidade: menor.
> Executa: criador.

## 1. Confirmação

**Confirmado.** O `DUVIDAS.md` l. 813 (P-27, "Pergunta") diz que os documentos citam "as três diferenças da correção de outubro ao DDORC em D-39, P-14 e T4.3". Procura dos três valores da correção (`Grep '226,42|1,24|1,68'` em `PLANO.md` e `DUVIDAS.md`, só leitura):

| Onde | O que cita |
|---|---|
| `PLANO.md` l. 537 (T4.3) | As três: `RI01`/`ReceitasGerais` −1,68, `R6`/`TotalAnoAnterior` +226,42, `ROT1`/`TotalAnoAnterior` −1,24 |
| `DUVIDAS.md` l. 415 (D-39) | Só a diferença em `RI01` do final de outubro ("`Total` ≠ soma das cinco fontes por 1,68"); nomeia `ROT1`/`TotalAnoAnterior` sem valor |
| `DUVIDAS.md` l. 722 (P-14) | Só a diferença em `RI01` ("o `Total` difere da soma das fontes em 1,68 €") |

`226,42` e `1,24` só aparecem na l. 537 do `PLANO.md`.

## 2. Causa

O texto da P-27 veio do plano `docs/planos/E-013_correcao.md`, l. 13 ("as três diferenças nos registos (T4.3, l. 537; D-39; P-14)"), escrito sem reler a D-39 e a P-14. O mesmo pressuposto (D-39 com os valores da correção) está na verificação da T1.1 (`PLANO.md` l. 480), que só procura nos ficheiros versionados "os valores reais citados na D-18 e na D-39" e por isso não procuraria +226,42 nem −1,24, que só estão na T4.3. A T4.3 é precisamente o teste que mais provavelmente os escreveria.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 813 (P-27, "Pergunta") | Atribui as três diferenças à D-39 e à P-14 | Passo 1 |
| `PLANO.md` l. 480 (T1.1, coluna "Verificação") | A procura de valores reais não inclui os da T4.3 | Passo 2 |
| `DUVIDAS.md` l. 813, resto da lista | "valores do DFC de outubro em D-18 e D-34" (l. 205, 364) e "as orgânicas do mapa SAP em D-06, D-27 e P-07" (l. 79, 294, 673): conferidos, corretos | Nenhuma |
| `PLANO.md` l. 440 (DT-09) | Fala de valores reais em geral, sem listar onde: correto | Nenhuma |
| `docs/planos/E-013_correcao.md` l. 13, 117 e 172 | Origem do texto | Não se edita: é registo de um plano já verificado. Fica referido aqui |

O passo 1 não muda o sentido da P-27 nem as opções (a) a (d): só corrige onde estão os valores. Não acrescenta nenhum valor real ao texto da pergunta.

## 4. Regras para o criador

- Ferramenta Edit. Os dois passos substituem um fragmento de uma linha; não acrescentam nem apagam linhas.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar. Passos independentes.

## 5. Passos

### Passo 1 — P-27, "Pergunta"

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
as três diferenças da correção de outubro ao DDORC em D-39, P-14 e T4.3;
```

- **Texto novo exato:**

```text
as três diferenças da correção de outubro ao DDORC na T4.3 e a diferença em `RI01` do DDORC final de outubro na D-39 e na P-14;
```

### Passo 2 — T1.1, verificação

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
contém os valores reais citados na D-18 e na D-39 (procura feita pelo validador)
```

- **Texto novo exato:**

```text
contém os valores reais citados na D-18, na D-39 e na T4.3 (procura feita pelo validador)
```

## 6. Verificação (validador)

Comandos só de leitura (PowerShell 5.1):

```powershell
$d = 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md'
$p = 'C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md'
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'ao DDORC em D-39, P-14 e T4.3').Count                                   # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'na T4.3 e a diferença em `RI01` do DDORC final de outubro na D-39 e na P-14').Count  # 1 (l. 813)
(Select-String -LiteralPath $p -Encoding UTF8 -SimpleMatch -Pattern 'citados na D-18 e na D-39').Count                                       # 0
(Select-String -LiteralPath $p -Encoding UTF8 -SimpleMatch -Pattern 'citados na D-18, na D-39 e na T4.3').Count                              # 1 (l. 480)
Select-String -LiteralPath $d, $p -Encoding UTF8 -Pattern '226,42|1,24|1,68' | ForEach-Object { "$($_.Filename) l. $($_.LineNumber)" }      # DUVIDAS l. 415 e 722; PLANO l. 537 (nada de novo)
(Get-Content -LiteralPath $d -Encoding UTF8).Count; (Get-Content -LiteralPath $p -Encoding UTF8).Count                                     # 856 e 610, como antes
```

As contagens do resumo do `DUVIDAS.md` não mudam.

## 7. Ordem

Independente. No `DUVIDAS.md` só muda a l. 813; no `PLANO.md` só a l. 480 (T1.1), que nenhum outro plano toca (o E-018 muda as l. 491 a 572).
