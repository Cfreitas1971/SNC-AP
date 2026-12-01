# E-029 — Plano de correção: "os EC e DPPI reais nunca foram validados"

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo planeador (proposta de reordenação). Gravidade: menor.
> Executa: **planeador** (`docs/planos/F1_plano.md` e `docs/PLANO.md` são seus). Verifica: validador.

## 1. Confirmação

**Confirmado.** `docs/planos/F1_plano.md`, l. 39:

> Razão para antecipar as verificações k e l: o MEGA_PROMPT §4.1 e §4.2 nunca foram reverificados com `lxml` (PLANO 1.3, R-13) e os EC e DPPI reais nunca foram validados; se falharem, sabe-se antes de construir a receção.

A frase estava certa quando o plano foi escrito, antes do lote A. Hoje não está. Segundo o gestor, no ponto de entrega A os testes `test_k_99_reportes_validam_no_nt2017` e `test_l_teste_4_2_so_xsd` (`tests/test_xsd_trabalho.py`, l. 269 e 287) passaram:

- **(k):** os 99 reportes validam no NT2017, incluindo os 3 EC e os 3 DPPI.
- **(l):** com `Ano` 2027, no NT2026 falham só os 3 DPPI, pelos elementos `Nivel…`, e os 3 EC, por valores negativos.

O teste (l) confirma a causa do EC pela classe: "valor negativo em campo `DecimalS3CPPositivo`" (I-05 em `docs/DECISOES.md`; l. 303–310 do teste). Não nomeia o campo. O gestor informa que o campo é `PagamentosPrevistosAteFinalAnoCorrente`, como o PLANO 1.3 e 2.3 já diziam.

**Limite.** O planeador não correu os testes: usa o PowerShell só para inspecionar, e o criador está a trabalhar no lote B. Leu o código dos testes (k) e (l) e confirmou que verificam o que o gestor relata. O resultado da execução é o do ponto de entrega A, tal como o gestor o transmitiu.

## 2. Causa

É a mesma do E-025: um estado provisório escrito no presente e sem data ("nunca foram"). Quando o lote A mudou esse estado, ninguém reviu as frases.

A mesma afirmação aparece noutros sítios (Grep `nunca foram|nunca validad|ainda sem|sem validação|não foram validad|reverificad` em `docs/` e no `CLAUDE.md`):

| Onde | Texto | Ação |
|---|---|---|
| `docs/planos/F1_plano.md` l. 39 | "nunca foram reverificados com `lxml`"; "os EC e DPPI reais nunca foram validados" | Passo 1: só esta frase, porque o criador está a usar o plano |
| `docs/PLANO.md` Fase 1, "Riscos" | "EC e DPPI reais ainda sem validação pelos testes da fase (a sessão principal informa que passam no XSD de 2017: 1.3, atualização)" | Passo 2 |
| `docs/PLANO.md` §1.3, primeiro ponto, última frase | "A confirmação formal é a dos testes da Fase 1 (T1.4 k e l; T1.8)." | Passo 3: acrescenta o resultado, como o E-025 previa (verificação 4) |
| `docs/PLANO.md` §2.1, linha "Resultado"; §2.2, n.º 1 e 2 ("[exige validador]"); §2.11 e §3.6 (C-09) | Registo do que a leitura da Fase 0 mostrou, com a fase indicada | Nenhuma: são afirmações datadas da Fase 0, e a marca "[exige validador]" diz que se confirmam na Fase 1. O §1.3 atualizado remete para os testes |
| `docs/planos/E-025_correcao.md` | Texto de um plano já aplicado | Nenhuma: é registo |
| `CLAUDE.md`, "Armadilhas": "nestes dois tipos o XSD de 2026 deve falhar [exige validador]" | Ainda com a marca "[exige validador]" | Não é documento do planeador: relatado ao gestor (a T1.4 l confirma; falta a T1.8, teste 6) |

## 3. Passos (Edit, planeador)

Cada texto atual tem de aparecer exatamente uma vez; se não aparecer, parar. Nenhum passo acrescenta nem retira linhas.

**Passo 1.** `docs/planos/F1_plano.md`, l. 39:
- atual: `Razão para antecipar as verificações k e l: o MEGA_PROMPT §4.1 e §4.2 nunca foram reverificados com `lxml` (PLANO 1.3, R-13) e os EC e DPPI reais nunca foram validados; se falharem, sabe-se antes de construir a receção.`
- novo: `Razão para antecipar as verificações k e l (escrita antes do lote A): o MEGA_PROMPT §4.1 e §4.2 ainda não tinham sido reverificados com `lxml` (PLANO 1.3, R-13), e os EC e DPPI reais ainda não tinham sido validados por nenhum teste; se falhassem, sabia-se antes de construir a receção. Resultado no ponto de entrega A (2026-11-29; E-029): os testes k e l passaram. Os 99 reportes, incluindo os 3 EC e os 3 DPPI, validam no NT2017; com `Ano` 2027, no NT2026 falham só os 3 DPPI (elementos `Nivel…`) e os 3 EC (valores negativos em campos `DecimalS3CPPositivo`).`

**Passo 2.** `docs/PLANO.md`, Fase 1, "Riscos":
- atual: `EC e DPPI reais ainda sem validação pelos testes da fase (a sessão principal informa que passam no XSD de 2017: 1.3, atualização);`
- novo: `EC e DPPI reais: já validados pelos testes T1.4 (k) e (l) do lote A (1.3, atualização; E-029); falta a confirmação pelo validador completo (T1.8, testes 1 e 6);`

**Passo 3.** `docs/PLANO.md`, §1.3, primeiro ponto:
- atual: `A confirmação formal é a dos testes da Fase 1 (T1.4 k e l; T1.8).`
- novo: `A confirmação formal é a dos testes da Fase 1 (T1.4 k e l; T1.8). Os testes T1.4 (k) e (l) passaram no ponto de entrega A (2026-11-29, relatado pelo gestor; E-029). O (l) confirma a causa do EC pela classe ("valor negativo em campo `DecimalS3CPPositivo`"), sem nomear o campo. Falta a T1.8.`

## 4. Verificação (validador)

1. `Grep 'nunca foram|ainda sem validação'` em `docs/planos/F1_plano.md` e `docs/PLANO.md`: 0 ocorrências.
2. No `F1_plano.md` mudou só a l. 39. Comparar o resto do ficheiro com o estado anterior, que o criador está a usar.
3. Correr `.\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py -k "test_k or test_l"` com `tests/fixtures_reais/` presente. Esperado: 2 passados e 0 saltados, como os passos 1 a 3 afirmam. Se não for assim, os passos 1 a 3 estão errados e voltam ao planeador.
4. Os passos não escrevem nenhum valor dos ficheiros reais (P-27): só contagens, nomes de elementos e nomes de tipos do XSD.
