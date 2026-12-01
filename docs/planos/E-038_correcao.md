# E-038 — Plano de correção: EC-002 na prioridade 2 (PLANO 5.1)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-3). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`; aplicado nesta data). Verifica: validador.
> Matéria de interpretação da norma: não se escolhe; alinha-se com os pressupostos já registados.

## 1. Confirmação

**Confirmado.** A prioridade 2 da 5.1 tinha "EC-002 e 003". A D-21 (Dados externos) põe a EC-002 entre as regras que dependem de dados que só o S3CP tem, e o seu PRESSUPOSTO (P-25, ponto 4) manda que essas fiquem sempre "não verificada pela aplicação". A T2.6 lote 1 só lista a EC-003.

Fonte da regra: EC-002, "Os códigos de Fonte de Financiamento são validados contra um ficheiro de dados mestre" (regras 2017 p. 17; L4, Anexo A, linha EC-002).

## 2. Causa e divergência entre notas

A lista da prioridade 2 foi feita a partir da L4 2.3 e do Anexo A da L4, que classificam a EC-002 como `F+T` (dentro do ficheiro, com tabela: `FontesFinanciamento_2018.xml`, `_2019.xml`), e não `EXT` (L4 l. 108 lista só BA-009, DOREC-024, DODES-009 e EC-001). A L2 2.7 e a D-21 classificam-na como dependente de dados externos (dados mestre de fontes). O planeador seguiu a L4 sem cruzar com a D-21.

As duas leituras dão o mesmo resultado com os pressupostos atuais, e é por isso que não é preciso escolher:

- com o PRESSUPOSTO da D-21 (P-25, ponto 4), a EC-002 fica "não verificada", motivo "dados só do S3CP";
- com o PRESSUPOSTO da D-25 (P-13), o perfil não tem tabela de fontes (a T1.5 exclui as `FontesFinanciamento`) e a `FonteFinanciamento` valida-se só pelo formato: a EC-002 também não se pode verificar.

O motivo exato que o catálogo guarda para a EC-002 decide-se na T2.3, com as respostas às P-13 e P-25. Se a resposta à P-13 trouxer a tabela de fontes, a EC-002 volta a poder ser implementada.

Outros sítios: a mesma verificação para as outras regras da D-21 (BA-009, BA-010, BA-015, DOREC-024, DODES-009, EC-001, VG-003, VG-005) contra a prioridade 2: BA-010 está só "a parte local"; as outras não estão. Nenhum outro caso.

## 3. Correção (aplicada)

`docs/PLANO.md` 5.1, prioridade 2: "EC-002 e 003" → "EC-003"; a seguir à frase da P-06, a EC-002 fica "não verificada pela aplicação", com o motivo e a ligação às D-21/P-25 (ponto 4) e D-25/P-13.

Contagem (não escrita no PLANO): a lista da prioridade 2 tinha 50 códigos (56 com AI, AFT e PI desdobrados); passa a 49 (55). A 5.1 não dá nenhum número para a prioridade 2; nada nela é incoerente com estas contagens.

## 4. Verificação

1. Na 5.1, a prioridade 2 não contém `EC-002`; a EC-002 aparece só na frase "não verificada pela aplicação", ligada à D-21 (P-25) e à D-25 (P-13).
2. A T2.6 continua a listar só a EC-003 (sem alteração).
