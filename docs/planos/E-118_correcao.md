# E-118, E-120 e E-121 — Plano de correção: o limite do DTAS para 011, a citação da tabela dos pressupostos e a premissa antiga do calendário da E6a

> Planeador, 2026-11-30. Erros registados em `docs/ERROS.md` (l. 130, 132 e 133) pelo validador, na reverificação de E-114 a E-117 (N-1, N-3 e N-4). Gravidade: menor (os três).
> Executa: o planeador (documentos seus: `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F2_plano.md`, `docs/planos/E-117_correcao.md`), **já aplicado** (secção 3). Nada para o criador. Verifica: `validador` (secção 6).
> Fontes lidas: `docs/ERROS.md` (l. 125–133); `docs/planos/E-117_correcao.md` (inteiro); `docs/PLANO.md` (l. 485–616, 627, 661, 665, 731–761; l. 3, fim); `docs/DUVIDAS.md` (l. 3, fim; l. 19; 770–831; 862–867; 1021–1026; 1118–1142; os "Bloqueia" das D-39, D-40, D-58, P-11, P-14, P-15 e P-40); `docs/planos/F2_plano.md` (l. 1–60, 100–109, 753–787, 848–863; cabeçalhos das secções).
> Valores reais: este ficheiro não tem nenhum (datas de calendário e contagens de dias de semana não são valores no sentido da P-27).
> Feriados: não se listam nem se assumem (D-57, P-37). Todas as contagens são de dias de semana (segunda a sexta), feitas com o calendário do PowerShell (secção 6, passo 1).

## 1. Confirmação

**E-118: confirmado.** O `PLANO.md` 5.1, "Conflito de capacidade", ponto 4, (4.2)(b) dizia "com a aprovação depois de 04/12, fica pronto a 18/12 ou depois e não serve 011". Pelo método do próprio ponto 4 (a E6a começa no dia de semana a seguir à aprovação de E2; o DTAS fica pronto no 8.º dia de semana, contando o início como o 1.º): aprovação na segunda 07/12 → início terça 08/12 → DTAS pronto quinta 17/12, com 2 dias de semana (18 e 21/12) até ao prazo de 011; na terça 08/12 → sexta 18/12, com 1 (21/12). A frase só passa a ser verdade a partir da aprovação na quarta 09/12 (DTAS pronto no próprio dia 21/12). A mesma afirmação estava no `DUVIDAS.md`, P-39, (4.2) ("depois de 04/12, não serve 011") e no `E-117_correcao.md`, secção 4, (4.2). A tabela (4.1) saltava de 04/12 para 08/12.

**Mesma causa, encontrada ao confirmar:** a (4.3)(ii) dava os dias livres antes de 08/01 como "3 a 9" (`PLANO.md`) e "3 a 9 dias de semana (conforme a data da aprovação)" (`DUVIDAS.md`, P-39, (4.3)): é o intervalo das linhas de exemplo, não de todas as datas; com a aprovação a 09/12 ou a 10/12 ficam 2 ou 1. E a (4.2)(b) dava "com a aprovação até sexta 04/12, fica pronto quarta 16/12", quando com a aprovação a 02/12 ou a 03/12 fica pronto a 14/12 ou a 15/12.

**E-120: confirmado.** `F2_plano.md` l. 9: "(secção 3, tabela dos pressupostos: o A-18 fica sem objeto; E-115)". A secção 3 do F2_plano é "Lotes, ordem e pontos de entrega" (l. 64); a tabela dos pressupostos com o A-18 (l. 106) está na secção 4.1 ("Pressupostos já registados que esta fase usa", l. 87). As outras secções citadas nas notas da cabeça (2, 13, 4.2, 5.x, 6.x, 7.x) são do próprio F2_plano e batem.

**E-121: confirmado.** `PLANO.md` l. 606 (agora 607), Fase 1, "Perguntas": "decidem o que se faz entre 14/12 e 08/01", quando o `DUVIDAS.md` l. 776 e a 5.1 já dizem "da aprovação de E2 até 08/01" (E-117). A procura pedida (secção 4) encontrou mais frases com a mesma premissa, listadas na secção 3.

## 2. Causa

**E-118:** o limite de (4.2)(b) foi escrito por salto entre linhas de exemplo da tabela (04/12 → 16/12; 08/12 → 18/12), e a frase "depois de 04/12 → 18/12 ou depois" generalizou a linha seguinte da tabela, saltando a segunda-feira 07/12. É também um juízo ("não serve") apresentado como conta: o número de dias que basta para verificar, aprovar e usar o DTAS não está no plano e é da pessoa. A correção dá a conta para cada data de aprovação e deixa o juízo à pessoa, sem mexer no pressuposto ((4.2)(a), nenhum formulário em 011).

**E-120:** erro de citação ao escrever a nota (o "3" é o número da secção do `E-115_correcao.md` onde a alteração está descrita, não a do F2_plano).

**E-121:** a mesma do E-115 e do E-117: textos de calendário escritos no presente que ninguém revê quando o estado muda. O E-117 corrigiu as passagens que falavam do conflito entre a E2 e a E6a, mas (i) não procurou as que davam o início da E6a a 14/12 como facto e não como pressuposto, e (ii) decidiu expressamente não tocar nos "Bloqueia" com "a partir de 14/12" (`E-117_correcao.md`, secção 3, "Não mudam", segundo ponto). Esta correção reverte essa decisão, para que a procura da secção 4 feche sem exceções por explicar.

## 3. O que o planeador mudou (já aplicado)

Nenhuma pergunta passa a respondida; nenhum pressuposto passa a aceite ou recusado; a numeração não muda. A P-39 continua "assumida até resposta" (`DUVIDAS.md` l. 782) e o seu pressuposto do ponto 4 continua (4.1)(b), (4.2)(a), (4.3)(a).

**Linhas.** A única linha nova é a da tabela (4.1) do `PLANO.md` (l. 537): as linhas do `PLANO.md` a partir da 537 avançam uma face às citações anteriores (por exemplo, nos `E-115_correcao.md` e `E-117_correcao.md`). Os outros acrescentos foram feitos dentro de linhas existentes; o `DUVIDAS.md` e o `F2_plano.md` não mudam de número de linhas.

| Erro | Ficheiro e sítio (linhas depois desta correção) | Antes | Depois |
|---|---|---|---|
| E-118 | `PLANO.md` l. 537 (tabela (4.1)) | — | linha nova: "segunda 07/12 \| terça 08/12 \| quinta 17/12 \| quarta 30/12 \| segunda 04/01 \| 4" |
| E-118 | `PLANO.md` l. 543 ((4.2)(b)) | "Com a aprovação de E2 até terça 01/12 … até sexta 04/12, fica pronto quarta 16/12 e sobram 3 … com a aprovação depois de 04/12, fica pronto a 18/12 ou depois e não serve 011." | Para cada data de aprovação, de 30/11 a 09/12, o dia em que o DTAS fica pronto e os dias de semana que sobram até 21/12 (7, 6, 5, 4, 3, 2, 1, 0); "de quinta 10/12 em diante, depois do prazo"; fim de semana = sexta anterior; "Com 0 dias, ou depois do prazo, o DTAS não serve 011; com 1 a 7, quantos dias bastam é da pessoa ao escolher (b), e o plano não fixa um mínimo"; a frase antiga citada entre parênteses como registo (E-118) |
| E-118 | `PLANO.md` l. 545 ((4.3)(ii)) | "(3 a 9)" | "(9 com a aprovação de E2 a 30/11, um a menos por cada dia de semana de atraso na aprovação, nenhum com a aprovação a 11/12; E-118)" |
| E-118 | `DUVIDAS.md` l. 1133 (P-39, (4.1)) | lista sem 07/12 | acrescenta "na segunda 07/12 → início terça 08/12, DTAS quinta 17/12, DDORC quarta 30/12, DFC segunda 04/01" |
| E-118 | `DUVIDAS.md` l. 1134 (P-39, (4.2)(b)) | "… com a aprovação até sexta 04/12, fica pronto quarta 16/12 e sobram 3 …; depois de 04/12, não serve 011." | a mesma lista do `PLANO.md`, em linguagem para a pessoa; "quantos dias bastam é decisão sua, se escolher (b)"; a frase antiga entre parênteses (E-118) |
| E-118 | `DUVIDAS.md` l. 1135 (P-39, (4.3)) | "3 a 9 dias de semana (conforme a data da aprovação)" | "9 com a aprovação a 30/11, um a menos por cada dia de semana de atraso na aprovação (5 a 04/12, 4 a 07/12, 3 a 08/12), nenhum a 11/12 (E-118)" |
| E-118 | `E-117_correcao.md`, fim | — | secção nova "Nota posterior (2026-11-30, correções E-118 e E-121)": o limite errado da (4.2), o "3 a 9" da (4.3), a reversão do "Não mudam", segundo ponto, e a correspondência de linhas do `PLANO.md`. O resto do plano fica como registo |
| E-120 | `F2_plano.md` l. 9 | "(secção 3, tabela dos pressupostos: …)" | "(secção 4.1, tabela dos pressupostos: …)"; no fim da mesma linha, "Revisto ainda em 2026-11-30 pelo plano de correção `docs/planos/E-118_correcao.md` (…)" |
| E-121 | `PLANO.md` l. 607 (Fase 1, "Perguntas") | "decidem o que se faz entre 14/12 e 08/01." | "decidem o que se faz da aprovação de E2 até 08/01 (E-121)." |
| E-121 | `PLANO.md` l. 521 ("Se o tempo não chegar") | "Entre 14/12 e 08/01 tem de caber toda a E6a, …" | "Com o pressuposto da P-39 (ponto 4, (4.1)(b)), entre 14/12 e 08/01 …; com a escolha (4.1)(a), a E6a começa no dia de semana a seguir à aprovação de E2 e tem até 08/01 os dias da tabela …" |
| E-121 | `PLANO.md` l. 526 ("Conflito de capacidade", ponto 2) | "… fica só com a E6a, como o ponto 1 da P-39 propunha;" | acrescenta "(é o pressuposto; a E6a pode começar antes de 14/12, logo após a aprovação de E2, se a pessoa o escolher: ponto 4, (4.1); E-121)" |
| E-121 | `PLANO.md` l. 573 ("O que isto implica", ponto 2) | "As P-43, P-44 e P-45 antes do lote 2 que usam (a partir de 14/12; …)." | "eram precisas antes do lote 2 que as usa, previsto a partir de 14/12; o lote 2 ficou feito a 30/11 com os seus pressupostos, e as três passam a fazer parte da aprovação de E2, com as P-41 a P-48 …" |
| E-121 | idem | "antes do formulário DFC (fim de dezembro)" | "antes do formulário DFC (o último da E6a: a partir de 06/01 com o pressuposto da P-39, ou antes, com a (4.1)(a); E-121)" |
| E-121 | idem | "P-04 (tipos de mensagem do catálogo NT2017) no início de dezembro." | "P-04 … na revisão do catálogo, na paragem de E2 (o catálogo ficou feito a 30/11 com o seu pressuposto; antes dizia-se "no início de dezembro"; E-121)." |
| E-121 | `PLANO.md` l. 575 ("O que isto implica", ponto 4, (i)) | "a janela de dezembro (14/12 a 08/01)" | "(14/12 a 08/01 com o pressuposto da P-39; desde a aprovação de E2, se a pessoa escolher a (4.1)(a) …; E-121)" |
| E-118, E-121 | `PLANO.md` l. 3 | — | nota "Atualizada ainda em 2026-11-30, nas correções E-118, E-120 e E-121 …" no fim da linha |
| E-121 | `DUVIDAS.md` l. 431 (D-39), 440 (D-40), 658 (D-58), 936 (P-14), 943 (P-15), 1142 (P-40), "Bloqueia" | "(E6a …), que começa a / a partir de 14/12/2026" | "… pelo pressuposto da P-39, ou antes: P-39, ponto 4, (4.1); E-121" |
| E-121 | `DUVIDAS.md` l. 783 (P-40), 799 (P-14), 800 (P-15), coluna "Bloqueia" | "a partir de 14/12" | "a partir de 14/12 ou antes (P-39, ponto 4)" |
| E-121 | `DUVIDAS.md` l. 796 (P-11, tabela) e 915 (P-11, "Bloqueia") | "E6a, fim de dezembro" / "(E6a, fim de dezembro de 2026)" | "formulário DFC da E6a, a partir de 06/01 ou antes, P-39, ponto 4" / "(o último da E6a: a partir de 06/01/2027 pelo pressuposto da P-39, ou antes, …; E-121)". Com o pressuposto, o DFC ocupa 06/01 a 08/01 (dias 18 a 20 a partir de 14/12): "fim de dezembro" não batia com nenhum calendário em vigor |
| E-121 | `DUVIDAS.md` l. 776 ("Urgentes") | "antes de a E6a começar a 14/12 (E-115)." | "antes de a E6a começar (a 14/12 pelo pressuposto da P-39, ou antes, se a pessoa o escolher; E-115, E-121)." |
| E-121 | `DUVIDAS.md` l. 831 (nota das exceções à ordem) | "e, com o ponto 4, o que passa de dezembro para janeiro." | "e, com o ponto 4, onde se usa o tempo ganho com a E2, que pode tirar trabalho da janela de janeiro (até 2026-11-30 dizia …: E-117, E-121)." |
| E-121 | `DUVIDAS.md` l. 1126 (P-39, "Pergunta") | "(1) … a par do resto da Fase 2 da norma de 2017 (que ficou feito a 30/11: ponto 4), …"; "(2) Se entre 14/12 e 08/01 não couber tudo" | "(1)" sem o "a par", com a nota "(A proposta punha os formulários a par do resto da Fase 2 …, que ficou feito a 30/11; … podem também começar mais cedo: ponto 4; E-117, E-121.)"; "(2) Se até 08/01 não couber tudo" |
| E-121 | `DUVIDAS.md` l. 1131 (P-39, "O que mudou") | "A janela de 14/12 a 08/01 fica só com os formulários, como no ponto 1." | acrescenta "(é o pressuposto; podem começar antes de 14/12, logo após a sua aprovação da Fase 2: (4.1); E-121)" |
| E-118, E-121 | `DUVIDAS.md` l. 3 | — | nota "Atualizado ainda em 2026-11-30, nas correções E-118 e E-121 …" no fim da linha |
| E-121 | `F2_plano.md` l. 859 (13.4, C-F2-6) | "… o lote 2 não cabe com a E3 e a Fase 4 na mesma janela: ordem de corte da secção 2" | acrescenta "**Registo; sem objeto desde 2026-11-30 (E-117, E-121):** os lotes 1, 2a e 2b ficaram feitos a 30/11, sem cortes (secção 2)" |

**Não mudam (e porquê):** as notas datadas de 2026-11-29 e as passagens já marcadas como registo ou "sem objeto" (lista completa na secção 4); as frases em que 14/12 é a data a partir da qual a aplicação tem de estar utilizável para 011 (P-30), não o início da E6a; a nota histórica da P-18 (`DUVIDAS.md` l. 829), que é condicional ("Se a pessoa aprovar a proposta 5.1 …") e termina numa "Atualização (2026-11-29)" que remete para o `PLANO.md` 5.1; o `E-117_correcao.md`, salvo a nota no fim, e os outros planos de correção, que descrevem o estado de então.

## 4. Procura exaustiva (E-121): o que o validador repete e o resultado esperado

**Ficheiros:** `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F2_plano.md`.

**Padrão** (expressão regular, sensível a maiúsculas):

```
entre 14/12 e 08/01|14/12 a 08/01|a partir de 14/12|começa a 14/12|começar a 14/12|fim de dezembro|a par d[ao] (resto|prioridade 2)|lote 2 que usam|de dezembro para janeiro|não cabe|não cabiam|início de dezembro
```

Comando (PowerShell, só leitura):

```powershell
$re = 'entre 14/12 e 08/01|14/12 a 08/01|a partir de 14/12|começa a 14/12|começar a 14/12|fim de dezembro|a par d[ao] (resto|prioridade 2)|lote 2 que usam|de dezembro para janeiro|não cabe|não cabiam|início de dezembro'
foreach ($f in 'docs\PLANO.md','docs\DUVIDAS.md','docs\planos\F2_plano.md') { $ls = Get-Content -Encoding UTF8 $f; for ($i=0; $i -lt $ls.Count; $i++) { $c = [regex]::Matches($ls[$i], $re).Count; if ($c) { "$f`:$($i+1) x$c" } } }
```

**Resultado esperado: 48 ocorrências** (`PLANO.md` 19, `DUVIDAS.md` 25, `F2_plano.md` 4), cada uma numa destas classes; **nenhuma** apresenta como facto atual a E2 em dezembro a par da E6a, nem o início da E6a a 14/12 ou a janela 14/12–08/01 da E6a sem a dizer pressuposto (ou proposta) e sem a alternativa da (4.1)(a).

| Classe | Ocorrências (linha: n.º de ocorrências, se mais de uma) |
|---|---|
| **R** — registo: nota datada de 2026-11-29, texto marcado "sem objeto", "até 2026-11-30 dizia", "em 2026-11-29 este ponto dizia", estimativa antiga, ou pergunta já respondida | `PLANO.md` 489 (x2, parte de 2026-11-29 antes de "Atualizada em 2026-11-30 (E-117)"), 504, 523, 525, 573 (P-04: "antes dizia-se"), 583, 731 ("Agravado em 2026-11-29", seguido da atualização E-117), 747 (x2, secção 8, atualização de 2026-11-29); `DUVIDAS.md` 829 (nota histórica da P-18), 831 ("até 2026-11-30 dizia"), 1064 e 1069 (P-31, respondida), 1126 (o "a par do resto", dentro de "A proposta punha …, que ficou feito a 30/11"), 1131 (x2: "Em 2026-11-29 este ponto dizia …"); `F2_plano.md` 55 (x2, parágrafo "Sem objeto … fica como registo"), 782 ("Sem objeto desde 2026-11-30"), 859 ("Registo; sem objeto") |
| **P** — pressuposto ou proposta, dito como tal, com a alternativa da (4.1)(a) na mesma frase ou na mesma secção | `PLANO.md` 510 ("PRESSUPOSTO até resposta: a proposta do ponto 1"), 521 ("Com o pressuposto da P-39 …; com a escolha (4.1)(a) …"), 526 (a segunda: "(é o pressuposto; …)"), 567 (dentro de "Com o PRESSUPOSTO da P-39, ponto 4 ((4.2)(a))": "entre 14/12 e 21/12 não cabe" é sobre um formulário em 011 com início a 14/12), 575 ("com o pressuposto da P-39; desde a aprovação de E2 …"), 661 ("ou desde a aprovação de E2"), 761 ("PRESSUPOSTO até resposta"); `DUVIDAS.md` 431, 440, 658, 783, 799, 800, 936, 943, 1142 ("pelo pressuposto da P-39, ou antes" / "ou antes (P-39, ponto 4)"), 776 ("pelo pressuposto da P-39, ou logo após a aprovação de E2"), 1060 ("que são proposta do planeador (P-39)"), 1126 ("Propomos: (1) os formulários do NT2017 de 14/12 a 08/01"), 1131 (a terceira: "(é o pressuposto; …)"), 1136 ("PRESSUPOSTO do ponto 4") |
| **F** — facto atual correto | `PLANO.md` 526 (a primeira: "não há trabalho da E2 entre 14/12 e 08/01"), 573 (P-43 a P-45: "previsto a partir de 14/12; o lote 2 ficou feito a 30/11") |
| **U** — 14/12 como data a partir da qual a aplicação tem de estar utilizável para 011 (P-30), não o início da E6a | `DUVIDAS.md` 681, 821, 1098, 1149 |

Contagem por classe: R 21 (`PLANO.md` 10, `DUVIDAS.md` 7, `F2_plano.md` 4), P 21 (`PLANO.md` 7, `DUVIDAS.md` 14), F 2, U 4; total 48. As linhas 526 e 573 do `PLANO.md` e 1126 e 1131 do `DUVIDAS.md` têm ocorrências de classes diferentes.

**Procuras complementares** (mesmos ficheiros):

- `3 a 9|depois de 04/12|fica pronto a 18/12` → só `PLANO.md` l. 3 e l. 543 (x2) e `DUVIDAS.md` l. 3 e l. 1134, todas a citar a frase antiga como registo ("o limite errado", "Até 2026-11-30 … dizia"). Nenhuma no `F2_plano.md`.
- `antes de a E6a começar` (sensível a maiúsculas) → 4 ocorrências: `PLANO.md` l. 541 (citação entre aspas, dentro da (4.1), na frase "Com (a), as perguntas que o plano dá como precisas … passam a ser precisas no novo início") e l. 573 (sem data); `DUVIDAS.md` l. 19 ("14/12 pelo pressuposto da P-39, ou na aprovação de E2") e l. 776 ("a 14/12 pelo pressuposto da P-39, ou antes").

## 5. Fora do âmbito (para o gestor)

1. `docs/ERROS.md`: passar E-118, E-120 e E-121 a "corrigido e verificado" depois do validador.
2. `docs/planos/E-115_correcao.md`, secção 5: a correspondência de linhas do `PLANO.md` que lá está (feita pelo E-117) fica desatualizada em uma linha a partir da 537 (l. 558 → 559, 572 → 573, 606 → 607, 626 → 627, 742 → 743, 758 → 759). Não toquei nesse plano (é registo, e o pedido não o incluía); a correspondência está aqui e na nota do `E-117_correcao.md`.
3. Nada no código, nos testes, no `CLAUDE.md`, no `docs/DECISOES.md` nem no `MEGA_PROMPT.md`.

## 6. Verificação (o validador repete)

Tudo só de leitura. Linhas de 2026-11-30, depois desta correção; se mudarem, localiza-se pelo texto.

1. **Contas do calendário.** Com uma função que soma N dias de semana a partir do início (o início conta como o 1.º), para cada aprovação de 30/11 a 11/12: início = dia de semana seguinte; DTAS = N 8; DDORC = N 17; DFC = N 20; "sobram" = dias de semana do dia a seguir ao DTAS até 21/12, inclusive; "livres" = dias de semana do dia a seguir ao DFC até 08/01, inclusive. Exemplo:

   ```powershell
   function Add-DiasSemana([datetime]$d,[int]$n){ $c=0; $x=$d; while($true){ if($x.DayOfWeek -ne 'Saturday' -and $x.DayOfWeek -ne 'Sunday'){ $c++; if($c -eq $n){ return $x } }; $x=$x.AddDays(1) } }
   function Get-ProxDiaSemana([datetime]$d){ $x=$d.AddDays(1); while($x.DayOfWeek -eq 'Saturday' -or $x.DayOfWeek -eq 'Sunday'){ $x=$x.AddDays(1) }; $x }
   function Get-ContaDias([datetime]$a,[datetime]$b){ $c=0; $x=$a; while($x -le $b){ if($x.DayOfWeek -ne 'Saturday' -and $x.DayOfWeek -ne 'Sunday'){ $c++ }; $x=$x.AddDays(1) }; $c }
   $ap=[datetime]'2026-11-30'; while($ap -le [datetime]'2026-12-11'){ $i=Get-ProxDiaSemana $ap; $t=Add-DiasSemana $i 8; $o=Add-DiasSemana $i 17; $f=Add-DiasSemana $i 20; "{0:dd/MM} ini {1:ddd dd/MM} DTAS {2:ddd dd/MM} DDORC {3:ddd dd/MM} DFC {4:ddd dd/MM} sobram {5} livres {6}" -f $ap,$i,$t,$o,$f,(Get-ContaDias $t.AddDays(1) ([datetime]'2026-12-21')),(Get-ContaDias $f.AddDays(1) ([datetime]'2027-01-08')); $ap=$ap.AddDays(1) }
   ```

   Esperado (aprovação → início, DTAS, DDORC, DFC, sobram, livres): 30/11 → ter 01/12, qui 10/12, qua 23/12, seg 28/12, 7, 9; 01/12 → qua 02/12, sex 11/12, qui 24/12, ter 29/12, 6, 8; 02/12 → qui 03/12, seg 14/12, sex 25/12, qua 30/12, 5, 7; 03/12 → sex 04/12, ter 15/12, seg 28/12, qui 31/12, 4, 6; 04/12, 05/12 e 06/12 → seg 07/12, qua 16/12, ter 29/12, sex 01/01, 3, 5; 07/12 → ter 08/12, qui 17/12, qua 30/12, seg 04/01, 2, 4; 08/12 → qua 09/12, sex 18/12, qui 31/12, ter 05/01, 1, 3; 09/12 → qui 10/12, seg 21/12, sex 01/01, qua 06/01, 0, 2; 10/12 → sex 11/12, ter 22/12, seg 04/01, qui 07/01, 0, 1; 11/12 → seg 14/12, qua 23/12, ter 05/01, sex 08/01, 0, 0. (Os dias da semana saem na língua do sistema.)
2. **E-118 no `PLANO.md`.** A tabela (4.1) (l. 532–539) tem 6 linhas de dados, incluindo "segunda 07/12 | terça 08/12 | quinta 17/12 | quarta 30/12 | segunda 04/01 | 4", e todas batem com o passo 1. A (4.2) (l. 543) tem, para cada aprovação de 30/11 a 09/12, o dia e o número do passo 1 ("sobram"); diz "de quinta 10/12 em diante, depois do prazo", "Uma aprovação ao sábado ou ao domingo dá o mesmo que a da sexta anterior" e "quantos dias bastam é da pessoa"; não tem a frase "não serve 011" aplicada a uma aprovação com 1 a 7 dias. A (4.3)(ii) (l. 545) diz "9 com a aprovação de E2 a 30/11, um a menos por cada dia de semana de atraso …, nenhum com a aprovação a 11/12".
3. **E-118 no `DUVIDAS.md`.** P-39, (4.1) (l. 1133) inclui "na segunda 07/12 → início terça 08/12, DTAS quinta 17/12, DDORC quarta 30/12, DFC segunda 04/01"; (4.2) (l. 1134) tem a mesma lista do passo 2; (4.3) (l. 1135) tem "5 a 04/12, 4 a 07/12, 3 a 08/12". Todos os números batem com o passo 1.
4. **A P-39 não ficou respondida.** `DUVIDAS.md` l. 782 acaba em "assumida até resposta"; l. 1136 mantém o "PRESSUPOSTO do ponto 4 até resposta: (4.1) (b) …; (4.2) (a) …; (4.3) (a) …"; `PLANO.md` l. 547 mantém "PRESSUPOSTO até resposta (P-39, ponto 4): (4.1)(b) …; (4.2)(a) …; (4.3)(a), margem". A lista de respondidas (`DUVIDAS.md` l. 19, "10 respondidas") não mudou.
5. **E-118 no `E-117_correcao.md`.** A secção 4 está igual (registo); no fim há "## Nota posterior (2026-11-30, correções E-118 e E-121 …)" com os três pontos (o limite da (4.2), a reversão do "Não mudam", a correspondência de linhas).
6. **E-120.** `F2_plano.md` l. 9 contém "(secção 4.1, tabela dos pressupostos: o A-18 fica sem objeto; E-115)" e não contém "secção 3, tabela"; a l. 106 está dentro da secção "### 4.1 Pressupostos já registados que esta fase usa" (l. 87) e tem "A-18 (sem objeto …)". A contagem de linhas do F2_plano não mudou, por isso as citações "l. 10, 51, 79, 173, 345, 390, 563 e 659" da mesma nota continuam certas (`Grep` `A-18` no `F2_plano.md` → as linhas 9, 10, 51, 79, 106, 173, 345, 390, 563 e 659).
7. **E-121, linha da Fase 1.** `PLANO.md` l. 607 contém "decidem o que se faz da aprovação de E2 até 08/01" e não contém "entre 14/12 e 08/01".
8. **E-121, procura exaustiva.** O comando da secção 4 dá 48 ocorrências, nas linhas e com as classes da tabela da secção 4; o validador confere a classe de cada uma pelo texto à volta. As procuras complementares dão o resultado da secção 4.
9. **Sem feriados assumidos.** No texto acrescentado, nenhuma data é dada como dia sem trabalho; as contagens são de dias de semana, e as frases remetem para os dias que a equipa e o criador não trabalhem, por indicar (D-57, P-37).
10. **Sem valores reais e sem caminhos da pasta de utilizador do Windows.** `Grep` `C:\\Users\\[A-Za-z]` em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/F2_plano.md`, `docs/planos/E-117_correcao.md` e neste plano → 0. O texto acrescentado não tem montantes, rubricas com valores nem nomes de ficheiros reais.
11. **Ficheiros que esta correção não tocou:** `CLAUDE.md`, `MEGA_PROMPT.md`, `docs/DECISOES.md`, `docs/ERROS.md`, `docs/planos/E-115_correcao.md`, `app/`, `tests/`, `scripts/` (declaração do planeador; sem commits, não há diff para o provar).

Os E-118, E-120 e E-121 ficam corrigidos quando os passos 1 a 10 passam.
