# Plano de tarefa — Fase 4, parte NT2017 (etapa E6a do `PLANO.md` 5.1): formulários de correção

> Planeador, 2026-11-30. Executa: `criador`. Verifica: `validador`.
> Origem: a pessoa mandou arrancar a E6a em 2026-11-30 (o que vale como aprovação da E2 para avançar, sem dar por aceites os pendentes: secção 1) e respondeu à P-42 e à P-39, ponto 4, (4.1)(a) e (4.2)(b) (`docs/DUVIDAS.md`).
> Fontes: MEGA_PROMPT §7.4, §7.5, §8.5, §9 (Fase 4); `docs/PLANO.md` 2.10 (com o bloco "Perfil NT2017"), 5.1 e Fase 4 (T4.1 a T4.4); `docs/DUVIDAS.md` D-15, D-17, D-31, D-32, D-39, D-40, D-53, D-58, D-60, P-14, P-15, P-26, P-38 a P-40, P-42; `docs/DECISOES.md` (F1-D3, F1-D10, F2-T3, F2-T8, I-43); `docs/planos/F2_plano.md` e `docs/planos/E-096_correcao.md` (revalidação a pedido, E-100); o código de `app/` e `tests/` em 2026-11-30; `docs/leituras/L3` 2.5 (layout 5 de 2017) e D8; a tabela `app/normas/nt2017/tabelas/NT2017n1_RubricasDTAS.xml` e o XSD de trabalho `app/normas/nt2017/xsd_trabalho/NT2017n1_01_DTAS.xsd` (lidos pelo planeador nesta data); `C:\Dev\EDIA\DKPI\DESIGN-SYSTEM.md` e `static\style.css`.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**. As contagens da secção 9 vêm de um protótipo só de leitura do planeador e não são valores no sentido da P-27.
> Números: as dúvidas, perguntas e pressupostos novos têm já o número definitivo (D-69, D-70, A-39 a A-41) e estão registados no `docs/DUVIDAS.md`. As decisões técnicas deste plano chamam-se `F4a-T…`; o criador regista-as em `docs/DECISOES.md` (secção 12). As correções ao PLANO (`C-F4a-…`, secção 13) estão aplicadas.
> **Correções (2026-11-30, E-124 a E-129; `docs/planos/E-124_correcao.md`):** o custo de mudar a P-40 (§2, 5.8, 7.2, 7.3, 10.1, 10.9: o YAML e os testes marcados `p40`, não "um teste"); a F4a-T4 reescrita (a versão de correção mantém byte a byte tudo o que não muda, incluindo a declaração e os fins de linha da partida; a I-59 fica substituída) e o que dela decorre (F4a-T5, 5.5, 5.6, 7.4, 7.5, 7.8, 10.5, 10.6); a releitura da última versão antes de `arquivar` (5.6); testes novos 8a, 14 (valores não canónicos), 16a, 16b, 19a, 22a e 22b.
> **Correção (2026-11-30, E-130; `docs/planos/E-130_correcao.md`):** a 7.9 não previa o teste de percurso das rotas GET (`tests/test_web.py`, E-045), que dá o id do BA à rota nova do formulário e exige 200; linha nova na 7.9 (um DTAS válido só para essa rota, numa lista explícita) e a regra para rotas GET novas; 10.8.
> **Resposta da pessoa na paragem do fim do lote 1 (2026-11-30):** o formulário DTAS fica aprovado à parte para 011 e a pessoa mandou avançar para o DDORC e o DFC, só com os campos do ano anterior. O aviso P-38 sai do DTAS (5.7) e **a secção 8 fica substituída por `docs/planos/F4a_lotes2e3_plano.md`**, que também muda a regra 13 da secção 0 (lotes 2 e 3 autorizados; regras entre ficheiros só com nova indicação). A P-40, ponto 2, não foi respondida por palavras: o pressuposto ([E] e [H] calculados) fica aceite tacitamente, por confirmar.
> **Correções (2026-11-30, E-131 a E-133; `docs/planos/E-131_correcao.md`):** E-131, o plano não tratava pedidos feitos pelo navegador da pessoa a mando de outra página: decisão nova F4a-T13 (verificação única de `Sec-Fetch-Site`/`Origin` para todos os pedidos que não sejam `GET`, `HEAD` ou `OPTIONS`), 5.1, 5.7 ("Pedidos de outros sítios"), testes 35 a 38 (7.7), regra para rotas `POST` novas (7.9), 10.8 e 10.9. E-132, a 7.8 (teste 34) passa a dizer como se verifica "nenhum elemento de 2026" (conjuntos de nomes dos XSD de trabalho, como o teste 15); linha na 7.9. E-133, a regra 9 da secção 0 e a 10.7 eram mais largas do que a resposta à P-27 (b): passam a valer para `app/`, `tests/`, `scripts/` e para os documentos que esta etapa escreve.

## 0. Regras desta etapa (para o criador)

1. **Nunca** contactar o webservice do S3CP nem descarregar o WSDL. O modo de envio continua `simulado`.
2. `dados\` e a pasta do OneDrive são só leitura. `tests/fixtures_reais/` lê-se; nos testes, os reais copiam-se para pastas temporárias. Só o `scripts/validar_reais.py` escreve em `tests/fixtures_reais/fase2_nt2017/` (lote 0).
3. **O servidor da pessoa está a correr em `127.0.0.1:8000`**, com a base em `%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3` e a pasta `entrada` do projeto. O criador **não o pára, não o reinicia e não lhe faz pedidos**; não abre essa base; não escreve em `<raiz>\entrada`, `<raiz>\validados` nem `<raiz>\arquivo`. Os testes isolam base e pastas como na secção 9.
4. O original do SAP não se altera: a correção cria uma versão nova; o original arquivado mantém o SHA-256.
5. Nada se corrige em silêncio: cada campo que muda numa versão de correção tem uma linha de alteração (campo, valor anterior, valor novo, autor, data, justificação).
6. **Nunca inventar dados contabilísticos nem leituras da norma.** O formulário não insere linhas, não preenche valores por omissão e não decide o que a P-40 decide: segue o `formularios.yaml` do perfil (secção 5.2).
7. Valores em `Decimal`, nunca `float`; no XML e no ecrã, ponto decimal e exatamente 2 casas.
8. `app/correcao/` não contém `NT2017`, `NT2026`, `2026` nem `2027` (nem em comentários) e não tem `if` sobre o perfil ou o ano: tudo o que muda entre perfis vem de `app/normas/<perfil>/formularios.yaml`.
9. Valores reais fora do git: nenhum ficheiro de `app/`, `tests/` (fora de `tests/fixtures_reais/`) ou `scripts/`, nem nenhum documento que esta etapa escreva ou altere (os planos com a declaração "Este ficheiro entra no git: não contém valores dos ficheiros reais", o `docs/DECISOES.md` e o `CLAUDE.md`), contém valores tirados dos ficheiros reais; os testes com reais calculam o que afirmam a partir do próprio ficheiro. O resto de `docs/` (fora de `docs/leituras/`, que não entra no git) segue a resposta da pessoa à P-27, opção (b): entra como está, com os valores que já cita (E-133).
10. O criador não escreve no `MEGA_PROMPT.md`, no `docs/PLANO.md`, no `docs/DUVIDAS.md`, em `docs/planos/` nem em `docs/leituras/`; no `CLAUDE.md` só a secção "Comandos" (secção 12). Regista as `F4a-T` e as `I-55` seguintes em `docs/DECISOES.md`.
11. **Sem commits.** Em cada ponto de entrega mostra `git status --porcelain --untracked-files=all`.
12. PowerShell 5.1: sem `&&` nem `||`; `& .\.venv\Scripts\python.exe` por extenso. **Sem dependências novas** (o `requirements.txt` não muda: secção 5.7, F4a-T11).
13. Só o âmbito deste plano: lote 0 e lote 1. **Os lotes 2 (DDORC) e 3 (DFC) não se executam sem nova indicação da pessoa** (secção 8). Nada do NT2026 (E6b), sem envio (E3), sem regras cruzadas (Fase 7).
14. **(Desde 2026-12-01, E-156 e E-153; vale também para o `docs/planos/F4a_lotes2e3_plano.md` e para os planos de correção desta etapa.)**
    - Mutações só numa cópia do projeto no scratchpad, com caminhos absolutos para a cópia, e nunca na árvore real, nem com reposição num `finally`.
    - Cada ficheiro mantém os seus fins de linha; ficheiros novos em LF.
    - Pormenores em `docs/PLANO.md` §6, "Regras de trabalho para todos os planos".

## 1. Âmbito e critério

**Âmbito:**

- **Lote 0 — P-42:** a DAPL-002 passa a aviso no perfil NT2017, no catálogo, com teste; reavaliação do registo de análise dos reais e do resumo dos 99.
- **Lote 1 — T4.1 e T4.2 no NT2017:** o mecanismo comum (`app/correcao/`), os dados do perfil NT2017 para o DTAS (`app/normas/nt2017/formularios.yaml`) e a interface do formulário DTAS. **Paragem obrigatória** quando o DTAS estiver pronto e verificado (secção 3).
- **Lotes 2 e 3 (T4.3 DDORC e T4.4 DFC, NT2017):** descritos na secção 8 para o calendário; não se executam sem nova indicação da pessoa.

**O que a aprovação de 2026-11-30 não cobre** (continuam pendentes e não se dão por aceites; os pressupostos mantêm-se até resposta): a revisão do catálogo NT2017; a análise das linhas do `analise_nt2017.tsv` (menos a DAPL-002, decidida pela P-42); as P-36 a P-41 e P-43 a P-48 (a P-39 só respondida no ponto 4, (4.1) e (4.2)); os A-23 a A-38; as F2-T1 a F2-T12 e as I-26 a I-54; as P-32 e P-33, os A-20 a A-22 e a identidade git.

**Critério do lote 1** (a parte do MEGA_PROMPT §9, Fase 4, que cabe ao DTAS do NT2017, "tudo auditado", mais o §8.5 aplicado ao layout 5 de 2017):

1. O formulário reproduz o layout 5 de 2017: 29 linhas pela ordem do layout, designações da tabela fonte do perfil, as 11 colunas [A], [B], [1] a [4], [D], [E], [F], [G], [H]; só as 20 linhas de rubrica têm células editáveis.
2. Totais recalculados: [E], [F], [G], [H] de cada linha pelas fórmulas do layout (com o pressuposto da P-40 para [E] e [H]); agregadoras e macro rubricas pelas fórmulas da tabela; linha "Soma".
3. Valor do SAP e valor corrigido lado a lado, diferenças destacadas, reversão por célula.
4. Gravar exige justificação, cria uma versão `CORRECAO` (SHA-256, arquivo endereçado pelo conteúdo, nome oficial) que é revalidada; cada campo que muda fica auditado; o original do SAP fica intocado.
5. Regras em tempo real DTAS-001, DTAS-002 e DTAS-005; DTAS-003 e DTAS-004 mostradas como "não verificada pela aplicação", com o motivo do catálogo.
6. Ponta a ponta com um DTAS real de 2026 (PLANO T4.2), sem valores reais em ficheiros versionáveis.

## 2. Datas

A pessoa escolheu a P-39, ponto 4, (4.1)(a) (a E6a começa no dia de semana a seguir à aprovação de E2: terça 01/12) e (4.2)(b) (o formulário DTAS tem de estar utilizável para os dados de novembro, 011, prazo segunda 21/12/2026). Contam-se dias de semana; as fontes não têm feriados e a lista não se escreve de conhecimento geral (D-57, P-37): os dias que a equipa, o criador e o validador não trabalhem empurram estas datas e indicam-se à parte.

| Passo | Quem | Data-alvo |
|---|---|---|
| Lote 0 (P-42) entregue e verificado | criador, validador, gestor | terça 01/12 |
| Lote 1a (núcleo: modelo, dados do perfil, grelha, XML, gravação, testes sem interface) | criador | entrega quinta 03/12 |
| Verificação do lote 1a | validador | sexta 04/12 (a par do lote 1b) |
| Lote 1b (interface, ponta a ponta com reais) | criador | entrega segunda 07/12 |
| Verificação do lote 1 completo e correções | validador, criador | terça 08/12 a quarta 09/12 |
| **DTAS pronto e verificado — paragem obrigatória** | gestor | **quinta 10/12** |
| A pessoa experimenta o formulário e decide se o aprova à parte para 011 (P-38, ponto 2; P-39, (4.2)(b)) | pessoa | sexta 11/12 a terça 15/12 |
| Uso em 011, se aprovado | equipa | até segunda 21/12 (prazo) |

Isto dá a contagem da P-39, ponto 4, (4.2)(b) para a aprovação de E2 a 30/11: DTAS pronto a 10/12 e 7 dias de semana até 21/12 (11, 14, 15, 16, 17, 18 e 21/12). A estimativa de 8 dias de semana para a T4.1 e o DTAS é do planeador, sem medição (`PLANO.md` 5.1); a E2 levou menos do que se estimava, mas a E6a é um módulo novo com interface em grelha sem componente no DKPI (Fase 4, "Riscos"). **Se a 09/12 o lote 1 não estiver verificado, o gestor diz à pessoa, nesse dia, quantos dias de semana sobram até 21/12**; com 0, o DTAS não serve 011 e a equipa edita à mão, como hoje (o caminho do portal nunca se retira: `PLANO.md` 5.1, ponto de partida 6).

**P-40 (urgente):** a resposta é precisa antes de a pessoa aprovar o DTAS para 011 (de 11/12 a 15/12). O desenho funciona com as duas respostas e muda-se por dados (secção 5.8): uma resposta diferente do pressuposto é uma alteração ao `formularios.yaml` e às expectativas dos testes marcados `p40` (15 no lote 1a, mais os do 1b; E-124), por plano de correção, sem mudar o código de `app/correcao/`. Estimativa do planeador, sem medição: cerca de um dia de semana entre o plano, a alteração e a verificação; com a resposta até 15/12, cabe antes de 21/12.

**Lotes seguintes (só com nova indicação):** com as durações do `PLANO.md` 5.1 (DDORC 9 dias de semana, DFC e paragem 3), a partir de 11/12: DDORC até quarta 23/12; DFC e paragem de E6a até segunda 28/12 (linha "segunda 30/11" da tabela (4.1) da 5.1).

## 3. Lotes, ordem e pontos de entrega

**Lote 0 — P-42** (secção 6). Ponto de entrega 0: saída do `pytest` completo (0 saltados com `tests/fixtures_reais/` presente), o resumo sem valores do `scripts/validar_reais.py`, as linhas acrescentadas ao registo de análise, `git status --porcelain --untracked-files=all`.

**Lote 1a — núcleo** (secção 7, tarefas 7.1 a 7.6): `Perfil.formularios`, `formularios.yaml` do NT2017, `app/correcao/definicao.py`, `grelha.py`, `xml.py`, `gravacao.py`, a tabela `alteracao`, a guarda da revalidação com `CORRIGIDO`, e os testes das secções 7.1 a 7.6.

**Ponto de entrega 1a.** Saída do `pytest` completo; lista dos testes existentes que mudaram (só os da secção 7.9); `git status`; `F4a-T` registadas.

**Lote 1b — interface e reais** (tarefas 7.7 e 7.8): rotas, template, JavaScript, CSS, ligação a partir do relatório, testes web e testes com os DTAS reais.

**Ponto de entrega 1b (fim do lote 1).** Como o 1a, mais: a lista dos testes com reais que correram (nenhum saltado com a pasta presente); duas capturas de texto do HTML do formulário (o `GET` de um DTAS sintético e o resultado de um "Recalcular"), sem valores reais. Depois o validador verifica (secção 10).

**Paragem obrigatória (fim do lote 1).** O gestor mostra à pessoa o que o formulário faz e o que não faz (secção 10, ponto 9) e pede: (a) a resposta à P-40; (b) a aprovação à parte do formulário DTAS para 011, ou a decisão de não o usar em 011; (c) se avança para o lote 2 (DDORC). Nada mais se executa até à resposta.

## 4. Pressupostos e decisões técnicas

### 4.1 Pressupostos já registados que este plano usa

| Pressuposto | Origem |
|---|---|
| [E] e [H] do DTAS do NT2017 calculados pelas fórmulas do layout de 2017 | D-58, P-40 (urgente) |
| [C] = [1] + [2] + [3] + [4] (logo [F] = [A] + [1] + [2] + [3] + [4]) | A-24 |
| Agregadoras e macro rubricas pelas fórmulas da tabela fonte do perfil | D-17, P-26 |
| Designações das linhas: tabela fonte do perfil | D-53 (L3 D13), A-17 |
| Comparações exatas em `Decimal`, sem tolerância | A-27 |
| Autor = conta Windows | A-20 |
| Arquivo endereçado pelo conteúdo, nunca sobrescrito | F1-D3, D-55 (P-28) |
| Fase 4 em duas partes e com duas paragens; um formulário só se usa numa entrega oficial depois de aprovado | P-38 |
| Hierarquia das linhas do DTAS pela tabela (o título "0103" sem valores) | D-69, A-40 (novo) |
| Cabeçalho da versão de correção igual ao da versão de partida (incluindo `Data`) | D-70, A-39 (novo) |
| DAPL-002: a regra inteira passa a aviso no NT2017 | P-42 (respondida), A-41 (novo) |

### 4.2 Decisões técnicas deste plano (o criador regista-as em `docs/DECISOES.md`, "assumida, à espera de aprovação")

| # | Decisão | Porquê |
|---|---|---|
| F4a-T1 | Os dados dos formulários de cada perfil vivem em `app/normas/<perfil>/formularios.yaml` (mantido à mão, como o `regras.yaml`), nomeado pelo campo novo `Perfil.formularios` (`"formularios.yaml"` no NT2017; `None` no NT2026 até à E6b). O carregador está em `app/correcao/definicao.py` e valida tudo ao carregar (secção 5.3) | `PLANO.md`, Fase 4, "Dados do perfil (forma a fixar no plano da tarefa)"; YAML legível pela pessoa (a P-40 muda-se aí); sem `if ano` (MEGA_PROMPT §7.3) |
| F4a-T2 | Sem rascunho no servidor: o navegador envia todos os valores editáveis em cada recálculo e na gravação; o servidor recalcula sempre e nunca aceita do navegador um valor de célula calculada (um valor enviado para uma célula não editável é recusado, 422). Sair da página sem gravar perde a edição (aviso `beforeunload`) | O mínimo que cumpre o §8.5; um rascunho na base seria estado novo sem requisito |
| F4a-T3 | Recálculo e regras em tempo real no servidor: `POST /ficheiros/{id}/formulario/calcular` (JSON) chamado pelo JavaScript a cada alteração (com espera de 300 ms) e `POST /ficheiros/{id}/formulario` com `acao=recalcular` (HTML, funciona sem JavaScript). As regras em tempo real são o resultado de `app.validacao.niveis.validar` sobre o XML que se gravaria, filtrado pelas listas do perfil | Uma só implementação dos cálculos, em Python e testável; o JavaScript só envia e escreve |
| F4a-T4 (corrigida pelo E-129) | O XML da versão de correção gera-se a partir dos **bytes** da versão de partida: só muda o texto dos campos cujo valor (`Decimal`) muda, escrito com ponto e 2 casas; **tudo o resto fica byte a byte como está**: a declaração XML (aspas, maiúsculas, `standalone`), o que vem antes e depois da raiz, os fins de linha (LF ou CRLF), as tabulações e espaços entre elementos, o cabeçalho (incluindo `Data`), IDs, ordem, declarações de namespace da raiz. Forma: prefixo (bytes de partida antes da etiqueta de abertura da raiz) + raiz serializada pelo `lxml` (UTF-8, sem declaração), com `\n` → `\r\n` se o troço da raiz na partida tiver CRLF, + sufixo (bytes de partida depois da etiqueta de fecho). **Condição:** a mesma operação sem mudanças tem de dar exatamente os bytes de partida; se não der, o formulário não abre esse ficheiro (409, com o motivo) e nada se grava | Restrição 5 (a declaração e os fins de linha não mudam sem linha de alteração); a forma do ficheiro fica a que o S3CP já recebeu nesse tipo (os 10 DTAS reais têm todos a assinatura B, L6 2.1.3; a versão anterior desta decisão escrevia a declaração da assinatura A e dava uma forma híbrida que o S3CP nunca recebeu: E-129); a ordem do XSD fica garantida pela própria partida, que passou no XSD (F4a-T7). Protótipo do planeador (E-124_correcao 7.2): a operação reproduz byte a byte os 101 XML de reporte da pasta de reais |
| F4a-T5 | Versão `CORRECAO`: a versão de partida é a última versão do ficheiro; o "valor do SAP" é o da última versão de origem `SAP`. A gravação recusa, sem gravar nada: justificação vazia ou só com espaços; nenhuma diferença face à versão de partida; versão de partida que já não é a última (409: "o ficheiro mudou entretanto; reabra o formulário"); um valor inválido; o XML gerado com ocorrências de erro dos níveis 1 ou 2; uma versão de partida cuja forma não se reproduz byte a byte (F4a-T4; 409, já em `abrir`). **Se todos os valores ficarem iguais aos da última versão SAP**, a versão nova guarda os bytes do original SAP (mesmo SHA-256 e mesmo caminho no arquivo), não XML gerado | Restrição 4 ("um ficheiro sem alterações é enviado byte a byte"); a reversão total volta ao original e não a uma cópia reescrita |
| F4a-T6 | Tabela nova `alteracao`, uma linha por campo que muda entre a versão de partida e a nova (secção 5.6), com o tipo `editado`, `calculado` ou `revertido`; mais uma linha de `auditoria` com a ação `correcao` (contagens, SHA-256, justificação). Nenhuma coluna nova em tabelas existentes; `Versao.origem` = `CORRECAO` cabe nos 10 carateres | MEGA_PROMPT §7.5 (Alteração: campo, antes, depois, autor, data, justificação); F1-D10 (`create_all` cria a tabela em falta numa base existente, também na da pessoa quando ela reiniciar o servidor) |
| F4a-T7 | **Estado `CORRIGIDO` e revalidação (ligação ao E-096/E-100).** Gravar põe o ficheiro em `CORRIGIDO` e faz commit (versão, alterações, auditoria); logo a seguir, **no mesmo bloqueio** da leitura e da revalidação (F1-D6), revalida a versão nova com a função da F2-T8 (`app/rececao/leitura.py`, a mesma que o botão "Revalidar" usa), que grava os resultados e o estado que a validação dá (`COM_ERROS`, `COM_AVISOS`, `VALIDO`) e a auditoria `revalidacao`. Se a revalidação falhar (exceção ou `ErroRevalidacao`), o ficheiro fica em `CORRIGIDO` e a página diz "versão gravada; revalidação por fazer", com o botão "Revalidar". Para isso a guarda da revalidação passa de `ESTADOS_DE_VALIDACAO` para a constante nova `ESTADOS_REVALIDAVEIS = ESTADOS_DE_VALIDACAO \| {CORRIGIDO}` (em `app/core/modelos.py`; a mensagem da guarda lista os cinco pela ordem do ciclo de vida). O formulário abre e grava só nos estados de `ESTADOS_DE_VALIDACAO`, sem ocorrências de erro dos níveis 1 ou 2 na última versão, e quando o perfil tem formulário para o tipo | MEGA_PROMPT §7.4 ("`CORRIGIDO` → revalidação") e §8.5 ("cria nova versão do XML, que é revalidada"); E-100 pede que o plano da E6a decida e alargue a guarda com teste. `CORRIGIDO` passa a ter um sentido verificável ("versão de correção gravada e ainda não revalidada") em vez de um estado que nunca se vê |
| F4a-T8 | Entrada de valores: sinal opcional, dígitos, um separador decimal `.` ou `,`, no máximo 2 casas, sem separador de milhares nem espaços no meio (os das pontas tiram-se). Vazio, notação científica ou outro texto: erro na célula, nada se grava. O ecrã mostra os valores com ponto e 2 casas | Restrição 7; a equipa escreve com vírgula; com no máximo 2 casas, `1,234` é inválido e não há ambiguidade com o separador de milhares |
| F4a-T9 | O formulário não abre um ficheiro cuja estrutura não coincida com a tabela do perfil: rubrica, agregadora ou macro rubrica da tabela em falta, a mais ou repetida, nos registos ou nos resumos. Mostra a lista e não insere linhas | Inserir uma linha a zeros seria inventar dados (restrição 6); nos 10 DTAS reais a estrutura coincide (secção 9) |
| F4a-T10 | Diferenças e reversão: o destaque compara com a última versão SAP; reverter = repor numa célula editável o valor do SAP (botão por célula). Na gravação, as linhas de alteração comparam com a versão de partida; uma célula editável cujo valor novo é o do SAP e o anterior não era fica com o tipo `revertido` | MEGA_PROMPT §8.5 ("lado a lado o valor do SAP e o valor corrigido … possibilidade de reverter"); "cada reversão fica auditada" (PLANO T4.1) |
| F4a-T11 | Os pedidos `application/x-www-form-urlencoded` do formulário leem-se com `urllib.parse.parse_qs` sobre o corpo do pedido (`keep_blank_values=True`, `strict_parsing=True`, `max_num_fields=2000`); o recálculo em JSON com `await request.json()`. Sem `python-multipart` | O `Request.form()` do Starlette exige o `python-multipart`, que não está instalado (verificado no `.venv`, 2026-11-30); uma dependência nova obrigaria a reinstalar em cada posto |
| F4a-T12 | A linha "Soma" é a soma das macro rubricas da tabela; só se mostra (não há elemento no XML) | Layout 5 (L3 2.5); as 20 rubricas pertencem cada uma a uma agregadora e cada agregadora a uma macro, por isso é também a soma dos registos |
| F4a-T13 (E-131) | **Pedidos de outros sítios.** Todos os pedidos cujo método não seja `GET`, `HEAD` ou `OPTIONS` passam, antes de qualquer rota, por um só middleware em `criar_app` (regra em `app/web/origem.py`): com `Sec-Fetch-Site`, aceita-se só `same-origin` ou `none`; sem ele e com `Origin`, aceita-se só se `Origin` for `<esquema>://<Host>` do próprio pedido; sem nenhum dos dois (cliente que não é navegador), aceita-se. Recusa: 403, página "Pedido recusado" com o cabeçalho comum, a rota não corre, `WARNING` no registo sem o corpo. Pormenor em `docs/planos/E-131_correcao.md` 1.4 | Qualquer página aberta no navegador da pessoa conseguia gravar uma versão `CORRECAO`, ler a entrada ou revalidar (E-131); o envio da Fase 5 exige confirmação humana (MEGA_PROMPT §1, ponto 5), que só vale se outra página não puder carregar no botão. Mecanismo único, sem dependências, sem token, sem mudar templates nem JavaScript; os testes existentes não mudam (o `TestClient` não manda esses cabeçalhos) |

## 5. Desenho

### 5.1 Ficheiros no fim do lote 1

```
app\normas\
   perfis.py                     (+ campo `formularios`: "formularios.yaml" no NT2017, None no NT2026)
   nt2017\regras.yaml            (lote 0: DAPL-002)
   nt2017\formularios.yaml       (novo, 5.2)
app\correcao\                    (novo; sem NT2017/NT2026/2026/2027)
   __init__.py
   definicao.py                  (5.3: dataclasses, carregador, validação)
   grelha.py                     (5.4: ler, recalcular, diferenças, entrada de valores)
   xml.py                        (5.5: gerar)
   gravacao.py                   (5.6: abrir, calcular, gravar; versão CORRECAO; alterações; revalidação)
app\core\modelos.py              (+ Alteracao; + ESTADOS_REVALIDAVEIS)
app\rececao\leitura.py           (guarda com ESTADOS_REVALIDAVEIS; o que for preciso para revalidar dentro do bloqueio, 5.6)
app\web\main.py                  (regista as rotas do formulário; pode_revalidar com ESTADOS_REVALIDAVEIS;
                                  E-131: o middleware da F4a-T13)
app\web\origem.py                (novo, E-131: a regra da F4a-T13, sem FastAPI)
app\web\correcao.py              (novo: rotas do formulário, 5.7)
app\web\templates\formulario.html (novo)
app\web\templates\relatorio.html  (ligação ao formulário; cartão "Alterações desta versão")
app\web\static\formulario.js     (novo, pequeno)
app\web\static\style.css         (+ estilos da grelha, 5.7)
tests\test_correcao_definicao.py, test_correcao_grelha.py, test_correcao_xml.py,
tests\test_correcao_gravacao.py, test_web_formulario.py, test_correcao_reais.py   (novos)
tests\test_web_origem.py         (novo, E-131: testes 35 a 38)
tests\test_catalogo_nt2017.py    (lote 0: um teste novo)
tests\test_regras_lote1.py       (lote 0: um teste novo)
```

### 5.2 Dados do perfil: `app/normas/nt2017/formularios.yaml`

Formato (o carregador recusa chaves desconhecidas e obrigatórias em falta):

```yaml
# Formulários de correção do perfil NT2017 (docs/PLANO.md 2.10, bloco "Perfil NT2017"; docs/planos/F4a_plano.md 5.2).
# Mantido à mão. As designações das linhas vêm da tabela fonte; aqui só a ordem do layout e a classificação económica.
formularios:
  DTAS:
    tabela: NT2017n1_RubricasDTAS.xml
    layout: "Layout 5, requisitos NT 1/2017 (v1.6), p. 23–24"
    blocos:
      registos:    {caminho: Registos/Registo, chave: Rubrica}
      agregadoras: {caminho: Resumo/ResumoRubricaAgregadora, chave: RubricaAgregadora}
      macros:      {caminho: Resumo/ResumoMacroRubrica, chave: MacroRubrica}
    colunas:
      - {id: A, grupo: "Dívida vincenda", titulo: "Curto prazo", registo: DividaVincendaCurtoPrazo, resumo: TotalDividaVincendaCurtoPrazo}
      - {id: B, grupo: "Dívida vincenda", titulo: "Médio/longo prazo", registo: DividaVincendaMedioLongoPrazo, resumo: TotalDividaVincendaMedioLongoPrazo}
      - {id: "1", grupo: "Intervalos de antiguidade da dívida vencida (em dias) [C]", titulo: "< 90", registo: IntervalosAntiguidadeDividaVencidaMenor90Dias, resumo: TotalIntervalosAntiguidadeDividaVencidaMenor90Dias}
      - {id: "2", grupo: "Intervalos de antiguidade da dívida vencida (em dias) [C]", titulo: "[90 - 180[", registo: IntervalosAntiguidadeDividaVencidaDe90a180Dias, resumo: TotalIntervalosAntiguidadeDividaVencidaDe90a180Dias}
      - {id: "3", grupo: "Intervalos de antiguidade da dívida vencida (em dias) [C]", titulo: "[180 - 365]", registo: IntervalosAntiguidadeDividaVencidaDe180a365Dias, resumo: TotalIntervalosAntiguidadeDividaVencidaDe180a365Dias}
      - {id: "4", grupo: "Intervalos de antiguidade da dívida vencida (em dias) [C]", titulo: "> 365 dias", registo: IntervalosAntiguidadeDividaVencidaMaior365Dias, resumo: TotalIntervalosAntiguidadeDividaVencidaMaior365Dias}
      - {id: D, titulo: "Exceções", registo: Excecoes, resumo: TotalExcecoes}
      # P-40, ponto 2 (D-58): [E] e [H] calculados até resposta. Sem a chave `formula`, a coluna passa a editável.
      - {id: E, titulo: "Pagamentos em atraso", registo: PagamentosEmAtraso, resumo: TotalPagamentosEmAtraso, formula: "[2] + [3] + [4] - [D]"}
      # [F] = [A] + [C], com [C] = [1] + [2] + [3] + [4] (A-24)
      - {id: F, grupo: "Total dívida por natureza da despesa", titulo: "Curto prazo", registo: TotalDividaPorNaturezaDespesaCurtoPrazo, resumo: TotalDividaPorNaturezaDespesaCurtoPrazo, formula: "[A] + [1] + [2] + [3] + [4]"}
      - {id: G, grupo: "Total dívida por natureza da despesa", titulo: "Médio/longo prazo", registo: TotalDividaPorNaturezaDespesaMedioLongoPrazo, resumo: TotalDividaPorNaturezaDespesaMedioLongoPrazo, formula: "[B]"}
      - {id: H, grupo: "Total dívida por natureza da despesa", titulo: "Soma", registo: TotalDividaPorNaturezaDespesa, resumo: TotalGeralDividaPorNaturezaDespesa, formula: "[F] + [G]"}
    linhas:
      - {macro: DTAS1}
      - {agregadora: DTAS11}
      - {rubrica: DTAS111, classificacao: "0101"}
      - {rubrica: DTAS112, classificacao: "0102"}
      - {titulo: "Segurança Social das quais:", classificacao: "0103"}
      - {agregadora: DTAS12, classificacao: "010301; 010302"}
      - {rubrica: DTAS121, classificacao: "010301; 010302"}
      - {rubrica: DTAS122, classificacao: "010301; 010302"}
      - {agregadora: DTAS13, classificacao: "010305"}
      - {rubrica: DTAS131, classificacao: "010305 A0 A0"}
      - {rubrica: DTAS132, classificacao: "010305 A0 B0"}
      - {rubrica: DTAS133, classificacao: "010305 A0 C0"}
      - {agregadora: DTAS14, rubrica: DTAS141, classificacao: "010303; 010304, 010306 a 010310"}
      - {agregadora: DTAS15, rubrica: DTAS151, classificacao: "02"}
      - {agregadora: DTAS16, rubrica: DTAS161, classificacao: "03"}
      - {agregadora: DTAS17, classificacao: "04"}
      - {rubrica: DTAS171, classificacao: "0403 a 0406"}
      - {rubrica: DTAS172, classificacao: "0401; 0402; 0407 a 0409"}
      - {agregadora: DTAS18, rubrica: DTAS181, classificacao: "05"}
      - {agregadora: DTAS19, rubrica: DTAS191, classificacao: "06"}
      - {macro: DTAS2}
      - {agregadora: DTAS21, rubrica: DTAS211, classificacao: "07"}
      - {agregadora: DTAS22, classificacao: "08"}
      - {rubrica: DTAS221, classificacao: "0803 a 0806"}
      - {rubrica: DTAS222, classificacao: "0801; 0802; 0807 a 0809"}
      - {agregadora: DTAS23, rubrica: DTAS231, classificacao: "09"}
      - {agregadora: DTAS24, rubrica: DTAS241, classificacao: "10"}
      - {agregadora: DTAS25, rubrica: DTAS251, classificacao: "11"}
      - {soma: true}
    regras_tempo_real: [DTAS-001, DTAS-002, DTAS-005]
    regras_cruzadas: [DTAS-003, DTAS-004]
```

Fontes de cada parte (o validador confere):

- **Colunas, letras, títulos e fórmulas:** layout 5 de 2017, transcrito na L3 2.5 ("Colunas e fórmulas do layout de 2017, tal como estão"). Elementos: XSD de trabalho `NT2017n1_01_DTAS.xsd`, `Registo` (filhos nas l. 87–101 da cópia de trabalho; l. 86–100 do original, L3 2.5; a cópia tem uma linha a mais, E-101) e `ResumoMacroRubrica`/`ResumoRubricaAgregadora` (no resumo, o [H] chama-se `TotalGeralDividaPorNaturezaDespesa`; no registo, `TotalDividaPorNaturezaDespesa`).
- **Linhas:** códigos e hierarquia da tabela `NT2017n1_RubricasDTAS.xml` (2 macros, 14 agregadoras, 20 rubricas; lida pelo planeador em 2026-11-30); ordem e classificação económica do layout, pela L3 2.5 ("Linhas … por ordem"), sem conferência visual do PDF (a ferramenta de PDF não funciona neste PC: `docs/DECISOES.md` I-36). Composição: 2 de macro, 5 só de agregadora (`DTAS11`, `DTAS12`, `DTAS13`, `DTAS17`, `DTAS22`), 11 só de rubrica, 9 de agregadora com a sua única rubrica, 1 título, 1 "Soma" = 29; 20 linhas com rubrica (`PLANO.md` 2.10).
- **Título "0103":** texto do layout (L3 2.5), sem código na tabela; só texto, sem valores (D-69, A-40).
- **`DTAS11`:** a designação é a da tabela ("Despesas de pessoal") e o valor é o da fórmula da tabela (`DTAS111 + DTAS112`), embora a indentação do layout ponha a "0103" debaixo de "Despesas com Pessoal" (D-69, A-40). O XML não muda com nenhuma das leituras.
- **Regras:** RV p. 13 e catálogo NT2017 (DTAS-001, 002, 005 `nivel_3`; DTAS-003, 004 `X-BA`, `implementacao: nao`).

### 5.3 Definição e carregador (`app/correcao/definicao.py`)

```python
@dataclass(frozen=True)
class Coluna:
    id: str                 # "A", "1", … (a letra do layout sem parênteses)
    titulo: str; grupo: str | None
    registo: str            # elemento no bloco dos registos
    resumo: str             # elemento nos blocos dos resumos
    formula: tuple[tuple[int, str], ...] | None   # ((+1, "A"), (+1, "1"), …); None = editável

@dataclass(frozen=True)
class Linha:
    tipo: str               # "macro" | "agregadora" | "rubrica" | "agregadora_rubrica" | "titulo" | "soma"
    macro: str | None; agregadora: str | None; rubrica: str | None
    texto: str | None       # só no título
    classificacao: str | None

@dataclass(frozen=True)
class Bloco:
    caminho: str; chave: str

@dataclass(frozen=True)
class Formulario:
    tipo: str; tabela: str; layout: str
    registos: Bloco; agregadoras: Bloco; macros: Bloco | None
    colunas: tuple[Coluna, ...]; linhas: tuple[Linha, ...]
    regras_tempo_real: tuple[str, ...]; regras_cruzadas: tuple[str, ...]

def carregar_formularios(perfil: Perfil) -> Mapping[str, Formulario] | None: ...      # em cache; None se perfil.formularios for None
def carregar_formularios_de_bytes(perfil: Perfil, dados: bytes) -> Mapping[str, Formulario]: ...   # usado também pelos testes
```

O carregador valida, com `ValueError` que diz o formulário e o elemento: chaves conhecidas; `tipo` em `TIPOS`; `tabela` em `perfil.tabelas`; ids de coluna únicos; fórmula com a forma `[X] (+|- [Y])*` (o primeiro termo sem sinal), só com ids existentes e, se o id for de uma coluna calculada, de uma que vem antes na lista; cada linha com exatamente uma das formas da 5.2; cada rubrica, agregadora e macro da tabela exatamente uma vez nas linhas; uma linha `agregadora` + `rubrica` só se a fórmula da agregadora na tabela for exatamente `+ rubrica`; `regras_tempo_real` com códigos do catálogo do perfil, desse tipo de ficheiro e `implementacao: nivel_3`; `regras_cruzadas` com códigos do catálogo desse tipo e `implementacao: nao`. A existência dos elementos no XSD verifica-se por teste (7.2, teste 2), não no carregador.

### 5.4 Grelha, recálculo e diferenças (`app/correcao/grelha.py`)

- Uma célula identifica-se por `(bloco, código, coluna)`, com `bloco` em `registos`, `agregadoras`, `macros` (mais a "Soma", só de apresentação). Os valores são `Decimal`.
- `ler(formulario, perfil, arvore) -> Valores`: lê cada coluna de cada linha dos três blocos (`.strip()`, `Decimal`); levanta `EstruturaIncompativel` com a lista do que falta, sobra ou se repete (F4a-T9).
- `editaveis(formulario) -> conjunto de células`: as dos registos nas colunas sem fórmula.
- `recalcular(formulario, perfil, editaveis: Mapping[célula, Decimal]) -> Valores`: (1) nos registos, as colunas com fórmula pela ordem da lista; (2) cada agregadora, em todas as colunas, pela fórmula da tabela (`tabela_rubricas(perfil, formulario.tabela).agregadoras[cod].elementos`, com o sinal); (3) cada macro pela fórmula da tabela sobre as agregadoras; (4) a "Soma" (F4a-T12).
- `diferencas(a, b) -> lista ordenada de (célula, antes, depois)` (só valores diferentes).
- `ler_entrada(texto) -> Decimal` (F4a-T8) e um erro por célula com a mensagem para a equipa.

Nenhuma destas funções conhece o tipo de ficheiro: tudo vem do `Formulario` e da tabela.

### 5.5 XML gerado (`app/correcao/xml.py`)

`gerar(dados_partida: bytes, formulario, valores_partida, valores_novos) -> bytes` (F4a-T4, corrigida pelo E-129): lê a árvore dos bytes; para cada célula com valor diferente, escreve `f"{valor:.2f}"` no elemento do bloco e da chave; devolve prefixo + `etree.tostring(raiz, encoding="utf-8")` (com `\n` → `\r\n` se o troço da raiz na partida tiver CRLF) + sufixo, sem escrever nenhuma declaração. Verifica sempre que a mesma operação sem mudanças dá exatamente `dados_partida`; senão levanta `FormaNaoReproduzivel`. Nunca acrescenta nem remove elementos.

### 5.6 Gravação, versão `CORRECAO`, alterações e revalidação (`app/correcao/gravacao.py`, modelos, receção)

**Modelo (`app/core/modelos.py`):**

```python
ESTADOS_REVALIDAVEIS = ESTADOS_DE_VALIDACAO | {CORRIGIDO}   # F4a-T7

class Alteracao(Base):
    """Cada campo que muda numa versão de correção (MEGA_PROMPT §7.5; F4a-T6)."""
    __tablename__ = "alteracao"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    versao_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))        # a versão CORRECAO criada
    versao_base_id: Mapped[int] = mapped_column(ForeignKey("versao.id"))   # a versão de partida
    campo: Mapped[str] = mapped_column(String(200))   # ex. "Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo"
    valor_anterior: Mapped[str] = mapped_column(String(40))   # "10.00"
    valor_novo: Mapped[str] = mapped_column(String(40))
    tipo: Mapped[str] = mapped_column(String(10))     # editado | calculado | revertido
    autor: Mapped[str] = mapped_column(String(100))
    data_hora: Mapped[datetime] = mapped_column(DataHoraUTC(), default=agora)
    justificacao: Mapped[str] = mapped_column(Text)
```

Sem `relationship` ambíguas (duas chaves para `versao`); se o criador precisar de uma, indica `foreign_keys`.

**Funções** (os nomes são sugestão; o comportamento é o que conta):

- `abrir(config, fabrica, ficheiro_id) -> Vista | Recusa`: verifica a F4a-T7 (estado, níveis 1 e 2, perfil e tipo com formulário), lê a última versão do arquivo conferindo o SHA-256 (como a revalidação, I-43), lê a última versão SAP, aplica `ler` às duas e `recalcular` aos editáveis da última, e confirma que a última se reproduz byte a byte (`gerar` sem mudanças; `FormaNaoReproduzivel` → recusa 409, a seguir à da estrutura: E-129). A `Vista` tem as linhas, as colunas, por célula o valor atual, o valor do SAP e se difere, as diferenças entre o recalculado e o ficheiro aberto (normalmente nenhuma: secção 9), e as regras em tempo real (abaixo).
- `calcular(…, entradas) -> Vista`: o mesmo com os valores enviados (erros por célula se algum for inválido ou de célula não editável, F4a-T2).
- **Regras em tempo real:** gera o XML (5.5) e chama `validar(bytes, identificar(nome))`; mostra, para cada código de `regras_tempo_real`, o resultado e as mensagens; para cada código de `regras_cruzadas`, "não verificada pela aplicação" com `motivo_nao_verificada` do catálogo; as ocorrências de nível 1 e 2, se houver (por exemplo, um valor com dígitos a mais); e o estado que a versão teria.
- `gravar(config, fabrica, ficheiro_id, numero_base, entradas, justificacao, autor) -> Resultado`: dentro do bloqueio de `app/rececao/leitura.py` (o da leitura e da revalidação, F1-D6), sem o largar até ao fim da revalidação: (1) as recusas da F4a-T5 e da F4a-T7; (2) os bytes: o original SAP se todos os valores forem os do SAP, senão o XML gerado; (3) na sessão que vai criar a versão, **antes de arquivar**, reler a última versão do ficheiro e recusar (409) se já não for a de partida (só acontece com outro processo sobre a mesma base: E-128), e só então `arquivar(bytes, sha, ident, pasta_arquivo)` (a função da receção, F1-D3); (4) `Versao(numero = último + 1, origem = "CORRECAO", nome = nome oficial da versão de partida, sha256, tamanho, caminho_arquivo, autor)`; (5) uma `Alteracao` por diferença entre a versão de partida e a nova, com o tipo (F4a-T10); (6) `registar(…, "correcao", "<nome>: versão N (CORRECAO) a partir da versão M; SHA-256 …; K campos (E editados, C calculados, R revertidos); justificação: …")`; (7) `ficheiro.estado = CORRIGIDO`; commit; (8) revalidação pela função da F2-T8 (o `_revalidar` de `leitura.py`, chamado já dentro do bloqueio), que lê a versão nova do arquivo, confere o SHA-256, grava os resultados, o estado e a auditoria `revalidacao`; (9) se a revalidação falhar, o `Resultado` diz "versão gravada; revalidação por fazer" e o estado fica `CORRIGIDO` (F4a-T7). O criador expõe em `leitura.py` só o necessário para isto (por exemplo, o bloqueio e a função interna de revalidação), sem mudar o comportamento de `ler_entrada` nem de `revalidar`.
- A guarda de `revalidar` e o `pode_revalidar` de `app/web/main.py` passam a `ESTADOS_REVALIDAVEIS`; `ESTADOS_ORDENADOS` passa a ter os cinco, pela ordem do ciclo de vida (`RECEBIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO`, `CORRIGIDO`).

**A receção não muda:** uma versão SAP nova do mesmo ficheiro continua a criar a versão seguinte e a ser a última (a correção fica no histórico); a comparação "sem alteração" continua a ser com a última versão SAP (`_registar_ficheiro`).

### 5.7 Interface (`app/web/correcao.py`, `formulario.html`, `formulario.js`, `style.css`)

**Rotas** (registadas em `criar_app`, com a mesma `config` e a mesma fábrica de sessões):

| Rota | O quê |
|---|---|
| `GET /ficheiros/{id}/formulario` | A página do formulário, ou a página de erro (404 ficheiro inexistente; 409 com o motivo de recusa da F4a-T7/T9) |
| `POST /ficheiros/{id}/formulario` | Corpo `application/x-www-form-urlencoded` (F4a-T11): `versao_base`, `justificacao`, `acao` (`recalcular` ou `gravar`) e um campo `v:<rubrica>:<coluna>` por célula editável. `recalcular` → a página com os valores recalculados; `gravar` → 303 para `/ficheiros/{id}` ou a página com os erros (422/409) e nada gravado |
| `POST /ficheiros/{id}/formulario/calcular` | JSON `{versao_base, valores: {"<rubrica>:<coluna>": "texto"}}` → JSON com as células (valor, valor SAP, difere), os erros por célula e as regras em tempo real |

**Página** (design pelo DKPI: tokens, tipografia e componentes já copiados em `app/web/static/style.css`; a grelha não tem componente no DKPI e desenha-se com os mesmos tokens; nenhum recurso externo):

- Cabeçalho comum ("Envio: simulado", como todas as páginas); título "Formulário DTAS — <nome do ficheiro>", o perfil, a versão de partida (número e origem) e a versão SAP de referência; o layout (`layout` do YAML).
- Aviso fixo (`.aviso`): "Um formulário só se usa numa entrega oficial depois de aprovado pela pessoa (P-38)" enquanto a aprovação não existir (texto estático; o gestor tira-o por plano de correção quando a pessoa aprovar). **2026-11-30:** a pessoa aprovou o DTAS; o aviso passa a depender da chave `aprovacao` de cada formulário (`docs/planos/F4a_lotes2e3_plano.md`, tarefa 0, F4a-T19): sai do DTAS e fica no DDORC e no DFC até à aprovação deles.
- **Grelha** (`<table class="tabela grelha">` dentro de `.tabela-envolve`): colunas "Classificação económica", "Código", "Designação" (fixas à esquerda com `position: sticky`), depois as 11 colunas com o `grupo` numa linha de cabeçalho por cima e o `[id]` e o `titulo` na de baixo; cabeçalho fixo em cima. Números em `td.num` (Manrope tabular, já no `style.css`). Linhas de macro e de agregadora a negrito com `--tinta-forte`; o título "0103" como linha de texto; a "Soma" a negrito, com filete por cima.
- **Célula editável:** `<input class="valor" inputmode="decimal">` alinhado à direita, largura de cerca de 12 carateres, estilo dos campos do DKPI (`input` em `C:\Dev\EDIA\DKPI\static\style.css` l. 369–381; foco por `outline`, nunca `box-shadow`, DESIGN-SYSTEM "Pisos de leitura"). **Célula calculada:** texto em fundo `--superficie-2`.
- **Diferença face ao SAP:** a célula leva a classe `difere`, com fundo terracota-claro (`#FAEDE4`, o da edição manual no DKPI, "Selo de proveniência … terracota-claro para edição manual") e, por baixo do valor, "SAP: 10.00" em `--muted`; nas editáveis, o botão `button.ligeiro` "Repor SAP". Por baixo da grelha, a tabela "Diferenças face ao SAP" (campo, SAP, corrigido) — é o "lado a lado" do §8.5 para todas as células que diferem.
- **Regras em tempo real** (`.cartao`): uma linha por regra com `.selo-estado` (`ok` passou, `erro` erro, `parcial` aviso, `neutro` não verificada) e a descrição do catálogo; as mensagens das ocorrências; o estado previsto da versão.
- **Gravar:** `<textarea name="justificacao" required>` e os botões "Recalcular" (`ligeiro`) e "Gravar nova versão" (primário). Nada se grava sem a justificação.
- **JavaScript (`formulario.js`, só funções do navegador, sem bibliotecas):** em cada `input` (espera de 300 ms) envia o JSON para `…/calcular` e escreve os valores, as classes, os erros e o cartão de regras devolvidos; "Repor SAP" põe no campo o valor do atributo `data-sap` e dispara o recálculo; `beforeunload` avisa se há alterações por gravar. Sem cálculos no JavaScript.
- **Relatório (`relatorio.html`):** botão "Corrigir no formulário" quando o formulário abre para o ficheiro (as condições da F4a-T7); na tabela das versões, a origem `CORRECAO` já aparece; numa versão `CORRECAO`, cartão "Alterações desta versão" (campo, valor anterior, valor novo, tipo, autor, data local, justificação) e, se o estado for `CORRIGIDO`, o texto "Versão gravada; revalidação por fazer" junto do botão "Revalidar".

**Pedidos de outros sítios (E-131; F4a-T13).** As rotas `POST` desta tabela, e as anteriores (`/ler-entrada`, `/ficheiros/{id}/revalidar`), só se aceitam se vierem das páginas da própria aplicação: um middleware único em `criar_app` confere `Sec-Fetch-Site` e, na falta dele, `Origin` contra o `Host`, e recusa com 403 ("Pedido recusado") antes de a rota correr. O `<form>` sem JavaScript e o `fetch` do `formulario.js` não mudam (o navegador põe os cabeçalhos). Regras de desenho que daqui decorrem: nenhuma rota que mude estado aceita `GET`; nenhuma página define `Referrer-Policy: no-referrer` (um navegador sem `Sec-Fetch-Site` mandaria `Origin: null` nos pedidos da própria aplicação); uma rota `POST` nova fica protegida sem código próprio. Pormenor e testes em `docs/planos/E-131_correcao.md`.

### 5.8 P-40: as duas respostas, por dados

| Resposta da pessoa | O que muda | Onde |
|---|---|---|
| [E] e [H] calculados (o PRESSUPOSTO, D-58) | Nada | — |
| [E] editável | Tirar a chave `formula` da coluna `E` | `app/normas/nt2017/formularios.yaml` |
| [H] editável | Tirar a chave `formula` da coluna `H` | idem |

Em todos os casos o código de `app/correcao/` não muda. O teste 12 da 7.3 prova as três formas com definições injetadas (`carregar_formularios_de_bytes`), sem depender do estado do `formularios.yaml`. **Os testes que fixam o comportamento do perfil com [E] e [H] calculadas mudam com a resposta** (corrigido pelo E-124; antes dizia-se, sem verdade, que só mudava o teste 1 da 7.2): levam a marca `p40` (`pytest.ini`; `docs/planos/E-124_correcao.md` 2.4), e uma resposta diferente do pressuposto é uma alteração ao `formularios.yaml` e às expectativas desses testes, escritas à mão por plano de correção. No lote 1a falhavam 16 (6 só com [E] editável, 15 só com [H], 16 com as duas, contados numa cópia; E-124_correcao 2.1); com o teste 12 tornado independente, ficam 15 marcados; o número do lote 1 completo conta-o o validador (10.1) e é esse que o gestor diz à pessoa (10.9). Com [E] ou [H] editáveis, as DTAS-001 e 002 continuam a verificar [F] e [G], que continuam calculadas.

## 6. Lote 0 — P-42 (DAPL-002 passa a aviso no NT2017)

**Decisão da pessoa (2026-11-30, P-42):** a DAPL-002 passa a aviso no perfil NT2017. Leitura do alcance: a regra inteira (PRESSUPOSTO A-41).

**6.1 Catálogo.** Em `app/normas/nt2017/regras.yaml`, registo `DAPL-002`, só estas duas mudanças:

```yaml
  tipo_mensagem: {esquema: fixo, valor: aviso, origem: "decisão da pessoa, P-42, 2026-11-30"}
  notas: "Antes: erro (documento 2026). Os DAPL de 2026 aceites pelo S3CP não trazem DAPL17 nem DAPL18 (D-60)."
```

Nenhum código muda (o tipo vem do catálogo: `tipo_mensagem(regra, ano, periodo)`). A origem diz quem decidiu e quando (restrição 5).

**6.2 Testes novos (e só estes):**

1. `tests/test_catalogo_nt2017.py::test_dapl_002_e_aviso_por_decisao_da_pessoa`: `tipo_mensagem(DAPL-002, 2026, p)` = `aviso` em 001, 011, 012 e 014; a origem contém `P-42` e `2026-11-30`.
2. `tests/test_regras_lote1.py::test_dapl_sem_dapl17_e_dapl18_fica_com_avisos`: `validar` do construtor `dapl(omitir=("DAPL17", "DAPL18"))`, com `Ano` 2026 → estado `COM_AVISOS` (não `COM_ERROS`); duas ocorrências DAPL-002, ambas `aviso`, uma por rubrica; nenhuma ocorrência `erro`. O mesmo DAPL com as 18 rubricas → `VALIDO`.

O teste existente `test_regras_lote1.py` (DAPL-002 "falha" sem a última rubrica) continua a passar ("falha" = `erro` ou `aviso`).

**6.3 Reais.** O criador corre `& .\.venv\Scripts\python.exe scripts\validar_reais.py --registo`, que acrescenta as 9 combinações (DAPL, `DAPL-002`, `aviso`) com `por analisar` e lista como "deixaram de ocorrer" as 9 (DAPL, `DAPL-002`, `erro`). O criador relata as duas listas e o resumo sem valores. **O gestor**, que é quem muda o estado da análise (F2_plano, secção 8), marca as 9 linhas `erro` como `desaparecida`, com a nota "DAPL-002 passou a aviso por decisão da pessoa (P-42, 2026-11-30)", e as 9 linhas `aviso` com o estado `decidido pela pessoa: aviso (P-42, 2026-11-30)`. Depois o `tests/test_reais_fase2.py` tem de passar sem mudanças.

**6.4 Verificação.** `pytest` completo, 0 saltados com os reais presentes. Resumo esperado nos 99 reais: `VALIDO 66, COM_AVISOS 31, COM_ERROS 2` (antes: 66, 22, 11; só os 9 DAPL mudam de estado; os 2 `COM_ERROS` são as AI-003, P-48). Qualquer outro resultado é condição de paragem (S7). O gestor atualiza o resumo no `CLAUDE.md` ("Estado") e a armadilha "DAPL (Fase 2)".

**6.5 O servidor da pessoa.** O catálogo está em memória no servidor a correr: a mudança só vale depois de a pessoa o reiniciar; os DAPL já recebidos nessa base continuam `COM_ERROS` até a pessoa carregar em "Revalidar com o catálogo atual" em cada um (uma nova leitura da `entrada` não os revalida, porque o conteúdo não mudou). O gestor di-lo à pessoa; o criador não reinicia nada.

## 7. Lote 1 — T4.1 (mecanismo comum) e T4.2 NT2017 (DTAS)

Comandos na raiz do projeto. Cada tarefa termina com a sua verificação. Os testes sintéticos usam `tests/construtores.py` (`dtas(…)`, com `registos`, `agregadoras` e `macros`) e valores inventados (`10.00`, `5.00`); **os valores esperados escrevem-se à mão no teste**, nunca calculados com o código em teste (F2_plano 6.6).

### 7.1 Perfil e ficheiro de dados

- `Perfil.formularios: str | None = None`; `"formularios.yaml"` no NT2017.
- `app/normas/nt2017/formularios.yaml` como na 5.2.
- **Teste existente que muda:** `tests/test_xsd_trabalho.py`, l. 225: `esperado = {n for n in (perfil.catalogo, perfil.formularios) if n}`; e `test_i_gerar_nao_toca_no_catalogo` passa a pôr também um `formularios.yaml` em cada pasta de perfil e a conferir que o gerador não lhe toca. O `scripts/gerar_xsd_trabalho.py` não muda.

### 7.2 Definição (`tests/test_correcao_definicao.py`)

1. O `formularios.yaml` do NT2017 carrega; DTAS: 11 colunas pela ordem `A, B, 1, 2, 3, 4, D, E, F, G, H`; editáveis `A, B, 1, 2, 3, 4, D`; calculadas `E, F, G, H`, com as fórmulas da 5.2 (escritas no teste); 29 linhas com a composição 2/5/11/9/1/1 da 5.2 e os códigos pela ordem escrita no teste; 20 linhas com rubrica. Marca `p40` (5.8).
2. Cada `registo` e `resumo` das colunas e cada `caminho`/`chave` dos blocos existe no XSD de trabalho do DTAS do perfil, no tipo complexo certo; e cada filho decimal (`DecimalS3CP`) de `Registo`, `ResumoRubricaAgregadora` e `ResumoMacroRubrica` está numa coluna (nenhum campo de valor fica fora do formulário).
3. As regras em tempo real e cruzadas cumprem a 5.3 (catálogo do perfil).
4. O carregador recusa (parametrizado, como `test_catalogo_nt2017.py`): chave desconhecida; coluna repetida; fórmula mal escrita; fórmula com id inexistente; fórmula que usa uma coluna calculada que vem depois; linha com duas formas; rubrica em falta e rubrica repetida nas linhas; linha `agregadora` + `rubrica` cuja agregadora tem mais de um elemento; tabela fora do perfil; regra inexistente ou de outro tipo.
5. `carregar_formularios(PERFIS["NT2026"])` é `None`.
6. Nenhum ficheiro de `app/correcao/` contém `NT2017`, `NT2026`, `2026` ou `2027` (procura no texto, como o teste da T1.5).

### 7.3 Grelha (`tests/test_correcao_grelha.py`)

7. DTAS sintético coerente: `ler` e `recalcular` sem edições → nenhuma diferença.
8. [A] de `DTAS111` de `0.00` para `10.00` → [F] e [H] dessa linha, [A], [F] e [H] de `DTAS11` e de `DTAS1` e a "Soma" passam a `10.00`; [B], [E], [G] e o resto não mudam (valores à mão).
8a. **(E-125)** Cada elemento das fórmulas da tabela entra com o seu sinal: o [A] das 20 rubricas em potências de 2 distintas (1.00 a 524288.00, pela ordem da tabela) → o [A] das 14 agregadoras, das 2 macros e da "Soma" com os valores escritos à mão (`docs/planos/E-124_correcao.md` 3.2). Só a coluna [A]: sem marca `p40`.
9. [2] = `5.00` e [D] = `2.00` em `DTAS151` → [E] = `3.00`, [F] = `5.00`, [H] = `5.00` nessa linha e em `DTAS15` (linha partilhada: agregadora igual à rubrica) e `DTAS1`.
10. Um valor negativo que o XSD aceita (`-1.00`) é aceite e propaga-se; nenhum sinal se troca.
11. Entrada (F4a-T8): `"1234,56"` e `" 1234.56 "` → `1234.56`; `"-3.5"` → `-3.50`; `"1.234"`, `"1,234"`, `"1e3"`, `"abc"`, `""`, `"1 000"` → erro com a célula.
12. **P-40 por dados (5.8; corrigido pelo E-124):** com definições injetadas a partir do ficheiro do perfil, com as fórmulas de `E` e `H` **fixadas pelo teste** (postas ou tiradas, sem assumir o estado do YAML), nas três formas da 5.8 ([E] editável; [H] editável; as duas): as colunas editáveis e calculadas de cada forma; um [E] = `7.00` e/ou um [H] = `99.00` introduzidos ficam (não se recalculam) e propagam-se às agregadoras, à macro e à "Soma"; a coluna que fica calculada dá `0.00`; [F] e [G] continuam calculadas; o XML gerado passa as DTAS-001 e 002. Com a definição do pressuposto (as duas fórmulas escritas no teste), um valor enviado para [E] é recusado (F4a-T2). Sem marca `p40`: passa com qualquer estado do YAML (`docs/planos/E-124_correcao.md` 2.4).
13. `EstruturaIncompativel` (F4a-T9): DTAS sem o registo `DTAS251`; sem o resumo de `DTAS25`; com `DTAS111` repetido → a mensagem nomeia cada caso.

### 7.4 XML (`tests/test_correcao_xml.py`)

14. Com a alteração do teste 8, **sobre uma partida com alguns valores escritos numa forma que o XSD aceita mas não é a canónica** (`"  0.00"`, `"00.00"`, `"-0.00"`, `"0.00 "`, `" 0.00"`, `"000.00"`; E-126, `docs/planos/E-124_correcao.md` 4.2): o XML gerado difere do de partida só nos elementos das células que mudaram (comparação elemento a elemento das duas árvores, texto a texto), com o texto `"10.00"`; os textos não canónicos das células que não mudam ficam como estavam; o `Cabecalho` é igual, incluindo `Data`; começa pelo prefixo da partida (`<?xml version="1.0" encoding="utf-8"?><DTAS>`, o do construtor), sem BOM.
15. Passa no XSD de trabalho do NT2017 (`validar_xsd`) e no `validar` completo sem erros; tem os quatro intervalos antigos em cada registo e resumo; os nomes de elementos são todos do XSD de 2017 (nenhum `Passivo`, `TotalPassivo` nem intervalo de 2026, conferido contra a lista de elementos do XSD de trabalho do NT2026 que não existem no de 2017).
16. Partida na assinatura B (L6 2.1.3: `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`, CRLF, tabulações, `xmlns:xsi` na raiz) e partida numa linha: as duas geram XML válido e mantêm os espaços entre elementos; na B, a saída mantém a declaração e a raiz byte a byte, o mesmo número de CRLF e nenhum LF sozinho (E-129).
16a. **(E-129)** Formas A1, A2 e B: `gerar` sem mudanças devolve exatamente os bytes de partida; com a edição do teste 8, a saída é diferente da partida e `gerar` de volta aos valores de partida devolve os bytes de partida. Sem marca `p40`.
16b. **(E-129)** Partida com fins de linha mistos: `gerar` levanta `FormaNaoReproduzivel`.

### 7.5 Gravação (`tests/test_correcao_gravacao.py`)

Todos com `config_temporaria(tmp_path)` e `nova_base(config)` do `tests/conftest.py`; o DTAS sintético entra por `ler_entrada` a partir de uma `entrada` temporária.

17. Justificação vazia e só com espaços → recusada; nada muda (número de versões, linhas `alteracao`, auditoria, estado, ficheiros do arquivo, `entrada`).
18. Sem diferenças face à partida → recusada; nada muda.
19. Partida desatualizada (outra versão criada depois de abrir) → 409; nada muda.
19a. **(E-128)** Outro processo cria a versão seguinte entre a primeira verificação e a segunda (simulado no teste) → 409; nada muda, **incluindo o arquivo** (nenhum ficheiro novo).
19c. **(E-180, E-189; acrescentado em 2026-12-05, `docs/planos/E-180_E-189_correcao.md`)** Falhas do arquivo que não são «não confere» → 409 com a mensagem de cada ramo de `gravar`. Um `replace` que falha dá «Não foi possível gravar no arquivo. Nada foi gravado.» e nada muda. Um destino que já existe com outro conteúdo dá «… não é sobrescrito: <destino> Nada foi gravado.» e não se sobrescreve. Uma releitura que levanta `OSError` dá a mesma mensagem do `replace` que falha, sem remoção, e o destino fica no arquivo (E178-T1, assumida).
20. Valor inválido ou enviado para célula não editável → recusada; nada muda.
21. XML gerado com erro de XSD (um valor com 19 dígitos) → recusada; nada muda.
22. **Gravar válido** (alteração do teste 8): versão 2, origem `CORRECAO`, nome oficial igual ao da versão 1, `sha256` = SHA-256 dos bytes no arquivo, caminho `<ano>/<período>/<sha256>/<nome>`; 9 linhas `alteracao` (1 `editado`: o [A] do registo; 8 `calculado`: [F] e [H] do registo, [A], [F] e [H] da agregadora e da macro), cada uma com campo, valor anterior, valor novo, autor, data em UTC e a justificação; auditoria `correcao` e `revalidacao`; estado final `VALIDO`; o original SAP no arquivo com o mesmo SHA-256 de antes; a `entrada` igual (`impressoes`).
22a. **(E-129)** DTAS sintético na assinatura B: a versão `CORRECAO` gravada mantém a declaração e a raiz da partida byte a byte, o mesmo número de CRLF e nenhum LF sozinho. Sem marca `p40`.
22b. **(E-129)** DTAS com fins de linha mistos (passa no XSD): o formulário não abre (409, "byte a byte" no motivo), não grava, nada muda.
23. **Reversão:** a partir da versão 2, repor em `DTAS111` [A] o valor do SAP e gravar → versão 3 com a alteração `revertido` (anterior `10.00`, novo `0.00`) e as 8 `calculado`; como tudo volta aos valores do SAP, a versão 3 tem o SHA-256 e o caminho do original SAP (F4a-T5).
24. **Revalidação que falha** (o `validar` usado pela revalidação substituído por um que levanta exceção, com `monkeypatch`): a versão fica gravada, o estado é `CORRIGIDO`, a auditoria `correcao` existe e a `revalidacao` não; depois, `revalidar` (já sem a substituição) dá o estado da validação.
25. Estados: o formulário recusa abrir e gravar (409, nada muda) em `CORRIGIDO` e em cada estado posterior à validação (`PRONTO`, `ENVIADO`, …); abre nos quatro estados de `ESTADOS_DE_VALIDACAO`. Um ficheiro com erro de nível 1 ou 2 na última versão → recusa. Um DTAS com `Ano` 2027 (perfil sem formulário) e um BA → recusa, com a mensagem.

### 7.6 Revalidação em `CORRIGIDO`

26. `revalidar` aceita `CORRIGIDO` e continua a recusar `CONVERTIDO`, `PRONTO`, `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO`, `VALIDADO_PARA_TDC`.

**Testes existentes que mudam por isto (e só estes, secção 7.9):** `tests/test_web.py::ESTADOS_DEPOIS_DA_VALIDACAO` perde `CORRIGIDO`; `test_revalidar_aceita_os_estados_da_validacao` ganha `CORRIGIDO` na parametrização.

**Verificação do lote 1a:** `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_definicao.py tests\test_correcao_grelha.py tests\test_correcao_xml.py tests\test_correcao_gravacao.py tests\test_xsd_trabalho.py tests\test_web.py` e o `pytest` completo.

### 7.7 Interface (`tests/test_web_formulario.py`)

27. `GET /ficheiros/{id}/formulario` de um DTAS sintético: 200; as 29 linhas pela ordem da 5.2 (códigos procurados no HTML pela ordem); as designações da tabela; 140 campos `v:<rubrica>:<coluna>` (20 × 7); nenhum campo para [E], [F], [G], [H] nem para linhas de agregadora ou macro; "Envio: simulado"; o aviso P-38.
28. `POST …/formulario/calcular` com o [A] de `DTAS111` a `10.00`: o JSON traz [F] e [H] da linha, de `DTAS11`, de `DTAS1` e a "Soma" a `"10.00"`, essas células com `difere` e o SAP `"0.00"`; DTAS-001, 002 e 005 `passou`; DTAS-003 e 004 "não verificada pela aplicação" com o motivo do catálogo.
29. `POST …/formulario` com `acao=recalcular` (sem JavaScript): a página com os mesmos valores, as células com a classe `difere` e "SAP: 0.00", e a tabela "Diferenças face ao SAP".
30. `POST …/formulario` com `acao=gravar` e justificação → 303 para `/ficheiros/{id}`; o relatório mostra a versão 2 `CORRECAO`, o estado, e o cartão "Alterações desta versão" com as 9 linhas.
31. "Corrigir no formulário" aparece no relatório de um DTAS do NT2017 `VALIDO` e não aparece num BA, num DTAS de 2027 nem num DTAS em `CORRIGIDO`.
32. `tests/test_web.py::test_sem_ligacoes_externas_e_fontes_presentes` passa a ler também `static/*.js` (teste existente que muda, 7.9); nenhum `http://` nem `https://` em `formulario.html`, `formulario.js` e `style.css`.

**Pedidos de outros sítios (E-131; `tests/test_web_origem.py`; pormenor, tabela de casos e corpos em `docs/planos/E-131_correcao.md` 1.6):**

35. A regra da F4a-T13 sozinha (`app/web/origem.py`, `motivo_de_recusa`), parametrizada: métodos seguros aceites mesmo de fora; `Sec-Fetch-Site` `cross-site`, `same-site` ou outro valor recusados, `same-origin` e `none` aceites (sem distinguir maiúsculas); sem `Sec-Fetch-Site`, `Origin` estranho, `null`, noutra porta, noutro esquema, com o anfitrião como prefixo, ou sem `Host` recusados, `Origin` igual a `http://testserver` aceite; sem nenhum dos dois aceite; `PUT`, `PATCH`, `DELETE` de fora recusados.
36. Recusa e nada muda: o pedido do validador (`POST …/formulario`, `acao=gravar`, `Origin` estranho, `cross-site`) → 403 "Pedido recusado" com "Envio: simulado" e nenhuma versão, alteração ou auditoria nova; o mesmo em `/ler-entrada` (nada lido), `/ficheiros/{id}/revalidar` e `…/formulario/calcular` (JSON como `text/plain`); os `GET` de fora continuam a dar 200.
37. O caminho legítimo continua: `gravar` com `Origin: http://testserver` e `Sec-Fetch-Site: same-origin` → 303 e versão `CORRECAO`; `calcular` com os mesmos cabeçalhos → 200; `/ler-entrada` com só `Origin` igual, ou com `Sec-Fetch-Site: none` → 303.
38. Percurso de todas as rotas `POST` de `app.routes` com cabeçalhos de fora → 403 em todas, nada muda, `percorridas >= 4`; um parâmetro de caminho sem valor de teste → `pytest.fail`.

### 7.8 Com os DTAS reais (`tests/test_correcao_reais.py`; saltado sem `tests/fixtures_reais/`)

33. **Fidelidade (substitui, no DTAS, a exclusão da T4.1; C-F4a-1):** para cada um dos 10 DTAS de `tests/fixtures_reais/2026_plana/` (9 de 2026, 1 de 2025), só com as funções de `app/correcao/` sobre os bytes (sem base): `ler` não levanta `EstruturaIncompativel`, `recalcular` com os editáveis do próprio ficheiro dá zero diferenças face ao que o ficheiro traz, e `gerar` sem mudanças devolve os bytes do ficheiro (E-129).
34. **Ponta a ponta (PLANO T4.2):** um DTAS real de 2026, copiado para uma `entrada` temporária → `ler_entrada` com `config_temporaria` → `GET` do formulário → [A] de `DTAS111` = valor lido do ficheiro + `1.00` (calculado no teste a partir do ficheiro; nenhum valor real escrito no teste) → `calcular`: [F] e [H] da linha, [A], [F] e [H] de `DTAS11` e de `DTAS1` e a "Soma" sobem `1.00` → `gravar` com justificação → versão `CORRECAO` que passa no XSD de trabalho do NT2017, com DTAS-001, 002 e 005 `passou`, 9 linhas de alteração, os quatro intervalos antigos presentes e nenhum elemento de 2026 (por conjuntos, como no teste 15: os nomes dos elementos do XML gravado contidos nos `xs:element` do XSD de trabalho do DTAS do NT2017 e sem nenhum dos que só estão no do NT2026, que são 10; nunca por palavras escritas à mão: E-132); com os mesmos bytes do ficheiro real antes da etiqueta de abertura da raiz, o mesmo número de CRLF e nenhum LF sozinho, e `gerar` de volta aos valores do ficheiro devolve os bytes do ficheiro real (E-129; tudo comparado no teste a partir do próprio ficheiro); o original arquivado com o SHA-256 do ficheiro real; a cópia na `entrada` temporária e o ficheiro em `tests/fixtures_reais/` iguais a antes.

**Verificação do lote 1:** `pytest` completo, 0 saltados com os reais presentes; `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_reais.py -v` mostra os 2 testes a correr.

### 7.9 Testes existentes que mudam (e só estes)

| Teste | Muda para |
|---|---|
| `tests/test_xsd_trabalho.py` (l. 225 e `test_i_gerar_nao_toca_no_catalogo`) | aceitar `perfil.formularios` na pasta do perfil; o gerador não lhe toca (7.1) |
| `tests/test_web.py::ESTADOS_DEPOIS_DA_VALIDACAO` | sem `CORRIGIDO` (7.6) |
| `tests/test_web.py::test_revalidar_aceita_os_estados_da_validacao` | com `CORRIGIDO` (7.6) |
| `tests/test_web.py::test_sem_ligacoes_externas_e_fontes_presentes` | também `static/*.js` (7.7) |
| Testes do lote 1a listados na secção 8 do `docs/planos/E-124_correcao.md` | correções E-124 a E-129 (marca `p40`, teste 12, testes 14 e 16, `gerar` com bytes, asserção do arquivo no teste 22) |
| `tests/test_web.py::test_todas_as_rotas_get_tem_simulado_e_nada_externo` | **(E-130)** a rota `GET /ficheiros/{ficheiro_id}/formulario` só dá 200 para um DTAS que o formulário abra (5.7; 7.5 teste 25): o teste acrescenta, só para si, um DTAS sintético válido (período 002) e dá o id dele a essa rota numa lista explícita `valores_por_rota`; as outras rotas continuam com o id do BA e com as mesmas quatro asserções; a lista só pode ter rotas que existem; `percorridas >= 4`. Sem marca `p40`. Pormenor e verificação em `docs/planos/E-130_correcao.md` |
| `tests/test_correcao_reais.py::test_ponta_a_ponta_com_um_dtas_real_de_2026` (teste 34 do lote) | **(E-132)** "nenhum elemento de 2026" por conjuntos de nomes tirados dos dois XSD de trabalho (como o teste 15), em vez de procurar `Passivo` e `Maior90`. Pormenor e verificação em `docs/planos/E-131_correcao.md`, secção 2 |

Qualquer outro teste existente que falhe é condição de paragem S1. **A correção do E-131 não muda nenhum teste existente** (o `TestClient` não manda `Origin` nem `Sec-Fetch-Site`; protótipo em `docs/planos/E-131_correcao.md` 1.9): um teste existente que falhe por causa dela é S1.

**Regra para rotas GET novas (E-130):** o teste de percurso dá a cada rota GET o id do BA e exige 200. Um plano que crie uma rota GET que não sirva qualquer ficheiro diz, na sua lista de testes que mudam, que ficheiro sintético a rota recebe em `valores_por_rota`; nunca a exclui do percurso.

**Regra para rotas POST novas (E-131):** uma rota `POST` nova fica protegida pelo middleware da F4a-T13 sem código próprio e entra sozinha no teste 38 (percurso das rotas `POST` com cabeçalhos de fora → 403). Um plano que crie uma rota `POST` com um parâmetro de caminho novo diz que valor ela recebe nesse teste; nunca a exclui do percurso nem lhe põe uma exceção à F4a-T13.

## 8. Lotes seguintes (descritos; não se executam sem nova indicação da pessoa)

> **Substituída (2026-11-30)** por `docs/planos/F4a_lotes2e3_plano.md`, depois da resposta da pessoa (só os campos do ano anterior no DDORC e no DFC: D-71, A-42, A-43). O texto seguinte fica como registo; onde diverge, manda o plano novo (por exemplo, o `Total` deixa de ser editável e as agregadoras `DFCX06`, `DFCX11` e `DFCX12` deixam de o ser).

**Lote 2 — T4.3 NT2017 (DDORC).** Dados do perfil: o formulário `DDORC` no mesmo `formularios.yaml` (tabela `NT2017n1_RubricasDDORC_2019.xml`; duas metades, recebimentos e pagamentos; 7 colunas RP, RG, UE, EMPR, FUNDOS ALHEIOS, TOTAL, n-1; `Total` editável, sem fórmula, PRESSUPOSTO P-40, ponto 1; rubrica-mãe não derivada, P-15; regras em tempo real DDORC-003 a 010 e 012; cruzadas DDORC-001, 002, 011, DFC-001, 002). O mecanismo terá de aceitar um resumo só de agregadoras (`macros: null`) e agregadoras que usam outras agregadoras na fórmula (`RA06 = RA04 + RA05 + RI01`, L5 B.3), com a ordem de cálculo pela dependência. Testes: os da T4.3 (teste "outubro", P-14) e a fidelidade nos DDORC com a assinatura "SAP" (T4.1). Antes de começar, o planeador confere as fórmulas e a ordem das linhas com a tabela e escreve o plano do lote. Alvo, se a pessoa mandar avançar a 10/12: quarta 23/12.

**Lote 3 — T4.4 NT2017 (DFC) e paragem de E6a.** Dois blocos de registos (`Registos` e `RegistosConciliacao`), `DFC31` e `DFC34` em duas posições (A-35), agregadoras com e sem fórmula, DFC42 e DFC43; regra em tempo real DFC-004. Antes, resposta ou aceitação da P-11 (sinais). Alvo: segunda 28/12, com a paragem de E6a (critério: DDORC de outubro, P-14, e "tudo auditado").

## 9. Testes: isolamento da base e das pastas

- **O que já existe:** `tests/conftest.py::config_temporaria(base)` cria uma `Config` com `entrada`, `validados`, `arquivo` e a base (`base\bd\snc_ap.sqlite3`) dentro de uma pasta temporária do `pytest`, anfitrião `127.0.0.1` e leitura periódica desligada; `nova_base(config)` cria essa base; os testes web usam `criar_app(config_temporaria(tmp_path))`; os testes da configuração chamam `carregar_config` com um ambiente explícito e `raiz=tmp_path`; a fixture `leitura_plana` lê os reais de `tests/fixtures_reais/2026_plana/` (só leitura) para base e arquivo temporários.
- **Regras para os testes novos:** nunca `carregar_config()` sem ambiente explícito nem `criar_app()` sem `config`; nunca um caminho com `LOCALAPPDATA`, `<raiz>\entrada`, `<raiz>\validados` ou `<raiz>\arquivo`; os reais copiam-se para `tmp_path` antes de entrarem numa `entrada`; nenhum pedido ao servidor da pessoa (`TestClient` só).
- **Protótipo do planeador (2026-11-30, só leitura, `lxml` e `Decimal`, sobre os 10 DTAS de `tests/fixtures_reais/2026_plana/`; script no scratchpad, fora do projeto):** nos 10, os registos têm as 20 rubricas da tabela pela ordem da tabela e IDs 1 a 20; os resumos têm as 14 agregadoras e as 2 macros pela ordem da tabela; as etiquetas `RubricaAgregadora`/`MacroRubrica` coincidem com as fórmulas da tabela; nos registos e nos resumos, [F] = [A] + [1] + [2] + [3] + [4], [G] = [B], [H] = [F] + [G] e [E] = [2] + [3] + [4] − [D] em todas as linhas; cada agregadora e cada macro é a soma pela fórmula da tabela em todas as colunas; todos os valores com ponto e 2 casas, sem espaços nem negativos. **Consequência:** abrir qualquer dos 10 no formulário não mostra diferenças (teste 33). Como [2], [3], [4] e [D] valem zero nos reais (D-58), o [E] não distingue as leituras da P-40.

## 10. O que o validador verifica

1. Todos os testes listados existem e passam; com `tests/fixtures_reais/` presente, 0 saltados; sem ela, os de reais saltados com motivo. Só os testes da 7.9 mudaram (comparação com o estado anterior), mais os da secção 8 do `docs/planos/E-124_correcao.md`. **Marca `p40` (E-124):** numa cópia, com o `formularios.yaml` sem `formula` em [E], em [H] e nas duas, `pytest -m "not p40"` passa nas três variantes e cada teste marcado falha em pelo menos uma; o número de marcados (`pytest -m p40 --collect-only -q`) vai para o gestor (ponto 9).
2. **Isolamento:** antes e depois do `pytest` completo, a lista de SHA-256 de `<raiz>\entrada` é igual; `<raiz>\validados` e `<raiz>\arquivo` não ganharam ficheiros; procura nos testes novos de `carregar_config(`, `criar_app()`, `LOCALAPPDATA` e dos nomes das pastas de trabalho do projeto, sem ocorrências fora das regras da secção 9. O validador também não abre a base da pessoa nem faz pedidos a `127.0.0.1:8000`.
3. **Lote 0:** a mudança no `regras.yaml` é só a da 6.1; nenhum `if` sobre DAPL-002 no código (procura); o resumo dos 99 reais é o da 6.4; o registo de análise tem as 18 linhas da 6.3 com os estados certos.
4. **Dados do perfil:** o `formularios.yaml` confere com a 5.2 e com as fontes da 5.2 (tabela, XSD de trabalho, L3 2.5); as fórmulas são as do layout; a P-40 está marcada no ficheiro.
5. **Mecanismo:** `app/correcao/` sem `NT2017`, `NT2026`, `2026`, `2027` e sem `if` sobre o perfil, o ano ou o tipo de ficheiro (leitura do código); sem `float` (procura); a geração do XML só muda os textos das células que mudam e mantém tudo o resto byte a byte, sem escrever declaração (testes 14, 16, 16a, 22a e leitura; F4a-T4 corrigida pelo E-129); a gravação cumpre a 5.6 pela ordem dada, dentro do bloqueio, com a releitura da última versão antes de `arquivar` (E-128); a revalidação usa a função da F2-T8.
6. **Mutações** (numa cópia fora do repositório, uma de cada vez, cada uma tem de fazer falhar pelo menos um teste): trocar o sinal de um elemento na agregação, **cada um dos que não são os primeiros** (`DTAS112`, `DTAS122`, `DTAS132`, `DTAS133`, `DTAS172`, `DTAS222`; `DTAS12` a `DTAS19` em `DTAS1`; `DTAS22` a `DTAS25` em `DTAS2`), sem os reais (teste 8a; E-125); reescrever o texto de todas as células (teste 14; E-126); escrever a declaração fixa, não repor os CRLF, não verificar a reprodução, abrir uma partida que não se reproduz (testes 16, 16a, 16b, 22b; E-129); `arquivar` antes da releitura da última versão (teste 19a; E-128); ignorar a fórmula de [H]; aceitar um valor enviado para uma célula calculada; gravar sem justificação; escrever o valor com 3 casas; não registar as alterações `calculado`; gravar fora do bloqueio (por inspeção, se não houver teste que o apanhe: relatar); revalidar a versão de partida em vez da nova; aceitar `PRONTO` na guarda do formulário.
7. **Restrições:** o original SAP e a `entrada` intocados (testes 22, 23, 34); valores em `Decimal`; nenhum valor real em ficheiros versionáveis com o alcance da regra 9 da secção 0 (procura dos valores da P-27 em `app/`, `tests/` fora dos reais, `scripts/`, `docs/DECISOES.md`, `CLAUDE.md` e nos planos de `docs/planos/` que têm a declaração "Este ficheiro entra no git: não contém valores dos ficheiros reais"; os outros documentos de `docs/` seguem a P-27 (b) e não entram nesta procura: E-133); `requirements.txt` sem mudanças.
8. **Interface:** "simulado" em todas as páginas novas; sem recursos externos (a página do formulário, com 200, está no teste de percurso das rotas GET: 7.9, E-130); estilos com os tokens do `style.css` (sem cores novas além das citadas na 5.7); o JavaScript só chama `…/calcular` e escreve o que recebe (leitura). **Pedidos de outros sítios (E-131):** a verificação e as mutações de `docs/planos/E-131_correcao.md` 1.10; o `csrf.py` do validador dá 403 e não grava.
9. **Limites a dizer à pessoa na paragem** (o validador confirma que são verdade): o JavaScript não é executado pelos testes (o recálculo em tempo real no navegador confirma-se quando a pessoa o experimentar; o caminho sem JavaScript está testado); o formulário não abre ficheiros com erros de estrutura nem com linhas em falta (corrigem-se no SAP), nem ficheiros cuja forma não reproduz byte a byte (nos reais, nenhum); a versão de correção é o ficheiro de partida com os valores corrigidos e mais nada, byte a byte (declaração e fins de linha incluídos: E-129); [E] e [H] seguem o pressuposto da P-40, e uma resposta diferente muda o `formularios.yaml` e as expectativas dos N testes marcados `p40` (N contado no ponto 1), sem mudar o código, em cerca de um dia de semana (estimativa sem medição; E-124); as regras cruzadas (DTAS-003, que rejeitou o DTAS real de 005, e DTAS-004) não são verificadas; a hierarquia mostrada segue a tabela (D-69); a `Data` do cabeçalho não muda (A-39); **os pedidos que mudam estado só se aceitam vindos das páginas da aplicação** (F4a-T13, E-131): no uso normal nada muda, mas deixa de funcionar qualquer página de fora, ficheiro HTML aberto do disco ou bookmarklet corrido noutra página que faça um `POST` para a aplicação (perguntar à pessoa se usa algum); os scripts locais sem esses cabeçalhos continuam a funcionar; a proteção depende do navegador (Edge, Chrome e Firefox atuais) e não foi experimentada num navegador real; **o servidor que a pessoa tem aberto só fica protegido depois de ela o reiniciar** com o código corrigido; a religação de DNS fica por tratar antes do envio real (E-131_correcao 1.11).
10. `git status` sem nada de `tests/fixtures_reais/`; nenhum commit; `F4a-T1` a `F4a-T13` em `docs/DECISOES.md` (a F4a-T13 acrescentada pelo E-131).

## 11. Condições de paragem

| # | Quando | O que o criador faz |
|---|---|---|
| S1 | Um teste existente que não está na 7.9 falha | Para; relata o teste e a mensagem; não o altera |
| S2 | Um nome de elemento, bloco, tabela ou código da 5.2 não existe no XSD de trabalho, na tabela ou no catálogo | Para; é erro do plano |
| S3 | Algum dos 10 DTAS reais dá diferenças ao abrir (teste 33) ou não abre | Para; relata ficheiro e células (sem valores); não ajusta fórmulas |
| S4 | Algo exigiria parar, reiniciar ou usar o servidor, a base ou as pastas da pessoa | Para e relata |
| S5 | Algo exigiria uma dependência nova | Para e relata (a F4a-T11 evita o `python-multipart`) |
| S6 | O XML gerado a partir de um DTAS real falha no XSD | Para; relata o erro (sem valores) |
| S7 | No lote 0, outro real além dos 9 DAPL muda de estado, ou o resumo não é o da 6.4 | Para e relata |
| S8 | Cumprir este plano exigiria um `if` sobre o perfil, o ano ou o tipo em `app/correcao/` | Para; é erro do desenho |
| S9 | Uma regra do plano parece pedir uma leitura da norma que não está fixada aqui | Não escolhe: para e relata ao gestor |

## 12. Git, `CLAUDE.md` e `DECISOES.md`

- Sem commits. Em cada ponto de entrega: `git status --porcelain --untracked-files=all`; nada de `tests/fixtures_reais/`.
- `CLAUDE.md`, secção "Comandos" (pelo criador): no "Servidor", acrescentar "no relatório de um DTAS do perfil NT2017, «Corrigir no formulário» abre o formulário de correção (grava uma versão `CORRECAO`, com justificação, que é revalidada)". O "Estado" e as "Armadilhas" atualiza-os o gestor (6.4 e fim do lote 1), não o criador.
- `docs/DECISOES.md`: secção nova "Decisões do plano da Fase 4, parte NT2017 (F4a-T; `docs/planos/F4a_plano.md` secção 4.2)" com F4a-T1 a F4a-T12 e, pelo E-131, a F4a-T13 (na mesma secção, a seguir à F4a-T12), "assumida, à espera de aprovação"; e "Decisões de implementação que o plano deixou em aberto (Fase 4, lote 1)" a partir da I-55, com o porquê.

## 13. O que se integrou no PLANO e no DUVIDAS (2026-11-30)

**Respostas da pessoa (2026-11-30), registadas:** P-42 (DAPL-002 passa a aviso no NT2017; D-60 respondida); P-39, ponto 4, (4.1)(a) e (4.2)(b) (E6a a partir de 01/12; formulário DTAS utilizável para 011); a ordem de arrancar a E6a vale como aprovação da E2 para avançar, com os pendentes da secção 1. A P-40 passa a urgente. Em `docs/DUVIDAS.md`: cabeça, Resumo, D-58, D-60, secção nova M (D-69, D-70), nota "Urgentes", tabela de perguntas, P-39, P-40, P-42, pressupostos A-39 a A-41. Em `docs/PLANO.md`: cabeça, 5.1 (cabeça, tabela das etapas, "Se o tempo não chegar", "Conflito de capacidade", pontos 3 a 5, prioridade 1, "Por prazo", "O que isto implica", ponto 2), Fase 2 ("Perguntas"), Fase 4 e secção 8.

**Dúvidas, pressupostos e perguntas novos (números definitivos):**

| # | O quê |
|---|---|
| D-69 | DTAS do NT2017: a indentação do layout põe a "0103 Segurança Social das quais:" debaixo de "Despesas com Pessoal", mas na tabela `DTAS11` = `DTAS111 + DTAS112` e a "0103" não tem código. PRESSUPOSTO A-40: o formulário segue a tabela; o título "0103" não tem valores. O XML não muda com nenhuma leitura |
| D-70 | `Cabecalho/Data` na versão de correção: manter a da extração do SAP, ou pôr a data da correção? A VG-011 diz que conta "a data e hora mais recente" sem dizer se é a do cabeçalho. Os DTAS editados à mão em 2026, aceites, mantiveram a `Data` da extração (L6 2.2). PRESSUPOSTO A-39: mantém-se |
| A-39 | O cabeçalho da versão de correção é o da versão de partida, sem alteração (incluindo `Data`) |
| A-40 | Linhas do DTAS pela hierarquia da tabela (D-69) |
| A-41 | A resposta à P-42 muda o tipo da regra DAPL-002 inteira (qualquer rubrica em falta dá aviso no NT2017), e não só a falta de `DAPL17` e `DAPL18` |

Nenhuma pergunta nova: as três são pressupostos para aceitação, porque o XML (D-69) e o resultado das validações (D-70, A-41 nos reais) não mudam com a outra leitura; se a pessoa recusar algum, passa a pergunta.

**Correções ao PLANO (aplicadas):**

| # | Onde | O quê |
|---|---|---|
| C-F4a-1 | Fase 4, T4.1 (verificação, teste de fidelidade) | Os DTAS deixam de ficar de fora: o protótipo da secção 9 mostra que os 10 recalculam sem diferenças, apesar da assinatura "editado". A fidelidade dos DDORC e dos DFC fica para os lotes 2 e 3, com os seus dados |
| C-F4a-2 | Fase 4, "Revalidação a pedido (E-100)" | Decidido pela F4a-T7 |
| C-F4a-3 | Fase 4, "Dados do perfil" | A forma está fixada: `app/normas/<perfil>/formularios.yaml` (F4a-T1) |
| C-F4a-4 | 5.1 e Fase 4 | Respostas da pessoa de 2026-11-30 (secção 13, acima) |

## 14. Divergências entre as fontes e o MEGA_PROMPT ou o PLANO

1. **Layout 5 de 2017 contra a tabela `RubricasDTAS`** (D-69): a hierarquia que a indentação do layout sugere não é a das fórmulas da tabela. É divergência entre duas fontes do NT 1/2017, não com o MEGA_PROMPT; fica no `docs/DUVIDAS.md`, não na secção 3 do PLANO.
2. **PLANO T4.1** dava os DTAS como impróprios para o teste de fidelidade pela assinatura "editado"; os ficheiros mostram que recalculam sem diferenças (C-F4a-1). Não é erro de facto: a assinatura não prova edição nem a sua ausência (L6 2.5.2), e o PLANO já o dizia.
3. **Nenhuma divergência nova com o MEGA_PROMPT.** Os pontos do §8.5 que não valem para o NT2017 (colunas de 2026, DTAS-006 e 007) já estão no PLANO 2.10 e na C-06; o §7.4 e o §7.5 cumprem-se como estão (F4a-T6, F4a-T7). Nenhum facto do MEGA_PROMPT §4 usado aqui contradiz as fontes lidas.
