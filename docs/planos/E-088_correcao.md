# E-088 a E-091 — Plano de correção: dias sem trabalho, P-30, data alternativa do lote 1 e "P-38, ponto 2" em `docs/PLANO.md`, `docs/DUVIDAS.md` e `docs/planos/F2_plano.md`

> Planeador, 2026-11-29. Erros registados em `docs/ERROS.md` pelo validador (reverificação de E-078 a E-087, novos 1 a 4). Gravidade: menor.
> Executa: planeador (os três ficheiros são do planeador; as correções **já foram aplicadas**). Verifica: `validador`.
> Números de linha: os que o validador cita são os de antes desta correção; as verificações procuram texto, não linhas.
> Diferença face aos planos E-078 e E-080: desta vez a procura da mesma causa fez-se nos três ficheiros inteiros, com os padrões da secção 6, e a secção 6 é a procura que o validador repete, com o resultado esperado de cada padrão.

## Resumo

| Erro | Confirmado? | Causa | Onde se corrigiu |
|---|---|---|---|
| E-088 | Sim, nos 4 sítios citados; nenhum outro | Textos da 5.1, da linha "Riscos" da Fase 4 e da linha 2a do F2_plano escritos antes do E-078 e não revistos com o critério do ponto de partida 5 | `PLANO.md` 5.1 ("Se o tempo não chegar"; "Por prazo", coluna (b) de 011; "Conflito de capacidade", ponto 2), Fase 4 ("Riscos"); `F2_plano.md` secção 2, linha 2a; `DUVIDAS.md` P-18 e nota da P-18 ("8 dias úteis") |
| E-089 | Sim, nos 6 sítios citados e em mais 8 | O E-086 corrigiu a P-30 e o ponto de partida 4, mas não procurou as outras frases que dão a P-30 como respondida ou o 14/12 como dia de trabalho da equipa | `PLANO.md` 5.1 (nota inicial; "Por prazo"; "O que isto implica", ponto 2), Fase 1 ("Perguntas"), §8; `DUVIDAS.md` cabeçalho, "Estado" e "Urgentes" das perguntas, nota da P-18, nota das exceções, P-41, P-42 |
| E-090 | Sim | O `PLANO.md` 5.1 foi escrito com o 16/12 da primeira versão do F2_plano como data alternativa; o E-078 mudou o F2_plano para "senão, quando acabarem" e não alinhou o PLANO | `PLANO.md` 5.1 (tabela, E2; "Conflito de capacidade", ponto 1; "Por prazo"); `DUVIDAS.md` P-39, ponto 4; `F2_plano.md` secção 2, linha 1 |
| E-091 | Sim, nos 6 sítios citados e em mais 2 | O E-080 §5 anunciou a mudança e não a aplicou a todas as referências às paragens | `PLANO.md` 5.1 ("Paragens", tabela 4b), Fase 4 ("Riscos", "Pressupostos"); `DUVIDAS.md` P-14, P-31, P-39 (4b) |

Nenhuma pergunta, dúvida ou pressuposto novo nasce destes quatro erros. As contagens do `DUVIDAS.md` não mudam por eles (mudam pelo E-095, no plano `E-092_correcao.md`).

## 1. E-088 — dias sem trabalho dados como facto de calendário

**Confirmado.** Contra o `PLANO.md` 5.1, ponto de partida 5 ("as fontes lidas não têm um calendário de feriados, e o plano não usa listas de conhecimento geral … Para o planeamento contam-se dias de semana") e a D-57 ("Nenhuma das fontes lidas tem um calendário de feriados"):

- `PLANO.md` 5.1, "Se o tempo não chegar": "com o Natal pelo meio".
- `PLANO.md` 5.1, "Por prazo", 011, coluna (b): "o primeiro envio real cairia na semana do prazo, antes do Natal".
- `PLANO.md` Fase 4, "Riscos": "com o Natal e a prioridade 2 de E2 no mesmo intervalo".
- `F2_plano.md` secção 2, linha 2a: entrega quarta 23/12, verificação 28/12 a 30/12, utilizável 04/01. Pelo calendário (2026-11-29: 23/12 quarta, 24/12 quinta, 25/12 sexta, 28/12 segunda, 31/12 quinta, 01/01 sexta, 04/01 segunda), a linha deixava sem trabalho quatro dias de semana (24/12, 25/12, 31/12 e 01/01) sem o dizer.

**Causa.** Os três textos do PLANO vêm da revisão da 5.1 anterior à retirada da lista de feriados; a retirada (ponto de partida 5) e o E-078 procuraram listas de datas e não procuraram nomes de feriados nem datas omitidas numa contagem. A linha 2a do F2_plano foi dada como "igual" no E-078 (secção 3.1: "As linhas … 2a e 2b da tabela … ficam iguais") sem conferir os dias de semana.

**Mesma causa noutros sítios (procura da secção 6, S1 a S3, nos três ficheiros inteiros).** Encontrados e corrigidos também: `DUVIDAS.md`, P-18 ("janela de 8 dias úteis") e nota da P-18 ("o prazo é de 8 dias úteis"), contagens em "dias úteis" que pressupõem que não há feriados (o número, 8, é o de dias de semana de 11/01 a 20/01 e não muda). Revistos e mantidos: as frases da D-09, D-57, P-35 e P-37 que falam de "dia útil" como conceito da resposta à P-35 ou da pergunta (não contam dias); o texto histórico da P-35 ("o último dia útil para enviar é sexta, 18/12"), que é a pergunta tal como foi feita; "tolerância" em P-37 e D-57 (pergunta) e em A-27 e F2-A5 (comparações numéricas).

**Correção (aplicada).**

- `PLANO.md` 5.1, "Se o tempo não chegar": "em 20 dias de semana, menos os que a equipa e o criador não trabalhem (a indicar: ponto de partida 5; E-088)".
- `PLANO.md` 5.1, "Por prazo", 011, (b): "e o primeiro envio real cairia na semana do prazo."
- `PLANO.md` 5.1, "Conflito de capacidade", ponto 2: a linha 2a do F2_plano citada como "entrega 23/12, verificação nos 3 dias de semana seguintes".
- `PLANO.md` Fase 4, "Riscos": "com a prioridade 2 de E2 no mesmo intervalo e os dias que a equipa e o criador não trabalhem ainda por indicar (5.1, ponto de partida 5, …; E-088; …)".
- `F2_plano.md` secção 2, linha 2a: verificação "os 3 dias de semana a seguir à entrega (pelo calendário, de qui 24/12 a seg 28/12)"; utilizável "o dia de semana seguinte (pelo calendário, ter 29/12)"; "Contam-se dias de semana, sem assumir feriados (D-57): os dias que a equipa, o criador e o validador não trabalhem empurram estas datas e indicam-se à parte"; a versão anterior fica citada (E-088). A linha diz também o estado do lote 2a em 2026-11-29 (entregue e em verificação: E-092 a E-095). A linha 2b (entrega quarta 06/01, verificação 06/01 e 07/01, utilizável sexta 08/01) já contava dias de semana e não muda.
- `DUVIDAS.md`: "8 dias úteis" passa a "8 dias de semana" na P-18 e na nota da P-18.

A mudança de datas da linha 2a não muda nada fora do F2_plano: o `PLANO.md` só citava a verificação do lote 2a, e a opção 4b da P-39 (pressuposto) já dizia que o lote 2a fica no limite, sem folga.

## 2. E-089 — a P-30 dada como respondida por inteiro, ou a subpergunta dada como facto

**Confirmado** nos seis sítios citados: `DUVIDAS.md` "Estado em 2026-11-29" das perguntas (respondidas "P-29, P-30, P-31 e P-35", sem restrição), "Urgentes" ("antes de trabalhar 011 (14/12)" e "As P-29 a P-31 e a P-35 … foram respondidas"), P-42 ("antes de trabalhar 011 (14/12)"); `PLANO.md` 5.1, "Por prazo" ("14/12, o dia em que a equipa começa a trabalhar 011 (P-30)"), "O que isto implica", ponto 2, e Fase 1, "Perguntas" ("As P-29, P-30, P-31 e P-35 foram respondidas").

**Causa.** O E-086 corrigiu a P-30, a sua linha na tabela, o cabeçalho e o ponto de partida 4, e procurou subperguntas sem resposta noutras perguntas (E-080 §7), mas não procurou, nos dois ficheiros, as frases que enumeram a P-30 entre as respondidas nem as que tratam o 14/12 como o dia em que a equipa começa a trabalhar. A resposta à P-30 fixa a data em que **a aplicação tem de estar utilizável**; o dia em que a equipa começa a trabalhar é a subpergunta em aberto.

**Mesma causa noutros sítios (procura da secção 6, S4 e S5).** Além dos seis: `PLANO.md` nota inicial da 5.1 ("as datas … (P-30)"), "O que isto implica", ponto 2 ("antes de a equipa usar a aplicação para 011, a 14/12"), §8, parágrafo das decisões da pessoa ("respondeu às P-29, P-30, P-31 e P-35"); `DUVIDAS.md` cabeçalho, atualização das decisões da pessoa ("P-29, P-30, P-31 e P-35 respondidas"), nota da P-18 ("respondeu às P-29, P-30 e P-35" e "antes de a equipa usar a aplicação, a 14/12"), nota das exceções ("As P-29 a P-31 e a P-35, respondidas"), P-41 ("em uso a partir de 14/12").

**Correção (aplicada).** Em cada enumeração de respondidas, "(a P-30 só quanto às datas …)"; cada "dia em que a equipa trabalha / usa a aplicação" a 14/12 passa a "14/12, a data a partir da qual a aplicação tem de estar utilizável para 011 (P-30)"; no `PLANO.md` 5.1, "Por prazo", diz-se expressamente que o dia em que a equipa começa a trabalhar 011 é a subpergunta em aberto (E-089). Ficam como estão, por já dizerem o certo: o `PLANO.md` l. 4 e 5.1 ponto de partida 4, o `DUVIDAS.md` l. 5 e 19, a P-30 ("Estado") e a sua linha na tabela.

## 3. E-090 — data alternativa do lote 1

**Confirmado.** `PLANO.md` 5.1, tabela, linha E2 ("senão quarta 16/12") e "Conflito de capacidade", ponto 1 ("se não couber, fica utilizável a 16/12"), contra o `F2_plano.md` secção 2, linha 1 ("senão, quando acabarem (a estimativa da primeira versão desta secção era qua 16/12)") e a P-39, ponto 4 ("a primeira versão do plano da Fase 2 estimava quarta 16/12").

**Qual está certa.** A do F2_plano e da P-39: o 16/12 era a estimativa da primeira versão do F2_plano, feita quando o lote 1 ainda não tinha começado (E-078 §1, E-079); com o lote 1 feito e em verificação, a data em que fica utilizável, se não for 14/12, depende de quando acabar o ciclo de verificação e correções, e nenhuma fonte a fixa.

**Mesma causa noutro sítio.** `PLANO.md` 5.1, "Por prazo", 011, (a): "senão a 16/12, com 4 dias de semana até 21/12". Corrigido também. A P-39, ponto 4, não dizia "senão, quando acabar": acrescentado, para os três documentos dizerem o mesmo.

**Correção (aplicada).** A formulação comum nos três documentos: utilizável a 14/12 se a verificação e as correções acabarem antes; **senão, quando acabarem, sem data firme**; 16/12 só como a estimativa da primeira versão do F2_plano, com o efeito (4 dias de semana até 21/12 em vez de 6) no condicional. Sítios: `PLANO.md` 5.1, tabela (E2), "Conflito de capacidade", ponto 1, "Por prazo", 011; `DUVIDAS.md` P-39, ponto 4; `F2_plano.md` secção 2, linha 1 ("utilizável a 16/12 (a estimativa antiga, não uma data firme: E-090), teria 4").

## 4. E-091 — "P-38" sem ponto nas referências às paragens da Fase 4

**Confirmado** nos seis sítios citados: `PLANO.md` 5.1, "Paragens para aprovação" (E6a e E6b, "proposta, P-38"), tabela das opções, 4b ("antes da paragem completa de E6a: P-38"), Fase 4, "Riscos" ("só depois da paragem de E6a (P-38)"); `DUVIDAS.md` P-14, "Bloqueia" ("a parte NT2017 do critério da fase (P-38)"), P-39, (4b) ("antes da paragem completa da P-38").

**Causa.** O E-080 §5 escreveu "As referências às paragens da Fase 4 passam a 'P-38, ponto 2'" e não fez a procura que o provasse.

**Mesma causa noutros sítios (procura da secção 6, S6).** `PLANO.md` Fase 4, "Pressupostos" ("divisão em E6a e E6b e paragens (P-38)"), que junta os dois pontos: passa a "(P-38, ponto 1) … (P-38, ponto 2)". `DUVIDAS.md` P-31, "Estado" ("… duas paragens da Fase 4) … está nas P-38 e P-39"): passa a "P-38 (pontos 1 e 2)". As outras ocorrências de "P-38" sem ponto citam a pergunta inteira (listas de perguntas, linha da tabela, título, cabeçalhos, "As P-38, P-39 e P-40 decidem …") e ficam.

**Correção (aplicada).** Os oito sítios acima (seis citados e dois encontrados) passam a "P-38, ponto 2" (ou "pontos 1 e 2" onde se fala dos dois).

## 5. Cabeçalhos e §8

- `PLANO.md`, cabeçalho (l. 3): frase nova "Atualizada ainda em 2026-11-29, nas correções E-088 a E-091 …", e a da correção E-092 a E-095; l. 4: "D-01 a D-65; perguntas P-01 a P-46" (pelo E-095).
- `PLANO.md` §8: parágrafo novo "**Atualização (2026-11-29, correções E-088 a E-095):**".
- `DUVIDAS.md`, cabeçalho (l. 3): frase nova com as correções E-088 a E-091 e E-092 a E-095.
- `F2_plano.md`, cabeçalho: linha nova "Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-088_correcao.md` …".

## 6. A procura que o validador repete

Comandos na raiz do projeto, só de leitura. Cada um lista linha e contexto; o resultado esperado vem a seguir.

```powershell
Set-Location c:\Dev\EDIA\SNC-AP_Report
$docs = 'docs\PLANO.md','docs\DUVIDAS.md','docs\planos\F2_plano.md'
function Find-Texto($padroes, [switch]$Regex) {
  foreach ($f in $docs) { $n = 0
    foreach ($l in (Get-Content -Encoding UTF8 $f)) { $n++
      foreach ($p in $padroes) {
        $ms = if ($Regex) { [regex]::Matches($l, $p) } else { [regex]::Matches($l, [regex]::Escape($p), 'IgnoreCase') }
        foreach ($m in $ms) { $s = [Math]::Max(0, $m.Index - 90); $e = [Math]::Min($l.Length, $m.Index + $m.Length + 70)
          "{0}:{1} [{2}] ...{3}" -f $f, $n, $p, $l.Substring($s, $e - $s) } } } } }
```

**S1 — nomes de feriados e de épocas.**
`Find-Texto 'Natal','Ano Novo','Ano-Novo','consoada','Reis','Imaculada','Restaura','Implanta','Carnaval','Páscoa','Pascoa','Corpo de Deus','Assunção','Todos os Santos','Sexta-feira Santa','festas','férias','ferias'`
Esperado: **nenhuma linha.**

**S2 — datas de feriados nacionais e as da época de fim de ano.**
`Find-Texto '24/12','25/12','31/12','01/01','08/12','01/12','05/10','01/11','25/04','01/05','10/06','15/08'`
Esperado, e só isto: `PLANO.md` 5.1, "Conflito de capacidade", ponto 1, e `F2_plano.md` secção 2, linha 1 — "(30/11, 01/12 e 02/12)", dias de semana de avanço do lote 1; `F2_plano.md` secção 2, linha 2a — "de qui 24/12 a seg 28/12", dias de semana contados; `DUVIDAS.md` D-11 (citando a D-L2-04) — "data de submissão a partir de 01/01/2027", fronteira de vigência, não dia sem trabalho. Nenhuma destas trata a data como dia sem trabalho.

**S3 — contagens em dias úteis, feriados e tolerâncias.**
`Find-Texto 'dias úteis','dias uteis','feriad','tolerância'`
Esperado: cada linha é uma destas, e nenhuma conta dias com dias sem trabalho por assumir: (i) citação das fontes ("os requisitos … só falam/tratam de dias úteis/feriados nos semanais", 2.4 "Fins de semana", D-09, D-56, D-57, P-35, P-37); (ii) títulos e linhas de tabela da D-57 e da P-37, e o parágrafo histórico do §8 do PLANO que as enumera; (iii) feriados como configuração da equipa (secção 5, 5.1 ponto de partida 5, T5.4, linhas das Fases 5 e 6, D-57, P-37, F2_plano secção 2 "Feriados" e linhas 1 e 2a "sem assumir feriados"); (iv) registos de correções ("feriados retirados", E-078); (v) "tolerância" numérica (A-27, F2-A5). "8 dias úteis" não aparece.

**S4 — a P-30 entre as respondidas.**
```powershell
foreach ($f in $docs) { $n = 0; foreach ($l in (Get-Content -Encoding UTF8 $f)) { $n++
  if (($l -match 'P-30' -or $l -match 'P-29 a P-31') -and $l -match 'respond') {
    "{0}:{1} restrição={2}" -f $f, $n, ($l -match 'só quanto às datas' -or $l -match 'subpergunta') } } }
```
Esperado: todas as linhas com `restrição=True`. Leitura: em cada linha, a frase que enumera a P-30 entre as respondidas (ou "P-29 a P-31") leva "só quanto às datas" ou remete para a subpergunta em aberto **na mesma frase** (a contagem mecânica é por linha; o validador confere a frase).

**S5 — o 14/12 como dia de trabalho da equipa.**
`Find-Texto 'trabalhar 011','trabalhar 012','equipa começa','equipa usar','usar a aplicação','em uso a partir','dia em que a equipa','antes de trabalhar'`
Esperado, e só isto: `PLANO.md` cabeçalho e §8 (descrevem a correção: "não como dia em que a equipa começa a trabalhar"); `PLANO.md` 5.1, "Por prazo", 011 ("em que dia a equipa começa a trabalhar 011 é a subpergunta em aberto da P-30"); `PLANO.md` 5.1, "O que isto implica", ponto 2 ("antes de a equipa usar a prioridade 1 em 011", sem data); `DUVIDAS.md` P-30, "Estado" ("o dia em que a equipa começa a trabalhar cada entrega", como o que a resposta à subpergunta dirá).

**S6 — P-38 sem ponto.**
`Find-Texto -Regex 'P-38(?!, ponto| \(pontos)'`
Esperado: só citações da pergunta inteira — listas de perguntas (PLANO 5.1 "O que isto implica" ponto 2, Fase 1 e Fase 4 "Perguntas"; DUVIDAS "Resumo", "Urgentes", notas a seguir à tabela), a linha da P-38 na tabela, o título da P-38, os cabeçalhos e o §8 (que descrevem o ponto 1 novo). E:
`Find-Texto -Regex 'paragens?[^.;]{0,120}P-38(?!, ponto 2|, pontos 1 e 2| \(pontos 1 e 2)'` → **nenhuma linha.**

**S7 — data alternativa do lote 1.**
`Find-Texto '16/12'`
Esperado: em cada linha, o 16/12 aparece como estimativa da primeira versão do F2_plano ou como hipótese ("teria", "ficariam", "daria"), nunca como data firme; e a mesma linha (ou a frase anterior) diz "quando acabarem/acabar" ou "sem data firme". Sítios: `PLANO.md` cabeçalho, 5.1 tabela (E2), "Conflito de capacidade" ponto 1 (duas: a primeira versão e a hipótese), "Por prazo" 011, §8; `DUVIDAS.md` P-39, ponto 4; `F2_plano.md` secção 2, linha 1 (duas).

**S8 — calendário.** As datas da secção 2 do F2_plano e da 5.1 do PLANO batem com os dias da semana escritos e as contagens são de dias de semana:
```powershell
'2026-12-14','2026-12-16','2026-12-21','2026-12-23','2026-12-24','2026-12-28','2026-12-29','2027-01-06','2027-01-08','2027-01-11','2027-01-20' | % { "$_ " + ([datetime]$_).DayOfWeek }
$d = [datetime]'2026-12-14'; $c = 0; while ($d -le [datetime]'2027-01-08') { if ($d.DayOfWeek -notin 'Saturday','Sunday') { $c++ }; $d = $d.AddDays(1) }; $c   # 20
```
Esperado: segunda, quarta, segunda, quarta, quinta, segunda, terça, quarta, sexta, segunda, quarta; 20.

**S9 — as verificações dos planos E-078 e E-080 continuam a dar o resultado que lá está**, com uma exceção: no E-078 §4, o padrão `'01/12'` comentado na nota final continua a ter só a ocorrência "(30/11, 01/12 e 02/12)"; o `24/12` que agora aparece na linha 2a não estava nos padrões do E-078.

## 7. O que não se conseguiu confirmar

- Não há histórico (não há git): não se pode provar que nenhuma outra frase mudou além das indicadas; o validador compara pelo texto.
- Os dias que a equipa, o criador e o validador não trabalham entre 14/12 e 08/01 continuam por indicar (ponto de partida 5): as datas da linha 2a são as do calendário, sem os descontar.
