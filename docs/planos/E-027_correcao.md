# E-027 — Plano de correção: falta a tarefa da passagem `VALIDO` → `PRONTO`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo planeador (proposta de reordenação, `PLANO.md` 5.1, ponto 5). Gravidade: corrigir antes de fechar.
> Executa: **planeador**, que corrige o `docs/PLANO.md` e uma frase do `docs/DUVIDAS.md`. O código é do criador, na fase em que a tarefa cair: **não é da Fase 1** (secção 3). Verifica: validador.

## 1. Confirmação

**Confirmado.** O MEGA_PROMPT pede a passagem e a pasta:

- §5.4: "`validados` (ficheiros prontos para entrega por webservice)".
- §7.4: "`VALIDO` → (`CORRIGIDO` → revalidação) → `PRONTO` (cópia em `validados`) → `ENVIADO` …".
- §8.6: "Só se envia a partir de `validados`, e só ficheiros sem erros."

No `docs/PLANO.md` §6 (Fases 1 a 7), nenhuma tarefa escreve em `validados` nem dá o estado `PRONTO`. Grep `PRONTO|validados` no `PLANO.md`:

| Onde | O que diz |
|---|---|
| T1.1, T1.2, DT-09 | A pasta entra no `.gitignore` e na configuração; ninguém escreve lá (`F1_plano.md`, T1.2: "só configurada nesta fase") |
| T2.4 | Estados `COM_ERROS`, `COM_AVISOS` ou `VALIDO`; nada sobre `PRONTO` |
| T5.4 | "Fila e confirmação: só de `validados`"; teste "os bytes enviados têm o SHA-256 do ficheiro em `validados`": consome a pasta, mas ninguém a enche |
| 5.1, ponto 5 | A falha, anotada e não corrigida |

O `DUVIDAS.md` (D-55, PRESSUPOSTO) diz: "A escrita em `validados` e o envio planeiam-se depois da resposta" (à P-28). Ficou adiada sem que nenhuma tarefa a marcasse.

## 2. Causa

As tarefas foram escritas a partir dos requisitos do §8 (receção, validação, conversão, correção, envio, controlo). O ciclo de vida do §7.4 nunca foi passado a tarefas estado a estado. A passagem a `PRONTO` aparece só no §7.4 e no §5.4: o §8.6 trata `validados` como condição do envio e não como ação. Por isso ficou sem tarefa. A D-55 adiou a escrita em `validados` à espera da P-28 sem deixar uma tarefa em aberto.

**A mesma causa noutros estados.** Verificou-se se cada estado do §7.4 é atribuído por alguma tarefa do PLANO §6:

| Estado (§7.4) | Tarefa que o dá, antes desta correção | Ação |
|---|---|---|
| `RECEBIDO` | T1.6 e T1.8, pela DT-04 (o `F1_plano.md` T1.6 nomeia-o) | — |
| `CONVERTIDO` | Nenhuma o nomeia. A T3.4 cria a versão `CONVERSAO` e revalida | Passo 7: nomear na T3.4 |
| `COM_ERROS`, `COM_AVISOS`, `VALIDO` | T2.4 (e T1.8 para `COM_ERROS`) | — |
| `CORRIGIDO` | Nenhuma o nomeia. A T4.1 cria a versão `CORRECAO` e revalida | Passo 8: nomear na T4.1 |
| `PRONTO` | **Nenhuma faz a ação** | Passos 1 a 6: tarefa nova T5.7 |
| `ENVIADO`, `EM_VALIDACAO_S3CP` | Nenhuma os nomeia. A T5.5 guarda o identificador e consulta | Passo 10: nomear na T5.5 |
| `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO` | T5.5 (D-47, A-13) | — |
| `VALIDADO_PARA_TDC` | T5.4, como guarda da fila | Passo 9: passa a ser dado pela T5.7; a T5.4 mantém a guarda |

Em `CONVERTIDO`, `CORRIGIDO`, `ENVIADO` e `EM_VALIDACAO_S3CP` falta só o nome: a ação já está numa tarefa. Em `PRONTO` falta a ação.

## 3. Em que fase

**Na Fase 5**, como T5.7, executada antes da T5.4. Razões:

1. **Não é da Fase 1.** Não existe `VALIDO` antes da T2.4: na Fase 1 um ficheiro sem erros estruturais fica `RECEBIDO` (DT-04). O `F1_plano.md` exclui o envio (secção 0, regra 8) e deixa `validados` só configurada (T1.2). Pôr a tarefa na Fase 1 obrigaria a antecipar estados que essa fase não tem.
2. **Não é da Fase 2.** O critério da Fase 2 é sobre o catálogo e as regras. A cópia para `validados` só serve o envio por webservice (§5.4: "prontos para entrega por webservice"). No caminho (a) da proposta 5.1, em que a equipa envia no portal, não é precisa.
3. **Depende do que a Fase 5 decide.** Depende da P-28 (D-55: `validados` é comum aos PC) e é a entrada da T5.4.
4. **Encaixa na proposta 5.1.** Entra em E3 ("Fase 5 completa"), que já vem depois de E2 (T2.4, que dá `VALIDO`). Na ordem da secção 6, também vem depois da Fase 2.

## 4. Interpretações e decisão técnica

O MEGA_PROMPT não diz o que desencadeia a passagem a `PRONTO`:

- **(a) Ação explícita** de uma pessoa da equipa ("Preparar para envio"), com autor e auditoria.
- **(b) Automática**, logo que a validação dá `VALIDO` ou `COM_AVISOS`.

Não é matéria contabilística nem de interpretação da norma: é o funcionamento da aplicação, que o MEGA_PROMPT deixa em aberto. Por isso fica como decisão técnica, **DT-13 = (a)**, com (b) na coluna "Alternativa", à espera de aprovação como as outras DT. Razões para (a):

- `validados` é comum aos PC (D-55): uma cópia automática pode substituir a de outra pessoa sem ninguém ver.
- No caminho NT2017 da proposta 5.1, o catálogo ainda não foi revisto pela pessoa quando E3 acontece. Um ficheiro `VALIDO` não deve ficar pronto para envio sem alguém o ver.

Duas leituras do MEGA_PROMPT entram na T5.7. São escritas aqui para o validador as conferir:

- **`COM_AVISOS` pode passar a `PRONTO`.** O §8.6 diz "só ficheiros sem erros", e o §7.4 põe `COM_AVISOS` entre os estados que antecedem `PRONTO`.
- **Os períodos 013 e 014 não vão para `validados`.** O §5.4 define `validados` como "prontos para entrega por webservice", e estes períodos nunca se enviam (§4.4; restrição 11). Terminam em `VALIDADO_PARA_TDC` (§7.4).

## 5. Passos (Edit, planeador)

Cada texto atual tem de aparecer exatamente uma vez no ficheiro; se não aparecer, parar.

**Passo 1. `PLANO.md` §4, nova DT-13**, a seguir à linha da DT-12:

`| DT-13 | A passagem a `PRONTO` (cópia para `validados`, MEGA_PROMPT §7.4) é uma ação explícita de uma pessoa da equipa ("Preparar para envio"), com autor e auditoria, e não uma consequência automática da validação (E-027) | O MEGA_PROMPT não diz o que a desencadeia; `validados` é comum aos PC (D-55) e é o que o envio lê; no caminho NT2017 da proposta 5.1 o catálogo ainda não foi revisto quando a Fase 5 é feita | Cópia automática logo que a validação dá `VALIDO` ou `COM_AVISOS` |`

**Passo 2. `PLANO.md`, cabeçalho (l. 4).** `as DT-01 a DT-12 ficam assumidos` → `as DT-01 a DT-13 ficam assumidos`. Também `DUVIDAS.md` l. 5: `as decisões técnicas DT-01 a DT-12 do` → `as decisões técnicas DT-01 a DT-13 do`.

**Passo 3. `PLANO.md` §6, Fase 5, nova linha T5.7**, a seguir à T5.6:

`| T5.7 | **Passagem a `PRONTO` e cópia para `validados`** (`app/envio/validados.py`; MEGA_PROMPT §5.4, §7.4, §8.6; E-027). Executa-se **antes da T5.4**, que a consome. Ação "Preparar para envio" na página do ficheiro (DT-13), só para a última versão e só com o estado `VALIDO` ou `COM_AVISOS` (§8.6: "só ficheiros sem erros"). Copia para `validados\<nome da versão>` os bytes exatos dessa versão, lidos do arquivo (o original do SAP sem alterações segue byte a byte, restrição 4), por um ficheiro temporário e `os.replace`, e confere o SHA-256. Regista na base a versão que ficou pronta e uma linha de auditoria (autor, versão, SHA-256, destino); estado `PRONTO`. Nos períodos 013 e 014 não copia nada: o estado passa a `VALIDADO_PARA_TDC` (§7.4; restrição 11). Se em `validados` já houver um ficheiro com o mesmo nome e outro conteúdo (uma versão anterior, ou uma cópia feita noutro PC: D-55), só o substitui com confirmação explícita, que mostra os dois SHA-256 e fica na auditoria. Uma versão nova do mesmo ficheiro (receção, conversão ou correção) tira-lhe o `PRONTO`: o estado passa a ser o da validação da versão nova | Testes: `COM_ERROS`, `RECEBIDO` e uma versão que não é a última são recusados; `VALIDO` e `COM_AVISOS` ficam `PRONTO`, e o ficheiro em `validados` tem o SHA-256 da versão; num ficheiro do período 014 o estado fica `VALIDADO_PARA_TDC` e nada é escrito em `validados`; com um ficheiro diferente já presente, recusa sem confirmação e substitui com ela, e a auditoria tem os dois SHA-256; repetir a ação com o mesmo conteúdo não escreve; uma versão nova depois de `PRONTO` tira o estado `PRONTO`; a `entrada` e o arquivo não mudam (SHA-256 antes e depois) |`

**Passo 4. `PLANO.md`, T5.4.**
- `Fila e confirmação: só de `validados`, só sem erros;` → `Fila e confirmação: só ficheiros `PRONTO` (T5.7), lidos de `validados`, só sem erros;`
- `períodos 13 e 14 nunca enviados (`VALIDADO_PARA_TDC`);` → `períodos 13 e 14 nunca enviados (`VALIDADO_PARA_TDC`, dado pela T5.7);`
- Na verificação, `ficheiro com erros não entra na fila;` → `ficheiro com erros não entra na fila; um ficheiro cujo conteúdo em `validados` não tem o SHA-256 da versão pronta não entra na fila;`

**Passo 5. `PLANO.md`, Fase 5, "Pressupostos":** acrescentar `DT-13` a seguir a `DT-11` (`…, DT-10, DT-11, DT-13.`).

**Passo 6. `PLANO.md` 5.1.**
- Nota inicial: `Reordena; não muda o âmbito: nenhuma tarefa sai e nenhuma entra.` → `Reordena; não muda o âmbito: nenhuma tarefa sai, e a única que entra (T5.7, E-027) cobre um requisito do MEGA_PROMPT (§7.4, §8.6) que faltava ao plano.`
- Linha E3: `**Fase 5 completa** (T5.1 a T5.6)` → `**Fase 5 completa** (T5.1 a T5.7, com a T5.7 antes da T5.4)`.
- Ponto 5 de "O que isto implica": substituir todo o ponto por `5. **Falha do plano encontrada ao preparar esta proposta (E-027, corrigida):** nenhuma tarefa criava a passagem `VALIDO` → `PRONTO` (cópia para `validados`, MEGA_PROMPT §7.4 e §8.6), de que a T5.4 depende. Entra na Fase 5 como T5.7 (DT-13), antes da T5.4; nesta proposta fica em E3. Não pertence à Fase 1: o estado `VALIDO` só existe a partir da T2.4 (DT-04).`
- §6, nota de abertura: `As tarefas e a sua numeração não mudam.` → `As tarefas e a sua numeração não mudam (a T5.7, acrescentada pelo E-027, executa-se antes da T5.4).`

**Passo 7. `PLANO.md`, T3.4.** `nova versão `CONVERSAO`, original intocado; revalida no NT2026` → `nova versão `CONVERSAO` (estado `CONVERTIDO` até à revalidação, MEGA_PROMPT §7.4), original intocado; revalida no NT2026`.

**Passo 8. `PLANO.md`, T4.1.** `cria versão `CORRECAO` com hash e uma linha de alteração por campo` → `cria versão `CORRECAO` com hash e uma linha de alteração por campo (estado `CORRIGIDO` até à revalidação, MEGA_PROMPT §7.4)`.

**Passo 9.** Coberto pelo passo 4, segunda substituição.

**Passo 10. `PLANO.md`, T5.5.** `identificador guardado logo após a submissão;` → `identificador guardado logo após a submissão (estado `ENVIADO`; `EM_VALIDACAO_S3CP` enquanto as consultas não trouxerem o relatório final; MEGA_PROMPT §7.4, D-46);`.

**Passo 11. `DUVIDAS.md`, D-55, PRESSUPOSTO.** `A escrita em `validados` e o envio planeiam-se depois da resposta.` → `A escrita em `validados` (PLANO T5.7, DT-13) e o envio (T5.4) planeiam-se com este pressuposto. A T5.7 não substitui em `validados` um ficheiro com outro conteúdo sem confirmação explícita, que fica na auditoria. Uma resposta (b) ou (c) muda as duas tarefas.`

## 6. Verificação (validador)

1. `Grep 'PRONTO'` em `docs/PLANO.md`: a T5.7 é a única tarefa que dá o estado; a T5.4 cita a T5.7.
2. Cada estado do MEGA_PROMPT §7.4 aparece em pelo menos uma tarefa do PLANO §6 ou na decisão que a tarefa cita: `RECEBIDO` (DT-04; `F1_plano.md` T1.6), `CONVERTIDO` (T3.4), `COM_ERROS`, `COM_AVISOS` e `VALIDO` (T2.4), `CORRIGIDO` (T4.1), `PRONTO` e `VALIDADO_PARA_TDC` (T5.7), `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS` e `REJEITADO` (T5.5, D-47).
3. A T5.7 tem uma verificação concreta para cada comportamento que descreve (estados recusados e aceites, SHA-256, 013/014, substituição com e sem confirmação, idempotência, versão nova).
4. A DT-13 está no §4 com uma alternativa, e "DT-01 a DT-13" aparece no cabeçalho do PLANO e no `DUVIDAS.md` l. 5.
5. A 5.1 já não diz "nenhuma entra", e a E3 inclui a T5.7.
6. O `F1_plano.md` não foi tocado por este plano: a tarefa não é da Fase 1.
7. O `CLAUDE.md` cita "DT-01 a DT-12" na secção "Estado". Não é documento do planeador: relatado ao gestor.
