# E-056 — Plano de correção: "`dados\` entra no git" sem item que a pessoa leia

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, reverificação final, N-1). Gravidade indicada: menor (registar antes do primeiro commit).
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador.
> Não se dá resposta pela pessoa: o pressuposto passa a item de aceitação.

## 1. Confirmação

**Confirmado.**

- `docs/planos/F1_plano.md` 3.1 tinha a linha "`dados\` entra no git (são as normas publicadas, não dados da EDIA; a restrição 9 não as inclui)", com a origem "leitura da restrição 9 e da resposta à P-27".
- A P-27 (`DUVIDAS.md`, pergunta e resposta de 2026-11-29) fala só de `docs/` (opções (a) a (d)) e dos testes; não fala de `dados\`. A DT-09 (`PLANO.md` secção 4) lista o que fica fora do git (restrição 9, pastas de trabalho, `docs/leituras/`) e não fala de `dados\`. Nenhum P-xx nem A-xx o registava.
- `dados\` tem 108 ficheiros (65 em `NT2017`, 43 em `NT2026`), cerca de 11 MB: 34 `.xsd`, 59 `.xml`, 8 `.xlsx`, 1 `.xls`, 6 `.pdf`; todos com nome `NT2017n1_…` ou `NT2026n1_…` (listagem em PowerShell, 2026-11-29). O `.gitignore` não exclui `dados/` (`git check-ignore -v dados/NT2017/x.xml` sem saída) e `git status --porcelain --untracked-files=all` lista os 108 como `??`: entram no primeiro commit.
- A restrição 9 (`CLAUDE.md`) nomeia `tests/fixtures_reais/`, pastas de trabalho, base de dados e `.env`: não é violada (o validador confirmou que `dados\` só tem normas e tabelas publicadas).

## 2. Causa

A do E-052: uma decisão que nenhuma resposta cobre ficou escrita no plano como facto ("leitura da …"), em vez de ir a uma pergunta ou a um item de aceitação. O E-052 procurou as frases "fica como pressuposto", "mantém-se como pressuposto", "não contrariado"; esta linha usa outra forma ("leitura da restrição 9 e da resposta à P-27").

**Outros sítios (procura feita):** em `docs/PLANO.md` e `docs/planos/F1_plano.md`, todas as ocorrências de `pressupost…`, `assum…`, `leitura da restrição`, `leitura da resposta`, `entra no git`, `fica como`, `ficam como`, verificando se há um `P-xx`, `A-xx` ou `DT-xx` na mesma frase. Só esta linha não tinha. Em `docs/DUVIDAS.md`, cada **PRESSUPOSTO** está dentro de uma D-xx com "Estado" ligado a P-xx ou A-xx, ou numa P-xx; a frase "(pressuposto)" da D-55 está ligada à P-28 pelo estado da D-55.

## 3. Forma escolhida

**A-21** (item de aceitação), e não pergunta: é uma escolha técnica do repositório que aplica a restrição 9 tal como está escrita (as normas publicadas não são dados reais); não é interpretação da norma nem matéria contabilística. Se a pessoa a recusar, passa a pergunta e bloqueia o primeiro commit. Liga-se à DT-09 e à P-27 (as duas não falam de `dados\`).

## 4. Correção (aplicada)

`docs/DUVIDAS.md`:

- Lista "Pressupostos para aceitação": **A-21** novo — "A pasta `dados\` entra no git, no primeiro commit: 108 ficheiros, cerca de 11 MB (…); nenhum é dado da EDIA"; natureza (restrição 9, P-27, DT-09); "Se for recusado, bloqueia": fecho da Fase 1 (primeiro commit), com as consequências (`dados/` no `.gitignore`; a linha `dados/** -text` da F1-D8 deixa de ser precisa; os testes que leem os originais — T1.4 (g) a (j), T1.5 — falham sem `dados\`, porque não têm salto).
- P-27, "Estado": a pergunta e a resposta não falam de `dados\`; segue no A-21.
- Contagens: cabeçalho (nota de atualização), l. 5 e l. 19 (A-01 a A-21; 21), introdução das perguntas e título da lista (A-01 a A-21).

`docs/PLANO.md`: cabeça (l. 3 e l. 4: A-01 a A-21); linha "Pressupostos" da Fase 1 ("`dados\` no git (A-21; …)"); secção 8, "Atualização" (entrou o A-21).

`docs/planos/F1_plano.md`: 3.1, origem da linha de `dados\` = "A-21 (a DT-09 e a resposta à P-27 não falam de `dados\`; E-056)"; l. 4 (A-21) e cabeça.

Nenhum código muda.

## 5. Verificação

1. Grep `leitura da restrição 9` em `docs/planos/F1_plano.md`: 0.
2. A linha de `dados\` do `F1_plano.md` 3.1 cita o A-21; o A-21 está na lista do `DUVIDAS.md`, com as cinco colunas preenchidas, e cita a DT-09 e a P-27.
3. A P-27 ("Estado") remete para o A-21.
4. Contagens: `DUVIDAS.md` l. 19 "21 (A-01 a A-21)"; Grep `A-01 a A-20` em `DUVIDAS.md` e `PLANO.md`: só em notas de histórico datadas (`PLANO.md` §8 "Atualização", frase dos E-052/E-053).
5. A linha "Pressupostos" da Fase 1 do `PLANO.md` tem o A-21.

> **Nota (2026-11-29; E-070).** O A-22 (`.claude\` no git) mudou a contagem: o `DUVIDAS.md` l. 19 diz agora "22 (A-01 a A-22)". A verificação 4 vale para o estado depois do E-056 e antes do E-070; o estado atual verifica-se pelo plano E-070. O texto original fica acima como registo.
