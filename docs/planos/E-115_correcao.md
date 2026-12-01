# E-115 e E-116 — Plano de correção: o A-18 sem objeto, as perguntas "do fecho da Fase 1" e o cabeçalho do `DECISOES.md`

> Planeador, 2026-11-30. Erros registados em `docs/ERROS.md` pelo validador na reverificação de E-110 a E-113: **E-115** (N-2: `docs/DUVIDAS.md` l. 19, 776 e 1203, o A-18 ainda urgente) e **E-116** (N-3: `docs/DECISOES.md` l. 3, cabeçalho só da Fase 1). Gravidade: menor nos dois.
> Executa: **E-115**, o planeador (documentos seus: `docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F2_plano.md`), **já aplicado** (secção 2). **E-116**, o **criador**, só a l. 3 do `docs/DECISOES.md` (secção 4). Verifica: `validador` (secção 5).
> Fontes lidas: `docs/ERROS.md` (l. 122–128); `docs/DUVIDAS.md` (l. 1–19, 770–791, 829, 1040–1143, 1201–1231); `docs/PLANO.md` (l. 1–6, 485–616, 726–746); `docs/DECISOES.md` (l. 1–12, 60–124; títulos das secções); `docs/planos/F2_plano.md` (l. 1–8; as 10 linhas com `A-18`); `docs/planos/E-054_correcao.md`; `CLAUDE.md` (secção "Estado", l. 15–26); `app/normas/nt2017/regras.yaml` (contagens de `- codigo:` e de `descricao_transcrita: true`); `tests/test_catalogo_nt2017.py` (l. 141–149); `app/web/templates/relatorio.html` (l. 82, só a linha com `A-18`).
> Valores reais: este ficheiro não tem nenhum.

## 1. Confirmação e causa

### E-115 (confirmado)

- **O facto.** O catálogo NT2017 tem 261 regras (`app/normas/nt2017/regras.yaml`: 261 linhas `- codigo:`) e 261 linhas `descricao_transcrita: true` (contado em 2026-11-30 com `Grep` `^\s+descricao_transcrita: true\s*$`). O teste `tests/test_catalogo_nt2017.py::test_descricao_literal_das_261` (l. 141) afirma-o ("fim do A-18"). A I-36 do `docs/DECISOES.md` (lote 2a da Fase 2) diz "A transcrição das 261 descrições (fecha o A-18) …". O planeador não executou o teste: conta o que o validador já verificou no fecho da etapa (`CLAUDE.md`, Estado, l. 19).
- **O A-18** (`DUVIDAS.md`, lista de pressupostos; `PLANO.md` 5.1, "Regras NT2017 dentro do ficheiro", último ponto) é condicional: "se a transcrição … não estiver concluída a 11/12, o relatório de 011 mostra … o resumo". A condição já não se pode verificar. Mesmo assim, antes desta correção, o `DUVIDAS.md` dava-o como urgente (l. 19: "e o A-18, na lista de pressupostos"; l. 776: "as P-32 e P-33 e o A-18 continuam por responder … Alvo: fecho da Fase 1"; l. 1203: "O A-18 é urgente: decide-se no fecho da Fase 1") e o `PLANO.md` também (l. 489: "Continuam sem resposta as P-32 e P-33 e o A-18"; l. 562: "No fecho da Fase 1 …: …, P-32, P-33 e A-18"; l. 596, linha "Perguntas" da Fase 1: "No fecho da Fase 1: as P-32, P-33, P-38, P-39 e P-40 e o A-18").
- **As perguntas "do fecho da Fase 1".** O `PLANO.md` 5.1 ("O que isto implica", ponto 2, l. 562) e a linha "Perguntas" da Fase 1 (l. 596) põem as P-32, P-33, P-38, P-39 e P-40 no fecho da Fase 1 (sexta 04/12); o `DUVIDAS.md` l. 776 dá o mesmo alvo. A Fase 1 está concluída e a pessoa mandou arrancar a Fase 2 em 2026-11-29 (`CLAUDE.md`, Estado, l. 17; instrução citada no `PLANO.md` 5.1, "Conflito de capacidade", ponto 1) sem responder a essas cinco: a tabela de perguntas (`DUVIDAS.md` l. 781–785) tem-nas todas "assumida até resposta". O `DUVIDAS.md` l. 19 não diz "fecho da Fase 1" (a frase do pedido do gestor), mas lista as cinco como urgentes sem dizer quando se decidem; acrescentou-se o momento.

**Causa.** A do E-025, E-029, E-042 e E-053: textos de estado escritos no presente, ligados a um momento do projeto ("fecho da Fase 1", "continuam por responder"), que ninguém revê quando o estado muda. Quando o lote 2a fechou o A-18, a I-36 registou-o no `DECISOES.md`, mas nem o criador (que não escreve nos documentos do planeador) nem o planeador atualizaram o `DUVIDAS.md` e o `PLANO.md`; e o arranque da Fase 2 sem fecho formal da Fase 1 deixou sem data as perguntas marcadas para esse fecho. **A mesma causa afeta:** o `DUVIDAS.md` l. 5 e 772 e o `PLANO.md` l. 4 ("os A-01 a A-38 … ficam assumidos", sem exceção do A-18); o `F2_plano.md`, tabela dos pressupostos (l. 106 depois desta correção: "Relatório provisório … | A-18"); e, fora do âmbito deste plano, o que está na secção 3.

### E-116 (confirmado)

`docs/DECISOES.md` l. 3: "Registo das decisões técnicas da Fase 1. … Atualizado nos lotes A (T1.1 a T1.5) e B (T1.6 a T1.9) e nas correções de erros que se seguiram; …". O ficheiro tem, além das secções da Fase 1 (DT, F1-D, lotes A e B, I-01 a I-25), as da Fase 2: "Decisões do plano da Fase 2 (F2-T; …)" (l. 64, F2-T1 a F2-T12) e as I-26 a I-54 em três secções (l. 81 "Fase 2, lote 1"; l. 96 "Fase 2, lote 2a"; l. 112 "Fase 2, lote 2b e correções E-096 a E-100").

**Causa.** A mesma: o cabeçalho enumera as fases e os lotes do momento em que foi escrito e não foi revisto quando o criador acrescentou as secções da Fase 2. A correção (secção 4) diz como se acrescenta uma fase nova, para não voltar a acontecer em E6a.

## 2. O que o planeador mudou (E-115; já aplicado)

Nenhuma pergunta passa a respondida; nenhum pressuposto passa a aceite ou recusado; o A-18 continua na lista, como registo, com o texto original. A numeração não muda.

| Ficheiro e sítio | Antes | Depois |
|---|---|---|
| `DUVIDAS.md` l. 3 (nota de atualização) | — | nota nova "Atualizado em 2026-11-30, na correção E-115 …" no fim da linha |
| `DUVIDAS.md` l. 5 | "os pressupostos A-01 a A-38 e as decisões técnicas …" | "os pressupostos A-01 a A-38 (menos o A-18, que ficou sem objeto: E-115) e …" |
| `DUVIDAS.md` l. 19 (Resumo) | "pressupostos para aceitação: 38 (A-01 a A-38), assumidos até resposta." e "… e as P-32 e P-33, no topo da tabela de perguntas, e o A-18, na lista de pressupostos para aceitação." | "… assumidos até resposta, menos o A-18, que ficou sem objeto (…; E-115)." e "… e as P-32 e P-33, no topo da tabela de perguntas; estas cinco decidem-se no fecho da etapa E2 (a atual), o mais tardar sexta 11/12 (E-115)." |
| `DUVIDAS.md` l. 772 (cabeça das perguntas) | "(A-01 a A-38), que a pessoa aceita ou recusa um a um." | acrescenta "(o A-18 ficou sem objeto e fica na lista só como registo; E-115)" |
| `DUVIDAS.md` l. 776 ("Urgentes") | "as P-32 e P-33 e o A-18 continuam por responder desde a proposta. Alvo: fecho da Fase 1 (sexta 04/12/2026), o mais tardar sexta 11/12." | as P-32 e P-33 continuam por responder; as cinco estavam para o fecho da Fase 1, que está concluída sem resposta, e passam ao fecho da etapa E2, o mais tardar sexta 11/12, antes de a E6a começar a 14/12; o A-18 ficou sem objeto |
| `DUVIDAS.md` l. 1203 ("Estado" dos pressupostos) | "O A-18 é urgente: decide-se no fecho da Fase 1, com a proposta 5.1 do `PLANO.md` (E-054)." | "assumidos todos …, menos o A-18. **O A-18 ficou sem objeto (2026-11-30, E-115):** …" com a fonte (I-36, catálogo, teste), "facto do projeto, não uma aceitação nem uma recusa da pessoa", e o texto antigo entre parênteses como "Antes" |
| `DUVIDAS.md` l. 1226 (linha do A-18) | coluna "Pressuposto": "Se a transcrição …"; última coluna: "Proposta 5.1: E2 (…)" | "**Sem objeto (2026-11-30, E-115): …** Texto original: se a transcrição …"; última coluna "Nada: sem objeto (E-115). Antes: proposta 5.1, E2 (…)" |
| `PLANO.md` l. 3 (nota de atualização) | — | nota nova "Atualizada em 2026-11-30, na correção E-115 …" no fim da linha |
| `PLANO.md` l. 4 | "os A-01 a A-38 e as DT-01 a DT-13 ficam assumidos" | "os A-01 a A-38 (menos o A-18, que ficou sem objeto: E-115) e …" |
| `PLANO.md` l. 489 (5.1, cabeça) | "Continuam sem resposta as P-32 e P-33 e o A-18." | "Continuam sem resposta as P-32 e P-33; o A-18 ficou sem objeto, porque a transcrição … (`docs/DECISOES.md` I-36; E-115)." |
| `PLANO.md` l. 548 (5.1, PRESSUPOSTO A-18) | texto do pressuposto | o mesmo texto + "**Sem objeto (2026-11-30, E-115):** …" |
| `PLANO.md` l. 562 (5.1, "O que isto implica", ponto 2) | "No fecho da Fase 1, até sexta 04/12, ou o mais tardar até sexta 11/12, antes de a E6a começar: P-38, P-39 (…) e P-40 (…), P-32, P-33 e A-18." | "No fecho da etapa E2 (a atual), o mais tardar até sexta 11/12, antes de a E6a começar: P-38, P-39 (…) e P-40 (…), P-32 e P-33. Estavam para o fecho da Fase 1 …; O A-18 … ficou sem objeto …" |
| `PLANO.md` l. 596 (Fase 1, "Perguntas") | "No fecho da Fase 1: as P-32, P-33, P-38, P-39 e P-40 e o A-18 (…): não bloqueiam …" | as cinco estavam para o fecho da Fase 1 e passam ao fecho da etapa E2, o mais tardar sexta 11/12; "Não bloquearam a execução da Fase 1"; o A-18 ficou sem objeto |
| `PLANO.md` l. 616 (Fase 2, "Perguntas") | — | acrescenta "No fecho de E2 (vindas da Fase 1; …; E-115): P-32, P-33, P-38, P-39 e P-40." |
| `PLANO.md` secção 8 (l. 748, novo) | — | parágrafo "**Atualização (2026-11-30, correção E-115):** …", com a contagem dos assumidos ("os A-01 a A-38 menos o A-18") |
| `F2_plano.md` cabeça (l. 9, nova) e tabela dos pressupostos (l. 106) | "… \| A-18 \|" | "… \| A-18 (sem objeto: as 261 transcritas no lote 2a, I-36; E-115) \|"; a nota da cabeça diz porque as outras 8 referências ao A-18 no plano não mudam |

**Não mudam (e porquê):**

- Notas de atualização antigas que dizem quando o A-18 ou as perguntas entraram: `DUVIDAS.md` l. 3 (a parte "perguntas novas P-29 a P-33 … e A-18"), `PLANO.md` l. 3 (a parte "perguntas novas P-29 a P-34 e A-18" e "a aprovar pela pessoa no fim da Fase 1") e `PLANO.md` secção 8, "Atualização (2026-11-29, Fase 1; E-042)" (l. 732). São registo datado.
- `DUVIDAS.md` l. 829 (nota da P-18): condicional ("Se a pessoa aprovar a proposta 5.1 …") e já com uma "Atualização" que remete para o `PLANO.md` 5.1, ponto 2, agora corrigido.
- `DUVIDAS.md` l. 1048 (P-29) e l. 1066 (P-31): "Bloqueia" de perguntas respondidas, histórico.
- `DUVIDAS.md` l. 611 e 1041 (P-28: "uso … a partir do fim da Fase 1") e `PLANO.md` l. 51 e 519: não falam do A-18 nem das cinco perguntas.
- Cabeçalho da lista "Pressupostos para aceitação (A-01 a A-38)" (`DUVIDAS.md` l. 1201): é o intervalo da numeração; o A-18 continua na lista.
- `F2_plano.md`, as outras 8 referências ao A-18: descrevem o plano do lote 1, o mecanismo do resumo (que fica na aplicação) ou já dizem "fim do A-18".
- Corpo das P-32, P-33, P-38, P-39 e P-40 e as suas linhas na tabela (`DUVIDAS.md` l. 781–785; 1071–1143): nenhum diz "fecho da Fase 1"; ficam "assumida até resposta".

## 3. Fora do âmbito: a mesma causa noutros sítios (para o gestor decidir)

Não se corrigem neste plano: a primeira toca numa pergunta à pessoa e no calendário da 5.1; a segunda é código.

1. **"Conflito de capacidade" (`PLANO.md` 5.1) e P-39, ponto 4 (`DUVIDAS.md` l. 1130–1136).** Partem de que a prioridade 2 de E2 (lotes 2a e 2b) ocupa o criador de 14/12 a 08/01 ao mesmo tempo que a E6a. Em 2026-11-30 a E2 está feita, com os lotes 2a e 2b, e à espera de aprovação (`CLAUDE.md`, Estado, l. 17 e 19; `docs/ERROS.md` E-101 a E-109, "lote 2b", corrigidos e verificados; `docs/DECISOES.md` I-37 e I-42, `APP-ID-01`, e I-50, regras do CPLC, que estavam nos cortes do pressuposto 4b). O mesmo para a linha E2 da tabela da 5.1 ("Prioridade 2 e paragem de E2 até sexta 08/01 (lote 2a até 23/12, lote 2b até 06/01 …)"), para o `DUVIDAS.md` l. 19 ("agora com o ponto 4: o lote 2 da E2 e a E6a não cabem os dois entre 14/12 e 08/01") e para o `CLAUDE.md` l. 22. A premissa do ponto 4 deixou de se verificar, mas a escolha entre (4a) e (4d) e o calendário da E6a são da pessoa: proponho que o gestor registe um erro novo e que o plano de correção reveja a 5.1 e reescreva o ponto 4 da P-39 como facto ("a prioridade 2 ficou feita antes de 14/12"), sem dar a P-39 como respondida. Esta correção não mexeu nessas frases.
2. **Mensagem "(A-18)" na aplicação.** `app/web/templates/relatorio.html` l. 82 mostra "Catálogo provisório: … (A-18)" quando um catálogo tem regras sem transcrição; o `F2_plano.md` l. 563 diz que o mecanismo fica para catálogos futuros, como o do NT2026. O A-18 é só do catálogo NT2017. Se o catálogo NT2026 (E4) usar o mecanismo, o plano de E4 decide o pressuposto que a mensagem cita. Hoje nada a fazer.

## 4. E-116: o que o criador muda (só a l. 3 do `docs/DECISOES.md`)

Substituir a linha 3 inteira pelo texto novo, sem outra alteração no ficheiro.

Texto atual:

```
Registo das decisões técnicas da Fase 1. As marcadas "assumida, à espera de aprovação" ficam assim até a pessoa as aprovar ou recusar (DT-xx em `docs/PLANO.md` secção 4; F1-Dx em `docs/planos/F1_plano.md` secção 3.2). Atualizado nos lotes A (T1.1 a T1.5) e B (T1.6 a T1.9) e nas correções de erros que se seguiram; cada linha que vem de uma correção cita o E-xxx (`docs/ERROS.md`).
```

Texto novo:

```
Registo das decisões técnicas de implementação, uma secção por fase e lote: Fase 1 (lotes A e B) e Fase 2, parte NT2017 (etapa E2 do `docs/PLANO.md` 5.1: lotes 1, 2a e 2b). As DT-xx (`docs/PLANO.md` secção 4), as F1-Dx (`docs/planos/F1_plano.md` secção 3.2) e as F2-Tx (`docs/planos/F2_plano.md` secção 4.2) marcadas "assumida, à espera de aprovação" ficam assim até a pessoa as aprovar ou recusar. As I-xx são decisões que o plano deixou em aberto, numeradas seguidas de uma fase para a outra (I-01 a I-25 na Fase 1, a partir da I-26 na Fase 2). Cada linha que vem de uma correção cita o E-xxx (`docs/ERROS.md`). Quando entra a primeira secção de uma fase ou etapa nova, acrescenta-se aqui.
```

Fontes de cada afirmação do texto novo: títulos das secções do `DECISOES.md` (l. 5, 15, 30, 46, 64, 81, 96, 112); "secção 3.2" do `F1_plano.md`, do cabeçalho atual; "secção 4.2" do `F2_plano.md`, do título da l. 64; I-01 na l. 34 e I-25 na l. 44 (secções da Fase 1), I-26 na l. 85 (primeira da Fase 2).

## 5. Verificação (o validador repete)

Tudo só de leitura. Os números de linha são os de 2026-11-30, depois desta correção; se mudarem, localiza-se pelo texto. **Nota (2026-11-30, correção E-117):** a correção E-117 acrescentou 10 linhas ao `docs/PLANO.md` na 5.1 ("Conflito de capacidade"); as linhas do `PLANO.md` citadas abaixo a partir da 548 passam a: 548 → 558, 562 → 572, 596 → 606, 616 → 626, 732 → 742, 748 → 758 (as l. 3, 4, 51, 489 e 519 não mudam). O `docs/DUVIDAS.md` e o `docs/planos/F2_plano.md` mantêm os números (a E-117 não lhes acrescentou linhas).

**E-115**

1. Facto de partida: em `app/normas/nt2017/regras.yaml`, `Grep` `^- codigo:` (ou `^\s*- codigo:`) → 261; `Grep` `^\s+descricao_transcrita: true\s*$` → 261; `Grep` `descricao_transcrita: false` → 0. `& .\.venv\Scripts\python.exe -m pytest tests/test_catalogo_nt2017.py::test_descricao_literal_das_261 -q` → 1 passed.
2. `Grep` `A-18` em `docs/DUVIDAS.md`: só as l. 3, 5, 19, 772, 776, 1203 e 1226. Em cada uma, fora da parte antiga da l. 3 ("perguntas novas P-29 a P-33 … e A-18"), a mesma frase diz que o A-18 ficou **sem objeto**. Nenhuma diz que é urgente, que está por responder ou que se decide num fecho, salvo dentro do parêntese "(Antes: …)" da l. 1203 e do "Antes:" da l. 1226.
3. `Grep` `A-18` em `docs/PLANO.md`: só as l. 3, 4, 489, 548, 562, 596, 732 e 748. A l. 732 (atualização E-042) e a primeira ocorrência da l. 3 são registo histórico; as outras dizem "sem objeto" na mesma frase. Nenhuma junta o A-18 às perguntas por responder ("continuam sem resposta … e o A-18" → 0; "P-33 e A-18" → 0).
4. `Grep` `(fecho|fim) da Fase 1` em `docs/DUVIDAS.md` e `docs/PLANO.md`: nenhuma ocorrência marca para o fecho da Fase 1 uma decisão ainda por tomar sobre as P-32, P-33, P-38, P-39, P-40 ou o A-18. As que ficam são as que a secção 2 lista ("estavam para o fecho da Fase 1" nas l. 3 e 776 do `DUVIDAS.md` e nas l. 3, 562, 596 e 748 do `PLANO.md`; o resto histórico ou alheio a estas perguntas: `DUVIDAS.md` l. 611, 829, 1041, 1048, 1066, 1203; `PLANO.md` l. 3, primeira ocorrência, l. 51 e 519).
5. O momento novo está nos três sítios: `DUVIDAS.md` l. 19 e 776 e `PLANO.md` l. 562 e 596 dizem "fecho da etapa E2" e "o mais tardar sexta 11/12"; `PLANO.md` l. 616 (Fase 2, "Perguntas") lista as P-32, P-33, P-38, P-39 e P-40 "No fecho de E2".
6. Nenhuma pergunta passou a respondida: no `DUVIDAS.md`, as linhas da tabela das P-32, P-33, P-38, P-39 e P-40 (l. 781–785) acabam em "assumida até resposta"; a lista das respondidas na l. 5 ("P-01, P-02, P-03, P-18, P-27, P-29, P-30 (só quanto às datas), P-31 e P-35") e a contagem da l. 19 ("10 respondidas") não mudaram; o "Resumo" (l. 12–17) não mudou.
7. Contagens: `DUVIDAS.md` l. 5 e 19 e `PLANO.md` l. 4 excluem o A-18 dos assumidos; `PLANO.md` l. 748 termina com "os A-01 a A-38 menos o A-18 e as DT-01 a DT-13."; a linha do A-18 (l. 1226) mantém o texto original depois de "Texto original:".
8. `docs/planos/F2_plano.md`: `Grep` `A-18` → 10 linhas (9, 10, 51, 79, 106, 173, 345, 390, 563, 659); a l. 106 tem "sem objeto"; a nota da l. 9 cita as outras oito com os números certos.
9. Sem valores reais e sem `C:\Users` no texto acrescentado: `Grep` `C:\\Users` em `docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F2_plano.md` e neste plano → 0.

**E-116**

10. `docs/DECISOES.md` l. 3 é igual, carater a carater, ao bloco "Texto novo" da secção 4; `Grep` `Registo das decisões técnicas da Fase 1` → 0.
11. Nada mais mudou no `DECISOES.md`: os títulos `^## ` são os mesmos 8, pela mesma ordem (l. 5, 15, 30, 46, 64, 81, 96, 112), e o número de linhas é o mesmo (123, por `(Get-Content -Encoding UTF8 docs\DECISOES.md).Count` em 2026-11-30).
12. As afirmações do texto novo conferem: `Grep` `^\| I-01 ` → l. 34 e `^\| I-25 ` → l. 44 (secções da Fase 1); `^\| I-26 ` → l. 85 (secção "Fase 2, lote 1"); `F2_plano.md` tem a secção 4.2 com as F2-T; `F1_plano.md` tem a secção 3.2 com as F1-D.

O E-115 fica corrigido quando os passos 1 a 9 passam; o E-116 quando os passos 10 a 12 passam.
