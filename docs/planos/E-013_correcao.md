# E-013 — Plano de correção: valores dos ficheiros reais nos documentos e fronteira do git

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (Fase 0).
> Executa: criador, **depois do E-007** (ver "Ordem").

## 1. Confirmação

**Confirmado.**

- Restrição 9 (`CLAUDE.md`; MEGA_PROMPT §6, n.º 9): "Dados reais fora do git: `.gitignore` para `tests/fixtures_reais/`, pastas de trabalho, base de dados e `.env`."
- Valores tirados dos ficheiros reais nos documentos de trabalho (leitura de `docs/PLANO.md` e `docs/DUVIDAS.md`):
  - DFC de outubro: o total de `DFCX04` e as cinco parcelas de DFC21 a DFC30 (D-18, l. 193; D-34, l. 336; T4.1, l. 535).
  - Correção de outubro ao DDORC: as três diferenças nos registos (T4.3, l. 537; D-39; P-14).
  - Orgânicas do mapa SAP `…010MDOREC.HTML`: os dois códigos, com o número de linhas e o centro financeiro (D-06, D-27, P-07).
  - Este plano não repete esses valores; mas o "Texto atual exato" de alguns planos de correção (E-010, passo 1; este plano, passo 7) tem de os conter, porque é o texto a substituir.
  - A nota L6 tem muitos mais (contagens e valores de BA, DDORC, EC, DPPI, DFC; L6 2.4, 2.5, 2.9).
- `PLANO.md` l. 480 (T1.1): `.gitignore` com "`tests/fixtures_reais/`, pastas de trabalho, `*.db`, `*.sqlite`, `.env`, `.venv/`"; l. 440 (DT-09): "Repositório git local criado na Fase 1, sem remoto". Nenhum dos dois diz se `docs/` entra no git, e nada diz que os testes (que entram no git) não podem escrever valores dos ficheiros reais — a T4.1 e a T4.3 levavam o criador a escrevê-los.

## 2. Causa

O PLANO tratou a restrição 9 como uma lista fechada de caminhos e não perguntou onde mais os dados reais aparecem: nos documentos (que citam valores como prova) e nos testes (que os usariam como valores esperados). Decidir se esses excertos são "dados reais" para efeitos da restrição 9 é da pessoa, não da equipa.

## 3. Outros sítios afetados pela mesma causa

| Onde | Situação | Ação |
|---|---|---|
| `PLANO.md` T1.1 (l. 480) | `.gitignore` sem `docs/` | Passos 3 e 4 |
| `PLANO.md` DT-09 (l. 440) | Fronteira do git por definir | Passo 5 |
| `PLANO.md` Fase 1, "Perguntas" (l. 492) | Falta a pergunta | Passo 6 |
| `PLANO.md` T4.3 (l. 537) | Os três valores da correção de outubro seriam escritos no teste | Passo 7 |
| `PLANO.md` T4.1 (l. 535) | `DFCX04` = 10833383.02 | Já tratado pelo E-010 (o valor sai da T4.1; o teste lê-o do ficheiro) |
| `DUVIDAS.md` D-06, D-18, D-27, D-34, D-39, P-07, P-14 | Valores citados como prova | Ficam enquanto a pessoa não responder a P-27; se a resposta for (c), o planeador escreve um plano para os substituir antes do primeiro commit |
| `docs/leituras/` | Muitos valores | Fora do git pelo pressuposto de P-27 (b) |
| `docs/planos/` | O "Texto atual exato" de alguns planos de correção repete os valores que substitui | Entram no git pelo pressuposto (b); se a resposta for (c), entram também no plano de substituição |
| `CLAUDE.md` | Não cita valores; a restrição 9 é da pessoa e não se altera | Nenhuma |

## 4. Correção: pergunta à pessoa (P-27) e pressuposto

A fronteira do git é decisão da pessoa (restrição 9). Passa a pergunta **P-27**, com quatro opções e um pressuposto: **(b)** `docs/leituras/` fica fora do git e o resto de `docs/` entra; os testes leem os valores das fixtures. O PLANO passa a usar este pressuposto na T1.1, na DT-09 e na T4.3.

A numeração e as contagens (27 perguntas; P-27 na linha "Pressupostos" da Fase 1; §8, ponto 1) já estão no E-007 (passos 4, 29, 31, 34 e 44). Este plano cria a linha da tabela e a secção da P-27 e muda o PLANO.

## 5. Regras para o criador

- Aplicar **depois do E-007**: os passos 1 e 2 ancoram em texto criado pelo E-007 (linha da P-26 e título "### Pressupostos para aceitação (A-01 a A-17)").
- Ferramenta Edit; `old_string` = "Texto atual exato", `new_string` = "Texto novo exato". Os passos 3, 4 e 7 são fragmentos únicos dentro de linhas de tabela: substituir só o fragmento, sem mexer nas barras `|`.
- Se o texto atual não aparecer exatamente uma vez, parar e relatar.

## 6. Passos

### Passo 1 — DUVIDAS: linha da P-27 na tabela das perguntas

- **Ficheiro:** `docs/DUVIDAS.md`
- **Texto atual exato** (criado pelo E-007, passo 28):

```text
| P-26 | Agregados que as regras não escrevem | Fases 2 e 4 | — | nova |
```

- **Texto novo exato:**

```text
| P-26 | Agregados que as regras não escrevem | Fases 2 e 4 | — | nova |
| P-27 | O que entra no git | Fase 1 (antes do `git init`) | — | nova |
```

### Passo 2 — DUVIDAS: secção da P-27

- **Ficheiro:** `docs/DUVIDAS.md`
- **Onde:** antes do título da lista de pressupostos (inserção; o título mantém-se).
- **Texto atual exato** (criado pelo E-007, passo 30):

```text
### Pressupostos para aceitação (A-01 a A-17)
```

- **Texto novo exato:**

```text
### P-27 — O que entra no git (nova)

- **Pergunta:** A restrição 9 manda manter os dados reais fora do git, e na Fase 1 cria-se um repositório git local, sem remoto (DT-09). Os documentos de trabalho citam valores dos ficheiros reais para provar o que afirmam: o `PLANO.md`, o `DUVIDAS.md` e alguns planos de correção em `docs/planos/` citam alguns (valores do DFC de outubro em D-18 e D-34; as três diferenças da correção de outubro ao DDORC em D-39, P-14 e T4.3; as orgânicas do mapa SAP em D-06, D-27 e P-07); as notas de leitura (`docs/leituras/`) citam muitos (contagens e valores de BA, DDORC, EC, DPPI e DFC). O que fica fora do git? (a) nada de `docs/`: estes excertos são documentação; (b) `docs/leituras/`, entrando o resto de `docs/` tal como está; (c) como (b), e os valores dos ficheiros reais saem também do `PLANO.md`, do `DUVIDAS.md` e de `docs/planos/`, substituídos pela indicação do ficheiro e do elemento; (d) `docs/` todo. E aceitam que os testes, que entram no git, não escrevam valores dos ficheiros reais, mas os leiam de `tests/fixtures_reais/`, e que, sem essa pasta, sejam saltados, com a contagem visível no resumo do `pytest`?
- **Porquê:** restrição 9 (`CLAUDE.md`; MEGA_PROMPT §6); o `.gitignore` da T1.1 e a DT-09 não diziam nada sobre `docs/` nem sobre valores reais nos testes (E-013).
- **Bloqueia:** Fase 1 (T1.1: `.gitignore` e `git init`); a resposta tem de chegar antes do `git init`.
- **PRESSUPOSTO:** (b), e os testes leem os valores das fixtures. Se a resposta for (c), o planeador escreve um plano para substituir os valores nesses ficheiros antes do primeiro commit.

### Pressupostos para aceitação (A-01 a A-17)
```

### Passo 3 — PLANO T1.1: conteúdo do `.gitignore`

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
`.gitignore` (`tests/fixtures_reais/`, pastas de trabalho, `*.db`, `*.sqlite`, `.env`, `.venv/`)
```

- **Texto novo exato:**

```text
`.gitignore` (`tests/fixtures_reais/`, pastas de trabalho, `*.db`, `*.sqlite`, `.env`, `.venv/` e, pelo PRESSUPOSTO P-27, `docs/leituras/`)
```

### Passo 4 — PLANO T1.1: verificação

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
`git check-ignore tests/fixtures_reais/x.xml .env app.db` devolve os três; `git status` não mostra nada de `tests/fixtures_reais/`
```

- **Texto novo exato:**

```text
`git check-ignore tests/fixtures_reais/x.xml .env app.db docs/leituras/L6_ficheiros_reais_design.md` devolve os quatro; `git status` não mostra nada de `tests/fixtures_reais/` nem de `docs/leituras/`; nenhum ficheiro versionado de `app/` ou `tests/` contém os valores reais citados na D-18 e na D-39 (procura feita pelo validador); o `git init` só se faz com a regra que resultar de P-27
```

### Passo 5 — PLANO DT-09

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
| DT-09 | Repositório git local criado na Fase 1, sem remoto | O `.gitignore` das restrições 9 pressupõe git | — |
```

- **Texto novo exato:**

```text
| DT-09 | Repositório git local criado na Fase 1, sem remoto. Ficam fora do git os caminhos da restrição 9 e, pelo PRESSUPOSTO P-27, `docs/leituras/`; o resto de `docs/` entra. Os testes, que entram no git, não escrevem valores dos ficheiros reais: leem-nos de `tests/fixtures_reais/` e, sem essa pasta, são saltados (`skip`), com a contagem visível no resumo do `pytest` | O `.gitignore` da restrição 9 pressupõe git; as notas de leitura e alguns pontos do PLANO e do DUVIDAS citam valores dos ficheiros reais (E-013) | `docs/` todo dentro ou todo fora do git; retirar os valores também do PLANO, do DUVIDAS e dos planos (P-27) |
```

### Passo 6 — PLANO Fase 1: perguntas

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
- **Perguntas:** P-01, P-02, P-03.
```

- **Texto novo exato:**

```text
- **Perguntas:** P-01, P-02, P-03, P-27.
```

### Passo 7 — PLANO T4.3: valores lidos das fixtures

- **Ficheiro:** `docs/PLANO.md`
- **Texto atual exato:**

```text
`ROT1`/`TotalAnoAnterior` −1,24; os 3 campos ficam iguais ao final
```

- **Texto novo exato:**

```text
`ROT1`/`TotalAnoAnterior` −1,24 (o teste lê estes valores do par `_ant`/final em `tests/fixtures_reais/` e não os escreve: PRESSUPOSTO P-27); os 3 campos ficam iguais ao final
```

## 7. Verificação (validador)

Depois do E-007 e deste plano:

1. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\DUVIDAS.md -Pattern '^### P-27 '` devolve 1 linha, e a secção tem as quatro linhas `- **Pergunta:**`, `- **Porquê:**`, `- **Bloqueia:**` e `- **PRESSUPOSTO:**`; a tabela das perguntas tem a linha `| P-27 |`; a P-27 fica entre a P-26 e "### Pressupostos para aceitação".
2. `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\docs\PLANO.md -SimpleMatch -Pattern 'P-27'` devolve 7 linhas: cabeçalho, T1.1, DT-09, "Pressupostos" e "Perguntas" da Fase 1, T4.3 e §8, ponto 1.
3. A verificação do E-007 (secção 7) corre sem mensagens e dá `perguntas: 27`.
4. Na Fase 1, depois da resposta a P-27: `git check-ignore` como na T1.1; e, nos ficheiros versionados de `app/` e `tests/` (`git ls-files app tests`), a procura dos valores citados na D-18 e na D-39 não devolve nada.

## 8. Ordem

- **Depois do E-007** (passos 1 e 2 dependem dos passos 28 e 30 do E-007; o E-007 já conta a P-27).
- Com o E-010: o E-010 muda a T4.1 (e tira-lhe o valor de `DFCX04`); este plano muda a T4.3. Linhas diferentes, sem texto em comum.
- Ordem sugerida para todos: E-006, E-007, E-013, E-008, E-009, E-010, E-011, E-012.
