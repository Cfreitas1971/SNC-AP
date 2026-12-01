# Plano de tarefa — Fase 2, parte NT2017 (etapa E2 do `PLANO.md` 5.1)

> Planeador, 2026-11-29. Executa: `criador`. Verifica: `validador`.
> Revisto em 2026-11-29 pelos planos de correção `docs/planos/E-074_correcao.md` (5.1, 5.9, 6.3, 6.8, 12: o teste T1.4 (i) e o catálogo na pasta do perfil) e `docs/planos/E-075_correcao.md` (4.2 F2-T11, 5.1, 5.4, 5.7, 6.4, 6.6, 6.8, 12: regras de um nível que não correu).
> Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-078_correcao.md` (secção 2: estado do lote 1, feriados retirados, P-35 registada como resposta da pessoa, conflito de capacidade alinhado com a ordem aprovada e com a P-39, ponto 4; E-078 e E-079).
> Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-088_correcao.md` (secção 2, linha 2a da tabela: datas contadas em dias de semana, sem dias sem trabalho por assumir; estado do lote 2a; E-088) e pelo plano de correção `docs/planos/E-092_correcao.md` (6.8: alterações a testes existentes no lote 2a; E-094).
> Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-096_correcao.md` (4.2: F2-T8 com a guarda dos estados e F2-T12 nova; 5.8: parciais que falham; 6.6: parâmetros explícitos; 6.8: nota; 7.1: `APP-TAB-01`, DPPI-001, 002, 007 e 008, revalidação; 12; E-096 a E-100).
> Revisto em 2026-11-29 pelo plano de correção `docs/planos/E-101_correcao.md` (4.2: citação do XSD na F2-T12; 5.2: `tabela_fonte` com lista; 5.3: `plano_contas_central(perfil, nome)`; 6.6: teste 9; 6.8: regra geral, lote 2b e testes que mudam pelo E-101; 7.2: AI/AFT/PI-002 e 003, CPLC-006, 008 e 009; 9; 12; 14; E-101 a E-106) e, no mesmo plano, pelas correções E-107 a E-109 (6.8; 7.2: CPLC-006 completa e CPLC-008 com a conta central fora do plano; 12, ponto 3). Regra de citação: uma linha de XSD cita-se com o ficheiro de que é, original (`dados\…`) ou XSD de trabalho (`app\normas\<perfil>\xsd_trabalho\…`).
> Revisto em 2026-11-30 pelo plano de correção `docs/planos/E-115_correcao.md` (secção 4.1, tabela dos pressupostos: o A-18 fica sem objeto; E-115). As outras referências ao A-18 neste plano (l. 10, 51, 79, 173, 345, 390, 563 e 659, contadas depois desta nota) descrevem o plano do lote 1, o mecanismo do resumo, que fica na aplicação, ou o fim do A-18, e não mudam. Revisto ainda em 2026-11-30 pelo plano de correção `docs/planos/E-117_correcao.md` (secção 2: estado da E2, feita e verificada a 30/11 com os lotes 1, 2a e 2b; o "Conflito de capacidade" e a ordem de corte ficam sem objeto, como registo; secção 13, linha "Conflito de capacidade"; E-117). Revisto ainda em 2026-11-30 pelo plano de correção `docs/planos/E-118_correcao.md` (esta nota: a tabela dos pressupostos é a da secção 4.1, E-120; secção 13.4, linha C-F2-6, marcada como registo, E-121).
> Fontes: MEGA_PROMPT §7.2–§7.5, §8.2, §9 (Fase 2); `docs/PLANO.md` 2.8, 4 (DT-02, DT-04, DT-05), 5.1 (E2, prioridades 1 a 3, A-18) e 6 (Fase 2, T2.1 a T2.7); `docs/DUVIDAS.md` (D-04, D-07, D-11, D-12, D-14 a D-25, D-41, D-48, D-51, D-53; P-04, P-05, P-06, P-11, P-13, P-21, P-25, P-26; A-05, A-07, A-08, A-09, A-15, A-17, A-18); `docs/DECISOES.md`; `docs/planos/F1_plano.md`; o código de `app/` e `tests/` em 2026-11-29; notas `docs/leituras/L2` (tipos de 2026, Anexo), `L3` (layout DTAS 2017, 2.5), `L4` (regras de 2017, 2.2, 2.3 e Anexo A), `L5` (2.6–2.9, Anexos A e B), `L6` (2.7); PDF `dados\NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf` (citado "RV p. N"); tabelas e XSD de trabalho em `app/normas/nt2017/` (nomes de elementos verificados nesta data contra os XSD de trabalho do NT2017).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**. As contagens que cita (número de ficheiros, de registos ou de ocorrências) vêm de protótipos só de leitura feitos pelo planeador (secção 9) e não são valores no sentido da P-27.
> Numeração própria deste plano: dúvidas `F2-D…`, perguntas `F2-P…`, pressupostos para aceitação `F2-A…` (secção 13, para o planeador integrar no `DUVIDAS.md`); decisões técnicas `F2-T…` (o criador regista-as em `docs/DECISOES.md`, secção 4.2).

## 0. Regras desta fase (para o criador)

1. **Nunca** contactar o webservice do S3CP nem descarregar o WSDL. O modo de envio continua `simulado`; nada nesta fase o muda.
2. `dados\` e a pasta do OneDrive são **só leitura**. `tests/fixtures_reais/` lê-se; só se escreve nas subpastas que este plano cria lá (secção 8), nunca nos ficheiros copiados.
3. O original do SAP não se altera. A validação só lê. Nada se corrige em silêncio.
4. **Nunca inventar dados contabilísticos nem leituras da norma.** Uma regra cuja leitura não esteja fixada neste plano (por uma fonte ou por um pressuposto com número) fica `implementacao: nao`, com o motivo, e o criador relata ao gestor. Nunca se ajusta uma regra para fazer desaparecer um erro num ficheiro real, nem se força um resultado.
5. Valores monetários em `Decimal` (lidos do texto com `.strip()`), nunca `float`. Nas mensagens, ponto decimal e exatamente 2 casas (`f"{valor:.2f}"`). Comparações exatas, sem tolerância (F2-A5).
6. Credenciais fora do código e dos logs; servidor só em `127.0.0.1`; períodos 13 e 14 nunca se enviam (não há envio nesta fase).
7. **Valores reais fora do git.** Nenhum ficheiro de `app/`, `tests/` (fora de `tests/fixtures_reais/`), `scripts/` ou `docs/` contém valores tirados dos ficheiros reais. Os testes sintéticos usam valores inventados (`10.00`, `5.00`, contas `01`, `02.1`, descrições "Conta sintética"). A lista de ocorrências nos reais grava-se só em `tests/fixtures_reais/fase2_nt2017/` (secção 8).
8. O criador não escreve no `MEGA_PROMPT.md`, no `docs/PLANO.md`, no `docs/DUVIDAS.md`, em `docs/planos/` nem em `docs/leituras/`. No `CLAUDE.md` escreve só a secção "Comandos" (secção 10). Regista as F2-T em `docs/DECISOES.md`.
9. **Sem commits.** Em cada ponto de entrega mostra `git status --porcelain --untracked-files=all`.
10. PowerShell 5.1: sem `&&` nem `||`. Comandos na raiz do projeto; `& .\.venv\Scripts\python.exe` por extenso em cada comando.
11. Só o âmbito deste plano: sem catálogo nem regras do NT2026 (E4), sem regras cruzadas ou entre períodos (Fase 7), sem regras só dos períodos 13 e 14 (E7), sem exportação Excel ou PDF (Fase 6, DT-03), sem conversão, sem formulários.

## 1. Âmbito e critério de aceitação

**Âmbito (PLANO 5.1, E2):** T2.1 só com as tabelas do NT2017; T2.3 (catálogo NT2017, 261 registos, AI, AFT e PI desdobrados); T2.4 (motor, relatório, estados `COM_ERROS`, `COM_AVISOS`, `VALIDO`; "não verificada pela aplicação" com motivo; inativas como "não aplicável"); T2.5 e T2.7 só para o NT2017; T2.6 no NT2017 pelas prioridades 1 e 2. A prioridade 3 (BA-005, BA-024 e a parte do período 14 de DOREC-005, DODES-007 e DODES-008) fica fora (E7). O catálogo e as regras do NT2026 ficam fora (E4); o desenho prevê-os (secção 5.9), sem os preencher.

**Critério (MEGA_PROMPT §9, aplicado a esta metade):**

1. Catálogo NT2017 completo (261 registos, descrições literais) e **revisto pela pessoa**. A revisão é da pessoa, na paragem de E2; o plano prepara a página T2.7 e a lista para a revisão.
2. Cada regra implementada tem um caso que passa e um que falha; um teste de cobertura garante-o (secção 6.6).
3. Os XML reais não geram falsos erros: execução sobre os 99 reportes reais, com a lista de erros e avisos. **Cada erro encontrado nos reais é listado para análise com a pessoa e não é resolvido por palpite** (secção 8). A aplicação reproduz os avisos dentro do ficheiro dos relatórios reais: DOREC-001 nos DOREC de 008, 009 e 010 e DODES-037 nos DODES de 008, 009 e 010 (L6 2.7.4).

**Leitura do critério 3 (PRESSUPOSTO F2-A1):** "falso erro" é uma ocorrência de tipo `erro` num reporte real que tem relatório de aceitação do S3CP (L6 2.7.6). Num reporte sem relatório, uma ocorrência de erro também vai à lista, marcada "sem relatório: desfecho desconhecido". Nenhuma das duas se resolve no código sem decisão da pessoa.

## 2. Datas: o que é realista e o que se corta

Datas pedidas: lote 1 (prioridade 1) até **sexta 11/12/2026**, utilizável para os dados de novembro (011) a partir de **segunda 14/12/2026** (resposta da pessoa à P-30) e antes do prazo, **segunda 21/12/2026** (o dia 20 é domingo; prorrogação para o dia útil seguinte: resposta da pessoa à P-35, 2026-11-29, registada em `docs/DUVIDAS.md`). Lote 2 (prioridade 2) até **sexta 08/01/2027**, para 012 e T004 (prazo quarta 20/01/2027: resposta da pessoa à P-18).

**Estado do lote 1 (2026-11-29; E-078):** começou domingo 29/11, antes da aprovação formal da Fase 1, por ordem do gestor depois de a pessoa mandar arrancar a Fase 2 (instrução da pessoa transmitida ao gestor em 2026-11-29: "Arranca a Fase 2 no perfil NT2017, conforme o plano revisto"; `PLANO.md` 5.1, E2). Está feito e em verificação pelo validador; os erros desse ciclo estão em `docs/ERROS.md`. **Estado da E2 (2026-11-30; E-117):** os lotes 1, 2a e 2b ficaram feitos e verificados pelo validador na segunda 30/11, sem nenhum dos cortes da ordem abaixo (as regras do CPLC e do DPPI, `APP-ID-01`, EC-003 e os filtros da T2.7 estão feitos: `app/normas/nt2017/regras.yaml`, `docs/DECISOES.md` I-37, I-44, I-50). As datas da tabela seguinte e o "Conflito de capacidade" ficam como registo do plano. A E2 está à espera de aprovação da pessoa (paragem de E2): revisão do catálogo (que a linha 2b propunha para 05/01 a 07/01 e pode fazer-se já), análise das ocorrências de erro nos reais (DAPL-002 nos 9 DAPL, P-42, urgente; AI-003 em 2 AI, P-48) e respostas às P-41 a P-48. O calendário da E6a que daí resulta é a P-39, ponto 4, reescrita (`PLANO.md` 5.1, "Conflito de capacidade").

**Feriados:** este plano não os lista. As fontes lidas não têm calendário de feriados, e a lista não se escreve de conhecimento geral: é configuração fornecida pela equipa (D-57, P-37). As contagens desta secção são de dias de semana (segunda a sexta); os dias que a equipa e o criador não trabalhem indicam-se à parte (`PLANO.md` 5.1, ponto de partida 5).

| Lote | Entrega do criador | Validação e correções | Utilizável | Avaliação franca |
|---|---|---|---|---|
| 1 | feito (começou dom 29/11; estado em 2026-11-29) | em curso desde 29/11 | seg 14/12 (P-30), se a verificação e as correções acabarem antes; senão, quando acabarem (a estimativa da primeira versão desta secção era qua 16/12) | A primeira versão desta secção dizia "realista só se o lote 1 começar até quinta 03/12", com os cortes da linha seguinte; começou a 29/11, com 3 dias de semana de avanço sobre essa data (30/11, 01/12 e 02/12). O lote 1 não muda nada que a Fase 1 entregou, só acrescenta. A obra é de cerca de 5 dias de trabalho do criador; o que mais pesa é o ciclo validador → correções (o registo de erros chegou ao E-073 entre a Fase 0 e a Fase 1). Utilizável a 14/12, a equipa tem 6 dias de semana até ao prazo de 011 (14, 15, 16, 17, 18 e 21/12); utilizável a 16/12 (a estimativa antiga, não uma data firme: E-090), teria 4 (16, 17, 18 e 21/12) (`PLANO.md` 5.1, "Conflito de capacidade", ponto 1). Contam-se dias de semana, sem assumir feriados (D-57). |
| 1 (cortes já feitos) | — | — | — | Ficam fora do lote 1: a página do catálogo (T2.7), a transcrição literal das descrições das regras não implementadas (A-18: o relatório mostra o resumo), a revalidação a pedido, as validações pelas tabelas fonte (T2.5). **Mínimo que não se corta:** motor, estados, relatório, as 19 regras com os seus casos, o catálogo com os 261 códigos, resumos, motivos e os tipos das regras implementadas. |
| 2a | qua 23/12 (estado em 2026-11-29: entregue, antes desta data-alvo, e em verificação pelo validador; E-092 a E-095) | os 3 dias de semana a seguir à entrega (pelo calendário, de qui 24/12 a seg 28/12) | o dia de semana seguinte (pelo calendário, ter 29/12) | BA, DOREC, DODES, BLC, DR, EC, DPPI, T2.5, T2.7, transcrição literal completa, revalidação. Realista **se o criador estiver só nesta etapa** de 14/12 a 23/12. Contam-se dias de semana, sem assumir feriados (D-57): os dias que a equipa, o criador e o validador não trabalhem empurram estas datas e indicam-se à parte (`PLANO.md` 5.1, ponto de partida 5). A primeira versão desta linha dava a verificação de 28/12 a 30/12 e o uso a 04/01, deixando sem trabalho quatro dias de semana sem dizer porquê (E-088). |
| 2b | qua 06/01 | 06/01 – 07/01 | 08/01 | AI, AFT e PI (T004), CPLC, execução final nos reais, lista para análise, paragem de E2. A **revisão do catálogo pela pessoa** (261 registos) precisa de uma ou duas sessões; proposta: 05/01 a 07/01. |

**Conflito de capacidade (alinhado com a ordem aprovada; E-078). Sem objeto desde 2026-11-30 (E-117):** o lote 2 ficou feito a 30/11, antes da janela de 14/12 a 08/01, e nenhum dos cortes abaixo foi aplicado; o texto fica como registo. Na ordem aprovada pela pessoa (resposta à P-31, 2026-11-29; `PLANO.md` 5.1), a E3 (Fase 5) não está nesta janela: vai de segunda 11/01 a sexta 29/01/2027 (datas propostas pelo planeador, P-39). O que está nela, ao lado do lote 2, é a Fase 4 do NT2017 (E6a): a decisão da pessoa pôs a correção por formulário antes de E4 e de E5, e a divisão da Fase 4 em E6a (NT2017) e E6b (NT2026, depois de E5) é leitura do planeador (P-38, ponto 1). **O lote 2 e a E6a não cabem inteiros entre segunda 14/12 e sexta 08/01** (20 dias de semana, menos os que a equipa e o criador não trabalhem). O que cede é a P-39, ponto 4. **PRESSUPOSTO até resposta (opção 4b):** nesta janela, da E6a, só a T4.1 e o formulário DTAS; o DDORC e o DFC da E6a passam para depois de 08/01, antes de E4; o lote 2 corre ao lado, com os cortes abaixo, por esta ordem e até onde for preciso (o que se corta passa para E4, onde volta a ser preciso para 2027). Com a 4b, o lote 2a deixa de ter o criador "só nesta etapa" (linha 2a da tabela): fica no limite da capacidade, sem folga para o ciclo de correções (`PLANO.md` 5.1, opção 4b). Os cortes decidem-se no ponto de entrega 1, pelo gestor, com a resposta da pessoa ou com o pressuposto (secção 13.0). Ordem de corte:

1. Regras do CPLC (lote 2b): não se espera nenhum CPLC de 2026 até 20/01 (o próximo é o de 2027, no perfil NT2026, onde as mesmas regras são precisas em E4).
2. Regras do DPPI (o envio do DPPI é facultativo pelo PRESSUPOSTO D-36).
3. Unicidade de IDs (`APP-ID-01`, só avisos) e EC-003.
4. Filtros da página T2.7 (fica a lista simples).

Não se cortam: BA, DOREC, DODES, BLC e DR (mensais em 012) nem AI, AFT e PI (T004 vai com 012).

## 3. Lotes, ordem e pontos de entrega

**Lote 1 — prioridade 1 (19 regras) e o mínimo para 011**

1. Dependência PyYAML (DT-02), tabelas `TabelaRubricas` (T2.1-a).
2. Catálogo NT2017 com os 261 códigos (T2.3-a) e o seu carregador.
3. Modelo `ResultadoRegra`, motor e estados (T2.4).
4. Quatro verificadores genéricos e as 19 regras (T2.6-1).
5. Construtores sintéticos, casos por regra e teste de cobertura.
6. Ligação à validação, à receção e ao relatório web; ajuste dos testes da Fase 1 listados (6.8).
7. Descrição literal das 19 regras implementadas e das 7 VG estruturais.
8. `scripts/validar_reais.py`, execução sobre os 99 reais, registo para análise (secção 8).

**Ponto de entrega 1.** Saída completa do `pytest` (0 saltados com `tests/fixtures_reais/` presente); o resumo sem valores de `scripts/validar_reais.py` (contagens por código, tipo e ficheiro); a comparação com a previsão da secção 9; o caminho do registo de análise; `git status --porcelain --untracked-files=all`; as F2-T registadas. O gestor mostra à equipa o que o relatório diz e o que não verifica, antes de 011.

**Lote 2a** (secção 7.1): T2.1 completa para o NT2017; T2.5; prioridade 2 de BA, DOREC, DODES, BLC, DR, EC e DPPI; reprodução dos avisos reais; transcrição literal das 261 descrições (fim do A-18); T2.7; revalidação a pedido.

**Lote 2b** (secção 7.2): AI, AFT e PI-002, 003 e 005; CPLC; execução final nos reais; registo para análise completo.

**Ponto de entrega 2 (fim de E2).** Como o 1, mais: a página T2.7 a listar os 261; o registo de análise completo. Depois o validador verifica (secção 12) e o gestor faz a paragem com a pessoa: revisão do catálogo e análise de cada erro nos reais.

## 4. Pressupostos e decisões técnicas

### 4.1 Pressupostos já registados que esta fase usa

| Pressuposto | Origem |
|---|---|
| Tipos de mensagem do NT2017: códigos e textos de 2017, tipos e vigências do documento de 2026, com a origem guardada; "a partir de 2027" lê-se pelo `Ano` | D-11, P-04 (completado por F2-D1) |
| IDs repetidos: aviso, nunca erro; IDs próprios de cada estrutura, dentro do elemento pai | D-04, P-05 |
| BA-002, 004, 015, 016, 018 e a parte orgânica de BA-028 e DODES-040: "não verificada pela aplicação" | D-19, D-20, P-06 |
| Agregados pelas fórmulas da tabela fonte do perfil; só as fórmulas a que uma regra numerada se refere | D-17, P-26 |
| DFC: as agregadoras calculam-se pela fórmula, não pela etiqueta `RubricaAgregadora` | D-18, P-26 |
| Regras com dados só do S3CP: "não verificada", motivo "dados só do S3CP"; a EDIA é Administração Central | D-21, P-25 |
| AI, AFT e PI desdobrados (15 registos) | D-22, A-08 |
| AI/AFT/PI-002 e 003 dentro do ficheiro; o PI traz os dois modelos | D-23, P-25 |
| Rubrica fora da tabela fonte do perfil: erro local | D-24, A-09 |
| `FonteFinanciamento` só pelo formato (o XSD já o faz); EC-002 "não verificada" | D-25, P-13 |
| DOREC-005, DODES-007 e 008 não se aplicam ao período 13 | D-16, P-25 |
| Campos "de 2018" e "de 2019": sem erro nem aviso | D-51, A-15 |
| Estado ou tipo em branco no documento: "em branco", sem inventar | D-14, A-07 |
| "Primeiros dois meses": períodos 001 e 002 do `Ano` | D-12, A-05 |
| Resoluções da D-53 (`DTAS-002` normalizado; colunas [20] e [21] do DPPI; "ND" = coluna do DPPI; notação de períodos) | D-53, A-17 |
| Relatório provisório sem descrição literal (resumo) se a transcrição não estiver pronta | A-18 (sem objeto: as 261 transcritas no lote 2a, I-36; E-115) |
| Catálogos em YAML (PyYAML); códigos inativados no catálogo com esse estado | DT-02, DT-05 |
| Desfecho conhecido de cada fixture (AFT de T002 e T003 rejeitados por AFT-004, cruzada) | D-48, P-21 |

Os pressupostos novos (F2-A1 a F2-A12) e as dúvidas novas (F2-D1 a F2-D6) estão na secção 13.

### 4.2 Decisões técnicas deste plano (o criador regista-as em `docs/DECISOES.md`, "assumida, à espera de aprovação")

| # | Decisão | Porquê |
|---|---|---|
| F2-T1 | Pacote `app/validacao/regras/` (`motor.py`, `verificadores.py`, `nt2017.py`, `__init__.py`) em vez do módulo `app/validacao/regras.py` | O PLANO T2.4 diz `regras.py` e a T2.6 `regras/`: não podem existir os dois (correção C-F2-1, secção 13) |
| F2-T2 | O catálogo diz **o quê** (código, texto, estado, tipo, nível, implementação); os parâmetros técnicos de cada regra (caminhos, campos, tabela) ficam em Python, num registo por perfil (`app/validacao/regras/nt2017.py`), escolhido por `perfil.codigo` | O YAML é para a pessoa rever; caminhos XML no YAML misturam as duas coisas. O registo por perfil evita `if ano` (MEGA_PROMPT §7.3) |
| F2-T3 | Nova tabela `resultado_regra` (uma linha por versão e código: resultado, motivo, SHA-256 do catálogo); as ocorrências de nível 3 vão para a `resultado_validacao` que já existe, com `nivel=3`. Nenhuma coluna nova em tabelas existentes | F1-D10 (sem migrações): `create_all` cria tabelas em falta numa base existente, mas não acrescenta colunas |
| F2-T4 | Estado: algum erro (níveis 1 a 3) → `COM_ERROS`; senão algum aviso → `COM_AVISOS`; senão `VALIDO`. Um perfil sem catálogo (NT2026 até E4) fica `RECEBIDO` com o texto da Fase 1 | PLANO T2.4; DT-04 deixa de valer para o NT2017 e continua a valer para o NT2026 até E4 |
| F2-T5 | `VALIDO` mostra-se sempre com o número de regras "não verificadas pela aplicação" (na lista e no relatório) | MEGA_PROMPT §8.2: nunca "passou" para o que não se verificou; `VALIDO` não pode parecer completo |
| F2-T6 | Um verificador que levanta exceção dá "não verificada pela aplicação", motivo "erro interno ao verificar (ver o registo)", e a exceção vai ao log; nunca "passou". Vale também para as verificações `APP-` (F2-T9): a exceção não deixa ocorrência (E-092) | Nada passa sem ter sido verificado. Um erro interno não é uma constatação sobre o ficheiro: como ocorrência (aviso ou erro) confundir-se-ia com uma |
| F2-T7 | Valores nas mensagens como no XML (ponto, 2 casas) | Restrição 7; a equipa procura o valor no ficheiro |
| F2-T8 | Revalidação a pedido (lote 2a): `POST /ficheiros/{id}/revalidar` revalida a última versão a partir do arquivo (SHA-256 conferido), substitui os resultados dessa versão e regista na auditoria o estado anterior e as contagens por código. Só com o ficheiro num dos estados que a validação dá (`RECEBIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO`: `ESTADOS_DE_VALIDACAO`); noutro estado, 409 e nada muda, e o botão não aparece (E-100) | Uma regra corrigida depois da análise com a pessoa tem de se aplicar a ficheiros já recebidos sem nova extração do SAP; MEGA_PROMPT §7.4 prevê revalidação. A guarda impede que a revalidação apague um estado do ciclo de vida posterior à validação (`PRONTO`, `ENVIADO`, `ACEITE`, …); se e como se revalida nesses estados decidem-no os planos das fases que os criam (T3.4, T4.1, T5.5, T5.7), com teste |
| F2-T9 | Códigos da aplicação sem regra numerada: `APP-TAB-01` (código fora da tabela fonte do perfil, erro, A-09) e `APP-ID-01` (ID repetido, aviso, P-05). Não entram nos 261 nem no cartão e nas contagens das regras. Cada uma tem, nos tipos de ficheiro a que se aplica, uma linha em `resultado_regra` com o mesmo vocabulário das regras (`passou`, `erro`, `aviso`, `nao_verificada` com motivo), como a 5.4 diz (E-092) | F1-D5: os `APP-` nunca aparecem como regras da norma. MEGA_PROMPT §8.2 põe a unicidade de IDs e os valores das tabelas fonte no nível 3: quando a verificação não se faz, o relatório tem de o dizer (F2-T11) |
| F2-T10 | A lista de ocorrências nos reais grava-se só debaixo de `tests/fixtures_reais/` (o script recusa outra pasta) | Restrição 9; P-27 |
| F2-T11 | Uma regra só tem `passou` (ou `passou_parcial`) se a sua verificação correu sobre o ficheiro. Se o nível que a verifica não correu (paragem nos níveis 1 ou 2) ou não a chegou a fazer (falta o dado de que depende), fica `nao_verificada` com o motivo. `erro`/`aviso` só por ocorrência do próprio código vinda de um nível que correu; na VG-021 e na VG-022, só a VG-000 do nível 2 (5.4, linha 7). Substitui a I-27 do `docs/DECISOES.md` (E-075) | MEGA_PROMPT §8.2 ("nunca como passou"), F2-T6. Uma VG-000 do nível 1 (cabeçalho incompleto) não prova erro nas classificações orçamentais (VG-021) nem nos valores (VG-022), e a sua falta não prova que passaram |
| F2-T12 | Um campo comparado com uma tabela fonte (`APP-TAB-01`, `pertence_a_tabela`) compara-se no espaço de valores do seu tipo no XSD do perfil: tipos inteiros como inteiros (o `TipoReceitaDespesa`, `xs:integer` no DOREC e no DODES: `01` e `+1` valem 1), com os valores da tabela convertidos da mesma forma (um valor da tabela que não converta é erro da aplicação, F2-T6); tipos de texto como texto com `strip`. A mensagem mostra o valor como está no ficheiro (E-097) | O XSD declara o tipo e remete para a tabela: no XSD de trabalho `NT2017n1_01_DOREC.XSD`, l. 41 (resumo) "Consultar tabela de Tipos de Receita ou Despesa "TipoReceitaDespesa.xml"" e l. 80 (registo) "Consultar tabela de Tipos de Receita "TipoReceitaDespesa.xml""; no original de `dados\NT2017`, l. 40 e 79 (E-101); `01` e `1` são o mesmo `xs:integer`. A DOREC-023 e a DODES-036 já leem o campo como inteiro. Dos campos comparados com tabelas, só este é numérico (os outros são `xs:normalizedString` ou `xs:string`) |

## 5. Desenho

### 5.1 Ficheiros no fim de E2

```
app\normas\
   perfis.py                 (+ campo `catalogo`: "regras.yaml" no NT2017, None no NT2026)
   tabelas.py                (novo, T2.1)
   catalogo.py               (novo, T2.3/T2.4: carregador, tipo de mensagem, aplicabilidade)
   nt2017\regras.yaml        (novo, T2.3)
app\validacao\
   nomenclatura.py           (+ parâmetro opcional `nao_verificadas`, E-075; 5.4)
   niveis.py                 (nível 3 ligado; estado F2-T4)
   regras\__init__.py        (REGISTOS = {"NT2017": nt2017.REGRAS})
   regras\motor.py           (T2.4)
   regras\verificadores.py   (T2.6, famílias)
   regras\nt2017.py          (T2.6, ligação código → verificador com parâmetros)
   tabelas_fonte.py          (lote 2a, T2.5: APP-TAB-01, VG-002, APP-ID-01)
app\core\modelos.py          (+ ResultadoRegra)
app\rececao\leitura.py       (grava os resultados do nível 3; revalidar no lote 2a)
app\web\main.py, templates\  (relatório com nível 3; lista; /catalogo no lote 2a)
scripts\validar_reais.py     (novo)
tests\construtores.py        (novo: XML sintéticos válidos por tipo)
tests\test_tabelas.py, test_catalogo_nt2017.py, test_motor.py, test_regras_lote1.py,
tests\test_regras_vg.py, test_regras_lote2.py (lote 2), test_tabelas_fonte.py (lote 2),
tests\test_cobertura_regras.py, test_reais_fase2.py   (novos)
tests\test_xsd_trabalho.py   (teste da T1.4 (i) limitado ao que o gerador escreve, mais dois testes novos: E-074, 6.8)
tests\fixtures_reais\fase2_nt2017\   (fora do git: ocorrencias.tsv, resultados_regras.tsv, analise_nt2017.tsv)
requirements.txt             (+ PyYAML, versão fixa)
```

**O catálogo na pasta do perfil (E-074).** O `scripts/gerar_xsd_trabalho.py` (T1.4) só escreve `app/normas/<perfil>/xsd_trabalho/`, `app/normas/<perfil>/tabelas/` e `app/normas/CORRECOES.md`, e não toca em mais nada de `app/normas/` (`docs/planos/F1_plano.md` T1.4, "Interface"; o script, l. 6 e 369–378). O `regras.yaml` fica em `app/normas/<perfil>/`, ao lado dessas pastas (PLANO T2.2 e T2.3; MEGA_PROMPT §7.2 e §7.3), é mantido à mão e nunca é escrito pelo gerador. O script não muda.

### 5.2 Catálogo: formato de cada registo (`app/normas/nt2017/regras.yaml`)

Cabeçalho do ficheiro: um comentário com a origem (RV versão 1.4, 17-07-2019; L4 Anexo A para os resumos; L2 Anexo para os tipos de 2026) e a nota "mantido à mão; a transcrição literal vem do PDF". Corpo: lista `regras:` com um registo por código, pela ordem do documento (VG, CPLC, BA, DDORC, DOREC, DODES, DTAS, BLC, DR, DAPL, DFC, EC, AI, AFT, PI, DPPI).

```yaml
regras:
  - codigo: DTAS-002
    ficheiro: DTAS                 # tipo de ficheiro; "todos" nas VG
    codigo_original: "DTAS -002"   # só quando difere (D-53/L4 D21; "AI/AFT/PI-001" nos desdobrados, D-22)
    pagina: 13                     # página do PDF (= número impresso a partir da p. 4)
    resumo: "Vincenda de médio/longo prazo [B] = total de médio/longo prazo [G], por agregado"   # L4 Anexo A
    descricao: "…texto literal do PDF…"   # vazio até transcrito (A-18)
    descricao_transcrita: true
    estado: ativa                  # ativa | inativada | eliminada | desativada | em_branco | NA
    estado_literal: ""             # como no documento ("Inativada" nas 3)
    vigencia: null                 # ou {desde: {ano: 2026, periodo: "010"}, origem: "documento 2026, nota 2"}
    desativada_desde: null         # {ano, periodo} (usado no NT2026)
    periodos: todos                # ou lista de códigos de 3 dígitos, ex. ["001", …, "012"]
    tipo_mensagem:
      esquema: fixo                # fixo | trimestral | dois_primeiros_meses | datado | em_branco | NA | por_definir
      valor: erro                  # só em "fixo"
      datas: []                    # só em "datado": [{desde: {ano, periodo}, valor: aviso|erro}]
      origem: "documento 2026"     # documento 2017 | documento 2026 | documento 2026, nota N | relatório do S3CP | por definir
    nivel: D                       # XSD | D | X-BA | X-ficheiro | P | EXT | INF | PROC
    nivel_secundario: null         # ex. EXT na 2.ª parte da BA-010
    cruza_com: null                # em X-ficheiro: CPLC, DR, BLC, DDORC, DOREC
    tabela_fonte: null             # nome do ficheiro em app/normas/nt2017/tabelas, quando a regra usa tabela; uma lista quando usa mais de uma (CPLC-008, VG-009: L4 Anexo A; E-103)
    aplicabilidade: todas          # todas | AC | "AC (2.ª parte)"
    implementacao: nivel_3         # nao | nivel_1 | nivel_2 | nivel_3
    lote: 1                        # 1 | 2 | E7 | fase7 | null (prioridade do PLANO 5.1)
    parte_nao_verificada: null     # texto da parte que a aplicação não verifica (regras parciais)
    motivo: null                   # obrigatório se implementacao = nao e não houver motivo por omissão (5.4)
    notas: ""
    # Só no NT2026 (opcionais, E4): asterisco, nova_ou_alterada, fonte_alteracao
```

Correspondência dos níveis da L4 (Anexo A, legenda) para o campo `nivel`: `F` e `F+T` → `D` (com `tabela_fonte` no segundo); `BA` → `X-BA`; `X:nome` → `X-ficheiro` (`cruza_com`); `P`, `EXT`, `PROC`, `XSD` iguais. Fica a classificação principal da L4 (BA-010 é `D`, com `nivel_secundario: EXT`).

**Tipo de mensagem no NT2017 (regra de preenchimento, P-04 e F2-D1):**

1. DOREC-001: `fixo` `aviso`, origem "documento 2017" (RV p. 10: "o sistema emite apenas um aviso de alerta").
2. Códigos com nota do documento de 2026 para dados de 2026 (notas 2, 4, 6 e 8: BA-009, BA-010, BA-015, BA-025, DOREC-024, DODES-009; nota 3: BA-024): `vigencia.desde` = 2026/010 (BA-024: período 014 de 2026), `fixo` `aviso`, origem "documento 2026, nota N" (L2 2.4).
3. Os restantes códigos que existem no documento de 2026: o esquema da coluna "Tipo de mensagem" de 2026 (L2 Anexo): `Erro`/`Aviso` → `fixo`; "E/A trim" → `trimestral` (erro em 003, 006, 009, 012 e 014; aviso nos outros); "E/A 2m" → `dois_primeiros_meses` (aviso em 001 e 002; erro nos outros); `NA` → `NA`; em branco → `em_branco`. Origem "documento 2026". Onde há relatório real com o mesmo tipo (L6 2.7.4: DTAS-001, DTAS-003, AFT-004, DFC-001, DFC-002 `Erro`; DOREC-001, DODES-037, DDORC-001 `Aviso`), acrescenta-se "; confirmado por relatório do S3CP".
4. Códigos sem tipo no documento de 2026 (os 3 eliminados; BA-006 e BA-007, em branco): `em_branco` ou `por_definir`, com origem. **Nenhuma regra com `por_definir`, `em_branco` ou `NA` pode ter `implementacao: nivel_3`** (o teste do catálogo garante-o; se acontecer, condição de paragem S7).
5. As VG não têm coluna de tipo em nenhum dos documentos (L4 2.1; L2 2.1). As 7 VG estruturais (`nivel_1`/`nivel_2`) e a VG-002 (lote 2a) ficam `fixo` `erro`, origem "documento 2017, VG-013 (informação que não cumpre a forma ou o conteúdo é rejeitada)"; é o tipo que os níveis 1 e 2 já dão (F1-D5). As outras VG ficam `NA`.

**Estado no NT2017:** o do documento de 2017 (`ativa`; `inativada` nas DOREC-017, DPPI-004 e DPPI-005). "Desativada 2027" do documento de 2026 (BA-022, DODES-037) não se aplica a dados de 2026 (fica em `notas`).

### 5.3 Tabelas fonte (`app/normas/tabelas.py`, T2.1)

```python
@dataclass(frozen=True)
class Elemento:            # Funcao/Elemento
    tipo: str              # "Rubrica" | "RubricaAgregadora" | "MacroRubrica"
    sinal: int             # +1 | -1 (o texto vem " + " / " - ", com espaços)
    codigo: str

@dataclass(frozen=True)
class Agregado:            # MacroRubrica ou RubricaAgregadora da tabela
    codigo: str; designacao: str; obrigatorio: bool; resumo_da_funcao: str; elementos: tuple[Elemento, ...]

@dataclass(frozen=True)
class TabelaRubricas:
    nome: str; macros: Mapping[str, Agregado]; agregadoras: Mapping[str, Agregado]
    rubricas: Mapping[str, tuple[str, bool]]    # código -> (designação, obrigatório), pela ordem do ficheiro

def tabela_rubricas(perfil: Perfil, nome: str) -> TabelaRubricas: ...   # em cache por (perfil.codigo, nome); nome tem de estar em perfil.tabelas
```

- Lê de `perfil.pasta_tabelas / nome` com `etree.XMLParser(resolve_entities=False, no_network=True)` a partir dos bytes (o BOM fica com o `lxml`). Textos com `.strip()`. Um `Sinal` que não seja `+` ou `-` depois do `strip`, ou um `Tipo` fora dos três, levanta `ValueError` (nunca se assume).
- O `Tipo` `MacroRubrica` existe na tabela do BLC (`PL1P1 = P1 + PL1`, verificado em `NT2017n1_RubricasBLC_2019.xml`).
- Lote 2a acrescenta `plano_contas_central(perfil, nome) -> Mapping[str, str]` (código → `A`/`M`; o nome da tabela é explícito desde o E-103) e `valores_tabela_pequena(perfil, nome) -> frozenset[str]` para `PlanosContas`, `TipoReceitaDespesa` e `TiposContasCPLC` (com o texto solto de `TiposContasCPLC`, L5 2.6), e só para estas: o plano de contas central lê-se só por `plano_contas_central` (E-103, que desfaz a I-50). Todas as funções de leitura de tabelas recebem o nome da tabela. `RelacaoContasRubricas` fica para a Fase 7 (C-F2-3).

### 5.4 Motor (`app/validacao/regras/motor.py`, T2.4)

```python
@dataclass(frozen=True)
class Falha:                       # o que um verificador devolve; não sabe o tipo de mensagem
    mensagem: str; caminho: str | None = None; linha: int | None = None; id_registo: str | None = None

@dataclass(frozen=True)
class Contexto:
    arvore: etree._ElementTree; perfil: Perfil; ano: int; periodo: str; tipo: str

Verificador = Callable[[Contexto], list[Falha]]

@dataclass(frozen=True)
class ResultadoRegraCalc:
    codigo: str; resultado: str; motivo: str | None   # resultado: passou | passou_parcial | erro | aviso | nao_verificada | nao_aplicavel

@dataclass
class Nivel3:
    ocorrencias: list[Ocorrencia]; resultados: list[ResultadoRegraCalc]; catalogo_sha256: str

def avaliar(ctx: Contexto, ocorrencias_n12: list[Ocorrencia], parado_em: int | None,
            *, nao_verificadas_n1: Mapping[str, str] | None = None) -> Nivel3 | None:
    """None se o perfil não tiver catálogo (NT2026 até E4).
    nao_verificadas_n1: código -> motivo das verificações que o nível 1 não chegou a fazer (E-075)."""
```

Os parâmetros `catalogo` e `registo` que o código já tem, só para os testes, mantêm-se.

Para cada regra do catálogo com `ficheiro` = tipo do ficheiro ou `todos`, pela ordem do catálogo, o primeiro caso que se aplica:

| # | Condição | Resultado | Motivo (texto para a equipa) |
|---|---|---|---|
| 1 | `estado` `inativada` ou `eliminada` | `nao_aplicavel` | "Regra inativada na norma" / "Regra eliminada" |
| 2 | `desativada_desde` ≤ (ano, período) | `nao_aplicavel` | "Desativada a partir de AAAA/PPP" |
| 3 | `vigencia.desde` > (ano, período) | `nao_aplicavel` | "Só se aplica a partir de AAAA/PPP (origem)" |
| 4 | período fora de `periodos` | `nao_aplicavel` | "Não se aplica ao período PPP" |
| 5 | `parado_em` não é `None` (houve erros nos níveis 1 ou 2) e a regra é de nível 3 | `nao_verificada` | "A validação parou no nível N (erros de estrutura)" |
| 6 | `implementacao: nao` | `nao_verificada` | `motivo` do registo, ou o motivo por omissão do nível: `X-BA`/`X-ficheiro` → "Regra cruzada com outro ficheiro: Fase 7"; `P` → "Regra entre períodos: Fase 7"; `EXT` → "Depende de dados que só o S3CP tem"; `PROC`/`INF` → "Regra processual ou informativa: não se verifica no conteúdo do ficheiro"; `D` com `lote: 2` → "Ainda não implementada (prevista no lote 2)"; `D` com `lote: E7` → "Só nos períodos 13 e 14: fica para a etapa E7" |
| 7 | `implementacao: nivel_1` ou `nivel_2` | Por esta ordem (E-075, F2-T11): **7a** `erro`/`aviso` se houver ocorrência com o código da regra; na VG-021 e na VG-022, as ocorrências VG-000 **de nível 2** (`nivel == 2`: o XSD verifica-as e o S3CP reporta-as como VG-000, DT-06; uma VG-000 do nível 1 é do cabeçalho e não conta para elas). **7b** `nivel_1` e código em `nao_verificadas_n1` → `nao_verificada`. **7c** `nivel_2` e `parado_em == 1` → `nao_verificada`. **7d** `passou` | 7b: o motivo que o nível 1 deu (tabela abaixo). 7c: "A validação parou no nível 1 (erros de estrutura)" |
| 8 | `implementacao: nivel_3` | tipo = `tipo_mensagem(regra, ano, periodo)`; chama o verificador do registo do perfil; com falhas → `erro`/`aviso` e uma `Ocorrencia(nivel=3, codigo, tipo, …)` por falha; sem falhas → `passou`, ou `passou_parcial` se `parte_nao_verificada` | `parte_nao_verificada` quando há |

**Invariante (F2-T11, E-075).** `passou` e `passou_parcial` só quando a verificação da regra correu sobre o ficheiro. Uma regra de um nível que não correu, ou cuja verificação o próprio nível não fez, é `nao_verificada` com o motivo. Na Fase 7 (nível 4) vale o mesmo. Consequências na linha 7:

- **VG-000** com paragem no nível 1: `erro` se o nível 1 deu VG-000 (cabeçalho em falta ou incompleto é erro de estrutura, RV p. 5); senão `nao_verificada` (o XSD não correu).
- **VG-021 e VG-022** com paragem no nível 1: sempre `nao_verificada`, mesmo com VG-000 do nível 1.
- **VG das verificações do nível 1** que o `nomenclatura.py` não chega a fazer, com perfil determinado (sem perfil, o motor não corre e não há resultados de regras). O `validar_nomenclatura` ganha o parâmetro opcional, só por nome, `nao_verificadas: dict[str, str] | None = None`. Quando é dado, regista `código → motivo` assim:

| Código | O nível 1 não faz a verificação quando | Motivo registado |
|---|---|---|
| VG-009 | o cabeçalho não tem `Periodicidade` (ou está vazia) | "Não verificada: o cabeçalho não tem Periodicidade (ver VG-000)" |
| VG-009 | a `Periodicidade` é `S` ou `D` | "Não verificada: a periodicidade S ou D não é aceite pela aplicação (ver APP-NOM-02)" (com a letra do ficheiro) |
| VG-019 | o cabeçalho não tem `Periodo` ou `Periodicidade` | "Não verificada: o cabeçalho não tem <campos em falta, separados por vírgula> (ver VG-000)" |
| VG-019 | a `Periodicidade` é `S` ou `D` | o mesmo motivo da VG-009 nesse caso |
| VG-020 | o cabeçalho não tem `Entidade` (a comparação do NIF do nome corre sempre) | "Não verificada: o cabeçalho não tem Entidade (ver VG-000); só se comparou o NIF do nome do ficheiro" |

  O `nomenclatura.py` não muda mais nada: as mesmas ocorrências, pela mesma ordem, e o mesmo retorno. A VG-018 corre sempre que há perfil. Uma VG-020 com erro no NIF do nome dá `erro` pela 7a, antes da 7b.

- Exceção num verificador: F2-T6.
- **Verificações da aplicação (`APP-`, F2-T9; E-092).** O registo é `VERIFICACOES_APP[perfil.codigo]`: código → (tipo da ocorrência, verificador, tipos de ficheiro a que se aplica, ou `None` para todos). Correm em `avaliar`, depois das regras do catálogo, e só quando nem o `catalogo` nem o `registo` são injetados (I-37). Para cada uma que se aplica ao tipo do ficheiro, por esta ordem: (1) `parado_em` não é `None` → `nao_verificada`, motivo "A validação parou no nível N (erros de estrutura)" (o mesmo texto da linha 5); (2) o verificador levanta exceção → `nao_verificada`, motivo "erro interno ao verificar (ver o registo)", exceção no log, nenhuma ocorrência (F2-T6); (3) com falhas → o tipo do registo e uma `Ocorrencia(nivel=3, …)` por falha; (4) sem falhas → `passou`. O resultado junta-se a `Nivel3.resultados`, depois das regras, e grava-se em `resultado_regra` como as outras linhas. Um tipo de ficheiro a que a verificação não se aplica não tem linha (como as regras de outros ficheiros). `APP-TAB-01` aplica-se aos tipos com tabela (as chaves de `TABELAS_POR_TIPO`, `SALDOS_POR_TIPO` e `PEQUENAS_POR_TIPO`: não ao EC nem ao DPPI, que têm a EC-003 e a DPPI-006, I-42); `APP-ID-01`, a todos. O estado (F2-T4) não muda: vem das ocorrências.
- `catalogo_sha256` = SHA-256 dos bytes do `regras.yaml` carregado.
- Nenhum `if ano`: o catálogo vem de `perfil.catalogo`; o registo de verificadores de `REGISTOS[perfil.codigo]`. O teste da T1.5 ("nenhum literal `2027` fora de `app/normas/`") continua a passar.

**`app/normas/catalogo.py`:** `carregar_catalogo(perfil) -> Catalogo | None` (em cache; `yaml.safe_load`); valida cada registo ao carregar (chaves desconhecidas, obrigatórias em falta, valores fora das listas da 5.2 → `ValueError` com o código da regra); `tipo_mensagem(regra, ano, periodo) -> str | None`; `aplica(regra, ano, periodo) -> (bool, motivo)`.

### 5.5 Verificadores genéricos (`app/validacao/regras/verificadores.py`)

Cada família é uma função que recebe os parâmetros e devolve um `Verificador`. Regras comuns:

- Caminhos relativos ao elemento raiz (`raiz.findall("Registos/Registo")`).
- Um **campo obrigatório no XSD** ausente num elemento é um erro da aplicação (levanta exceção → F2-T6), nunca se lê como zero. Um campo `minOccurs="0"` ausente conta como `0.00`.
- Uma **linha** (rubrica, agregadora) ausente do ficheiro conta como `0.00` na conta e a mensagem diz quais faltavam (a falta é assinalada pela regra "todas as rubricas", F2-A4).
- `caminho` = `arvore.getpath(elemento)`; `linha` = `elemento.sourceline`; `id_registo` = `"<nome do 1.º filho ID_…>=<valor>"` do elemento em causa (ex. `ID_Registo=3`, `ID_RubricasAgregadoras=7`); com vários registos, os IDs separados por vírgulas até 60 carateres (com "…" se cortados) e a lista completa na mensagem.

| Família | Assinatura | O que verifica | Mensagem (forma) |
|---|---|---|---|
| `todas_as_rubricas` | `(tabela, blocos: tuple[str, ...])` | Cada código de `Rubricas/Rubrica` da tabela aparece em pelo menos um elemento dos `blocos` (filho `Rubrica`) | "Falta a rubrica DTAS251 (designação) da tabela NT2017n1_RubricasDTAS.xml: todas as rubricas têm de constar, mesmo com valor 0.00." `caminho` = o primeiro bloco |
| `resumo_igual_registos` | `(resumo: str, chave_resumo: str, registos: str, chave_registo: str, pares: tuple[tuple[str, str], ...], normalizar_chave)` | Para cada valor da chave presente no resumo ou nos registos: cada campo do resumo = soma do campo correspondente nos registos com a mesma chave. Resumo sem registos → soma 0.00; registos sem linha de resumo → uma falha por campo, com o resumo a 0.00 e a mensagem "não há linha de resumo para …"; chave repetida no resumo → falha "linha de resumo repetida" | "Resumo TipoReceitaDespesa = 1: TotalReceitasLiquidadas = 10.00; soma de ReceitasLiquidadas nos 3 registos = 9.00; diferença 1.00." |
| `agregado_pela_formula` | `(tabela, codigos: tuple[str, ...], colunas: tuple[tuple[str, str], ...], resumo_agregadoras: str, resumo_macros: str \| None, registos: str)` | Para cada código (agregadora ou macro da tabela) e cada par de colunas: valor no resumo = Σ sinal × valor do elemento; elemento `Rubrica` = soma dos registos com essa `Rubrica` (coluna do registo); `RubricaAgregadora`/`MacroRubrica` = linha do resumo com esse código (coluna do resumo). Linha do resumo do próprio código em falta → falha "falta no resumo" | "RA02 (Receita Corrente), coluna TotalGeral: no resumo 10.00; pela fórmula da tabela (=R1 + R2 + …) 9.00; diferença 1.00. Em falta no ficheiro (contadas como 0.00): R7." |
| `soma_em_linha` | `(linhas: tuple[tuple[str, tuple[tuple[str, int], ...], str, str], ...])` — cada linha: (caminho, parcelas (campo, sinal), campo total, rótulo) | Em cada elemento de cada caminho: Σ sinal × parcela = total | "Registo ID_Registo=3 (rubrica DTAS111): [A] + [C] = 15.00; [F] = 10.00; diferença 5.00." |

As famílias do lote 2 (`menor_ou_igual_por_chave`, `valor_nulo`, `total_igual_total`, `coluna_igual_coluna`, `pertence_a_tabela`, `ids_unicos` e as específicas do BA e do CPLC) estão na secção 7.

### 5.6 Modelo de dados (`app/core/modelos.py`)

```python
class ResultadoRegra(Base):
    __tablename__ = "resultado_regra"
    __table_args__ = (UniqueConstraint("versao_id", "codigo"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    versao_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))
    codigo: Mapped[str] = mapped_column(String(20))
    resultado: Mapped[str] = mapped_column(String(20))
    motivo: Mapped[str | None] = mapped_column(Text, nullable=True)
    catalogo: Mapped[str] = mapped_column(String(64))   # SHA-256 do regras.yaml
```

Os estados `COM_AVISOS` e `VALIDO` já existem como constantes. O comentário "Nesta fase só se usam RECEBIDO e COM_ERROS" passa a dizer quais se usam na Fase 2.

### 5.7 Validação por níveis (`app/validacao/niveis.py`)

`RelatorioValidacao` ganha `resultados_regras: list[ResultadoRegraCalc] | None` e `catalogo_sha256: str | None`. `validar(dados, ident)`: nível 1 (com um `dict` vazio passado como `nao_verificadas` ao `validar_nomenclatura`, que segue para `avaliar(…, nao_verificadas_n1=…)` em todos os casos, E-075); se erros, para (nível 3 com o motivo da linha 5 da tabela 5.4, e as linhas 7b e 7c); nível 2; se erros, idem; nível 3 com `avaliar`. Estado pela F2-T4. Se `avaliar` devolver `None`, o estado é o da Fase 1 (`RECEBIDO`) e mantém-se `TEXTO_ESTRUTURA_VALIDA`.

`app/rececao/leitura.py`: o bloco que grava as ocorrências passa a uma função `_gravar_relatorio(sessao, ficheiro, versao, relatorio)`, que grava também as linhas `ResultadoRegra`. Sem outras mudanças na receção.

### 5.8 Relatório e lista (`app/web/`)

- **Lista (`/`):** selos `VALIDO` `.ok`, `COM_AVISOS` `.parcial`, `COM_ERROS` `.erro`, `RECEBIDO` `.neutro` (classes que já existem no `style.css`); coluna "Regras não verificadas" (número, F2-T5); o subtítulo deixa de dizer que as regras de conteúdo não são verificadas e passa a dizer que se verificam as regras implementadas e que as outras aparecem como "não verificada pela aplicação".
- **Relatório (`/ficheiros/{id}`):** novo cartão "Regras de conteúdo (nível 3)", só quando a versão tem linhas `ResultadoRegra`:
  - linha de resumo: "Catálogo NT2017 (versão SHA-256 abreviado)"; "Verificadas: X (passou P, com erro E, com aviso A); não verificadas pela aplicação: Y; não aplicáveis: Z";
  - se houver regras com `descricao_transcrita: false`: "Catálogo provisório: N regras mostram o resumo em vez da descrição literal (A-18)";
  - tabelas por resultado, por esta ordem: erro, aviso, passou parcial, não verificada (com o motivo), passou, não aplicável (com o motivo). Cada linha: código, descrição (a literal; se não houver, o resumo com a marca "resumo"), número de ocorrências. "Passou" e "não aplicável" dentro de `<details>` (sem JavaScript).
  - Uma regra parcial que falha (BA-010, 013, 014: `erro`/`aviso` com `parte_nao_verificada`) diz o que ficou por verificar: nos grupos "Com erro" e "Com aviso", a coluna "Parte não verificada pela aplicação" aparece quando alguma linha do grupo a tem (o motivo gravado pela 5.4, linha 8); o mesmo título vale em "Passou, em parte"; "Não verificada" e "Não aplicável" mantêm "Motivo" (MEGA_PROMPT §8.2; E-098).
  - A tabela de ocorrências que já existe mantém-se; o código de cada ocorrência de nível 3 liga à linha da regra (`#regra-DTAS-001`).
  - As linhas `APP-` de `resultado_regra` não entram neste cartão nem nas suas contagens, nem no número de regras não verificadas da lista e do relatório (F2-T5, F2-T9; E-092).
- **Bloco "Verificações da aplicação (sem regra numerada na norma)"** (lote 2a; E-092): aparece sempre que a versão tem linhas `APP-`. Uma tabela com uma linha por verificação (código, resultado com os mesmos títulos dos grupos das regras, motivo, número de ocorrências) e, havendo ocorrências `APP-`, a tabela dessas ocorrências.
- Sem catálogo (NT2026): mantém-se o texto da Fase 1.
- Nenhum `http://` nem `https://` nos templates; "Envio: simulado" em todas as páginas (os testes da Fase 1 continuam a garanti-lo).

### 5.9 O que já fica preparado para o NT2026 (E4), sem o preencher

- O formato do registo (5.2) cobre os campos do NT2026: os quatro esquemas de tipo de mensagem, `estado` `eliminada`/`desativada`/`em_branco`, `desativada_desde`, `vigencia`, `nivel` `INF`, `aplicabilidade`, e os opcionais `asterisco`, `nova_ou_alterada`, `fonte_alteracao`. O carregador valida-os já, para o E4 não o refazer.
- O motor não conhece o perfil; o E4 acrescenta `app/normas/nt2026/regras.yaml`, `perfil.catalogo = "regras.yaml"` no NT2026 e `app/validacao/regras/nt2026.py`, reutilizando as famílias com outros parâmetros (por exemplo DTAS-001 de 2026: [B] + [D] = [G], com os campos novos). O teste da T1.4 (i) já aceita o catálogo na pasta do perfil quando `perfil.catalogo` o nomeia (E-074): o E4 não muda esse teste. Se o ficheiro for criado sem preencher `perfil.catalogo`, o teste falha, e é esse o comportamento pretendido.
- O carregador de tabelas é o mesmo para os dois perfis (as contagens do NT2026 testam-se em E4).

## 6. Tarefas do lote 1

Comandos na raiz do projeto. Cada tarefa termina com a sua verificação.

### 6.1 Dependência PyYAML

`& .\.venv\Scripts\python.exe -m pip install PyYAML`; acrescentar ao `requirements.txt` a linha `PyYAML==<versão instalada>` (o resto do `pip freeze` não muda). Se a instalação falhar: S1.

**Verificação:** `& .\.venv\Scripts\python.exe -c "import yaml; print(yaml.__version__)"`; `git diff requirements.txt` mostra só essa linha.

### 6.2 T2.1-a — Tabelas `TabelaRubricas`

`app/normas/tabelas.py` como em 5.3 (sem as funções do lote 2a).

**Testes (`tests/test_tabelas.py`):**

1. Contagens (macros / agregadoras / rubricas), L5 2.6 e verificadas pelo planeador nesta data: `NT2017n1_RubricasDDORC_2019.xml` 2/21/76; `NT2017n1_RubricasDFC_2019.xml` 0/12/43; `NT2017n1_RubricasDTAS.xml` 2/14/20; `NT2017n1_RubricasBLC_2019.xml` 4/5/56; `NT2017n1_RubricasDR_Desde2022.xml` 0/4/24; `NT2017n1_RubricasDAPL_2019.xml` 0/0/18.
2. `DFCX07` da tabela do NT2017 tem o elemento `DFC42` (L5 2.7).
3. `RA01` do DDORC tem `RI04` com sinal −1 (L5 B.3); `PL1P1` do BLC tem dois elementos `MacroRubrica` (`P1`, `PL1`).
4. `Sinal` com espaços (`" + "`) dá +1; um XML sintético (escrito no teste, numa pasta temporária, com um perfil de teste) com `Sinal` `"x"` levanta `ValueError`.
5. Um nome que não está em `perfil.tabelas` levanta `ValueError`.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_tabelas.py`

### 6.3 T2.3-a — Catálogo NT2017 (261 registos) e carregador

1. Criar `app/normas/nt2017/regras.yaml` com os 261 registos (5.2). Os campos `codigo`, `ficheiro`, `pagina`, `resumo`, `estado`, `nivel`, `cruza_com` e `tabela_fonte` tiram-se da L4 Anexo A (pode usar-se um script de uma só vez, no scratchpad, fora do projeto; o YAML é a partir daí mantido à mão). Desdobrar AI/AFT/PI-001 a 005 em `AI-00n`, `AFT-00n`, `PI-00n` com `codigo_original: "AI/AFT/PI-00n"` e `ficheiro` próprio (D-22).
2. `tipo_mensagem` de **todos** os 261 pela regra da 5.2 (fonte: L2 Anexo, tipos de 2026; L6 2.7.4 para "confirmado"). As 19 regras do lote 1 e as 7 VG estruturais têm-no obrigatoriamente; nas outras, se o criador não o conseguir fixar a tempo, `por_definir` com origem "por definir (lote 2)".
3. `implementacao`: `nivel_1` em VG-009, VG-018, VG-019, VG-020 (códigos que o `nomenclatura.py` já emite); `nivel_2` em VG-000, VG-021, VG-022; `nivel_3` nas 19 do lote 1; `nao` em todas as outras, com `lote` (2, E7, `fase7`) ou `motivo`. Motivos explícitos obrigatórios: BA-002, 004, 015, 016, 018 → "Redação com mais de uma leitura: a ler com a pessoa na revisão do catálogo (P-06)"; EC-002 → "Depende de dados que só o S3CP tem (D-21, D-25)"; VG-015 → "Não se verifica no conteúdo além do cabeçalho (que o nível 1 verifica)"; VG-016 → "Processual: o NIF é verificado como VG-020 no nível 1".
4. `periodos` e `vigencia` só onde o texto de 2017 ou uma nota de 2026 os fixa: BA-004 `001`–`013`; BA-005 `014`; BA-006 `001`–`004`; BA-007 `005`–`014`; BA-008 `001`–`013`; BA-024 `014`; DOREC-005, DODES-007, DODES-008 `001`–`012` (no `014` o texto de 2017 não impõe zero, e a "parte do período 14" do PLANO 5.1 é prioridade 3: fica em `notas` "período 14: etapa E7 (D-16)"; o `013` fica fora pela D-16); DOREC-016, DODES-024, DODES-025, BLC-027 `014`. As vigências das notas de 2026 (5.2, ponto 2).
5. `descricao` literal das **19 do lote 1 e das 7 VG estruturais** (transcrição: 6.9). Nas outras, `descricao: ""` e `descricao_transcrita: false` (A-18).
6. `app/normas/catalogo.py` (5.4) e `perfis.py` com o campo `catalogo`.

**Testes (`tests/test_catalogo_nt2017.py`):**

1. Total 261; por ficheiro: VG 23, CPLC 11, BA 25, DDORC 12, DOREC 24, DODES 37, DTAS 5, BLC 60, DR 27, DAPL 2, DFC 4, EC 8, AI 5, AFT 5, PI 5, DPPI 8 (L4 2.2, desdobrado); códigos únicos; sem saltos na numeração de cada ficheiro.
2. `inativada` exatamente em DOREC-017, DPPI-004, DPPI-005.
3. Níveis: `D` 88 (84 específicas + VG-002, 009, 015, 019), `X-BA` 130, `X-ficheiro` 9, `P` 8, `EXT` 7, `PROC` 15, `XSD` 4 (L4 2.3, desdobrado; soma 261).
4. Tipos (funções `tipo_mensagem` e `aplica`): DOREC-001 `aviso` com origem "documento 2017"; DODES-037 e DDORC-001 `aviso` com origem a começar por "documento 2026" (PLANO T2.3); BA-009 em 2026/011 aplica-se com tipo `aviso` e em 2026/009 não se aplica (vigência desde 2026/010); DOREC-023 em 2026/011 `aviso` e em 2026/012 `erro` (F2-D1); BA-008 em 2026/011 `erro`; DTAS-001 `erro`.
5. Nenhuma regra com `implementacao: nivel_3` tem esquema `por_definir`, `em_branco` ou `NA`; todas as `nao` têm motivo (explícito ou por omissão, pela função do motor).
6. As 19 do lote 1 e as 7 VG estruturais têm `descricao_transcrita: true` e descrição não vazia.
7. O carregador recusa: chave desconhecida, `estado` fora da lista, `esquema` `fixo` sem `valor`, `implementacao` `nao` com nível `D` sem `lote` nem `motivo` (YAML sintéticos escritos no teste).
8. `perfis.PERFIS["NT2026"].catalogo is None`.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_catalogo_nt2017.py tests\test_perfis.py tests\test_xsd_trabalho.py` (o último com as alterações da 6.8, E-074: criar o `regras.yaml` na pasta do perfil fazia falhar o teste da T1.4 (i))

### 6.4 T2.4 — Modelo, motor e estados

`ResultadoRegra` (5.6); `motor.py` (5.4); `niveis.py` (5.7); `_gravar_relatorio` em `leitura.py`.

**Testes (`tests/test_motor.py`)**, com um catálogo e um registo de verificadores de teste (injetados; não o do NT2017) e com o real do NT2017 onde indicado:

1. Regra `nao` de nível `D` com `lote: 2` → `nao_verificada`, motivo "Ainda não implementada (prevista no lote 2)".
2. Regra `X-BA` → `nao_verificada`, motivo com "Fase 7" (PLANO T2.4).
3. Regra `inativada` → `nao_aplicavel` (DOREC-017 num DOREC sintético, catálogo real).
4. Fora de `periodos` → `nao_aplicavel`; fora da vigência → `nao_aplicavel`.
5. Verificador que levanta exceção → `nao_verificada`, motivo "erro interno…", e nunca `passou` (F2-T6).
6. Estados: só ocorrências de erro → `COM_ERROS`; só avisos (nível 3 ou `APP-NOM-03`) → `COM_AVISOS`; nada → `VALIDO`.
7. Erro de nível 2 → nível 3 não corre; as regras de nível 3 ficam `nao_verificada` com "parou no nível 2".
7b. (E-075) **Invariante F2-T11**, pelo `validar` completo, com o catálogo real do NT2017, sobre seis sintéticos parametrizados: DTAS com `Periodo` vazio no cabeçalho; DTAS com `Periodicidade` vazia; DTAS com `Entidade` vazia; DTAS com `Periodicidade` `S` (nome `M`); DTAS com periodicidade `T` no nome e no cabeçalho (paragem no nível 1 por VG-009); BA com um elemento a mais (paragem no nível 2). Em cada um, nenhuma regra com `implementacao` `nivel_2` (se `nivel_parado == 1`) ou `nivel_3` (se `nivel_parado` não é `None`) tem `passou` ou `passou_parcial`; e nenhuma regra tem `passou` se o seu código está nos `nao_verificadas` do nível 1 (o teste obtém-nos chamando `validar_nomenclatura` com o dicionário).
8. Perfil NT2026 (Ano 2027) → `avaliar` devolve `None`; estado `RECEBIDO`.
9. A mesma falha num DOREC sintético dá `aviso` em 2026/011 e `erro` em 2026/012 (DOREC-023, F2-D1).
10. Uma ocorrência de nível 3 traz código, mensagem com os valores (2 casas), caminho, linha e `id_registo`.
11. Base de dados: depois de `ler_entrada` com um sintético, a versão tem uma linha `ResultadoRegra` por regra do catálogo aplicável ao tipo (VG + as do tipo), com o SHA-256 do catálogo; nenhuma coluna `Float` (o teste de metadados da Fase 1 cobre a tabela nova). **Desde o lote 2a (E-092):** mais uma linha por verificação `APP-` que se aplica ao tipo (no BA sintético, `APP-TAB-01` e `APP-ID-01`, ambas `passou`).

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_motor.py tests\test_modelos.py`

### 6.5 T2.6-1 — As 19 regras da prioridade 1

Registo em `app/validacao/regras/nt2017.py`: `REGRAS: dict[str, Verificador]`. Os nomes das tabelas têm de estar em `PERFIS["NT2017"].tabelas` (teste). Tipos pela 5.2 (todos "documento 2026"). Nomes de campos verificados contra os XSD de trabalho do NT2017 em 2026-11-29.

| Código (RV p.) | Família | Parâmetros | Tipo |
|---|---|---|---|
| DTAS-001 (13) | `soma_em_linha` | Linhas (F2-A3): `Registos/Registo` — parcelas `DividaVincendaCurtoPrazo`, `IntervalosAntiguidadeDividaVencidaMenor90Dias`, `…De90a180Dias`, `…De180a365Dias`, `…Maior365Dias` (todas +1), total `TotalDividaPorNaturezaDespesaCurtoPrazo`; `Resumo/ResumoRubricaAgregadora` e `Resumo/ResumoMacroRubrica` — parcelas `TotalDividaVincendaCurtoPrazo`, `TotalIntervalosAntiguidadeDividaVencidaMenor90Dias`, `…De90a180Dias`, `…De180a365Dias`, `…Maior365Dias`, total `TotalDividaPorNaturezaDespesaCurtoPrazo`. Rótulo "[A] + [C]" e "[F]" ([C] = [1] + [2] + [3] + [4], F2-A2) | erro |
| DTAS-002 (13) | `soma_em_linha` | As mesmas três linhas: parcela `DividaVincendaMedioLongoPrazo` (resumos: `TotalDividaVincendaMedioLongoPrazo`), total `TotalDividaPorNaturezaDespesaMedioLongoPrazo`; rótulos "[B]" e "[G]" | erro |
| DTAS-005 (13) | `todas_as_rubricas` | `NT2017n1_RubricasDTAS.xml`; blocos `Registos/Registo` | erro |
| DDORC-003 (9) | `agregado_pela_formula` | `NT2017n1_RubricasDDORC_2019.xml`; código `RA02` (F2-A6) | erro |
| DDORC-004 (9) | idem | `RA03` | erro |
| DDORC-005 (9) | idem | `RA04` | erro |
| DDORC-006 (9) | idem | `RA05` | erro |
| DDORC-007 (9) | idem | `DA01` | erro |
| DDORC-008 (9) | idem | `DA02` | erro |
| DDORC-009 (9) | idem | `DA03` | erro |
| DDORC-010 (9) | idem | `DA04` | erro |
| DDORC-012 (9) | `todas_as_rubricas` | `NT2017n1_RubricasDDORC_2019.xml`; `Registos/Registo` | erro |
| BLC-060 (15) | `todas_as_rubricas` | `NT2017n1_RubricasBLC_2019.xml`; `Registos/Registo` | erro |
| DR-027 (16) | `todas_as_rubricas` | `NT2017n1_RubricasDR_Desde2022.xml`; `Registos/Registo` | erro |
| DAPL-002 (16) | `todas_as_rubricas` | `NT2017n1_RubricasDAPL_2019.xml`; `Registos/Registo` (F2-D2) | erro |
| DFC-004 (16) | `todas_as_rubricas` | `NT2017n1_RubricasDFC_2019.xml`; `Registos/Registo` e `RegistosConciliacao/Conciliacao` (F2-A4) | erro |
| BA-020 (8) | `resumo_igual_registos` | resumo `LstResumo/Resumo`, chave `SaldosEMovimentos`; registos `Registos/Registo/DetalheResumo`, chave `SaldosEMovimentos`; pares (`Debito`, `Debito`), (`Credito`, `Credito`) | erro |
| DOREC-023 (11) | `resumo_igual_registos` | resumo `Resumo/ResumoPorTipoDespesaReceita`, chave `TipoReceitaDespesa`; registos `Registos/Registo`, chave `TipoReceitaDespesa`; chave normalizada com `int()`; pares: cada filho `Total<X>` do resumo ↔ `<X>` do registo, exceto `TotalGeralReceitasCobradasLiquidas` ↔ `ReceitasCobradasLiquidasTotal`; `TotalRecebimentosDiferidos` ↔ `RecebimentosDiferidos` (ambos `0..1`) | trimestral (F2-D1) |
| DODES-036 (12) | `resumo_igual_registos` | igual ao DOREC; pares `Total<X>` ↔ `<X>`, exceto `TotalGeralDespesasPagasLiquidas` ↔ `DespesasPagasLiquidasTotal` | trimestral (F2-D1) |

Colunas do DDORC (pares resumo ↔ registo), para as oito regras: (`TotalReceitasProprias`, `ReceitasProprias`), (`TotalReceitasGerais`, `ReceitasGerais`), (`TotalFinanciamentoUniaoEuropeia`, `FinanciamentoUniaoEuropeia`), (`TotalEmprestimos`, `Emprestimos`), (`TotalFundosAlheios`, `FundosAlheios`), (`TotalGeral`, `Total`), (`TotalGeralAnoAnterior`, `TotalAnoAnterior`). Resumo `Resumo/RubricasAgregadoras` (chave `RubricaAgregadora`); sem bloco de macros no DDORC (L5 Anexo A).

Os pares do DOREC e do DODES escrevem-se como tuplos explícitos em `nt2017.py` (não se deduzem em tempo de execução). **Teste obrigatório:** lido o XSD de trabalho do NT2017, todos os filhos de `ResumoPorTipoDespesaReceita` menos o `ID_…` e `TipoReceitaDespesa` estão nos pares, e cada campo do registo dos pares existe no `Registo` (no DOREC: 18 pares; no DODES: 26). O mesmo teste para as colunas do DDORC, do DTAS e do BA.

### 6.6 Casos por regra e teste de cobertura

**`tests/construtores.py`:** funções que devolvem `bytes` de XML sintéticos **válidos contra o XSD de trabalho do NT2017**, com cabeçalho `503450189`, `Ano` 2026, período e periodicidade por argumento: `ba(…)`, `ddorc(…)`, `dorec(…)`, `dodes(…)`, `dtas(…)`, `blc(…)`, `dr(…)`, `dapl(…)`, `dfc(…)`.

- A lista de rubricas lê-se da tabela fonte do perfil (é a norma, não o código em teste); os valores são `0.00` salvo os que o teste passa por argumento.
- **Os valores dos resumos escrevem-se à mão em cada teste**, nunca calculados com `verificadores.py` (senão o teste confirmaria o próprio código). Exemplo DDORC: `R1` com `ReceitasProprias` e `Total` a `10.00`; o teste dá à mão `RA02`, `RA04`, `RA06`, `DA06`, `DA07`, `DA09`, `DA11`, `DA13`, `DA14` a `10.00` nas colunas respetivas e o resto a `0.00`.
- No DFC, `DFC31`–`DFC36`, `DFC42` e `DFC43` vão em `RegistosConciliacao`; as outras em `Registos`.
- Teste: cada construtor, com os valores por omissão, valida sem ocorrências nos níveis 1 e 2 e dá `passou` nas 19 regras.

**Casos (`tests/test_regras_lote1.py`, `tests/test_regras_vg.py`):** cada módulo expõe `CASOS: list[Caso]`, com `Caso(codigo: str, esperado: "passa" | "falha", executar: Callable[[], tuple[str | None, list[Ocorrencia]]], descricao: str)` (`executar` devolve o resultado da regra, ou `None` quando não há perfil, e as ocorrências), e um teste parametrizado que os corre. "falha" = o resultado é `erro` ou `aviso` **e** há pelo menos uma ocorrência com esse código; nas VG-021 e VG-022, uma ocorrência VG-000 (DT-06); na VG-018 com `Ano` ilegível não há perfil nem resultado, e basta a ocorrência VG-018. "passa" = `passou` e nenhuma ocorrência com esse código. Mínimo:

| Regra | Passa | Falha |
|---|---|---|
| DTAS-001 | DTAS com uma rubrica [A] 10.00, [1] 5.00, [F] 15.00 e resumos coerentes à mão | [F] dessa rubrica 14.00; **e** outro caso com o erro só na linha `ResumoRubricaAgregadora` (prova F2-A3) |
| DTAS-002 | [B] 7.00, [G] 7.00 | [G] 6.00 |
| DTAS-005 | 20 rubricas | sem `DTAS251` |
| DDORC-003 a 010 | DDORC coerente | um caso por regra: a sua agregadora com `TotalGeral` alterado; **e** um caso com outra coluna (`TotalFundosAlheios` de `RA02`) para provar as 7 colunas |
| DDORC-012 | 76 rubricas | sem `D7.2` |
| BLC-060, DR-027, DAPL-002 | todas | sem uma (a última da tabela) |
| DFC-004 | todas (com `DFC31` só em `RegistosConciliacao`, prova F2-A4) | sem `DFC41` |
| BA-020 | resumo = soma | `BA03` `Credito` do resumo +1.00 |
| DOREC-023 | coerente, com registos dos dois `TipoReceitaDespesa` | um `Total…` alterado; **e** registos de tipo 2 sem linha de resumo |
| DODES-036 | idem | idem |
| VG-000, VG-009, VG-018, VG-019, VG-020, VG-021, VG-022 | sintético válido | as mutações da Fase 1 (`tests/test_nomenclatura.py`, `tests/test_validacao_xsd.py`) pelo `validar` completo: elemento a mais; DTAS com `T`; `Ano` `20X6`; AI `013T`; `Entidade` diferente; `Medida` do BA com 4 carateres (no NT2017, depois da P7, as letras maiúsculas são admitidas: não servem de caso); três casas decimais |

**VG com paragem no nível 1 (E-075; `tests/test_regras_vg.py`, teste parametrizado novo; o `test_vg_estruturais_de_nivel_2_nao_passam_se_o_xsd_nao_correu`, que já existe, mantém-se).** Pelo `validar` completo. Os resultados esperados (`nv` = `nao_verificada`) são:

| Sintético (DTAS válido do construtor, com a mudança indicada) | VG-000 | VG-009 | VG-018 | VG-019 | VG-020 | VG-021, VG-022 |
|---|---|---|---|---|---|---|
| `<Periodo></Periodo>` | `erro` | `passou` | `passou` | `nv`, motivo com "Periodo" | `passou` | `nv`, motivo com "parou no nível 1" |
| `<Periodicidade></Periodicidade>` | `erro` | `nv`, motivo com "Periodicidade" | `passou` | `nv`, motivo com "Periodicidade" | `passou` | idem |
| `<Entidade></Entidade>` | `erro` | `passou` | `passou` | `passou` | `nv`, motivo com "Entidade" | idem |
| `<Periodicidade>S</Periodicidade>` (nome com `M`) | `nv` | `nv`, motivo com "APP-NOM-02" | `passou` | `nv`, motivo com "APP-NOM-02" | `passou` | idem |

Estes casos não entram nos `CASOS` (não são "passa" nem "falha" de uma regra) e o teste de cobertura não muda.

**Parâmetros explícitos (E-096).** Um caso por sentido não chega quando a regra tem uma lista de parâmetros (contas, campos, pares, chave): cada elemento da lista tem um caso que só falha se ele faltar ou mudar, e a lista escreve-se **no teste**, como literal tirado da fonte (RV, A-29, A-31, A-34, 7.1), nunca lida da constante em teste (uma mutação da constante encolheria também a parametrização). Os casos correm pelo `validar` completo, para apanhar também mutações no registo. Quando duas tabelas têm os mesmos códigos (EC e DPPI de 2019), nenhum caso distingue uma da outra: protege-o o teste de que cada regra consulta só as tabelas do seu `tabela_fonte` (`tests/test_cobertura_regras.py`; com os três leitores de tabelas espiados e a guarda de que não há outros, E-103). Pormenor e lista das mutações que cada teste mata: `docs/planos/E-096_correcao.md`, 7.1 e 7.7.

**`tests/test_cobertura_regras.py`:**

1. Códigos com `implementacao: nivel_3` no catálogo NT2017 = chaves de `REGISTOS["NT2017"]`.
2. Cada código com `implementacao` `nivel_1`, `nivel_2` ou `nivel_3` tem pelo menos um `Caso` "passa" e um "falha" no conjunto dos `CASOS` de todos os `tests/test_regras_*.py` (importados por `importlib` a partir de um `glob`, não de uma lista escrita no teste).
3. Nenhum `Caso` refere um código que não esteja implementado.
4. Os 19 códigos do lote 1 estão implementados (no lote 2, também os da secção 7).

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_regras_lote1.py tests\test_regras_vg.py tests\test_cobertura_regras.py`

### 6.7 Ligação à interface

`app/web/main.py` e templates como em 5.8.

**Testes (`tests/test_web.py`, acrescentados):**

1. Com o BA sintético válido (construtor) na `entrada`: `GET /` mostra `VALIDO` e o número de regras não verificadas; o relatório mostra "Regras de conteúdo (nível 3)", BA-020 em "passou" e uma regra cruzada (BA-019) em "não verificada" com "Fase 7".
2. Com um DTAS sintético que falha a DTAS-001: o relatório mostra `COM_ERROS`, a ocorrência DTAS-001 com o `ID_Registo` e os valores.
3. Com um DOREC sintético do período 011 que falha a DOREC-023: `COM_AVISOS`.
4. Uma regra sem descrição literal mostra o resumo e a marca "resumo"; o aviso "Catálogo provisório" aparece.
5. Um DTAS com `Ano` 2027 (NT2026) mostra o texto da Fase 1 e o estado `RECEBIDO`.
6. Os testes da Fase 1 sobre "simulado", `http://`/`https://` e páginas de erro continuam a passar.

### 6.8 Testes da Fase 1 que mudam (e só estes)

O nível 3 muda o estado de quem passa os níveis 1 e 2. O criador altera só estes testes, só como aqui se diz:

| Teste | Hoje | Passa a |
|---|---|---|
| `tests/test_validacao_xsd.py::test_sinteticos_pelo_validador_completo_ficam_recebidos` | `(perfil, estado, nivel_parado, ocorrencias) == ("NT2017", RECEBIDO, None, [])` | Sem ocorrências de nível 1 e 2; `nivel_parado is None`; perfil `NT2017`; estado diferente de `RECEBIDO` (o resultado do nível 3 dos sintéticos antigos não interessa a este teste); renomear para `…_sem_erros_de_estrutura` |
| `tests/test_validacao_xsd.py::test_criterio_99_reportes_recebidos_sem_erros` | os 99 `RECEBIDO` | Os 99 com perfil `NT2017` e **nenhuma ocorrência de nível 1 ou 2** (o critério da Fase 1 mantém-se); estados só `VALIDO`, `COM_AVISOS` ou `COM_ERROS`; os de nível 3 vão ao teste da secção 8 |
| `tests/test_validacao_xsd.py` (teste do §4.2, linha que compara com `RECEBIDO`) | `RECEBIDO` no NT2026 | Sem mudança de resultado: o NT2026 não tem catálogo e continua `RECEBIDO` (F2-T4). Se falhar, é regressão: S2 |
| `tests/test_web.py` (BA com "regras de conteúdo não verificadas") | texto da Fase 1 | O texto novo do relatório (6.7, teste 1) |
| `tests/test_xsd_trabalho.py::test_i_geracao_deterministica_e_igual_ao_guardado` (E-074) | Compara a saída do gerador com **todos** os ficheiros de `app/normas/nt2017/**`, `app/normas/nt2026/**` e `CORRECOES.md`; o `regras.yaml` faz falhar | Ver o pormenor a seguir à tabela. Mantém-se `a == b` (determinismo). A comparação fica limitada ao que o gerador escreve. Junta-se a afirmação de que fora das pastas geradas, em cada pasta de perfil, só existe o catálogo do perfil |
| `tests/test_xsd_trabalho.py`, dois testes novos (E-074) | — | `test_i_comparacao_deteta_alteracoes_e_ficheiros_a_mais` e `test_i_gerar_nao_toca_no_catalogo` (pormenor a seguir à tabela) |
| `tests/test_nomenclatura.py` (E-075) | — | **Não muda.** O parâmetro novo do `validar_nomenclatura` é opcional e não altera as ocorrências nem o retorno; se algum destes testes falhar: S2 |

**Pormenor do E-074 (`tests/test_xsd_trabalho.py`; `docs/planos/E-074_correcao.md`):**

```python
_PASTAS_GERADAS = ("xsd_trabalho", "tabelas")

def _gerados(normas: Path) -> dict[str, str]:
    """Hashes do que o gerador escreve: <perfil>/xsd_trabalho/**, <perfil>/tabelas/** e CORRECOES.md."""
    perfis = {p.pasta.name for p in PERFIS.values()}
    return {k: v for k, v in _hashes_pasta(normas).items()
            if k == "CORRECOES.md"
            or (len(Path(k).parts) > 2 and Path(k).parts[0] in perfis and Path(k).parts[1] in _PASTAS_GERADAS)}

def _fora_dos_gerados(normas: Path, perfil) -> set[str]:
    """Ficheiros da pasta do perfil fora de xsd_trabalho/ e tabelas/ (caminho relativo à pasta do perfil)."""
    pasta = normas / perfil.pasta.name
    return {str(p.relative_to(pasta)) for p in pasta.rglob("*")
            if p.is_file() and p.relative_to(pasta).parts[0] not in _PASTAS_GERADAS}
```

1. `test_i_geracao_deterministica_e_igual_ao_guardado`: `a == b` como hoje. Depois `_gerados(<tmp>/a/normas) == a`: o gerador não escreve nada fora do que lhe pertence. Depois `_gerados(NORMAS) == a`: as cópias guardadas são as geradas, sem cópias alteradas à mão, em falta ou a mais. Por fim, para cada perfil, `_fora_dos_gerados(NORMAS, perfil) == ({perfil.catalogo} if perfil.catalogo else set())`: na pasta do perfil, nada além do catálogo. Hoje dá `{"regras.yaml"}` no NT2017 e `set()` no NT2026.
2. `test_i_comparacao_deteta_alteracoes_e_ficheiros_a_mais(tmp_path)`: prova que os filtros não deixam passar o que o teste antigo apanhava. `SCRIPT.gerar(DADOS, normas)` numa pasta temporária e `gerado = _gerados(normas)`. Depois, em três passos, cada um começado por um novo `SCRIPT.gerar(DADOS, normas)` (que repõe as pastas geradas): (a) acrescentar um espaço ao fim de uma tabela copiada do NT2017 → `_gerados(normas) != gerado`; (b) criar `nt2017/xsd_trabalho/a_mais.xsd` → `_gerados(normas) != gerado`; (c) criar `nt2017/a_mais.xsd` → `_gerados(normas) == gerado` e `_fora_dos_gerados(normas, PERFIS["NT2017"]) == {"a_mais.xsd"}`, que é diferente de `{"regras.yaml"}`.
3. `test_i_gerar_nao_toca_no_catalogo(tmp_path)`: antes de gerar, criar em cada pasta de perfil de uma pasta temporária um `regras.yaml` com bytes sintéticos (`b"regras: []\n"`). Correr `SCRIPT.gerar` duas vezes. Os dois ficheiros ficam com os mesmos bytes (`docs/planos/F1_plano.md` T1.4: o gerador "não toca em mais nada de `app/normas/`").

Nenhum outro teste de `tests/test_xsd_trabalho.py` muda. O `scripts/gerar_xsd_trabalho.py` também não muda.

Qualquer outro teste da Fase 1 que falhe depois da integração: S2.

**Lote 2a: testes já existentes (do lote 1 ou do próprio lote 2a) que mudam, e só estes (E-094; E-092).** A tabela acima é a do lote 1. No lote 2a mudam estes, e mais nenhum teste existente; qualquer outro teste existente que falhe: S2.

| Teste | Antes | Passa a | O que continua a proteger |
|---|---|---|---|
| `tests/test_motor.py::test_receber_grava_as_ocorrencias_de_nivel_3` (feito pelo criador no lote 2a; confirmado, E-094) | Ocorrências gravadas = `[(3, "DOREC-023", "aviso")]` | `[(3, "DOREC-001", "aviso"), (3, "DOREC-023", "aviso")]`: o DOREC sintético tem `ReceitasLiquidadas` 1.00 > `PrevisoesCorrigidas` 0.00, que a DOREC-001 (aviso, A-34) assinala | Que `ler_entrada` grava as ocorrências de nível 3 com nível, código e tipo, pela ordem, e que só avisos dão `COM_AVISOS`. A lista continua a ser comparada por igualdade: uma ocorrência a mais ou a menos faz falhar |
| `tests/test_web.py`, teste 4 da 6.7 ("Catálogo provisório"), desdobrado em `test_todas_as_regras_mostram_a_descricao_literal_e_nao_ha_catalogo_provisorio` e `test_regra_sem_descricao_literal_mostra_o_resumo_e_a_marca` (feito pelo criador no lote 2a; confirmado, E-094) | Com o catálogo real, uma regra sem transcrição mostrava o resumo, a marca e o aviso | Com o catálogo real (as 261 transcritas, fim do A-18): sem aviso nem marca, descrição literal. Com um catálogo em que a BA-002 não está transcrita (substituído só na página): "Catálogo provisório: 1 regras", "(A-18)" e "(resumo)" na linha da BA-002 | O mecanismo do resumo e do aviso (para catálogos futuros, como o do NT2026) e, além disso, que o catálogo real já não precisa dele |
| `tests/test_tabelas_fonte.py::test_verificacao_da_aplicacao_que_levanta_excecao_deixa_um_aviso_e_vai_ao_log` (E-092) | Uma exceção numa verificação `APP-` deixa um aviso | Renomear para `…_fica_nao_verificada_e_vai_ao_log`: com `verificacoes_app={"APP-TESTE": ("erro", explode, None)}`, nenhuma ocorrência `APP-TESTE`; uma linha `APP-TESTE` com `nao_verificada` e motivo "erro interno ao verificar (ver o registo)"; a mensagem da exceção no log | Que a exceção nunca passa em silêncio nem como "passou" |
| `tests/test_tabelas_fonte.py::test_as_verificacoes_da_aplicacao_nao_correm_com_a_estrutura_com_erros` (E-092) | Nenhuma ocorrência `APP-` com paragem no nível 2 | O mesmo, e as linhas `APP-TAB-01` e `APP-ID-01` com `nao_verificada` e motivo com "parou no nível 2" | Que não correm sobre uma estrutura inválida; e agora que o relatório o diz |
| `tests/test_tabelas_fonte.py::test_app_id_01_so_avisa_estado_com_avisos_e_nao_e_regra_do_catalogo` (E-092) | "Sem linha de resultado de regra" para os `APP-` | Linha `APP-ID-01` com `aviso` e `APP-TAB-01` com `passou`; os códigos dos resultados que não começam por `APP-` estão todos no catálogo; nenhum código `APP-` está no catálogo | Estado `COM_AVISOS` só por avisos; os `APP-` nunca são regras do catálogo (F1-D5) |
| `tests/test_tabelas_fonte.py::test_app_tab_01_so_olha_para_os_tipos_que_tem_tabela` (E-092) | Só o verificador direto no EC | Mantém essa afirmação e junta: pelo `validar` completo, um EC sintético não tem linha `APP-TAB-01` e tem a linha `APP-ID-01` | Que a `APP-TAB-01` não verifica o EC nem o DPPI, e agora que não diz que os verificou |
| `tests/test_motor.py::test_receber_grava_uma_linha_por_regra_aplicavel_ao_tipo` (teste 11 da 6.4; E-092) | Linhas = regras do catálogo para o BA | Linhas = regras do catálogo para o BA + `APP-TAB-01` + `APP-ID-01`, estas duas `passou` | Uma linha por código aplicável, nem a mais nem a menos |
| `tests/test_motor.py::test_invariante_so_passa_o_que_foi_verificado` (E-092) | Lê `implementacao[x.codigo]` para todos os resultados (com as linhas `APP-` daria `KeyError`) | Para as linhas `APP-`: com `nivel_parado` diferente de `None`, `nao_verificada`; as outras linhas como hoje | O invariante F2-T11, alargado às `APP-` |
| `tests/test_web.py::test_verificacoes_da_aplicacao_aparecem_num_bloco_a_parte` (E-092) | Sem ocorrências `APP-`, o bloco não aparece | Com o DTAS válido, o bloco aparece com `APP-TAB-01` e `APP-ID-01` em "Passou" e sem tabela de ocorrências; com um DTAS com erro de XSD, as duas em "Não verificada pela aplicação" com "parou no nível 2"; nenhum `id="regra-APP-` no cartão das regras | O bloco à parte e a separação das regras (F1-D5) |
| `tests/test_web.py::test_revalidar_muda_o_resultado_regista_na_auditoria_e_nao_toca_no_original` (E-092) | 28 linhas (23 VG + 5 do DTAS) | 30 linhas (mais `APP-TAB-01` e `APP-ID-01`) | Que a revalidação substitui as linhas e não as duplica |
| `tests/test_web.py::test_ba_valido_mostra_valido_e_as_regras_nao_verificadas` (E-092) | `n` conta todas as linhas `nao_verificada` | `n` conta só as linhas cujo código não começa por `APP-` (o número mostrado é o das regras) | O número de regras não verificadas ao lado de `VALIDO` (F2-T5) |
| `tests/casos.py::direto` (auxiliar; E-092) | Desempacota `(tipo, verificador)` | Desempacota os dois primeiros elementos do registo de três | — |

Pelas correções E-096 a E-100 (`docs/planos/E-096_correcao.md`) nenhum teste existente muda: só se acrescentam testes. Qualquer teste existente que falhe depois delas: S2.

**Regra geral (E-104): testes que contam as regras implementadas.** Cada lote que implementa regras (os lotes de E2 e, depois, E4 e E7) muda os testes que contam as regras implementadas, sem precisar de linha própria nesta secção, e só assim: (1) `tests/casos.py` ganha o tuplo literal do lote (`LOTE_<x>`), com os códigos da tabela do plano desse lote escritos à mão (nunca lidos do registo nem do catálogo); (2) `tests/test_catalogo_nt2017.py::test_implementacao_por_nivel` (ou o equivalente do perfil) passa a incluir o lote novo na igualdade do `nivel_3`; (3) `tests/test_cobertura_regras.py` ganha o teste do lote novo (⊆, tamanho, disjunto dos anteriores) e a igualdade `set(REGISTOS[<perfil>]) == união dos lotes` passa para ele; (4) `tests/test_web.py::test_catalogo_filtros` passa a contagem de `implementacao=nivel_3` à soma dos tamanhos dos lotes. As igualdades continuam igualdades (nunca ⊆) e as contagens continuam literais. O criador regista em `docs/DECISOES.md` os que mudou. Qualquer outro teste existente que mude precisa de linha no plano do lote; sem ela, S2.

**Lote 2b: testes existentes que mudam (E-104; confirmados pelo planeador, `docs/planos/E-101_correcao.md` 3.1).** Pela regra geral; feitos pelo criador no lote 2b (I-51).

| Teste | Antes | Passa a | O que continua a proteger |
|---|---|---|---|
| `tests/test_catalogo_nt2017.py::test_implementacao_por_nivel` | `nivel_3` = `LOTE_1 + LOTE_2A` | `nivel_3` = `LOTE_1 + LOTE_2A + LOTE_2B` (tuplo literal com os 14 códigos da 7.2), mais tamanho 14 e disjunto | O catálogo marca `nivel_3` exatamente nas regras planeadas (igualdade) |
| `tests/test_cobertura_regras.py::test_as_39_do_lote_2a_estao_implementadas` e o novo `test_as_14_do_lote_2b_estao_implementadas_e_com_o_lote_1_e_o_2a_sao_todas` | A igualdade do registo com `LOTE_1 ∪ LOTE_2A` estava no primeiro | O primeiro fica com ⊆, tamanho 39 e disjunto; a igualdade `set(REGISTOS["NT2017"]) == LOTE_1 ∪ LOTE_2A ∪ LOTE_2B` passa para o segundo | O registo tem exatamente as regras planeadas (igualdade) |
| `tests/test_web.py::test_catalogo_filtros` | `implementacao=nivel_3` → 58 linhas | 72 (19 + 39 + 14) | O filtro devolve as regras implementadas e só essas, com uma contagem literal |

**Correções E-101 a E-106 (`docs/planos/E-101_correcao.md`, 6.5): testes existentes que mudam, e só estes.** E-103: `test_cobertura_regras.py::test_cada_regra_consulta_so_a_tabela_do_catalogo` (três leitores espiados, `set(regra.tabela_fonte)` e a guarda de que não há outros leitores); `test_tabelas.py::test_plano_de_contas_central_1702_contas_425_agregadoras_1277_movimento`, `::test_o_plano_de_contas_nao_aceita_contas_repetidas` (o nome da tabela passa a argumento) e `::test_tabela_pequena_desconhecida_ou_fora_do_perfil_levanta_valueerror` (mais duas afirmações); `test_regras_lote2.py::test_cada_conta_citada_nas_regras_do_ba_existe_no_plano_de_contas_central` (o nome da tabela) e `::test_nomes_das_tabelas_do_lote_2a_estao_em_perfil_tabelas`, `test_regras_lote2b.py::test_as_tabelas_do_lote_2b_estao_em_perfil_tabelas`, `test_catalogo_nt2017.py::test_tabelas_fonte_estao_no_perfil` e `::test_carregador_recusa` (`tabela_fonte` é um tuplo). E-105: o caso "descrição vazia" da CPLC-006 (passa a "passa"), `test_regras_lote2b.py::test_cplc_006_os_limites` (0 passa) e `::test_cplc_006_so_conta_a_descricao_da_conta_local_e_a_mensagem_diz_o_tamanho` (mensagem "o máximo é 150"). E-106: só comentários. E-107: nenhum existente (dois casos e um teste novos da CPLC-008). E-108: nenhum. E-109: só a docstring de `test_regras_lote2b.py::test_002_e_003_so_o_total_do_quadro_de_origem_conta`. Pormenor e o que cada um continua a proteger: no plano de correção, 6.1, 6.2 e 6.8 a 6.10. Qualquer outro teste existente que falhe: S2.

### 6.9 Transcrição literal (lote 1: 26 descrições; lote 2a: as restantes)

- Fonte: `dados\NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf`. Ler pela ferramenta Read (a L4 1.4 diz que devolve texto e imagem das 18 páginas) ou extrair o texto com um script só de biblioteca padrão, no scratchpad e fora do projeto, com `python -I` (como a L2 1.2). Não se instala biblioteca de PDF (DT-03).
- Regras de transcrição: juntar as linhas e as palavras partidas pela extração; um espaço entre palavras; manter a pontuação, as aspas e as maiúsculas do documento, incluindo gralhas (D-53: "transcreve como está"); nas fórmulas em imagem (BA-006), escrever a fórmula em texto e pôr em `notas` "fórmula em imagem no PDF". Em caso de dúvida na leitura de uma palavra, a imagem da página manda e `notas` diz "leitura conferida na imagem".
- O texto de "DTAS -002" fica em `codigo_original`; a descrição não leva o código.

### 6.10 Execução sobre os reais (lote 1)

Secção 8. No lote 1: `scripts/validar_reais.py` e `tests/test_reais_fase2.py` (testes 1 e 2 da secção 8).

## 7. Tarefas do lote 2

Cada regra entra com os seus casos (6.6) e passa no teste de cobertura. Os pares e campos escrevem-se explicitamente e conferem-se contra o XSD, como em 6.5.

### 7.1 Lote 2a

**T2.1 completa (NT2017):** funções do 5.3 para o plano de contas e as tabelas pequenas. Testes: `PlanoContasCentral_Desde2022` 1702 contas (425 `A`, 1277 `M`); `Periodo` 439 (A 1, M 14, T 5, S 53, D 366), lida pelo carregador novo (o `nomenclatura.py` não muda); `PlanosContas` {`SNC-AP`, `IAS/IFRS`}; `TipoReceitaDespesa` {`1`, `2`}; `TiposContasCPLC` {`A`, `M`} apesar do texto solto.

**T2.5 (`app/validacao/tabelas_fonte.py`, verificadores no registo do NT2017):**

| Código | O quê | Tipo |
|---|---|---|
| VG-002 | `Cabecalho/PlanoContasLocal` ∈ `PlanosContas` (L4 Anexo A; D-53, L3 D14) | erro (5.2, ponto 5) |
| APP-TAB-01 | `Rubrica`, `RubricaAgregadora` e `MacroRubrica` de DDORC, DTAS, BLC, DR, DAPL, DFC, AI, AFT, PI e `SaldosEMovimentos` do BA ∈ ao nível respetivo da tabela do perfil; `TipoReceitaDespesa` de DOREC e DODES ∈ `TipoReceitaDespesa`, comparado como inteiro (`xs:integer`; F2-T12; E-097); `TipoConta` do CPLC ∈ `TiposContasCPLC` (A-09, D-24) | erro |
| EC-003 | `RegistoPagamento/Rubrica` ∈ `NT2017n1_RubricasEC_2019.xml` | erro |
| DPPI-006 | `Registo/RubricaOrcamental` ∈ `NT2017n1_RubricasDPPI_2019.xml` | erro |
| APP-ID-01 | Em cada elemento cujo primeiro filho se chama `ID_…`: o valor (com `strip`, comparado como inteiro) é único entre os irmãos com o mesmo nome debaixo do mesmo pai; os `ID_…` seguintes (referências ao pai) não se verificam (D-04) | aviso (P-05) |

As ocorrências `APP-` aparecem no relatório num bloco "Verificações da aplicação (sem regra numerada na norma)". Onde correm, o que dão numa exceção ou com a estrutura com erros e como se gravam: 5.4 ("Verificações da aplicação") e 5.8 (E-092).

**Regras da prioridade 2 (mapas mensais):** conversão das contas citadas nas regras para a notação do plano (F2-A7): os dois primeiros dígitos, depois um dígito por nível (`0154` → `01.5.4`, `818` → `81.8`, `2431` → `24.3.1`); "conta X" = a `ContaLocal` igual a X ou a começar por "X."; teste: cada conta convertida existe no `PlanoContasCentral_Desde2022`. "Classe 0" = `ContaLocal` a começar por `0`. "Código preenchido" em `Atividade`/`Projeto` = não vazio e não só zeros.

| Código (RV p.) | Família / leitura | Tipo (5.2) |
|---|---|---|
| BA-001 (7) | Nos registos da classe 0, para cada `SaldosEMovimentos` (BA01 a BA04): Σ `Debito` = Σ `Credito` (F2-A8) | erro |
| BA-003 (7) | `valor_nulo`: Σ (`Debito` − `Credito`) de BA04 da conta 31 = 0 (F2-A7) | erro |
| BA-008 (7) | idem, conta 818; períodos `001`–`013` | dois primeiros meses |
| BA-010 (7) | Parte local: nos registos da classe 0, `Funcional`, `Programa`, `Medida`, `FonteFinanciamento`, `Economica`, `Atividade` e `Projeto` não vazios (F2-A9); `parte_nao_verificada`: "validação da chave orçamental contra o Orçamento Corrigido (dados só do S3CP)"; vigência 2026/010 | aviso (5.2, ponto 2) |
| BA-011 (7) | Contas 07.1 e 07.9.1 → `TipoEconomica` `R`; 07.2 e 07.9.2 → `D` (F2-A10) | erro |
| BA-012 (7) | Pelo menos um `Registo` (o XSD já o exige; o caso "falha" chama o verificador diretamente) | erro |
| BA-013 (8) | Contas 021–029 e 041–044 → `TipoEconomica` `D`; `parte_nao_verificada`: "classificação 12.00.00 só na conta 072" (F2-D5) | erro |
| BA-014 (8) | Contas 011–018, 031, 032 → `TipoEconomica` `R`; `parte_nao_verificada`: "classificação 17.00.00 só na conta 071" (F2-D5) | erro |
| BA-017 (8) | Classe 0: `Projeto` e `Atividade` não ambos preenchidos | erro |
| BA-021 (8) | Por `ContaLocal` (somados os registos): Σ (BA04 `Debito` − `Credito`) = Σ (BA03 `Debito` − `Credito`) (F2-A11) | erro |
| BA-022 (8) | Conta 02: `TipoOrcamento` `E` → `Atividade` preenchida; `I` → `Projeto` preenchido (`NA` não se verifica) | aviso |
| BA-023 (8) | `valor_nulo`: conta 2431, como a BA-003 | erro |
| DOREC-001 (10) | `menor_ou_igual_por_chave`: Σ `ReceitasLiquidadas` ≤ Σ `PrevisoesCorrigidas` por (`TipoOrcamento`, `Programa`, `Medida`, `Economica`) (F2-A12) | aviso (documento 2017) |
| DOREC-002 (10) | idem: `ReceitasCobradasLiquidasDePeriodosAnteriores` ≤ `ReceitasPorCobrarDePeriodosAnteriores` | aviso |
| DOREC-003 (10) | idem: `ReceitasCobradasLiquidasDoPeriodoCorrente` ≤ `ReceitasLiquidadas` | aviso |
| DOREC-004 (10) | idem: `ReceitasCobradasLiquidasTotal` ≤ `ReceitasCobradasBrutas` | trimestral |
| DOREC-005 (10) | `valor_nulo`: `ReceitasPorCobrarFinalDoPeriodo` = 0 em cada registo; períodos `001`–`012` | trimestral |
| DODES-001 a 005 (11) | `menor_ou_igual_por_chave` por (`TipoOrcamento`, `Funcional`, `Programa`, `Medida`, `Economica`): `Compromissos` ≤ `Cabimentos`; `Obrigacoes` ≤ `Compromissos`; `DespesasPagasLiquidasDoPeriodoCorrente` ≤ `Obrigacoes`; `DespesasPagasLiquidasDePeriodosAnteriores` ≤ `DespesasPorPagarPeriodosAnteriores`; `DespesasPagasLiquidasTotal` ≤ `DespesasPagasBrutas` | trimestral |
| DODES-006 (11) | idem, mesma chave (F2-D6), para cada sufixo `AnoNmais1` … `AnosSeguintes`: `ObrigacoesParaPeriodosFuturos<s>` ≤ `CompromissosAssumidosParaPeriodosFuturos<s>` | trimestral |
| DODES-007, 008 (11) | `valor_nulo`: `CompromissosATransitar`; `ObrigacoesPorPagar`; períodos `001`–`012` | trimestral |
| DODES-037 (12) | Por registo: `Projeto` e `Atividade` não ambos preenchidos; `E` → `Atividade` preenchida, `I` → `Projeto` preenchido, exceto nos registos cujos valores diferentes de zero estão só nos 10 campos de períodos futuros (F2-D4). Um registo com todos os valores a zero não está excluído: a parte E/I verifica-se (PRESSUPOSTO da P-45, ponto 1b; D-62; E-093) | aviso |
| BLC-001 (13) | `total_igual_total`: `ResumoMacroRubrica` `AT1` = `PL1P1`, em `TotalAnoCorrente` e `TotalAnoAnterior` | erro |
| BLC-028 (14) | `valor_nulo`: registos de rubrica `B35` com `ValorAnoCorrente` e `ValorAnoAnterior` a 0 | erro |
| BLC-044 (14) | `agregado_pela_formula`, todos os códigos da tabela (5 agregadoras e 4 macros), colunas (`TotalAnoCorrente`, `ValorAnoCorrente`), (`TotalAnoAnterior`, `ValorAnoAnterior`) | erro |
| DR-001 (15) | idem, código `DRX04` (D-17, P-26) | erro |
| DR-025 (16) | idem, `DRX01` a `DRX04` | erro |
| DPPI-001 (18) | Por (`NumeroDoProjeto`, `RubricaOrcamental`), somados os registos ("por Projeto e, dentro deste, por rubrica orçamental"; PRESSUPOSTO A-36; E-099): Σ `MontantePrevistoTotal` = Σ (`MontantePrevistoAnoN` + `…AnoNmais1` a `…AnoNmais4` + `MontantePrevistoAnosSeguintes`); família `igualdade_de_somas` com chave | erro |
| DPPI-002 (18) | Idem (A-36): Σ `MontanteExecutadoTotal` = Σ (`MontanteExecutadoAnosAnteriores` + `MontanteExecutadoAnoN`) | erro |
| DPPI-003 (18) | `resumo_igual_registos`, chave `NumeroDoProjeto`; pares `Total<X>` ↔ `<X>`, `TotalFonteDeFinanciamentoNaoDefinida` ↔ `FontedeFinanciamentoNaoDefinida`; sem os `Nivel…` (DPPI-004 e 005 inativadas) | erro |
| DPPI-007 (18) | Por registo (a regra não diz o nível: PRESSUPOSTO da P-47; D-66; E-099): `ReceitasGerais` + `ReceitasProprias` + `FinanciamentoUniaoEuropeia` + `Emprestimos` + `FontedeFinanciamentoNaoDefinida` = `MontantePrevistoTotal` + `MontanteExecutadoAnosAnteriores` (D-53: colunas [20] e [21]) | erro |
| DPPI-008 (18) | Por registo (a regra não diz o nível: PRESSUPOSTO da P-47; D-66; E-099): `MontanteExecutadoAnoN` ≤ `MontantePrevistoAnoN` | erro |

`menor_ou_igual_por_chave(registos, chave, a, b)`: soma `a` e `b` por chave e falha quando Σa > Σb; a mensagem lista a chave, as duas somas e os `ID_Registo`. `valor_nulo(registos, campos, filtro)`; `total_igual_total(linha_a, linha_b, colunas)`.

**Reprodução dos avisos reais (teste 3 da secção 8):** DOREC-001 com pelo menos um aviso nos DOREC de 008, 009 e 010; DODES-037 nos DODES de 008, 009 e 010.

**T2.3, fim do A-18:** `descricao` literal nas 261 (6.9); `tipo_mensagem` sem `por_definir` onde a 5.2 o fixa. Teste: as 261 com `descricao_transcrita: true`.

**T2.7 — página do catálogo:** `GET /catalogo?perfil=NT2017&ficheiro=&nivel=&implementacao=` (formulário `GET`, sem JavaScript): tabela com código, ficheiro, página, descrição (ou resumo marcado), estado, tipo (esquema, valor e origem), nível, implementação, motivo, notas. Ligação no cabeçalho de todas as páginas. `perfil=NT2026` → "O catálogo deste perfil ainda não existe (etapa E4)". **Testes:** lista 261 linhas para o NT2017; `ficheiro=DTAS` → 5; `implementacao=nivel_3` → o número de regras implementadas; "Envio: simulado"; sem `http://` nem `https://`. A contagem de 298 do NT2026 fica para E4.

**Revalidação (F2-T8):** botão "Revalidar com o catálogo atual" no relatório; `POST /ficheiros/{id}/revalidar` → 303 para o relatório. Usa o mesmo bloqueio da leitura (F1-D6). Se o SHA-256 do arquivado não conferir com a versão: não revalida e mostra o erro. Só nos estados `RECEBIDO`, `COM_ERROS`, `COM_AVISOS` e `VALIDO`; noutro, 409 sem alterar nada, e o botão não aparece (F2-T8; E-100). **Testes:** depois de trocar o catálogo de teste, a revalidação muda o resultado e a auditoria tem uma linha `revalidacao` com o estado antes e depois; com o ficheiro em cada um dos outros nove estados do MEGA_PROMPT §7.4 (lista escrita no teste), 409, as linhas de resultado e o estado iguais e nenhuma auditoria (`docs/planos/E-096_correcao.md`, 7.5).

### 7.2 Lote 2b

| Código (RV p.) | Leitura | Tipo |
|---|---|---|
| AI-002, AFT-002, PI-002 (17) | `coluna_igual_coluna`: em cada linha (registo pela `Rubrica`; resumos pela `RubricaAgregadora` e, no AFT, pela `MacroRubrica`), a coluna total do quadro de adições (`Total` nos registos, `TotalGeral` nos resumos) = `Adicoes`/`TotalAdicoes` do quadro principal; no PI, em cada um dos dois modelos (D-23). As linhas dos resumos são a linha "total" que os três quadros têm no layout (requisitos 2017 p. 35–45; L3 l. 757–777); o texto compara "colunas" e não diz se essa linha entra: **PRESSUPOSTO da P-48** (D-67; E-106), (a) entra | erro |
| AI-003, AFT-003, PI-003 (17) | idem com o quadro de diminuições e `Diminuicoes`/`TotalDiminuicoes`; a linha do total pelo **PRESSUPOSTO da P-48** (D-67; E-106) | erro |
| AI-005, AFT-005, PI-005 (17) | `todas_as_rubricas` em cada quadro (cada elemento com filho `Registos`), F2-A4 | erro |
| CPLC-001 (6) | Pelo menos uma `ContaLocal` | erro |
| CPLC-006 (6) | `Descricao` da conta local com **no máximo** 150 carateres, contados no valor como está no ficheiro (`xs:string` conserva os espaços); sem mínimo: o texto só fixa o máximo e o XSD não tem facetas de comprimento; "alfanumérico" = o tipo do campo (PRESSUPOSTO A-37; E-105, que retira o mínimo de 1 da primeira versão desta linha, sem fonte), que o XSD verifica no nível 2: a regra fica completa, `passou` sem `parte_nao_verificada` (E-108) | erro |
| CPLC-008 (6) | Cada `ContaLocal` é igual à `ContaCentral` do seu pai ou começa por ela + "."; `TipoConta` `M` só debaixo de conta central `M` no plano; uma conta local `M` debaixo de uma conta central que não consta do plano também falha, porque não é conta central de movimento (PRESSUPOSTO A-38, D-68; E-107, que retira o "não se avalia" da I-50, sem fonte); uma conta local `A` não falha a parte 2. Tabelas: `NT2017n1_TiposContasCPLC.xml` e `NT2017n1_PlanoContasCentral_Desde2022.xml` (as duas no `tabela_fonte`, L4 Anexo A; o plano por `plano_contas_central(perfil, nome)`; E-103) | erro |
| CPLC-009 (6) | `ContaCentral` ∈ `PlanoContasCentral_Desde2022` (`pertence_a_tabela` com o nível `plano`, que lê por `plano_contas_central`; E-103) | erro |
| CPLC-011 (6) | `ContaLocal` única no ficheiro | erro |
| CPLC-002, CPLC-007, CPLC-010 (6) | **Não se implementam:** `implementacao: nao`, motivo "Redação com mais de uma leitura: a ler com a pessoa" (F2-D3) | — |

O nome dos campos de AI, AFT e PI (colunas V1/V2/V3, J1/C1/A1/D1, L5 Anexo A) confere-se contra o XSD de trabalho, como em 6.5.

Execução final sobre os reais e registo de análise completo (secção 8).

## 8. Execução sobre os reais e lista para análise (fora do git)

**`scripts/validar_reais.py [pasta] [--registo]`** (por omissão `tests/fixtures_reais/2026_plana`):

- Identifica os reportes com `app.rececao.nomes.identificar` (os 47 ignorados ficam de fora) e corre `validar(bytes, ident)` em cada um. Não usa base de dados nem arquivo; não escreve na pasta de origem.
- Escreve **só** em `tests/fixtures_reais/fase2_nt2017/` (recusa qualquer destino que não resolva para dentro de `<raiz>/tests/fixtures_reais/`; F2-T10):
  - `ocorrencias.tsv` (UTF-8): ficheiro, nível, código, tipo, mensagem (com valores), caminho, linha, id_registo;
  - `resultados_regras.tsv`: ficheiro, código, resultado, motivo;
  - com `--registo`: `analise_nt2017.tsv`, uma linha por (ficheiro, código, tipo) de nível 3 e `APP-`: ficheiro, código, tipo, n.º de ocorrências, relatório do S3CP (`aceite`, `aceite com avisos`, `rejeitado`, `sem relatório`, preenchido a partir da L6 2.7.2), estado da análise (`por analisar` ao criar), nota. Se o ficheiro não existir, cria-o; se existir, **só acrescenta** as combinações novas (com `por analisar`) e nunca altera nem apaga linhas (guardam a análise feita com a pessoa); as combinações que deixaram de ocorrer imprimem-se, para o criador as relatar. O estado da análise só o muda o gestor, depois de a pessoa decidir (por exemplo `erro do ficheiro confirmado`, `regra a rever`, `desaparecida`).
- Imprime um resumo **sem valores**: por código e tipo, o n.º de ficheiros e de ocorrências; por ficheiro, o estado. É este resumo que vai para o relatório do criador.

**`tests/test_reais_fase2.py`** (saltado sem `tests/fixtures_reais/`; com a pasta presente, falha se faltar o registo):

1. Os 99 reportes: `validar` sem exceção; nenhuma ocorrência de nível 1 ou 2.
2. O conjunto {(ficheiro, código, tipo)} das ocorrências de nível 3 e `APP-` é **igual** ao das linhas do `analise_nt2017.tsv` que não estão `desaparecida`: uma ocorrência nova faz falhar (obriga a listá-la com `--registo`); uma que desaparece também (uma mudança numa regra nota-se e vai à pessoa).
3. (Lote 2a) DOREC-001 aviso nos DOREC de 008, 009 e 010; DODES-037 aviso nos DODES de 008, 009 e 010.
4. Nenhuma regra `nivel_3` com `nao_verificada` por "erro interno" em nenhum real.

**Na paragem de E2**, o gestor leva à pessoa o `analise_nt2017.tsv` (fora do git) e o resumo sem valores; a pessoa decide caso a caso. O resultado da análise escreve-se na coluna "estado da análise" e, se mudar uma regra, num plano de correção.

## 9. O que o planeador já encontrou nos reais (protótipos só de leitura, 2026-11-29)

Scripts no scratchpad do planeador (`…\scratchpad\f2\prototipo_lote1.py`, `prototipo_avisos.py`, `prototipo_lote2.py`, `dodes037.py`, `cplc.py`, `formatos_ba.py`; temporários), com `lxml` e `Decimal`, sobre `tests/fixtures_reais/2026_plana/`, só contagens. **Servem para o criador e o validador compararem, não substituem a execução da secção 8.**

| Regras (leitura deste plano) | Resultado nos reais |
|---|---|
| BA-020 (10 BA), DOREC-023 (10), DODES-036 (10), DTAS-001, 002, 005 (9 DTAS de 2026 + 1 de 2025, contando agregadoras e macros), DDORC-003 a 010 e 012 (9 DDORC), BLC-060 (7 de 2026 + 1 de 2025), DR-027 (7 + 1), DFC-004 (9) | **sem falhas** |
| DAPL-002 | **falha nos 9 DAPL** (8 de 2026 e o de 2025): faltam `DAPL17` e `DAPL18` em todos. O de 009 e o de 010 têm relatório de aceitação (L6 2.7.2). Ver F2-D2 |
| Fórmulas do DDORC **sem** regra numerada (as outras 13 agregadoras) | falham nos DDORC de 001, 002 e 010 (coerente com a D-17 e a D-39): confirma o pressuposto P-26 de verificar só as fórmulas a que uma regra se refere |
| DOREC-001 | avisos nos DOREC de 002 a 010 (não no de 001): reproduz os relatórios de 008, 009 e 010 |
| DODES-037 | avisos nos 10 DODES (registos `I` sem projeto), com e sem a exclusão dos períodos futuros (F2-D4): reproduz os relatórios |
| DOREC-002 a 005, DODES-001 a 008 | sem falhas |
| BA-001, 003, 008, 011, 013 e 014 (parte `TipoEconomica`), 017, 021, 022, 023; BLC-001, 028, 044; DR-001, 025; EC-003; DPPI-001, 002, 003, 006, 007, 008; AI/AFT/PI-005 | sem falhas |
| CPLC-008, 009, 011, 006 | sem falhas (CPLC-006 também sem o mínimo: nenhuma descrição vazia, com espaços nas pontas ou com mais de 150 carateres nas 1983 contas locais; E-105) |
| AI/AFT/PI-002 e 003 (leitura da 7.2, com a linha do total; acrescentado pelo E-106) | **AI-003 falha em 2 dos 3 AI** (2025/004, sem relatório; 2026/003, aceite pelo S3CP), só na linha do total do quadro das diminuições: o `TotalGeral` do `Resumo` não é a soma dos `Total` dos registos, que coincidem rubrica a rubrica com `Diminuicoes`. As outras, sem falhas. Fica para análise com a pessoa (D-67, P-48). Primeiro visto pelo criador no lote 2b (o protótipo desta secção não cobria estas regras); confirmado pelo planeador em 2026-11-29 |
| CPLC-002 (leitura "cada antepassado da conta local existe como conta local") | **33 contas locais** do CPLC real (aceite) sem um antepassado: esta leitura daria falsos erros. Ver F2-D3 |

Consequência para 011: com o lote 1, o DAPL de 011 deverá ficar `COM_ERROS` por DAPL-002. A equipa tem de saber, antes de 011, que esse erro está em análise e que não impede o envio pelo portal (PLANO 5.1). A pergunta F2-P2 é urgente (até 11/12).

## 10. Git, `CLAUDE.md` e `DECISOES.md`

- Sem commits. Em cada ponto de entrega: `git status --porcelain --untracked-files=all`; nada de `tests/fixtures_reais/` pode aparecer.
- `CLAUDE.md`, secção "Comandos", acrescentar: "Validar os reportes reais pelo catálogo (Fase 2): `& .\.venv\Scripts\python.exe scripts\validar_reais.py` (escreve só em `tests\fixtures_reais\fase2_nt2017\`, fora do git; `--registo` cria a lista para análise se não existir)." e, em "Desenvolvimento", a menção ao PyYAML vem do `requirements.txt` (sem passo novo).
- `docs/DECISOES.md`: secção "Decisões do plano da Fase 2 (F2-T)" com F2-T1 a F2-T12 (a F2-T12 pelo E-097), "assumida, à espera de aprovação"; as decisões de implementação que o plano não fixe, como na Fase 1 (I-xx), com o porquê. A I-27 não se apaga: o "Porquê" passa a terminar com "Substituída pela F2-T11 (E-075): confirmada para a VG-000; corrigida para a VG-021 e a VG-022, que ficam `nao_verificada` mesmo com VG-000 do nível 1; alargada às VG que o nível 1 não verificou".

## 11. Condições de paragem

| # | Quando | O que o criador faz |
|---|---|---|
| S1 | O `pip install PyYAML` falha | Para e relata. A alternativa (JSON, DT-02) decide-a o gestor com a pessoa |
| S2 | Um teste da Fase 1 que não está na 6.8 falha depois da integração, ou o do §4.2 muda de resultado | Para; relata o teste e a mensagem. Não altera o teste |
| S3 | Um real dá ocorrência de nível 1 ou 2 | Para (regressão da Fase 1) |
| S4 | Um verificador levanta exceção num real | Para; relata ficheiro, regra e exceção (sem valores no relato) |
| S5 | Um nome de campo, de bloco ou de tabela deste plano não existe no XSD de trabalho ou em `perfil.tabelas` | Para; é erro do plano |
| S6 | Uma regra implementada dá, nos reais, resultado diferente do da secção 9 | **Não para:** lista no registo, relata a diferença ao gestor e continua; não ajusta a regra |
| S7 | Uma regra que este plano manda implementar não tem tipo fixável pela 5.2 (`por_definir`, `em_branco`, `NA`) | Para essa regra (fica `nao`, motivo "tipo de mensagem por definir") e relata |
| S8 | A transcrição de uma descrição não é legível nem na imagem | `descricao_transcrita: false`, nota com a página; relata; continua |

## 12. O que o validador verifica

1. Todos os testes listados existem e passam; com `tests/fixtures_reais/` presente, 0 saltados; sem ela, os de reais saltados com motivo e os outros a passar.
2. **Catálogo:** contagens da 6.3; 20 descrições escolhidas por ele, mais as 19 do lote 1, conferidas contra o PDF; 20 tipos conferidos contra o documento de 2026 (L2 Anexo, e o PDF em caso de dúvida) pela regra da 5.2.
3. **Regras:** para cada regra implementada, a leitura do código coincide com a deste plano (famílias e parâmetros das 6.5 e 7); os casos "falha" falham pela razão certa (a mensagem nomeia a regra, a linha e os valores). Os parâmetros explícitos estão protegidos por testes de comportamento: as mutações da tabela 7.7 do `docs/planos/E-096_correcao.md`, aplicadas uma a uma numa cópia fora do repositório, fazem cada uma falhar o teste indicado (E-096); o mesmo para a tabela 6.6 do `docs/planos/E-101_correcao.md` (E-103, E-105, E-107, E-108). O teste 9 de cobertura espia os três leitores de tabelas e falha com um quarto; o plano de contas central lê-se só por `plano_contas_central`; a CPLC-006 só verifica o máximo (A-37) e dá `passou`, não `passou_parcial` (E-108); a CPLC-008 dá erro numa conta local `M` debaixo de uma conta central fora do plano (A-38; E-107); as AI/AFT/PI-002 e 003 têm o PRESSUPOSTO da P-48 marcado no código e nos casos (E-106).
4. **Reais:** corre `scripts/validar_reais.py` e compara o resumo com a secção 9 (com a linha das AI/AFT/PI-002 e 003, E-106: as 2 AI-003 continuam no registo, `por analisar`); confere que o registo existe, só em `tests/fixtures_reais/fase2_nt2017/`, e que nenhum valor real está em ficheiros versionáveis (procura, como na Fase 1, dos valores da P-27 em `app/`, `tests/` fora dos reais, `scripts/` e `docs/planos/`).
5. **Motor:** "não verificada" nunca aparece como "passou"; inativadas "não aplicável"; regra cruzada com "Fase 7"; NT2026 continua `RECEBIDO`. Com paragem no nível 1, as VG dão os resultados da tabela da 6.6 (E-075): a VG-021 e a VG-022 nunca dão `erro` por uma VG-000 do nível 1, e nenhuma VG que o nível 1 não verificou dá `passou`. As verificações `APP-` (E-092): com a estrutura com erros ou numa exceção, `nao_verificada` com o motivo, nunca ocorrência nem `passou`; sem linha nos tipos a que não se aplicam; fora do cartão e das contagens das regras. A `APP-TAB-01` compara o `TipoReceitaDespesa` como inteiro (F2-T12; E-097). A revalidação recusa os estados fora de `RECEBIDO`, `COM_ERROS`, `COM_AVISOS` e `VALIDO` sem alterar nada (F2-T8; E-100).
5b. **Teste da T1.4 (i) (E-074):** compara exatamente o que o gerador escreve (`<perfil>/xsd_trabalho/**`, `<perfil>/tabelas/**`, `CORRECOES.md`). Fora disso, na pasta do perfil, só aceita `perfil.catalogo`. Os dois testes novos passam. O `scripts/gerar_xsd_trabalho.py` não mudou (SHA-256 em `docs/planos/E-074_correcao.md`).
6. **Âmbito:** nada do NT2026 preenchido; nada da Fase 7 implementado; sem exportação Excel/PDF; sem `if ano` fora de `app/normas/` (teste da T1.5).
7. **Interface:** relatório e lista como em 5.8 (incluindo a "Parte não verificada pela aplicação" das parciais que falham; E-098); "simulado" em todas as páginas; sem `http://`/`https://`.
8. `git status` sem nada de `tests/fixtures_reais/`; nenhum commit; `requirements.txt` só com o PyYAML a mais.

## 13. Para integrar no PLANO e no DUVIDAS (números provisórios)

### 13.0 Correspondência com os números definitivos (integrado em 2026-11-29)

O texto das secções 1 a 14 mantém os números provisórios. Nos relatos e nos `docs/DECISOES.md`, cita-se o número definitivo.

| Provisório | Definitivo | Onde |
|---|---|---|
| F2-D1 | D-59 | `DUVIDAS.md`, secção L |
| F2-D2 | D-60 | idem |
| F2-D3 | D-61 | idem |
| F2-D4 | D-62 | idem (pergunta nova P-45, que este plano não tinha) |
| F2-D5 | D-63 | idem |
| F2-D6 | D-64 | idem (pergunta nova P-45) |
| F2-P1 | P-41 | `DUVIDAS.md`, perguntas |
| F2-P2 | P-42 | idem, no topo da tabela (urgente, antes de 11/12) |
| F2-P3 | P-43 | idem |
| F2-P4 | P-44 | idem |
| — | P-45 | idem: D-62 (DODES-037) e D-64 (DODES-006), leituras da norma que ficavam sem pergunta |
| F2-A1 a F2-A12 | A-23 a A-34 (pela mesma ordem: F2-A1 = A-23, …, F2-A12 = A-34) | `DUVIDAS.md`, pressupostos para aceitação |
| C-F2-1 | aplicada | `PLANO.md` T2.4 |
| C-F2-2 | aplicada | `PLANO.md` T2.1 (contagens do NT2026 marcadas para E4) |
| C-F2-3 | aplicada | `PLANO.md` T2.1 e Fase 7 |
| C-F2-4 | aplicada | `PLANO.md` 5.1, prioridade 2, e T2.6 |
| C-F2-5 | aplicada | `PLANO.md` 5.1, prioridade 2, e T2.6 |
| C-F2-6 | aplicada, reescrita na reconciliação de datas | `PLANO.md` 5.1 (tabela, "Por prazo", "Conflito de capacidade entre a E2 e a E6a"); `DUVIDAS.md` P-39, ponto 4 |
| C-F2-7 | aplicada | `PLANO.md` DT-04 |
| C-F2-8 | aplicada | `PLANO.md` T2.5 |
| C-F2-9 | aplicada | `PLANO.md` Fase 2 (nota antes da tabela) |
| Secção 2, "Conflito de capacidade" | P-39, ponto 4; PRESSUPOSTO opção 4b | `PLANO.md` 5.1; `DUVIDAS.md` P-39. Não muda o lote 1. Com o pressuposto, a partir de 14/12 o formulário DTAS (E6a) corre a par do lote 2, e os cortes da secção 2 (pela ordem dela) decidem-se no ponto de entrega 1, pelo gestor, com a resposta da pessoa ou com o pressuposto. **Sem objeto desde 2026-11-30 (E-117):** o lote 2 ficou feito a 30/11, sem cortes; a P-39, ponto 4, foi reescrita |
| F2-T1 a F2-T10 | sem mudança | `docs/DECISOES.md` (pelo criador) |
| 13.5 (armadilhas para o `CLAUDE.md`) | sem mudança | fica neste plano; o gestor leva-a ao `CLAUDE.md` no fim de E2 |

### 13.1 Dúvidas novas

**F2-D1 — Tipo de mensagem no NT2017 das regras "E/A trimestral" e das regras alteradas em 2026.**
- Fontes: o documento de 2026 (Âmbito, p. 4; L2 2.1, l. 64) diz que as validações de DOREC, DODES e EC "são efetuadas de forma vinculativa (com mensagem de erro), apenas trimestralmente", e dá esse tipo a DOREC-004, 005, 023, DODES-001 a 008, 036 (L2 Anexo); DOREC-002 e 003 têm `Aviso`. O documento de 2017 não tem tipos (L4 2.4). Os relatórios reais de 2026 só mostram DOREC-001 e DODES-037 (`Aviso`) nestes ficheiros (L6 2.7.4). A P-04 não diz se o esquema trimestral se aplica aos dados de 2026, nem que tipo usar nas regras marcadas com `*` (cujo texto de 2026 só vale a partir de 2027, mas cujo tipo vem da mesma coluna).
- Interpretações: (a) o esquema trimestral aplica-se aos dados de 2026 (011 aviso, 012 erro); (b) para dados de 2026 é sempre erro (o regime trimestral é da NT 2026); (c) é sempre aviso.
- Bloqueia: só o tipo (não o resultado) de DOREC-023 e DODES-036 no lote 1, e das DOREC/DODES do lote 2. Nos reais, nenhuma destas falha (secção 9).
- PRESSUPOSTO: (a), pela letra da P-04 ("os tipos de mensagem e as datas de ativação que o documento de regras de 2026 define para 2026"); as regras com `*` usam o texto de 2017 (D-15) e o tipo da coluna de 2026.
- Pergunta: F2-P1.

**F2-D2 — DAPL-002 e as rubricas `DAPL17` e `DAPL18`.**
- Fontes: a tabela do perfil, `NT2017n1_RubricasDAPL_2019.xml`, tem 18 rubricas (`DAPL17` "Correção de erros materiais", `DAPL18` "Subscrições de prémios de emissão"), igual à `RubricasDAPL_Desde2019` de 2026 (L5 2.6, 2.8); a versão base, `NT2017n1_RubricasDAPL.xml`, tem 16; o XSD aceita as 18. DAPL-002: "Todas as rubricas previstas … mesmo que apresentem valor igual a zero" (RV p. 16). Os 9 DAPL reais (8 de 2026, 1 de 2025) têm 16 rubricas, sem as duas; o de 009 e o de 010 foram aceites pelo S3CP (L6 2.7.2).
- Interpretações: (a) o S3CP não verifica a DAPL-002 (ou não estas rubricas); (b) o S3CP usa para 2026 outra versão da tabela (a base, com 16); (c) o SAP devia gerar as 18 e o S3CP tolera a falta.
- Bloqueia: o resultado do DAPL de 011 (lote 1) e o critério "sem falsos erros".
- PRESSUPOSTO: a regra aplica-se como está escrita, com a tabela do perfil (L5 2.8); os 9 ficheiros com erro vão à lista para análise; não se ajusta a regra nem a tabela.
- Pergunta: F2-P2 (urgente).

**F2-D3 — CPLC-002, CPLC-007 e CPLC-010: redação com mais de uma leitura.**
- Fontes (texto corrigido pelo E-113: as aspas tinham os resumos da L4, não o texto da RV): CPLC-002 "O plano de contas local deve apresentar a estrutura hierárquica completa, abrangendo tanto as contas de movimento como as contas agregadoras."; CPLC-007 "A correspondência com as contas centrais deverá ser efetuada para todas as contas locais, incluindo as agregadoras."; CPLC-010 "A Conta Local deve ser apresentada por graus/níveis, sendo que cada grau/nível pode ter o número de dígitos necessários." (RV p. 6; transcrição literal do catálogo). A leitura "cada antepassado de uma conta local existe como conta local" dá 33 faltas no CPLC real aceite (secção 9). A CPLC-007 é garantida pela estrutura do XSD (cada `ContaLocal` está dentro de uma `ContaCentral`) na leitura literal; a CPLC-010 coincide com o padrão do XSD (`[0-9]{2}(\.[0-9]+)*`) na leitura literal.
- Interpretações (CPLC-002): (a) cada antepassado da conta local existe no ficheiro como conta local; (b) existe como conta local ou como conta central; (c) basta haver contas `A` e `M`.
- PRESSUPOSTO: as três ficam "não verificada pela aplicação", como as da P-06, até se lerem com a pessoa. Muda o PLANO 5.1, prioridade 2 (C-F2-4).
- Pergunta: F2-P3 (junta-se à P-06).

**F2-D4 — DODES-037: "não é aplicável aos campos 'Compromissos assumidos para períodos futuros' e 'Obrigações para períodos futuros'".**
- Interpretações: (a) a parte E/I não se verifica nos registos cujos valores diferentes de zero estão só nesses 10 campos; (b) aplica-se a todos os registos: a exclusão diz só que esses campos não contam, o que não muda nada numa verificação feita sobre `Projeto`, `Atividade` e `TipoOrcamento`; (c) outra.
- Nos reais, as duas leituras dão os mesmos avisos (secção 9).
- PRESSUPOSTO: (a).

**F2-D5 — BA-013 e BA-014: "classificação 12.00.00" e "17.00.00".**
- Interpretações: (a) `Economica` cujos 6 primeiros carateres são `120000` (`170000`); (b) todo o capítulo 12 (17); (c) outra codificação.
- PRESSUPOSTO: essa parte fica "não verificada pela aplicação" (`parte_nao_verificada`); implementa-se só a parte contas ↔ `TipoEconomica` (F2-A10).
- Pergunta: F2-P4.

**F2-D6 — DODES-006: a que nível se compara.**
- Fonte: ao contrário das DODES-001 a 005, o texto não diz "ao nível do classificador" (RV p. 11).
- Interpretações: (a) a mesma chave das DODES-001 a 005; (b) por registo; (c) totais do ficheiro.
- Nos reais, (a) e (b) não dão falhas (secção 9).
- PRESSUPOSTO: (a).

### 13.2 Perguntas para a pessoa

| # | Pergunta | Bloqueia | PRESSUPOSTO |
|---|---|---|---|
| F2-P1 | Para os dados de 2026, as regras do DOREC e do DODES que a NT 2026 classifica "erro trimestral, aviso nos outros meses" (DOREC-004, 005, 023, DODES-001 a 008, 036) devem aparecer como aviso em novembro e erro em dezembro, como na NT 2026? (F2-D1; completa a P-04) | Tipo de DOREC-023 e DODES-036 em 011 | Sim (aviso em 011, erro em 012) |
| F2-P2 | **Urgente (até 11/12).** Os DAPL de 2026 vão sem as rubricas `DAPL17` e `DAPL18`, que a tabela de 2019 tem, e o S3CP aceitou-os. A aplicação deve dar erro (DAPL-002, como está escrita), e a equipa trata no SAP, ou é um caso a tratar de outra forma? (F2-D2) | Resultado do DAPL de 011 | Erro, listado para análise; não impede o envio pelo portal |
| F2-P3 | CPLC-002, 007 e 010: aceitam que fiquem "não verificada pela aplicação" até as lermos juntos, como as da P-06? (F2-D3) | Lote 2b (CPLC) | Sim |
| F2-P4 | BA-013 e BA-014: como se reconhece a "classificação 12.00.00" (17.00.00) no campo `Economica`? (F2-D5) | Parte dessas regras | Parte não verificada |

### 13.3 Pressupostos para aceitação

| # | Pressuposto | Natureza | Se for recusado |
|---|---|---|---|
| F2-A1 | Leitura do critério "sem falsos erros" (secção 1): erro num real com relatório de aceitação; os sem relatório também se listam | Leitura do critério da pessoa | Muda a forma da lista (secção 8) |
| F2-A2 | DTAS-001 no NT2017: [C] = [1] + [2] + [3] + [4] (L3 2.5 e D8: o layout usa [C] como etiqueta do grupo dos quatro intervalos) | Leitura do layout | DTAS-001 passa a "não verificada" |
| F2-A3 | DTAS-001 e 002: "por agregado … apresentado em linha no mapa" = cada `Registo`, cada `ResumoRubricaAgregadora` e cada `ResumoMacroRubrica` | Leitura literal ("em linha") | Verificam-se só os registos |
| F2-A4 | "Todas as rubricas, mesmo a zero": o nível `Rubricas/Rubrica` da tabela; no DFC conta a presença em `Registos` ou em `RegistosConciliacao`; em AI, AFT e PI, em cada quadro | Leitura literal ("rubricas") | Acrescentam-se agregadoras e macros, ou só um bloco no DFC |
| F2-A5 | Comparações exatas em `Decimal`, sem tolerância; uma linha (rubrica ou agregadora) ausente conta como 0.00 na fórmula, e a mensagem diz que faltava | Escolha técnica; os valores têm 2 casas | Tolerância a definir pela pessoa |
| F2-A6 | DDORC-003 a 010 ↔ `RA02`, `RA03`, `RA04`, `RA05`, `DA01`, `DA02`, `DA03`, `DA04`, pela designação na tabela (L5 B.3: "Receita Corrente", "Receita de Capital", "Receita Efetiva [2]", "Receita não efetiva [3]", "Despesa corrente", "Despesa de capital", "Despesa efetiva [5]", "Despesa não efetiva [6]"), nas 7 colunas do resumo | Correspondência de nomes | As regras passam a "não verificada" |
| F2-A7 | Contas citadas nas regras do BA: notação do plano (dois dígitos, depois um por nível); "conta X" = a própria e as subcontas, somadas; "saldada", "saldo nulo", "sem saldo" = Σ (Débito − Crédito) do saldo final = 0 | Leitura da notação (verificável contra o `PlanoContasCentral`) | BA-003, 008, 023 passam a "não verificada" |
| F2-A8 | BA-001: "equilíbrio" = Σ Débito = Σ Crédito em cada um dos quatro `SaldosEMovimentos`, nos registos da classe 0 | Leitura literal | BA-001 "não verificada" |
| F2-A9 | BA-010, parte local: "classificações orçamentais" = `Funcional`, `Programa`, `Medida`, `FonteFinanciamento`, `Economica`, `Atividade`, `Projeto`; preenchido = não vazio (o XSD aceita vazio) | Leitura dos campos do BA de 2017 | Outra lista de campos |
| F2-A10 | BA-011, 013, 014: "classificação económica de receita/despesa" reconhece-se pelo `TipoEconomica` (`R`/`D`), porque os códigos de receita e de despesa se repetem (L5 2.11) | Leitura dos campos | As partes passam a "não verificada" |
| F2-A11 | BA-021: "por conta local" = somados os registos da mesma `ContaLocal` | Leitura literal | Verifica-se por registo |
| F2-A12 | DOREC-001 a 004 e DODES-001 a 005: "ao nível do classificador" = soma por (`TipoOrcamento`, [`Funcional` no DODES,] `Programa`, `Medida`, `Economica`), como o texto de 2017 enumera (sem `FonteFinanciamento`) | Leitura literal | Por registo |

### 13.4 Correções ao PLANO

| # | Onde | O quê |
|---|---|---|
| C-F2-1 | §6, T2.4 e T2.6 | O motor fica em `app/validacao/regras/motor.py` (pacote), não em `app/validacao/regras.py`: os dois não podem coexistir (F2-T1) |
| C-F2-2 | §6, T2.1 | Na E2 só as tabelas do NT2017; as contagens de `RubricasDFC_aPartirDe2027` (12/41) e a fórmula de `DFCX07` sem `DFC42` testam-se em E4 |
| C-F2-3 | §6, T2.1 | O formato `RelacaoContasRubricas` (e a armadilha `Ficheiro`/`TipoFicheiro`) só é usado por regras cruzadas: passa para a Fase 7 |
| C-F2-4 | §5.1, prioridade 2 | CPLC-002, 007 e 010 saem da lista a implementar e ficam "não verificada" (F2-D3) |
| C-F2-5 | §5.1, prioridade 2 | BA-013 e BA-014 implementam-se em parte (F2-D5) |
| C-F2-6 | §5.1, "Por prazo" | O lote 1 para 011 só é realista começando até 03/12 ou entregando a 14/12 (secção 2); o lote 2 não cabe com a E3 e a Fase 4 na mesma janela: ordem de corte da secção 2. **Registo; sem objeto desde 2026-11-30 (E-117, E-121):** os lotes 1, 2a e 2b ficaram feitos a 30/11, sem cortes (secção 2) |
| C-F2-7 | §4, DT-04 | Deixa de valer para o NT2017 a partir da E2 (estados F2-T4); continua para o NT2026 até à E4 |
| C-F2-8 | §6, T2.5 | `FonteFinanciamento` "só pelo formato" já é o XSD: nada a implementar; a unicidade de IDs leva o código `APP-ID-01` (F2-T9) |
| C-F2-9 | §8.2 do MEGA_PROMPT ("exporta para Excel e PDF") | Não é desta etapa: Fase 6 (DT-03). Só registo, para o PLANO §6 o dizer na Fase 2 |

### 13.5 Para o `CLAUDE.md` (pelo gestor, no fim de E2)

"Armadilhas": os DAPL reais não trazem `DAPL17` e `DAPL18` (F2-D2; só os de 2026/008, 009 e 010 têm relatório de aceitação do S3CP, e o de 008 não está na pasta; corrigido pelo E-112); as fórmulas do DDORC sem regra numerada não fecham nos DDORC de 001, 002 e 010 (já D-17/D-39); a CPLC-002 lida à letra dá erro em 33 contas locais do CPLC real aceite (F2-D3; "falsos" só se a leitura literal estiver errada, o que está em aberto); em 2 dos 3 AI reais, a linha do total do quadro das diminuições não acompanha as rubricas, e a AI-003 com essa linha dá erro nos dois, um deles aceite (D-67, P-48; E-106); nas citações de linhas de XSD, o XSD de trabalho tem uma linha a mais no início do que o original (E-101).

## 14. Divergências entre as fontes e o MEGA_PROMPT ou o PLANO

1. **DAPL-002 contra os DAPL aceites** (F2-D2): a tabela do perfil (18 rubricas) e a regra contradizem dois ficheiros aceites pelo S3CP. Pela hierarquia e pelo CLAUDE.md, não se escolhe: pergunta-se.
2. **CPLC-002 contra o CPLC aceite** (F2-D3): a leitura mais direta do texto contradiz o ficheiro aceite.
3. **PLANO T2.4 (`regras.py`) contra T2.6 (`regras/`)**: incoerência interna (C-F2-1).
4. **PLANO 5.1, prioridade 2** dá como implementáveis CPLC-002, 007 e 010 e as BA-013 e 014 por inteiro; as fontes não chegam para isso (C-F2-4, C-F2-5).
5. **P-04 incompleta** quanto ao esquema trimestral e às regras com `*` nos dados de 2026 (F2-D1).
6. **MEGA_PROMPT §8.2** pede exportação Excel e PDF do relatório; o PLANO deixa-a para a Fase 6 (DT-03) sem o dizer na Fase 2 (C-F2-9). Não é contradição de factos.
7. **AI-003 contra o AI aceite** (D-67, P-48; E-106): a leitura da 7.2 (a coluna inclui a linha do total) dá erro num AI aceite pelo S3CP. A fonte é ambígua; não se escolhe: pergunta-se, e a regra fica como está até à resposta.
8. Nenhum facto do MEGA_PROMPT §4 usado neste plano contradiz as fontes lidas. As contagens do PLANO 2.8 para o NT2017 (261 registos; 3 inativadas; níveis da L4 2.3) conferem com a L4, desdobradas como na 6.3.
