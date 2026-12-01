# E-005 — Plano de correção: lista das regras marcadas com `*`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (Fase 0, leitura L2, C-L2-1). Gravidade menor.

## 1. Confirmação

**Confirmado por duas leituras independentes; falta a confirmação visual do PDF.**

- MEGA_PROMPT §4.3, última nota: "Regras novas ou alteradas em 2026 (marcadas com `*` no documento): BA-026 a BA-028, DODES-038 a DODES-040, DOREC-025 e DOREC-026, DTAS-006 e DTAS-007, DDORC-013 e DDORC-014, DFC-005, AI-006 a AI-011, AFT-006 a AFT-011, PI-006 a PI-017, além de várias ativadas, desativadas ou reescritas (Anexo I, Tabela 7)." São 37 regras.
- L2 2.3 (documento de regras de 2026, extraído por script em duas reconstruções independentes, com o mesmo conjunto de marcas): 49 regras com `*`. As 12 em falta: BA-024 (p. 9), DOREC-001 a 004 (p. 11), DODES-001 a 003 (p. 13), DODES-004, 005, 007 e 008 (p. 14).
- L1 2.9 (requisitos de 2026, Tabela 7): as mesmas 12 aparecem como "redação alterada": 7.6 (BA-024), 7.10 (DODES-007 e 008), 7.17 (DOREC-001 a 004), 7.18 (DODES-001 a 005).
- Não abri o PDF (a ferramenta de leitura não o renderiza nesta máquina, e esta fase não relê os PDF); a L2 assinala que as marcas `*` devem ser confirmadas visualmente (L2 1.3).

## 2. Causa

O MEGA_PROMPT enumerou as regras com número novo (as 37 de código mais alto de cada ficheiro) e resumiu o resto em "várias ativadas, desativadas ou reescritas", mas apresentou a lista como a das regras "marcadas com `*`". É a leitura (a) da C-L2-1: lista incompleta, não um facto falso sobre as regras listadas. Contribui o facto de os dois documentos de 2026 não marcarem as alterações da mesma maneira: a DFC-005 tem `*` mas não tem linha na Tabela 7; DTAS-001 a 004 têm redação alterada pela Tabela 7 (7.24) sem `*`; a BLC-002 muda de tipo de mensagem sem linha na Tabela 7 (L1 2.9).

## 3. Outros sítios afetados pela mesma causa

| Onde | Efeito |
|---|---|
| MEGA_PROMPT §4.3, última nota | Lista |
| MEGA_PROMPT §8.2, campo "nova ou alterada em 2026" | Um catálogo preenchido pela lista do §4.3 marcaria como inalteradas 12 regras alteradas (e as do DTAS-001 a 004) |
| Testes do conversor e do catálogo | Não podem assumir que só as 37 mudaram |
| Contagens (§8.2; L4 2.2) | Sem efeito: as 12 mantêm os números de 2017 (238 + 37 = 275 continua certo) |
| CLAUDE.md | Sem efeito (não lista regras) |

## 4. Correção

**No `PLANO.md` (feito pelo planeador):** 2.3, "Regras novas ou alteradas" (as 49, as 12 e as três diferenças entre os documentos de 2026); 3.5 (texto atual, facto, evidência, proposta); Fase 2, T2.2: campos "marca `*`" (como está no documento) e "nova ou alterada em 2026" (com a fonte: página do documento de regras ou linha da Tabela 7), e testes "49 com `*`" e "37 nova". `DUVIDAS.md`: D-15 (o que muda nas regras com `*` que já existiam, assumida).

**No `CLAUDE.md` (criador):** nada. O detalhe pertence ao catálogo da Fase 2.

**No MEGA_PROMPT (proposta à pessoa):** o texto de `docs/PLANO.md`, secção 3.5, para a última nota do §4.3.

## 5. Verificação (validador)

1. `docs/PLANO.md`, secção 2.3: lista as 49 regras e nomeia as 12 em falta, com as páginas; conferir contra L2 2.3 e contra L1 2.9 (Tabela 7, linhas 7.6, 7.10, 7.17, 7.18).
2. Se a ferramenta do validador abrir o PDF `dados\NT2026\NT2026n1_Regras de Validacao.cleaned.pdf`, confirmar o `*` nas páginas 9, 11, 13 e 14; se não abrir, registar "não verificado visualmente".
3. `docs/DUVIDAS.md`: D-15 existe e remete para E-005.
4. Na Fase 2: os testes de T2.2 "49 com `*`" e "37 nova" passam.
