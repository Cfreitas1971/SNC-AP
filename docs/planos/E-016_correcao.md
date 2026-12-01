# E-016 — Plano de correção: "períodos 01 a 12" e "período 14" atribuídos às DODES-007 e 008 de 2026 (P-25)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0, reverificação, N-2). Gravidade: menor.
> Executa: criador.

## 1. Confirmação

**Confirmado.** O `DUVIDAS.md` l. 800 (P-25, "Porquê", ponto 2) diz: "as regras dizem "períodos 01 a 12" e "período 14", sem o 13 (L4 D8; D-L2-06)", referindo-se às três regras do ponto 2 da pergunta (DOREC-005, DODES-007, DODES-008), sem distinguir o ano. Nas fontes ("RV p. N" = regras de 2017, página do PDF, convenção da L4; "regras 2026 p. N" = página do PDF, convenção da L2; texto conferido em `rv2017.txt`, `rv2026.txt` e `rq2026.txt` da pasta `%TEMP%\claude\<sessão>\scratchpad\V2\`, pasta temporária da sessão do validador, fora do repositório):

| Regra | Fonte | Texto |
|---|---|---|
| DOREC-005 (2017) | RV p. 10 | "deve ser igual a zero nos períodos 01 a 12. Só pode apresentar um valor diferente de zero no período 14" |
| DODES-007 e DODES-008 (2017) | RV p. 11 | "devem ser iguais a zero nos períodos 01 a 12. Só podem apresentar um valor diferente de zero no período 14" |
| DOREC-005 (2026) | regras 2026 p. 11 | igual à de 2017 (é a base da D-L2-06) |
| DODES-007* (2026) | regras 2026 p. 14 | "Os "Compromissos a transitar" devem ser iguais à diferença entre os "Compromissos" e as "Obrigações" (conforme fórmula apresentada no layout), nos períodos 01 a 12." Estado "Ativa (a partir do relato de 2027)" |
| DODES-008* (2026) | regras 2026 p. 14 | "As "Obrigações por pagar" devem ser iguais à diferença entre as "Obrigações" e as "Despesas pagas líquidas total" (conforme fórmula apresentada no layout), nos períodos 01 a 12." Mesmo estado |
| Tabela 7 (7.10) | requisitos 2026 p. 52 | "Alteradas as regras DODES-007 e DODES-008." / "podem apresentar valor durante o ano, nos períodos 01 a 12 (conforme fórmulas apresentadas no Layout). No final do ano […] sendo aplicadas as regras DODES-024 e DODES-025." |

As DODES-007 e 008 de 2026 não falam do período 14. A frase da P-25 só vale para a DOREC-005 (2017 e 2026) e para as DODES-007 e 008 de 2017.

## 2. Causa

O "Porquê" juntou numa só frase duas fontes de anos diferentes: a L4 D8 (regras de 2017: DOREC-005, DODES-007 e 008) e a D-L2-06 (regras de 2026: só a DOREC-005). Não se teve em conta que a NT 2026 reescreveu as DODES-007 e 008 (marca `*`; Tabela 7 (7.10)).

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `DUVIDAS.md` l. 800 (P-25, "Porquê", ponto 2) | Atribui a redação de 2017 às três regras sem ano | Passo 1 |
| `DUVIDAS.md` l. 186 (D-16, "Fonte") | Cita a frase com "RV p. 10–11", isto é, só as regras de 2017: correto | Nenhuma |
| `DUVIDAS.md` l. 174 (D-15) e `PLANO.md` l. 113 | Listam DODES-007 e 008 como "redação alterada" com `*`: correto | Nenhuma |
| `DUVIDAS.md` l. 799 (P-25, "Pergunta", ponto 2) | "DOREC-005, DODES-007 e DODES-008 não se aplicam ao período 13, porque no período 13 só se envia o BA (D-16)": continua válida nos dois perfis (o período 13 de 2026 é do perfil NT2017; no NT2026 as DODES-007 e 008 também não referem o 13) | Nenhuma: a pergunta não muda |
| `docs/leituras/L4…` D8 (l. 147, 347) e `L2…` D-L2-06 (l. 415) | Cada uma fala só do seu ano: correto | Nenhuma |

## 4. Regras para o criador

- Ferramenta Edit. Um passo, que substitui um fragmento de uma linha; não acrescenta nem apaga linhas.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar.

## 5. Passos

### Passo 1 — P-25, "Porquê", ponto 2

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato:**

```text
(2) as regras dizem "períodos 01 a 12" e "período 14", sem o 13 (L4 D8; D-L2-06);
```

- **Texto novo exato:**

```text
(2) a DOREC-005 (RV p. 10; regras 2026 p. 11) e as DODES-007 e DODES-008 de 2017 (RV p. 11) dizem "nos períodos 01 a 12" e "no período 14", sem o 13 (L4 D8; D-L2-06); as DODES-007 e DODES-008 de 2026 foram reescritas (requisitos 2026, Tabela 7 (7.10), p. 52) e dizem só "nos períodos 01 a 12", sem o 13 nem o 14 (regras 2026 p. 14);
```

## 6. Verificação (validador)

Comandos só de leitura (PowerShell 5.1):

```powershell
$d = 'C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md'
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'as regras dizem "períodos 01 a 12"').Count                       # 0
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern 'de 2026 foram reescritas (requisitos 2026, Tabela 7 (7.10), p. 52)').Count  # 1 (l. 800)
(Select-String -LiteralPath $d -Encoding UTF8 -SimpleMatch -Pattern '(2) DOREC-005, DODES-007 e DODES-008 não se aplicam ao período 13, porque no período 13 só se envia o BA (D-16).').Count  # 1 (l. 799, inalterada)
(Get-Content -LiteralPath $d -Encoding UTF8).Count                                                                                     # 856, como antes
```

Conferir no PDF: regras 2017 p. 10 (DOREC-005) e p. 11 (DODES-007, 008); regras 2026 p. 11 (DOREC-005) e p. 14 (DODES-007*, 008*); requisitos 2026 p. 52 (Tabela 7, linha DODES "Alteradas as regras DODES-007 e DODES-008"). As contagens do resumo do `DUVIDAS.md` não mudam.

## 7. Ordem

Independente. Só muda a l. 800; o E-015 muda as l. 195 e 806, o E-017 a l. 813, o E-018 as l. 703, 710 e 759 e o E-019 as l. 146, 149 e 828 do `DUVIDAS.md`.
