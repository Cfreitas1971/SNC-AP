# E-004 — Plano de correção: P2, duas grafias nos `xs:include` de 2017

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (Fase 0, leitura L5 4.1). Gravidade menor.

## 1. Confirmação

**Confirmado** (síntese, só leitura: `Grep 'schemaLocation='` em `dados\NT2017`):

- `NT2017n1_01_AFT.XSD` e `NT2017n1_01_AI.XSD`, linhas 3 e 4: `schemaLocation="TiposDadosS3CP.xsd"` e `schemaLocation="TiposDadosRubricas.xsd"` (extensão em minúsculas).
- Os outros 13 XSD de mapa (BA, BLC, CPLC, DAPL, DDORC, DFC, DODES, DOREC, DPPI, DR, DTAS, EC, PI), linhas 3 e 4: `TiposDadosS3CP.XSD` e `TiposDadosRubricas.XSD`.
- Os ficheiros reais chamam-se `NT2017n1_01_TiposDadosS3CP.xsd` e `NT2017n1_01_TiposDadosRubricas.xsd`: nenhuma das duas grafias existe (L5 2.1).

O MEGA_PROMPT §4.1 (P2) só nomeia a grafia `.XSD`.

## 2. Causa

A mesma do E-003: o §4.1 descreve num enunciado único o que difere ficheiro a ficheiro, aqui pela grafia maioritária. No Windows a diferença de maiúsculas passa despercebida a uma inspeção manual, mas não a um script que substitua o texto literal `TiposDadosS3CP.XSD` (a substituição de texto em Python distingue maiúsculas): AFT e AI ficariam por corrigir e não carregariam.

## 3. Outros sítios afetados pela mesma causa

| Onde | Efeito |
|---|---|
| MEGA_PROMPT §4.1, P2 | Redação da correção |
| Script dos XSD de trabalho (Fase 1) | Tem de tratar as duas grafias |
| CLAUDE.md | Só remete para P1 a P7 |

## 4. Correção

**No `PLANO.md` (feito pelo planeador):** 2.1, linha P2 (CORRIGE); 3.4 (texto atual, facto, evidência, proposta); Fase 1, T1.4: "P2 (nas duas grafias, E-004)" e verificação (c): "os 60 `schemaLocation` apontam para ficheiros que existem".

**No `CLAUDE.md` (criador):** `docs/planos/F0_revisao_CLAUDE.md`, passo 10, ponto "XSD de trabalho (Fase 0)".

**No MEGA_PROMPT (proposta à pessoa):** o texto de `docs/PLANO.md`, secção 3.4.

**Instrução para a Fase 1 (criador, quando chegar lá):** no script, a substituição do `schemaLocation` faz-se pelo nome-base sem distinguir maiúsculas (por exemplo `TiposDadosS3CP\.xsd` com `re.IGNORECASE`), e o teste (c) tem um caso com nome próprio para AFT e AI.

## 5. Verificação (validador)

1. Repetir o `Grep` da secção 1: 2 ficheiros com `.xsd` (AFT, AI) e 13 com `.XSD`.
2. `docs/PLANO.md`: a linha P2 da tabela 2.1 nomeia as duas grafias e os dois ficheiros; T1.4 diz "nas duas grafias".
3. Depois do F0: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -SimpleMatch -Pattern 'têm duas grafias'` devolve 1 linha.
4. Na Fase 1: o teste T1.4 (c) passa e inclui o caso de AFT e AI; os XSD de trabalho de AFT e AI carregam com `lxml`.
