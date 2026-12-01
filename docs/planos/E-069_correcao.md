# E-069 — Plano de correção: a verificação 3 do plano E-066 não pode passar

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (reverificação final, N-1). Gravidade indicada: menor.
> Executa: **planeador** (`docs/planos/E-066_correcao.md` e `docs/planos/E-042_correcao.md`; aplicado nesta data). Verifica: validador (secção 5).
> Nenhum código muda.

## 1. Confirmação

**Confirmado.** `docs/planos/E-066_correcao.md`, secção 5, verificação 3: "Grep `P-01` em `app/core/auditoria.py`: 0; Grep `A-20`: 1." O passo 3 do mesmo plano manda escrever a docstring `"""O autor é a conta Windows da sessão (pressuposto A-20; a resposta à P-01 não fala da identificação)."""`, que contém "P-01". Grep `P-01|A-20` em `app/core/auditoria.py` (2026-11-29): uma linha, a l. 12, com essa docstring. O código está como o passo 3 manda; a verificação é que contradiz o passo.

## 2. Causa

A verificação foi escrita a partir da intenção ("a docstring deixa de dar a P-01 como origem do autor") e não a partir do texto exato que o passo manda escrever. Procurar uma sigla é demasiado largo quando o texto novo continua a citá-la, para dizer que a resposta não cobre o ponto.

**Outros sítios (procura feita).** Em todos os planos de `docs/planos/`, as verificações com contagem esperada (Grep `(Grep|grep).{0,160}:\s*\d+`, Grep `\|\s*\d+\s*\|$` nas tabelas de verificação, e as procuras "em `docs/`") foram repetidas sobre os ficheiros atuais e comparadas com os passos do próprio plano:

| Plano | Verificação | Resultado |
|---|---|---|
| E-025 (1), E-028 (3), E-029 (1), E-037, E-041 (1), E-044 (3), E-051 (1), E-052 (1), E-056 (1), E-058 (1) | Grep de texto antigo num documento concreto: 0 | Passam hoje; nenhum passo do próprio plano escreve o padrão procurado |
| E-034 | Grep `SQLite devolve datas sem fuso` em `app/`: 0 | Passa |
| E-067 (1 a 12) | Grep no `CLAUDE.md` | Passam (`exige validador`, `por esclarecer`, `deve falhar`, `confirmam-se na Fase 1`: 0); nenhum texto "depois" das alterações 1 a 4 contém um padrão que a tabela espera a 0 |
| **E-042** | "Grep `P-18, assumida` em `docs/`: 0 fora de `docs/planos/E-0xx_correcao.md`" | **Não passa, pela mesma razão de fundo:** o `docs/ERROS.md` (linha do E-042) cita "(P-18, assumida)" para descrever o erro. O plano excluiu os planos de correção e não o registo de erros, que existe antes do plano e não se corrige. Não contradiz um passo do próprio plano, mas é uma verificação impossível de passar como escrita |
| E-056 (4) | "`DUVIDAS.md` l. 19 "21 (A-01 a A-21)"" | Passa hoje; deixa de passar com o A-22 (E-070), que muda a contagem. Não é contradição com os passos do E-056: é uma mudança posterior. Nota acrescentada no E-056 |

Nenhum outro plano tem uma verificação que contradiga os seus próprios passos.

## 3. Correção (aplicada pelo planeador; sem reescrever o histórico)

- `docs/planos/E-066_correcao.md`, secção 5, a seguir à verificação 3: nota datada "(2026-11-29; E-069)" que diz porque a verificação 3 não pode passar e a substitui por: Grep `sessão \(P-01\)` em `app/core/auditoria.py`: 0; Grep `pressuposto A-20`: 1; a docstring de `autor_atual` é exatamente a do passo 3. O texto original da verificação 3 fica.
- `docs/planos/E-042_correcao.md`, secção 4: nota datada "(2026-11-29; E-069)" que restringe a procura a `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/planos/F1_plano.md`. O texto original fica; o E-042 continua fechado.
- `docs/planos/E-056_correcao.md`, secção 5: nota datada "(2026-11-29; E-070)" sobre a contagem (ver o plano E-070).

Regra que se segue daqui em diante nos planos do planeador: uma verificação "Grep …: 0" procura a forma exata do texto antigo, nunca uma sigla que o texto novo continua a citar, e diz em que ficheiros procura, sem incluir o `docs/ERROS.md` nem os planos de correção, que citam o texto errado para o descrever.

## 4. O que fica para o criador

Nada. O código do E-066 está como o plano manda.

## 5. Verificação (validador)

1. Grep `sessão \(P-01\)` em `app/core/auditoria.py`: 0. Grep `pressuposto A-20` em `app/core/auditoria.py`: 1.
2. `docs/planos/E-066_correcao.md`: a verificação 3 original continua lá, seguida da nota "(2026-11-29; E-069)".
3. Grep `P-18, assumida` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F1_plano.md`: 0. `docs/planos/E-042_correcao.md` tem a nota "(2026-11-29; E-069)" a seguir à verificação original.
4. Repetir, se quiser, a tabela da secção 2: as verificações listadas como "Passam" passam.
