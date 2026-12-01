# Plano de correção — E-135 (b) (regra de desenho da F4a-T13 fora do "Estado" do `CLAUDE.md`) e E-136 (início da E6a a 14/12 ainda dado como pressuposto)

> Planeador, 2026-11-30. Executa: `criador` (E-135 (b): um acrescento ao `CLAUDE.md`) e planeador (E-136: `docs/DUVIDAS.md` e `docs/PLANO.md`, já aplicado: secção 2.4). Verifica: `validador`.
> Origem: `docs/ERROS.md`, E-135 (l. 147) e E-136 (l. 148) (validador, reverificação de E-131 a E-134). A parte (a) do E-135 foi corrigida pelo gestor e não é tratada aqui.
> Fontes, lidas pelo planeador nesta data: `CLAUDE.md` (secções "Estado", "Arquitetura — o que atravessa vários módulos", "Armadilhas já verificadas"); `docs/planos/E-131_correcao.md` (1.4, 1.5 ponto 4, 1.11, secção 4); `docs/planos/F4a_plano.md` (5.7, parágrafo "Pedidos de outros sítios"; 7.7; secção 2; secção 8; 10.9); `docs/DECISOES.md` (linha F4a-T13); `app/web/origem.py` (`METODOS_SEGUROS`, `SITIOS_ACEITES`, `motivo_de_recusa`); `app/web/main.py` (middleware `recusar_pedidos_de_outros_sitios`, l. 277–278; rotas l. 324, 364, 369, 428, 461); `app/web/correcao.py` (rotas l. 306, 315, 340); `tests/test_web_origem.py` (l. 212); `.venv\Lib\site-packages\starlette\middleware\trustedhost.py` (l. 40–64); `docs/DUVIDAS.md` (D-39, D-40, P-11, P-14, P-15, P-30, P-39 com a resposta de 2026-11-30, notas "Estado" e "Urgentes"); `docs/PLANO.md` (cabeça, 5.1, Fase 4, secção 8).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**.

## 0. Resumo

| Erro | Causa | Correção | Quem |
|---|---|---|---|
| E-135 (b) | **Erro do plano** (`E-131_correcao.md` secção 4): pôr a linha no `CLAUDE.md` ficou "do gestor, no fim do lote", sem texto nem secção fixados; o texto acabou só no "Estado", que se reescreve em cada fase, e só com o mecanismo, sem as três regras de desenho | Um ponto novo na secção "Arquitetura — o que atravessa vários módulos", com o texto exato da 1.3 | criador |
| E-136 | **Erro de execução do planeador**: ao registar a resposta à P-39, ponto 4, (4.1)(a), atualizou-se a D-58, a P-40, as notas e a 5.1 em parte, mas não se procuraram as frases que o E-121 tinha posto em "pelo pressuposto da P-39, ou antes" | As 9 passagens com texto corrente passam a dizer que a E6a começou a 01/12, com o lote em que cada pergunta é precisa; as passagens que já estão marcadas como registo ficam | planeador (aplicado) |

Nenhuma dúvida, pergunta ou pressuposto novo. Nenhuma decisão nova. A religação de DNS fica como nota para a pessoa (1.5), sem correção decidida.

---

## 1. E-135 (b) — regra de desenho da F4a-T13 no `CLAUDE.md`

### 1.1 Confirmação

Confirmado, e um pouco mais largo do que o registo diz. No `CLAUDE.md` atual, `F4a-T13` só aparece no "Estado" (l. 17, 19 e 21). A l. 19 diz que os pedidos de outros sítios com método que não seja GET, HEAD ou OPTIONS são recusados e que o servidor aberto só fica protegido depois de reiniciado. **As três regras de desenho não estão no `CLAUDE.md` em lado nenhum**, nem no "Estado": "nenhuma rota que mude estado aceita `GET`", "nada de `no-referrer`" e "uma rota `POST` nova fica protegida sem código próprio". Procurei `Referrer`, `no-referrer` e `Sec-Fetch` no `CLAUDE.md`: nada. As regras estão no `docs/planos/F4a_plano.md` 5.7 e no `docs/DECISOES.md` (linha F4a-T13), que uma sessão nova não lê se não estiver a trabalhar nessa etapa.

O código bate com as regras. A verificação é um só middleware (`app/web/main.py` l. 277–278) que chama `motivo_de_recusa` (`app/web/origem.py`). `METODOS_SEGUROS` é `{"GET", "HEAD", "OPTIONS"}` e `SITIOS_ACEITES` é `{"same-origin", "none"}`. Nenhum ficheiro de `app/` contém `referrer`. As rotas `GET` de hoje são `/`, `/ficheiros/{id}`, `/catalogo` e `/ficheiros/{id}/formulario`; as que gravam são `POST`. O teste que percorre todas as rotas `POST` existe: `tests/test_web_origem.py::test_todas_as_rotas_post_recusam_pedidos_de_fora_e_nada_muda` (l. 212).

### 1.2 Causa

A causa está no plano. A secção 4 do `E-131_correcao.md` dizia: "a linha 'todos os pedidos que mudam estado passam pela verificação de origem (F4a-T13)' nas 'Armadilhas' ou na 'Arquitetura' é do gestor, no fim do lote". Não fixava a secção nem dava o texto exato. A frase proposta também só nomeava o mecanismo, não as três regras de desenho, e são essas regras que um agente de uma fase futura tem de respeitar sem ler o plano da E6a. O gestor pôs o que tinha, uma frase sobre o mecanismo, no sítio que atualiza em cada lote.

**A mesma causa noutros sítios.** Procurei, nos planos de correção `docs/planos/E-1*_correcao.md`, outras passagens que mandam pôr no `CLAUDE.md` uma regra que vale para além da fase. Encontrei duas além do E-131. O `E-101_correcao.md` remete para o `F2_plano.md` 13.5, que dava o texto das armadilhas da Fase 2. O `E-112_correcao.md` dá o texto exato e a secção ("Armadilhas"). Só o E-131 deixou a linha sem texto nem secção fixados. **Regra para os próximos planos:** quando um plano manda pôr no `CLAUDE.md` uma regra que vale para além da fase, dá o texto exato e uma secção que não seja "Estado".

### 1.3 Correção (criador): acrescento ao `CLAUDE.md`

**Onde:** secção "## Arquitetura — o que atravessa vários módulos", como **último ponto da lista**, logo a seguir ao ponto que começa por `- **Envio.**` e antes de `## Armadilhas já verificadas`.

**Porquê "Arquitetura" e não "Armadilhas":** as "Armadilhas" guardam factos verificados nas fontes e nos ficheiros reais. Isto é uma regra de desenho que atravessa vários módulos: vale para todas as rotas de `app/web/`, as de hoje e as futuras, incluindo o envio da Fase 5, que é o ponto anterior da mesma lista. É o critério do título da secção.

**Texto exato** (uma linha, em Markdown, com a mesma forma dos outros pontos):

```markdown
- **Pedidos de outros sítios (F4a-T13, E-131).** Um só middleware em `criar_app` (`app/web/main.py`; a regra em `app/web/origem.py`) recusa com 403, antes de a rota correr, os pedidos com método que não seja `GET`, `HEAD` ou `OPTIONS` vindos de outra página: aceita só `Sec-Fetch-Site` `same-origin` ou `none` e, na falta dele, `Origin` igual a `<esquema>://<Host>`; sem nenhum dos dois (o `TestClient`, um script local) aceita. Regras de desenho que daqui decorrem: (1) nenhuma rota que mude estado aceita `GET` (os `GET`, `HEAD` e `OPTIONS` passam sem verificação); (2) nenhuma página define `Referrer-Policy: no-referrer` nem `<meta name="referrer" content="no-referrer">` (um navegador sem `Sec-Fetch-Site` mandaria `Origin: null` nos pedidos da própria aplicação, e seriam recusados); (3) uma rota `POST` nova, como a do envio da Fase 5, não leva verificação própria: fica protegida pelo middleware e entra sozinha em `tests/test_web_origem.py::test_todas_as_rotas_post_recusam_pedidos_de_fora_e_nada_muda`. Não protege contra a religação de DNS (`docs/planos/E-131_correcao.md` 1.11): tratar antes do envio real, com decisão da pessoa.
```

**Não muda:** o "Estado" (é do gestor; a frase da l. 19 pode ficar ou sair na próxima reescrita, à escolha dele, porque a regra deixa de depender dela). Também não mudam as outras secções do `CLAUDE.md`, o `MEGA_PROMPT.md`, o `docs/DECISOES.md`, o código e os testes.

### 1.4 Verificação (validador)

1. **Sítio:** no `CLAUDE.md`, o ponto que começa por `- **Pedidos de outros sítios (F4a-T13, E-131).**` existe **uma vez**, entre a linha `## Arquitetura — o que atravessa vários módulos` e a linha `## Armadilhas já verificadas`, e a seguir ao ponto `- **Envio.**`. Prova, em PowerShell:
   ```powershell
   $l = Get-Content -Encoding UTF8 'CLAUDE.md'
   $a = [array]::IndexOf($l, '## Arquitetura — o que atravessa vários módulos')
   $b = [array]::IndexOf($l, '## Armadilhas já verificadas')
   $p = (0..($l.Count-1)) | Where-Object { $l[$_].StartsWith('- **Pedidos de outros sítios (F4a-T13, E-131).**') }
   $e = (0..($l.Count-1)) | Where-Object { $l[$_].StartsWith('- **Envio.**') }
   "$a $e $p $b"   # tem de dar a < e < p < b, com um só valor em p
   ```
2. **Texto:** a linha é igual, carater a carater, ao bloco da 1.3 (sem as cercas ```` ``` ````). Contém `GET`, `HEAD`, `OPTIONS`, `same-origin`, `none`, `no-referrer`, `Origin: null` e o nome do teste.
3. **Coerência com o código:** os valores citados batem com `app/web/origem.py` (`METODOS_SEGUROS`, `SITIOS_ACEITES`). O teste citado existe em `tests/test_web_origem.py`. A regra é a mesma da linha F4a-T13 do `docs/DECISOES.md` e do 5.7 do `F4a_plano.md`.
4. **Nada mais mudou:** a diferença do `CLAUDE.md` antes e depois é só esta linha (e a linha em branco, se houver). `MEGA_PROMPT.md`, `docs/DECISOES.md`, `app/` e `tests/` ficam iguais.

### 1.5 Nota para a pessoa: religação de DNS (sem correção decidida)

A correção não é decidida aqui. Isto completa o `E-131_correcao.md` 1.11, para que o gestor o possa levar à pessoa.

- **O risco.** Uma página de um sítio na Internet pode pôr o seu nome a apontar para `127.0.0.1` depois de carregada. Para o navegador, os pedidos dessa página à aplicação passam a ser da mesma origem: `Sec-Fetch-Site: same-origin`, e `Origin` igual ao `Host`, que é o nome do sítio. A F4a-T13 aceita-os. Ao contrário do E-131, a página consegue também **ler** as respostas, isto é, as páginas da aplicação com valores dos ficheiros reais. Na Fase 5, poderia carregar no botão do envio.
- **O que se confirmou nesta sessão.** A aplicação não confere o `Host`: não há `TrustedHostMiddleware` nem outra verificação em `app/`; procurei `TrustedHost` no projeto e só aparece em `docs/`. O `TrustedHostMiddleware` do Starlette instalado compara só o nome do anfitrião, sem a porta (`trustedhost.py` l. 41–50), e responde 400 a um nome fora da lista. O resto do mecanismo do ataque é conhecimento geral do planeador e **não foi verificado em fonte nem experimentado**.
- **As opções que vão à pessoa:**
  - (a) Aceitar só os nomes `127.0.0.1` e `localhost`, ou a lista que vier da configuração (`SNCAP_ANFITRIAO`), com o `TrustedHostMiddleware`, sem dependência nova. Efeito: só esses nomes funcionam na barra de endereço. Os 10 `TestClient(...)` de `tests/` (contados nesta data) usam `Host: testserver` e passam a precisar desse nome na lista de teste, ou de `base_url` própria.
  - (b) Não tratar e aceitar o risco enquanto o envio for só `simulado`.
  - (c) Tratar no plano da Fase 5, antes de o modo real poder ser ligado.
- **Recomendação do planeador**, que não é decisão: (a) ou (c), mas sempre antes de a pessoa poder ligar o modo real, porque aí uma submissão é uma entrega oficial (restrição 1).
- Não se registou pergunta nova em `docs/DUVIDAS.md`, porque isso não foi pedido nesta correção. Se o gestor quiser que vá à pessoa por escrito, é uma P-49 que o planeador redige com estas três opções.

---

## 2. E-136 — o início da E6a ainda dado como "14/12 pelo pressuposto da P-39, ou antes"

### 2.1 Confirmação

Confirmado nas 7 passagens citadas: `docs/DUVIDAS.md` D-39 (l. 431), D-40 (l. 440), P-14 (l. 966), P-15 (l. 973), as linhas P-14 e P-15 da tabela (l. 828 e 829), e `docs/PLANO.md` l. 662 ("Riscos" da Fase 4). Todas tinham o texto que o E-121 lhes deu ("a partir de 14/12/2026 pelo pressuposto da P-39, ou antes"). Mas a resposta da pessoa à P-39, ponto 4, (4.1)(a) (`docs/DUVIDAS.md`, P-39, "Resposta (2026-11-30, em parte)") diz que a E6a arranca já, com o primeiro dia de trabalho terça 01/12. O `docs/planos/F4a_plano.md` (secções 2, 3 e 8) diz também que os lotes 2 (DDORC) e 3 (DFC) não se executam sem nova indicação da pessoa.

### 2.2 Causa

Foi um erro de execução do planeador ao registar as respostas de 2026-11-30. Atualizei a D-58, a P-40, a cabeça, o Resumo, as notas "Estado" e "Urgentes" e a 5.1 do `PLANO.md` em parte. Não procurei as frases que o E-121 tinha posto em "pelo pressuposto da P-39, ou antes". O E-121 deixou essas frases à espera de uma resposta, e a resposta, quando veio, não as foi buscar.

**A mesma causa noutros sítios.** Procurei em `docs/` fora de `docs/leituras/`, de `docs/planos/E-*`, do `docs/ERROS.md` (não é do planeador) e dos planos de fases fechadas (`F0_revisao_CLAUDE.md`, `F1_plano.md`, `F2_plano.md`). Usei os padrões `pressuposto da P-39`, `ou antes`, `a partir de 14/12`, `começa a 14/12`, `14/12 a 08/01`, `entre 14/12 e 08/01`, `06/01`, `se a pessoa o escolher`, `se a pessoa escolher a (4.1)`, `logo após a aprovação de E2` e `antes de a E6a começar`, nos ficheiros `DUVIDAS.md`, `PLANO.md`, `DECISOES.md` e `planos/F4a_plano.md`. Classifiquei cada ocorrência:

| Classe | Onde | O que se faz |
|---|---|---|
| **R** — resto, texto corrente (o E-136) | `DUVIDAS.md` l. 431, 440, 828, 829, 966, 973; `PLANO.md` l. 662 | corrigido (2.3) |
| **R** — resto, texto corrente (**mais**, encontrado na procura) | `DUVIDAS.md` P-11 "Bloqueia" (l. 945: "a partir de 06/01/2027 pelo pressuposto da P-39, ou antes") e linha P-11 da tabela (l. 825: "a partir de 06/01 ou antes"); P-30 "Estado" (l. 1090: as datas de E6a "14/12 a 08/01" ditas "proposta do planeador", sem dizer que a resposta as substituiu); `PLANO.md` 5.1, "Porquê E6a antes de E3" (l. 517: "pode começar logo após a aprovação de E2, se a pessoa o escolher"), "Conflito de capacidade", ponto 2 (l. 526: "é o pressuposto; a E6a pode começar antes de 14/12 … se a pessoa o escolher") e "O que isto implica", ponto 4 (i) (l. 575: "14/12 a 08/01 com o pressuposto da P-39; desde a aprovação de E2, se a pessoa escolher a (4.1)(a)") | corrigido (2.3) |
| **H** — registo marcado como tal | `DUVIDAS.md` l. 806 (nota com o título "Urgentes (até 2026-11-30, registo; …)"); `PLANO.md` l. 573 (depois de "O texto seguinte é o de antes destas respostas"), l. 521 e 547 (parênteses "Até 2026-11-30 …"), secção 8 (atualizações datadas, l. 748, 752, 762), cabeças dos dois ficheiros | fica |
| **Q** — texto da pergunta posta à pessoa, respondida logo a seguir | `DUVIDAS.md` P-39, "Pergunta" (l. 1156) e "O que mudou" (l. 1161); P-39 "PRESSUPOSTO … (histórico quanto a (4.1) e (4.2))" (l. 1166); `PLANO.md` 5.1, ponto 4, (4.1) a (4.3) (l. 530–545), com o "Respondido em parte" no título do ponto 4 | fica (é o que a pessoa leu ao responder) |
| **U** — 14/12 como a data em que a aplicação tem de estar utilizável para 011 (P-30), não o início da E6a | `DUVIDAS.md` l. 682, 845, 850, 1128, 1181, 1188; `PLANO.md` l. 498, 499, 509 | fica (E-089) |

Não houve ocorrências em `docs/DECISOES.md` nem em `docs/planos/F4a_plano.md`.

Fora do âmbito: o `docs/planos/F2_plano.md` (Fase 2, NT2017, fechada) tem 6 ocorrências de `14/12`, todas da classe U ou já marcadas como registo ("Sem objeto desde 2026-11-30", l. 55, 782 e 859). Não se edita (plano de fase fechada).

### 2.3 Correção (planeador, aplicada em 2026-11-30)

**Redação:** cada passagem passa a dizer que a E6a começou terça 01/12/2026, pela resposta da pessoa à P-39, ponto 4, (4.1)(a). As perguntas do DDORC (D-39/P-14, D-40/P-15) passam a ser precisas "antes do lote 2 da E6a (formulário DDORC), que só se executa com nova indicação da pessoa". A P-11 passa a ser precisa antes do lote 3 (DFC), com a mesma condição. É o que o `PLANO.md` 5.1, "O que isto implica", ponto 2, já dizia desde 2026-11-30 ("as P-14, P-15 e P-26 são precisas antes do lote 2 (DDORC) e a P-11 antes do lote 3 (DFC)"). As passagens mais longas guardam o texto antigo entre parênteses ("Até 2026-11-30 dizia …"), como no resto destes ficheiros.

| Ficheiro, linha | Antes | Depois |
|---|---|---|
| `DUVIDAS.md` l. 431 (D-39, "Bloqueia") | "…(E6a do `PLANO.md` 5.1), que começa a 14/12/2026 pelo pressuposto da P-39, ou antes, se a pessoa o escolher (P-39, ponto 4, (4.1); E-121): a resposta é precisa antes, não em fevereiro." | "…(E6a do `PLANO.md` 5.1), que começou terça 01/12/2026 (resposta da pessoa à P-39, ponto 4, (4.1)(a)): a resposta é precisa antes do lote 2 da E6a (formulário DDORC), que só se executa com nova indicação da pessoa (`docs/planos/F4a_plano.md`, secções 2 e 8), não em fevereiro. (Até 2026-11-30 dizia "começa a 14/12/2026 pelo pressuposto da P-39, ou antes"; E-121, E-136.)" |
| `DUVIDAS.md` l. 440 (D-40, "Bloqueia") | "…(E6a, a partir de 14/12/2026 pelo pressuposto da P-39, ou antes: P-39, ponto 4, (4.1); E-121)." | "…(E6a, desde terça 01/12/2026: resposta da pessoa à P-39, ponto 4, (4.1)(a)); a resposta é precisa antes do lote 2 da E6a (formulário DDORC), que só se executa com nova indicação da pessoa (`docs/planos/F4a_plano.md`, secções 2 e 8). (Até 2026-11-30 dizia …; E-121, E-136.)" |
| `DUVIDAS.md` l. 825 (linha P-11 da tabela, "Bloqueia") | "formulário DFC da E6a, a partir de 06/01 ou antes, P-39, ponto 4" | "formulário DFC, lote 3 da E6a, E6a desde 01/12, P-39, ponto 4" |
| `DUVIDAS.md` l. 828 (linha P-14 da tabela) | "(E6a, a partir de 14/12 ou antes, P-39, ponto 4)" | "(E6a desde 01/12, P-39, ponto 4: antes do lote 2, DDORC)" |
| `DUVIDAS.md` l. 829 (linha P-15 da tabela) | idem | idem |
| `DUVIDAS.md` l. 945 (P-11, "Bloqueia") | "(o último da E6a: a partir de 06/01/2027 pelo pressuposto da P-39, ou antes, se a pessoa escolher a (4.1)(a) do ponto 4; E-121)" | "(o último da E6a, lote 3: a E6a começou terça 01/12/2026, resposta da pessoa à P-39, ponto 4, (4.1)(a); o lote 3 só se executa com nova indicação da pessoa e, pela estimativa do `docs/planos/F4a_plano.md`, secção 2, acaba com a paragem de E6a por volta de segunda 28/12; até 2026-11-30 dizia …; E-121, E-136)" |
| `DUVIDAS.md` l. 966 (P-14, "Bloqueia") | "(E6a do `PLANO.md` 5.1, a partir de 14/12/2026 pelo pressuposto da P-39, ou antes, P-39, ponto 4, (4.1); E-121: o DDORC de outubro é de 2026); é a parte NT2017 do critério da fase (P-38, ponto 2)." | "(E6a do `PLANO.md` 5.1, desde terça 01/12/2026, resposta da pessoa à P-39, ponto 4, (4.1)(a): o DDORC de outubro é de 2026); a resposta é precisa antes do lote 2 da E6a (formulário DDORC), que só se executa com nova indicação da pessoa (`docs/planos/F4a_plano.md`, secções 2 e 8); é a parte NT2017 do critério da fase (P-38, ponto 2). (Até 2026-11-30 dizia …; E-121, E-136.)" |
| `DUVIDAS.md` l. 973 (P-15, "Bloqueia") | "(E6a, a partir de 14/12/2026 pelo pressuposto da P-39, ou antes: P-39, ponto 4, (4.1); E-121)." | como a D-40 |
| `DUVIDAS.md` l. 1090 (P-30, "Estado") | "acrescenta as de E6a (14/12 a 08/01), que são proposta do planeador (P-39)." | "acrescenta as de E6a (14/12 a 08/01), que eram proposta do planeador (P-39) e foram substituídas pela resposta da pessoa à P-39, ponto 4, (4.1)(a): a E6a começou terça 01/12/2026 (E-136)." |
| `DUVIDAS.md` l. 3 (cabeça) | — | acrescentada a frase "Atualizado ainda em 2026-11-30, na correção E-136 …" |
| `PLANO.md` l. 517 ("Porquê E6a antes de E3") | "(Com a E2 feita a 30/11, pode começar logo após a aprovação de E2, se a pessoa o escolher: "Conflito de capacidade", ponto 4, (4.1); E-117.)" | "(Com a E2 feita a 30/11, a pessoa escolheu começá-la logo: começou terça 01/12, resposta à P-39, ponto 4, (4.1)(a); "Conflito de capacidade", ponto 4; E-117, E-136.)" |
| `PLANO.md` l. 526 ("Conflito de capacidade", ponto 2) | "A janela de 14/12 a 08/01 (20 dias de semana, …: ponto de partida 5) fica só com a E6a, como o ponto 1 da P-39 propunha (é o pressuposto; a E6a pode começar antes de 14/12, logo após a aprovação de E2, se a pessoa o escolher: ponto 4, (4.1); E-121);" | "Até 08/01 o criador fica só com a E6a, como o ponto 1 da P-39 propunha; a E6a começou terça 01/12 (resposta da pessoa à P-39, ponto 4, (4.1)(a)) e não a 14/12, como dizia o pressuposto (a janela de 14/12 a 08/01, 20 dias de semana; E-121, E-136);" |
| `PLANO.md` l. 575 ("O que isto implica", ponto 4 (i)) | "(i) a janela de dezembro (14/12 a 08/01 com o pressuposto da P-39; desde a aprovação de E2, se a pessoa escolher a (4.1)(a) do "Conflito de capacidade", ponto 4; E-121) passa a ter a E6a em vez da E3;" | "(i) a janela de dezembro (de terça 01/12 a 08/01, pela resposta da pessoa à P-39, ponto 4, (4.1)(a); até 2026-11-30, de 14/12 a 08/01 com o pressuposto; E-121, E-136) passa a ter a E6a em vez da E3;" |
| `PLANO.md` l. 662 (Fase 4, "Riscos") | "tempo de E6a entre 14/12 e 08/01 (ou desde a aprovação de E2, se a pessoa o escolher: P-39, ponto 4, (4.1)), com os dias …" | "tempo de E6a de terça 01/12 a 08/01 (resposta da pessoa à P-39, ponto 4, (4.1)(a); até 2026-11-30 dizia "entre 14/12 e 08/01", o pressuposto; E-136), com os dias …" |
| `PLANO.md` l. 3 (cabeça) | — | acrescentada a frase "Atualizada ainda em 2026-11-30, na correção E-136 …" |

Os números de linha são os de antes da edição. As edições não acrescentaram nem tiraram linhas, por isso continuam válidos.

### 2.4 Verificação (validador)

1. **A procura não encontra nenhum resto em texto corrente.** Em PowerShell, na raiz:
   ```powershell
   $re = 'pressuposto da P-39, ou antes|a partir de 14/12 ou antes|a partir de 06/01 ou antes|se a pessoa o escolher|se a pessoa escolher a \(4\.1\)|logo após a aprovação de E2|entre 14/12 e 08/01 \(ou desde'
   foreach ($f in 'docs\DUVIDAS.md','docs\PLANO.md','docs\DECISOES.md','docs\planos\F4a_plano.md') {
     $l = Get-Content -Encoding UTF8 $f
     for ($i = 0; $i -lt $l.Count; $i++) { if ($l[$i] -match $re) { "$f`:$($i+1)" } }
   }
   ```
   Resultado esperado, verificado pelo planeador depois da edição: `DUVIDAS.md` l. 431, 440, 945, 966 e 973, só dentro dos parênteses "Até 2026-11-30 dizia …" (citação do texto antigo); `DUVIDAS.md` l. 806 (classe H, a nota "Urgentes (até 2026-11-30, registo; …)"); `PLANO.md` l. 573 (classe H, depois de "O texto seguinte é o de antes destas respostas"). Nenhuma outra linha.
2. **As 7 passagens do registo e as 7 a mais** têm, cada uma, `01/12` e `(4.1)(a)` (as da tabela, l. 825, 828 e 829, têm `desde 01/12`), e nenhuma tem `14/12` fora de uma citação "Até 2026-11-30 …".
3. **Coerência com a resposta:** as datas citadas (início terça 01/12, DFC e paragem de E6a por volta de segunda 28/12) e a condição "só com nova indicação da pessoa" são as da P-39, "Resposta (2026-11-30, em parte)", e do `docs/planos/F4a_plano.md` (secção 2, l. 66; secção 0, regra 13). Nenhuma pergunta passou a respondida e nenhum pressuposto mudou.
4. **Nada mais mudou:** a diferença do `DUVIDAS.md` e do `PLANO.md` contém só as linhas da 2.3. Os ficheiros `docs/ERROS.md`, `MEGA_PROMPT.md`, `CLAUDE.md`, `docs/planos/F2_plano.md` e `docs/planos/F4a_plano.md` ficam iguais.

---

## 3. Ordem e interação

- As duas correções são independentes: ficheiros diferentes, a E-135 (b) no `CLAUDE.md` e a E-136 em `docs/DUVIDAS.md` e `docs/PLANO.md`. Nenhuma toca em código nem em testes, por isso não há `pytest` a correr por causa delas.
- O `CLAUDE.md` é do gestor; neste caso escreve o criador, por indicação do gestor. Se o gestor reescrever o "Estado" no mesmo momento, o ponto novo da "Arquitetura" não colide (secções diferentes).
- Observação lateral, que não é deste erro: na linha F4a-T13 do `docs/DECISOES.md` falta o ponto final entre "entra sozinha no teste 38" e "Porquê:". Fica para o criador corrigir na próxima vez que tocar no ficheiro; não se registou erro. (Acrescento de 2026-11-30: a observação devia ter procurado a mesma causa nas outras linhas; a mesma falha está em F4a-T1 a F4a-T12 e é o E-138, `docs/planos/E-138_correcao.md`.)

## 4. Documentos do planeador alterados (aplicado em 2026-11-30)

| Documento | O quê |
|---|---|
| `docs/DUVIDAS.md` | Cabeça (l. 3); D-39 e D-40, "Bloqueia"; linhas P-11, P-14 e P-15 da tabela de perguntas; P-11, P-14 e P-15, "Bloqueia"; P-30, "Estado" (secção 2.3) |
| `docs/PLANO.md` | Cabeça (l. 3); 5.1, "Porquê E6a antes de E3", "Conflito de capacidade", ponto 2, e "O que isto implica", ponto 4 (i); Fase 4, "Riscos" (secção 2.3) |
| `docs/planos/E-135_correcao.md` | este plano |

Não tocados: `MEGA_PROMPT.md`, `CLAUDE.md` (a 1.3 é para o criador), `docs/ERROS.md`, `docs/DECISOES.md`, `docs/planos/F4a_plano.md`, os planos de fases fechadas, `app/`, `tests/` e `scripts/`.
