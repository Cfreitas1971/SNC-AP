# E-078 e E-079 — Plano de correção: `docs/planos/F2_plano.md`, secção 2 (feriados, P-35, ordem aprovada, contagem de dias)

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md` pelo validador (documentos, erros 1 e 2). Gravidade: corrigir antes de fechar.
> Executa: planeador (o ficheiro é do planeador; a correção **já foi aplicada**). Verifica: `validador`.

## 1. Confirmação

### E-078 — confirmado

`docs/planos/F2_plano.md`, secção 2, na versão anterior:

- l. 39: "Feriados pelo meio: 01/12, 08/12, 25/12, 01/01." Quatro datas dadas como facto, sem fonte.
- l. 43: a avaliação do lote 1 contava "dias úteis" com esses feriados implícitos.

Contra: o `PLANO.md` 5.1, ponto de partida 5 ("o plano não usa listas de conhecimento geral … a lista é configuração fornecida pela equipa", D-57, P-37), e a D-57 (as fontes lidas não têm calendário de feriados; pela restrição 6, a lista não se escreve de memória). A versão anterior do próprio PLANO 5.1 tinha a mesma lista e foi corrigida (a D-57, "Origem", regista-o); o F2_plano foi escrito em paralelo e ficou com ela.

### E-079 — confirmado

Na mesma secção, versão anterior:

1. l. 37: "segunda 21/12/2026 (prorrogação comunicada pelo gestor; se for a resposta da pessoa à P-35, o planeador regista-a)". A P-35 está respondida pela pessoa em 2026-11-29 (`docs/DUVIDAS.md`, P-35, "Resposta": "(b). … O prazo dos dados de novembro de 2026 (011) passa a segunda-feira, 21/12/2026"). Não é comunicação do gestor por registar.
2. l. 48: "O PLANO 5.1 põe a E3 (Fase 5) na mesma janela (aceite até 08/01), e o gestor indicou que a Fase 4 vai entrar no caminho prioritário … O PLANO 5.1 já diz que, se não couberem, cede a E3". Na ordem aprovada (`PLANO.md` 5.1, tabela, linha E3: "a partir de segunda 11/01 … aceite até sexta 29/01 (proposta, P-39)"), a E3 não está na janela de dezembro; a Fase 4 no caminho prioritário é decisão da pessoa (P-31, "Resposta"), não indicação do gestor; e o que cede em dezembro é a P-39, ponto 4, com o pressuposto 4b (`PLANO.md` 5.1, "Conflito de capacidade", ponto 4; `DUVIDAS.md` P-39, "PRESSUPOSTO do ponto 4").
3. l. 43: "Se começar a 07/12 … com 2 a 3 dias úteis para a equipa". Contado até sexta 18/12, o antigo último dia útil do pressuposto (a) da P-35; com a resposta (b), o prazo é segunda 21/12. De segunda 14/12 a segunda 21/12 há 6 dias de semana; de quarta 16/12 a segunda 21/12, 4 (contagem por calendário, 2026-11-29: 14/12 e 21/12 são segunda, 16/12 quarta, 18/12 sexta). Além disso, o cenário "começar a 07/12" deixou de existir: o lote 1 começou a 29/11.

## 2. Causa

O F2_plano e a revisão do `PLANO.md` 5.1 foram escritos ao mesmo tempo, sem que um visse o outro (o PLANO 5.1, "Conflito de capacidade", já o dizia). Na integração da secção 13 do F2_plano, a reconciliação de datas fez-se no PLANO (5.1 e P-39, ponto 4) e a secção 2 do F2_plano ficou na versão original, com as três coisas que a reconciliação já tinha corrigido do lado do PLANO: feriados de memória, a E3 em dezembro e a P-35 por responder. O PLANO 5.1 apontava as diferenças ("O F2_plano lista quatro feriados …; este plano não os usa", "O F2_plano fala também da E3 nesta janela") em vez de as corrigir na fonte.

**Mesma causa noutros sítios.** Procura em `docs/planos/F2_plano.md` de `18/12`, `feriad`, `E3`, `P-35`, `dias úteis`, `01/01`, `25/12`, `08/12`, `Natal`, `gestor indicou` (2026-11-29): fora da secção 2, só a l. 813 (13.4, C-F2-6: "o lote 2 não cabe com a E3 e a Fase 4 na mesma janela"). Fica como está: a 13.4 é o registo das correções propostas ao PLANO, e a 13.0 já diz que a C-F2-6 foi "aplicada, reescrita na reconciliação de datas". No `PLANO.md`, as duas frases da 5.1 que apontavam para a versão antiga do F2_plano ficariam falsas depois da correção: corrigidas também (secção 3).

## 3. Correção (aplicada)

### 3.1 `docs/planos/F2_plano.md`

Cabeçalho: linha nova "Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-078_correcao.md` …".

Secção 2 (só esta secção; o resto do plano não muda):

| Onde | Antes | Depois |
|---|---|---|
| "Datas pedidas" | 21/12 como "prorrogação comunicada pelo gestor" | 21/12 como resposta da pessoa à P-35 (2026-11-29, registada em `docs/DUVIDAS.md`); 14/12 como resposta à P-30; 20/01 como resposta à P-18 |
| Parágrafo novo "Estado do lote 1" | — | Começou domingo 29/11, por ordem do gestor depois de a pessoa mandar arrancar a Fase 2, com a origem citada (instrução da pessoa transmitida ao gestor em 2026-11-29: "Arranca a Fase 2 no perfil NT2017, conforme o plano revisto"); está feito e em verificação pelo validador |
| "Feriados pelo meio: 01/12, 08/12, 25/12, 01/01." | lista de quatro datas | "Feriados": o plano não os lista; a lista é configuração da equipa (D-57, P-37); contam-se dias de semana |
| Linha "1" da tabela | entrega 11/12, uso 16/12, "realista só se começar até 03/12", cenário "07/12" com "2 a 3 dias úteis" | feito (começou 29/11), verificação em curso, utilizável a 14/12 (P-30) se a verificação acabar antes, senão quando acabar; 6 dias de semana até 21/12 se a 14/12, 4 se a 16/12; o texto antigo fica citado como "primeira versão desta secção" |
| "Conflito de capacidade" | a E3 na janela de dezembro; Fase 4 "indicada pelo gestor"; "cede a E3" | Ordem aprovada (P-31): a E3 de 11/01 a 29/01 (proposta, P-39); na janela está a E6a (a divisão da Fase 4 é leitura do planeador: P-38, ponto 1, do E-084); o que cede é a P-39, ponto 4, com o PRESSUPOSTO 4b (só T4.1 e DTAS da E6a em dezembro; DDORC e DFC depois de 08/01, antes de E4; lote 2 com os cortes, pela ordem da lista, que não muda); o lote 2a perde a condição "criador só nesta etapa" e fica no limite (PLANO 5.1, 4b); os cortes decidem-se no ponto de entrega 1 (13.0) |

As linhas "1 (cortes já feitos)", "2a" e "2b" da tabela, a lista de cortes e "Não se cortam" ficam iguais.

### 3.2 `docs/PLANO.md`, 5.1 (consequência)

- "Conflito de capacidade", ponto 1: a frase "O F2_plano lista quatro feriados nesta janela; este plano não os usa" passa a "Este plano e o F2_plano (secção 2, revista pelo E-078) contam dias de semana e não listam feriados"; o resumo das datas do F2_plano passa a "a sua primeira versão dava …"; acrescenta-se o estado do lote 1 (feito e em verificação) e a origem da instrução de arranque (ver o plano `E-080_correcao.md`, secção 9).
- "Conflito de capacidade", ponto 2: "(O F2_plano fala também da E3 nesta janela; …)" passa a "(A primeira versão do F2_plano punha também a E3 nesta janela; a secção 2 foi alinhada com a ordem aprovada pelo E-078 …)".
- Tabela da 5.1, linha E2: estado do lote 1 (feito e em verificação).

### 3.3 `docs/DUVIDAS.md`, P-39, ponto 4 (consequência)

"o plano da Fase 2 estima quarta 16/12" passa a "a primeira versão do plano da Fase 2 estimava quarta 16/12"; o estado do lote 1 e a origem da instrução de arranque entram na mesma frase do ponto 4.

## 4. Verificação

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
$f = 'docs\planos\F2_plano.md'
# feriados e contagens antigas: nada
foreach ($p in '01/12, 08/12','25/12','01/01','08/12','18/12','2 a 3 dias','Feriados pelo meio','comunicada pelo gestor','gestor indicou','E3 (Fase 5) na mesma janela','Se começar a 07/12') { "{0}: {1}" -f $p, (Select-String -LiteralPath $f -SimpleMatch -Pattern $p).Count }   # todos 0
# o que tem de estar
foreach ($p in 'resposta da pessoa à P-35','segunda 11/01 a sexta 29/01/2027','PRESSUPOSTO até resposta (opção 4b)','D-57, P-37','Arranca a Fase 2 no perfil NT2017, conforme o plano revisto','14, 15, 16, 17, 18 e 21/12','16, 17, 18 e 21/12','Está feito e em verificação') { "{0}: {1}" -f $p, (Select-String -LiteralPath $f -SimpleMatch -Pattern $p).Count }   # todos >= 1
# o PLANO deixou de apontar para a versão antiga
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'O F2_plano lista quatro feriados').Count   # 0
(Select-String -LiteralPath docs\PLANO.md -SimpleMatch -Pattern 'O F2_plano fala também da E3').Count       # 0
(Select-String -LiteralPath docs\DUVIDAS.md -SimpleMatch -Pattern 'o plano da Fase 2 estima quarta 16/12').Count   # 0
```

(A única ocorrência de `01/12` que fica no F2_plano é "(30/11, 01/12 e 02/12)", na linha 1 da tabela: os três dias de semana de avanço do lote 1, não um feriado.)

Leitura pelo validador: a secção 2 não afirma nenhum feriado; todas as contagens de dias são de dias de semana e batem com o calendário (14/12 a 21/12: 6; 16/12 a 21/12: 4; 14/12 a 08/01: 20); a E3 aparece só em janeiro; o que cede em dezembro é a P-39, ponto 4 (4b); a resposta à P-35 é da pessoa.
