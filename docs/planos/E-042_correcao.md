# E-042 — Plano de correção: estados desatualizados (mesma causa do E-025 e do E-029)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-7). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado**, nos três pontos:

| | Onde | Texto | Desatualizado porque |
|---|---|---|---|
| (a) | `PLANO.md` §8, "Fecho (2026-11-29)" | respostas P-01, P-02, P-03, P-27; "DT-01 a DT-12" | a P-18 foi respondida e a DT-13 criada (E-027) depois |
| (b) | `F1_plano.md` T1.5, `dia_prazo` | "(P-18, assumida)" | P-18 respondida em 2026-11-29 |
| (c) | `PLANO.md` 2.1, linha "Resultado" | "Não reverificado … EC e DPPI ficam por validar" | os testes T1.4 (a) e (k) do lote A validaram-nos (1.3, atualização; E-029) |

## 2. Causa

A mesma do E-025 e do E-029: textos escritos no presente, sem data, que ficam falsos quando o estado muda. As correções anteriores atualizaram os sítios que o validador apontou, sem procurar os outros da mesma classe.

Procura feita desta vez (Grep em `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/planos/F1_plano.md`):

| Padrão | Resultado |
|---|---|
| `P-18, assumida`, `P-18 (assumida` | só o (b) |
| `DT-01 a DT-12` | `PLANO.md` §8, ponto 1 (lista do que faltava para fechar a Fase 0: histórico, fica) e o "Fecho" (a) |
| `por validar`, `ainda não`, `nunca foram validados` | o (c); no `F1_plano.md` §2, "ainda não tinham sido validados" está no passado e datado (E-029): fica |
| `Falta a T1.8`, `falta a confirmação` | 1.3 e riscos da Fase 1: datados e corretos até ao fecho do lote B |

## 3. Correção (aplicada)

- (a) `PLANO.md` §8: parágrafo "Atualização (2026-11-29, Fase 1; E-042)" a seguir ao "Fecho", com a P-18, a DT-13 e as perguntas novas P-29 a P-34 e A-18. O texto do fecho fica como registo histórico.
- (b) `F1_plano.md` T1.5: "(P-18, respondida em 2026-11-29)".
- (c) `PLANO.md` 2.1, "Resultado": "Na Fase 0: …" e "Atualização (Fase 1, 2026-11-29; E-042): …" (34 carregam; os 99, incluindo EC e DPPI, validam no NT2017 no ponto de entrega A; a confirmação pelo validador completo é a da T1.8).

## 4. Verificação

Grep `P-18, assumida` em `docs/`: 0 fora de `docs/planos/E-0xx_correcao.md`. O "Fecho" do §8 é seguido da atualização. A linha "Resultado" do 2.1 diz a data de cada estado.

> **Nota (2026-11-29; E-069).** Tal como está escrita, a procura acima não dá 0: o `docs/ERROS.md` (linha do E-042, do gestor) cita o texto errado, "(P-18, assumida)", para descrever o erro, e esse registo não se corrige. A verificação passa a ser: Grep `P-18, assumida` em `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/planos/F1_plano.md`: 0 (os documentos que o passo (b) e a procura da secção 2 cobrem). O texto original fica acima como registo; o erro está fechado ("corrigido e verificado") e esta nota não o reabre.
