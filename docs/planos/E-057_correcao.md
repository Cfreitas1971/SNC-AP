# E-057 — Plano de correção: a P-34 e a D-26 sem o facto de a CPLC-005 ser informativa

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, reverificação final, N-2). Gravidade indicada: menor.
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`, nota em `docs/planos/E-055_correcao.md`; aplicado nesta data). Verifica: validador.
> Matéria de interpretação da norma: não se escolhe interpretação da CPLC-005; acrescenta-se o facto da fonte e revê-se a coluna "15/02", que é de planeamento.

## 1. Confirmação

**Confirmado na fonte.** Texto extraído (só leitura, `pypdf`, fora do projeto) da página 6 de `dados\NT2026\NT2026n1_Regras de Validacao.cleaned.pdf`:

- "CPLC-005 O CPLC é dependente de tempo devendo contemplar, em ficheiros separados, a correspondência entre contas locais e centrais do Ano N e do Ano N-1. NA NA" — "NA" nas colunas "Estado da regra" e "Tipo de mensagem". O mesmo para a CPLC-003 e a CPLC-004; as CPLC-001, 002 e 006 a 011 são "Ativa Erro".
- O Âmbito (p. 4; L2 l. 65): as colunas "Estado da Regra" (ativa/inativa) e "Tipo de mensagem" (erro/aviso) apresentam "NA" "nas regras em que esta classificação não é aplicável". A L2 classifica as três como informativas (l. 167, 251, 264, 606).
- No documento de 2017 (`dados\NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf`, p. 6) a CPLC-005 tem o mesmo texto e a tabela não tem estas colunas.
- A única regra que cruza outro ficheiro com o CPLC é a BA-019 ("as contas locais do BA estão previstas no CPLC", Ativa, Erro), que a L2 lê como "CPLC do ano" (L2 l. 272, 636).

A D-26, a P-34 (corpo e linha da tabela), a nota a seguir à tabela e o plano E-055 §3 justificavam o "sim" da coluna "15/02" com "a entrega sai sem um ficheiro que a norma pede", sem dizer que a regra não tem tipo de mensagem.

## 2. Causa

Ao criar a P-34 (E-041) e ao justificar a coluna (E-055), o planeador citou o texto da CPLC-005 pela L4 (2017, sem colunas de estado) e pela L2 secção 3 n.º 30 (só o texto), e não pela linha do inventário da L2 (Anexo A), que tem o estado e o tipo. A coluna foi preenchida pelo que a regra pede, sem ver se o S3CP a verifica.

**Outros sítios:** `PLANO.md` Fase 5, "Respostas da pessoa" (cita a CPLC-005 pela RV p. 6, sem o estado): corrigido. A P-03 ("Porquê", l. 696) e o `F1_plano.md` F1-D4 citam a CPLC-005 só para dizer que a resposta à P-03 não a cobre: não afirmam nada sobre o efeito no S3CP; ficam. A CPLC-003 (também "NA") sustenta "o CPLC é a primeira informação do ano" (PLANO T5.4, P-03): a ordem da fila é escolha da aplicação a partir do texto da regra e não depende de o S3CP a verificar; não muda nada.

## 3. Revisão da coluna "15/02" da P-34

A coluna "marca as que podem impedir a entrega do reporte de janeiro de 2027" (introdução da secção de perguntas). Com o facto novo:

| Opção | Valor | Argumento |
|---|---|---|
| A (escolhida) | "sim", com a ressalva "regra informativa" | A fila do arranque de 2027 (Fase 5) é a própria entrega de 15/02/2027, e a resposta decide se essa entrega leva um CPLC ou dois. Com a interpretação (a) e uma resposta tardia, a entrega sai sem um ficheiro que a CPLC-005 descreve, e a equipa teria de pedir ao SAP um ficheiro a mais antes do prazo. O que muda com o "NA" é a consequência: pelo que as fontes mostram, a falta não dá erro nem aviso do S3CP. A ressalva fica na própria célula para a pessoa a ver na tabela |
| B | "risco" | Sem tipo de mensagem, a falta não faz o S3CP rejeitar a entrega. Mas "risco" usa-se nesta tabela para perguntas que não bloqueiam nenhuma fase (P-16, P-24) ou que só decidem a proposta 5.1 (P-29, P-31, P-33); a P-34 bloqueia a Fase 5. E baixaria a prioridade de uma pergunta que, com a resposta (a), muda o que se entrega |

Fica a A: é a leitura que não esconde à pessoa nem a obrigação que a regra descreve nem o facto de o S3CP não a verificar. A escolha é de planeamento (o que a tabela mostra) e não escolhe nenhuma interpretação da CPLC-005. Se o gestor ou a pessoa preferirem a B, muda só a célula e a nota.

## 4. Correção (aplicada)

`docs/DUVIDAS.md`:

- D-26: campo novo "Estado e tipo da regra (E-057)", com o "NA" (p. 6), a frase do Âmbito (p. 4), a falta das colunas em 2017 e a BA-019; conclui "pelo que as fontes mostram, a falta de um CPLC do ano N-1 não aparece no relatório do S3CP como erro nem como aviso; as fontes não dizem se o S3CP a assinala de outra forma".
- P-34, linha da tabela: coluna "15/02" = "sim (regra informativa: ver nota)".
- P-34, corpo: "Porquê" com a regra informativa; "Bloqueia" com a justificação da opção A.
- Nota a seguir à tabela: a razão do "sim" com a ressalva (já não "pela mesma razão da P-03").
- Cabeçalho: nota de atualização.

`docs/PLANO.md`, Fase 5, "Respostas da pessoa": "(RV p. 6; regra informativa, com "NA" no estado e no tipo de mensagem nas regras de 2026, p. 6: E-057)".

`docs/planos/E-055_correcao.md` §3: nota posterior que remete para este plano (o registo do E-055 fica como estava).

## 5. Verificação

1. A D-26 tem "NA", "p. 6" e a BA-019; a P-34 ("Porquê" e "Bloqueia") e a nota a seguir à tabela dizem que a regra é informativa e que a falta não dá erro nem aviso, pelo que as fontes mostram.
2. A célula "15/02" da P-34 tem "sim" com a ressalva; o "Bloqueia" da P-34 justifica-a e diz porque não é "risco".
3. A linha "Respostas da pessoa" da Fase 5 do `PLANO.md` tem o "NA".
4. Na fonte: página 6 do PDF de regras de 2026, linha da CPLC-005, "NA NA".
