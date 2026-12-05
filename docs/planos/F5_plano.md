# Plano de tarefa — Fase 5 (etapa E3 do `PLANO.md` 5.1): envio por webservice ao S3CP

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Origem: decisão da pessoa de 2026-12-03 (`CLAUDE.md`, "Estado", atualização de 2026-12-03; `docs/DUVIDAS.md`, P-20, notas de 2026-12-03): a E6a está aprovada; a Fase 5 avança já, antes da E7a, com o objetivo da P-32 (b), enviar por webservice os dados de dezembro de 2026 (012 e T004, prazo quarta 20/01/2027). Os testes de envio fazem-se na pré-produção do S3CP (exceção à restrição 1).
> Fontes: MEGA_PROMPT §4.6, §5 (n.º 4, 5, 8), §6, §7.4, §7.5, §8.6, §9 (Fase 5); `docs/PLANO.md` 2.4, 2.5, 2.6, 3.2, 4 (DT-01, DT-08, DT-10, DT-11, DT-13) e Fase 5 (T5.1 a T5.7, "Revalidação a pedido (E-100)"); `docs/DUVIDAS.md` D-10, D-13, D-43 a D-47, D-55, P-19, P-20, P-21, P-28, P-32, P-35 a P-37, P-48, A-06, A-13; `docs/webservice/catalogoEE3A77.wsdl` (linhas citadas) e `docs/webservice/catalogoEE3A77_ppr.wsdl` (l. 131 e 134: `soap:address` `http://ppr-ws.…`); `docs/planos/E-131_correcao.md` 1.11; o código de `app/` e `tests/` em 2026-12-04 (`app/core/config.py`, `app/core/modelos.py`, `app/core/auditoria.py`, `app/rececao/leitura.py`, `app/web/main.py`, `app/web/correcao.py`, `app/normas/perfis.py`, `tests/conftest.py`, `tests/test_web.py`, `tests/test_web_origem.py`, `tests/test_config.py`); a estrutura de um relatório real do S3CP em `tests/fixtures_reais/2026_plana/` (sem namespace; `Relatorio/Processamento`, `NomeDoFicheiro`, `DataDeValidacao`, `Registos/Registo/{Tipo, NumeroDaRegra, Mensagem, ReferenteAosIDs}`); `cmdkey /list:SNCAP_S3CP_PPR` (só tipo e utilizador: credencial **genérica**, utilizador `503450189_teste`; a senha não foi lida).
> Este ficheiro entra no git: **não contém valores dos ficheiros reais nem a senha**.
> Números: as perguntas novas têm o número definitivo (P-52, P-53) e estão registadas no `docs/DUVIDAS.md`, com a P-32 marcada respondida. As decisões técnicas chamam-se `F5-T…` (secção 4.2); **o criador regista-as em `docs/DECISOES.md`** no lote 0, "assumida, à espera de aprovação". As correções ao `docs/PLANO.md` que este plano pede estão na secção 13, para a sessão principal aplicar (o planeador não edita o PLANO nesta sessão).

## 0. Regras desta etapa (para o criador)

1. **Nenhum agente contacta o S3CP**, nem a produção nem a pré-produção, nem descarrega WSDL. Só a pessoa, no navegador, carrega no botão de envio no modo `pre_producao` (lote 6). O criador nunca põe `SNCAP_MODO_ENVIO=pre_producao` num `.env` real nem arranca o servidor nesse modo.
2. **`pytest` nunca abre rede**: só o simulador local, ligado por `httpx.MockTransport` (sem sockets). A salvaguarda do lote 0 (DT-11) faz falhar qualquer ligação ou resolução de nome fora de `127.0.0.1`, `::1` e `localhost`.
3. **Senha:** nunca em ficheiros, código, testes, logs, base de dados, páginas ou mensagens de erro. Os testes usam um leitor de credenciais falso com uma senha sentinela e procuram-na em todo o lado (lote 2, 4, 5). Nenhum teste escreve no Gestor de Credenciais (`CredWriteW` proibido).
4. **TLS nunca desligado:** nada de `verify=False`, `ssl.CERT_NONE`, `check_hostname = False` nem `_create_unverified_context` em `app/` (teste estático no lote 2).
5. O modo `producao` **não se implementa como ativável** nesta etapa: a configuração recusa-o (lote 0). O desbloqueio é o lote 8, só com resposta à P-53 e lote 7 feito.
6. Períodos 013 e 014 nunca se enviam (restrição 11): três guardas (preparação, rota de envio, cliente), cada uma com teste.
7. O original do SAP é intocável; envia-se exatamente o conteúdo da versão preparada, lido de `validados` e conferido pelo SHA-256 (restrição 4).
8. **Sem colunas novas em tabelas existentes** (a base da pessoa já existe e o `create_all` só cria tabelas em falta: F1-D10, F4a-T6). Só tabelas novas.
9. Sem dependências novas: `httpx`, `lxml`, `ssl`, `ctypes` e `asyncio` chegam (o `requirements.txt` não muda; `httpx==0.29.0` já lá está).
10. O servidor da pessoa pode estar a correr em `127.0.0.1:8000`: o criador não o pára, não o reinicia, não lhe faz pedidos, não abre a base de `%LOCALAPPDATA%` e não escreve em `<raiz>\entrada`, `<raiz>\validados` nem `<raiz>\arquivo`. Testes com base e pastas temporárias (`tests/conftest.py::config_temporaria`).
11. Valores reais fora do git: nenhum ficheiro de `app/`, `tests/` (fora de `tests/fixtures_reais/`) ou `scripts/` contém valores dos reais; os testes com reais calculam o que afirmam a partir do próprio ficheiro e são saltados sem a pasta.
12. Mutações de teste só numa cópia do projeto no scratchpad; cada ficheiro mantém os seus fins de linha; ficheiros novos em LF (`docs/PLANO.md` §6; E-153, E-156).
13. O criador não escreve no `MEGA_PROMPT.md`, `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/`, `docs/leituras/`; no `CLAUDE.md` só a secção "Comandos" (lote 5: variáveis novas). Regista as `F5-T` e as decisões de implementação seguintes (`I-…`, próximo número livre) em `docs/DECISOES.md`.
14. Sem commits (salvo indicação da sessão principal). Em cada ponto de entrega: saída do `pytest` completo, `git status --porcelain --untracked-files=all`.
15. PowerShell 5.1: sem `&&` nem `||`.
16. Só o âmbito deste plano. Nada da E7a, da E4 parte B, da E5 nem da Fase 6.

## 1. Âmbito e critério

**Âmbito:** T5.1 a T5.7 do `docs/PLANO.md` (Fase 5), com as correções da secção 13, mais o modo `pre_producao` (decisão de 2026-12-03), a defesa contra a religação de DNS (E-131 1.11; P-52) e o desbloqueio da produção (P-53), estes dois só com resposta da pessoa.

**Critério da Fase 5** (MEGA_PROMPT §9): "ciclo completo contra o simulador, incluindo resposta demorada, rejeição, falha de rede e reinício a meio; nenhum teste toca no servidor real; guia escrito para a primeira ativação do modo real, feita por mim". Lido assim neste plano:

1. Simulador: aceite, aceite com avisos, rejeitado, resposta demorada, "Erro: …" na submissão, falha de rede antes e depois de o servidor receber, `Resultado` = 0, reinício a meio (com e sem identificador já gravado). Cada um com teste (lotes 2, 4, 5).
2. Nenhum teste toca no S3CP: salvaguarda de rede (lote 0) e simulador por `MockTransport`.
3. Pré-produção: o cliente real (o mesmo código do modo real, só muda o endereço e a credencial) testado **pela pessoa** contra a pré-produção (lote 6), com o resultado registado.
4. Guia `docs/guia_modo_real.md` (T5.6) no lote 8.

**Objetivo de calendário (P-32 (b)):** envio em produção de 012 e T004 de 2026 até quarta 20/01/2027. Depende do certificado `inst-informatica CA` (lote 6), das P-52 e P-53, e dos ficheiros de 012 estarem `VALIDO` ou `COM_AVISOS` (risco: AI de T004 com a AI-003, P-48; secção 12).

## 2. Datas

Estimativas do planeador, sem medição, em dias de semana; os dias que a equipa, o criador e o validador não trabalhem (e os feriados, que não se escrevem de memória: P-37) empurram as datas.

| Passo | Quem | Data-alvo |
|---|---|---|
| Lote 0 — configuração dos modos e salvaguarda de rede | criador | segunda 07/12 |
| Lote 1 — contrato SOAP e leitura do relatório | criador | terça 08/12 a quarta 09/12 |
| Lote 2 — cliente, credencial, TLS, simulador | criador | quinta 10/12 a sexta 11/12 |
| Verificação dos lotes 0 a 2 | validador | até segunda 14/12 |
| Lote 3 — preparação (`PRONTO`, `validados`) e tabela `envio` | criador | segunda 14/12 a terça 15/12 |
| Lote 4 — fila, prazo, confirmação e submissão | criador | quarta 16/12 a sexta 18/12 |
| Lote 5 — consulta em segundo plano, relatório, "verificar agora", reinício | criador | segunda 21/12 a quarta 23/12 |
| Verificação dos lotes 3 a 5 e correções | validador, criador | até terça 29/12 |
| **Paragem A:** a pessoa experimenta o ciclo no modo `simulado` | pessoa | a partir de quarta 30/12 |
| Lote 7 — religação de DNS (só com resposta à P-52) | criador, validador | 1 dia, a qualquer altura depois do lote 4 |
| Lote 6 — testes na pré-produção (só com o certificado) | pessoa (sessão principal acompanha) | segunda 04/01 a quarta 06/01/2027 |
| Lote 8 — desbloqueio da produção e guia (só com resposta à P-53 e lote 7 feito) | criador, validador | quinta 07/01 a sexta 08/01/2027 |
| **Paragem B:** a pessoa liga a produção e envia 012 e T004 | pessoa | segunda 11/01 a quarta 20/01/2027 (prazo) |

Sem o certificado até cerca de 06/01, ou sem resposta às P-52 e P-53 até 07/01, o envio de 012 por webservice fica em risco; o caminho do portal nunca se retira.

## 3. Lotes e pontos de entrega

Cada lote termina com: `pytest` completo (contagem; 0 saltados com `tests/fixtures_reais/` presente), lista dos testes existentes que mudaram (só os indicados no lote), `git status --porcelain --untracked-files=all`, `F5-T`/`I-` registadas. Depois o validador verifica com a secção 10. Os lotes 0 a 5 seguem sem paragem entre eles, salvo erro bloqueante; a paragem A é obrigatória.

## 4. Pressupostos e decisões

### 4.1 Pressupostos já registados que este plano usa

| Pressuposto | Origem |
|---|---|
| Cabeçalho `AuthUser` (`UserName`, `Password`), não WS-Security | D-43, P-20 |
| Endereço só da configuração, `https://`; nunca o `soap:address` `http://` do WSDL | D-44, P-20; WSDL l. 156, 159; `_ppr` l. 131, 134 |
| Parâmetros: `Ano` = `Cabecalho/Ano`; `TipoFicheiro` = tipo (elemento raiz); `Periodo` = 3 dígitos; `DesignacaoFicheiro` = nome oficial (`Versao.nome`); `Documento` = bytes; sem ZIP | D-45 (o lote 6 confirma ou desmente) |
| Identificador guardado tal qual; `EstadoDoFicheiro` guardado como texto, sem mapeamento | D-46 |
| Estado final pelo `Tipo` dos `Registo`, sem distinguir maiúsculas; regras pelo `NumeroDaRegra`; `ReferenteAosIDs` só quando preenchido | D-47, A-13 |
| Dependências: mensais do mesmo período; AI, AFT e PI do BLC do último mês do trimestre; `014T` do BLC `014`; só avisos | D-13, A-06; `PLANO.md` 2.5 |
| Prazo NT2017: dia 20; fim de semana prorroga para o dia útil seguinte; NT2026: dia 15 sem prorrogação, assinalado; feriados por configuração, sem lista → marca "feriados de AAAA não configurados: confirmar"; feriado em dia de semana assinala-se sem mudar a data | P-18, P-35 (respondidas); P-36, P-37 (pressupostos) |
| Fora de prazo: aviso "o S3CP pode rejeitar; só a título excecional (VG-012)"; nunca bloqueia | P-19, D-10 |
| A equipa combina fora da aplicação quem envia cada ficheiro; a base é de cada PC | P-28, D-55 |
| Passagem a `PRONTO` por ação explícita | DT-13 |
| Envio só de `VALIDO` ou `COM_AVISOS` | MEGA_PROMPT §8.6 ("só ficheiros sem erros"); T5.7 |

### 4.2 Decisões técnicas deste plano (o criador regista-as em `docs/DECISOES.md`, "assumida, à espera de aprovação")

| # | Decisão | Porquê |
|---|---|---|
| F5-T1 | **Modos.** `SNCAP_MODO_ENVIO` ∈ {`simulado` (omissão), `pre_producao`}. Qualquer outro valor (incluindo `producao` e `real`) recusa a configuração com `ConfiguracaoInvalida` e uma mensagem que remete para a P-53. No `pre_producao`, `SNCAP_S3CP_ENDERECO` é obrigatório, com esquema `https` e anfitrião exatamente `ppr-ws.s3cp.unileo.gov.pt` (constante única em `app/envio/`); outro anfitrião recusa. No `simulado`, `SNCAP_S3CP_ENDERECO` e `SNCAP_S3CP_CA` ignoram-se. O `soap:address` do WSDL nunca se lê | Decisão da pessoa de 2026-12-03; restrições 1 e 2; D-44. A verificação do anfitrião impede que um endereço de produção entre por engano no modo de testes |
| F5-T2 | **Credencial.** Lida do Gestor de Credenciais do Windows por `ctypes` (`advapi32.CredReadW`, tipo `CRED_TYPE_GENERIC`; `CredFree` sempre), com o nome fixo por modo: `SNCAP_S3CP_PPR` no `pre_producao`. Utilizador = `UserName` da credencial; senha = `CredentialBlob` (UTF-16LE). Lida a cada operação, nunca guardada em atributo, base, log ou mensagem. Sem variável de ambiente nem `.env` para a senha. No `simulado` não se lê credencial nenhuma (utilizador e senha fictícios do simulador). Credencial em falta → `CredencialEmFalta`, mensagem em português com o nome, nada se envia. **Substitui a DT-08** | Decisão da pessoa de 2026-12-03 (a senha vem do Gestor de Credenciais; o nome `SNCAP_S3CP_PPR` já existe, genérico: `cmdkey /list`); sem dependência nova (`keyring` obrigaria a instalar em cada posto) |
| F5-T3 | **TLS.** O cliente usa sempre um `ssl.SSLContext` com `verify_mode = CERT_REQUIRED` e `check_hostname = True`: sem `SNCAP_S3CP_CA`, `ssl.create_default_context()` (no Windows lê o armazém de certificados do sistema: serve se a informática instalar o `inst-informatica CA`); com `SNCAP_S3CP_CA` (caminho de um ficheiro `.cer`/`.crt`/`.pem`, PEM ou DER, fora do projeto), um contexto que confia **só** nesse certificado (`load_verify_locations(cadata=…)`). Ficheiro em falta ou ilegível → `ConfiguracaoInvalida` ao arrancar. Erro de certificado numa ligação → `FALHA_COMUNICACAO` com a mensagem "o certificado do servidor não foi validado: confirme o SNCAP_S3CP_CA" (alterada pela P-57, ver `docs/planos/F5_certificado_servidor_plano.md`) | P-20, nota de 2026-12-03 (o certificado da pré-produção é emitido por `inst-informatica CA`, que o Windows não reconhece; nunca desligar a verificação). O `httpx` por omissão usa o `certifi`, que não tem essa autoridade |
| F5-T4 | **Simulador** (`app/envio/simulador.py`): função de tratamento para `httpx.MockTransport` (sem sockets); valida o envelope contra o esquema tirado do WSDL, o `SOAPAction` e a presença de `AuthUser`; regista cada submissão recebida (bytes do `Documento` decodificados). **Identificador sem estado:** `SIMULADO-<cenário>-<instante em ms>-<8 hex>`; a consulta deduz do identificador e do relógio (injetável) se já há relatório, por isso sobrevive ao reinício da aplicação. Cenários: `aceite` (omissão), `aceite_com_avisos`, `rejeitado`, `erro_submissao` ("Erro: …"), `falha_rede` (exceção antes de registar), `falha_depois_de_receber` (regista e depois exceção de tempo esgotado), `resultado_0`, `tipo_desconhecido`. Atraso até ao relatório: `atraso_s` (omissão 20). No servidor, o cenário e o atraso vêm de `SNCAP_SIMULADOR_CENARIO` e `SNCAP_SIMULADOR_ATRASO_S`. Relatórios e DataSet **fictícios**, sintéticos, com "simulado" na `Mensagem`; a forma do DataSet (`xs:schema` + `diffgr:diffgram` + `NewDataSet/Table`) é hipótese marcada como tal (D-46) | MEGA_PROMPT §8.6 ("atrasos configuráveis"); PLANO T5.3 corrigido (secção 13, C-F5-2: os relatórios reais ficam fora do git e não existem nos outros PC, por isso não servem para o simulador em funcionamento; servem para o teste do leitor) |
| F5-T5 | **Estados dos envios de teste.** Cada submissão é uma linha da tabela nova `envio`, com o seu estado (`A_SUBMETER`, `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO`, `ERRO_SUBMISSAO`, `FALHA_COMUNICACAO`, `RELATORIO_POR_LER`) e o `modo`. Nos modos `simulado` e `pre_producao` o `Ficheiro.estado` **não muda** com o envio: fica `PRONTO`. Os estados `ENVIADO` … `REJEITADO` do ficheiro (MEGA_PROMPT §7.4) só se aplicam a envios do modo de produção (lote 8) | Um envio simulado ou à pré-produção não é entrega: o ficheiro mostrar `ACEITE` enganaria a equipa e impediria o envio real a seguir. O ciclo completo do critério verifica-se nos estados do `envio` |
| F5-T6 | **Tabelas novas, nenhuma coluna nova.** `preparacao` (ficheiro, versão, SHA-256, destino, autor, data, SHA-256 substituído) e `envio` (secção 5.3). A versão pronta de um ficheiro `PRONTO` é a da última linha de `preparacao` desse ficheiro | Regra 8 da secção 0 |
| F5-T7 | **Leitura do relatório** (**decidida pela pessoa em 2026-12-04**; alterada nessa data, secção 14). Sem namespace (como os reais). Final se `Resultado` = 1 e `Relatorio` traz um `<Relatorio>` legível. Com cada `Registo/Tipo` sem espaços nas pontas e em `casefold`, por esta ordem: (1) algum `erro` → `REJEITADO`, haja ou não tipos desconhecidos; (2) sem `erro`, algum `Tipo` que não seja `erro`, `aviso` nem `informação` (incluindo o vazio) → `RELATORIO_POR_LER`; (3) algum `aviso` → `ACEITE_COM_AVISOS`; (4) todos `informação` → `ACEITE`. Sem `Registo`, XML ilegível ou raiz que não é `Relatorio` → `RELATORIO_POR_LER`. `RELATORIO_POR_LER` é estado final que pede à pessoa que leia o relatório guardado. `Relatorio` vazio com `Resultado` = 1 → `EM_VALIDACAO_S3CP`. Até 2026-12-04, um `Tipo` desconhecido junto de um `aviso` (sem `erro`) dava `ACEITE_COM_AVISOS` (I-94). Pergunta feita à pessoa: «quando o relatório do S3CP traz um `Tipo` de mensagem desconhecido e, no mesmo relatório, um "Aviso" e nenhum "Erro", a aplicação dá "aceite com avisos"; proponho que fique "por ler"; um "Erro" continua a dar "rejeitado"». Resposta (2026-12-04): «Concordo» | A-13 (D-47); um `Tipo` que os 43 relatórios reais não mostram não se classifica em silêncio (restrição 5); decisão da pessoa de 2026-12-04 |
| F5-T8 | **Falhas.** `ERRO_SUBMISSAO`: o serviço respondeu e recusou (texto do resultado começado por "Erro", sem distinguir maiúsculas, ou SOAP Fault); guarda-se o texto. `FALHA_COMUNICACAO`: resultado desconhecido (ligação, TLS, tempo esgotado, HTTP diferente de 200 sem Fault, resposta ilegível ou vazia, aplicação parada durante a submissão); a página diz "o S3CP pode ter recebido o ficheiro: confirme no portal antes de voltar a enviar". **Nunca há reenvio automático**; um envio novo é sempre uma confirmação nova, que mostra as tentativas anteriores. Recusa-se (409) um envio da mesma versão, no mesmo modo, enquanto outro estiver `A_SUBMETER`, `ENVIADO` ou `EM_VALIDACAO_S3CP`. **Confirmação nova (alterada em 2026-12-05, E-185):** o formulário leva `ultima_tentativa`, o `id` do `envio` mais recente deste ficheiro (todos os modos e versões) que a página mostrou, ou 0; dentro do bloqueio dos envios, se houver outro mais recente, 409 sem enviar ("abra de novo a confirmação"); assim um duplo clique ou o mesmo formulário repetido depois de uma `FALHA_COMUNICACAO` ou de um `ERRO_SUBMISSAO` não volta a submeter (`docs/planos/E-184_E-188_correcao.md`, I-118) | MEGA_PROMPT §8.6 ("Distingue claramente 'Erro' devolvido na submissão, falha de rede e rejeição"); WSDL l. 76–81 |
| F5-T9 | **Identificador gravado de imediato.** Antes da chamada, a linha `envio` grava-se `A_SUBMETER` (commit). A resposta grava-se numa transação própria (identificador e `ENVIADO`, ou a falha) **antes** da auditoria e da página. **Se essa gravação falhar (alterada em 2026-12-05, E-184):** tenta-se de novo depois de 1 s e de 3 s; se nenhuma gravar, a linha fica `A_SUBMETER`, o estado, o identificador e a mensagem vão para o log (`ERROR`), para a auditoria `envio` (se esta se gravar) e para uma página 500 própria, que nunca diz "nada foi enviado"; uma exceção inesperada na rota de envio dá uma página que diz que não se sabe se o ficheiro chegou ao S3CP (`docs/planos/E-184_E-188_correcao.md`, I-117). No arranque, um `envio` que ficou `A_SUBMETER` passa a `FALHA_COMUNICACAO` com a mensagem "a resposta da submissão não ficou gravada: a aplicação parou durante a submissão ou a base de dados não a gravou; veja a auditoria do envio e o registo do servidor" | MEGA_PROMPT §8.6 ("guarda o `Id_Ficheiro` de imediato"); a linha prévia evita duas submissões por duplo clique e regista a interrupção |
| F5-T10 | **Consulta em segundo plano** (DT-10). Tarefa `asyncio` no `lifespan`, como a leitura periódica: corre logo ao arrancar e depois a cada 15 s; consulta (em `asyncio.to_thread`, com o bloqueio dos envios) os `envio` `ENVIADO` ou `EM_VALIDACAO_S3CP` **do modo atual** cuja próxima consulta já passou. Intervalos crescentes depois de cada consulta sem relatório final: 30, 60, 120, 300, 600 s e depois 1800 s, sem limite. `Resultado` = 0: guarda a `Mensagem` e continua. Credencial em falta ou falha de rede numa consulta: regista e continua no intervalo seguinte (consultar não submete nada). Botão "Verificar agora" | MEGA_PROMPT §8.6; envios de outro modo não se consultam com o transporte errado (um envio da pré-produção nunca é consultado ao simulador, nem o contrário) |
| F5-T11 | **Confirmação.** `GET /ficheiros/{id}/enviar` mostra a página de confirmação; `POST` com `versao_id`, `sha256`, `ultima_tentativa` (F5-T8; obrigatório, 0 a `ID_MAXIMO`, senão 422; alterada em 2026-12-05, E-185) e `confirmo=sim` (lidos com `parse_qs`, F4a-T11). Sem `confirmo=sim`, ou com versão ou SHA-256 que já não são os da versão pronta → 409 e nada se envia. Um ficheiro por confirmação; sem envio em lote | MEGA_PROMPT §5.8 e §8.6; o que se confirmou é o que se envia |
| F5-T12 | **Revalidação e estados novos (E-100, ponto 1).** `PRONTO` e `VALIDADO_PARA_TDC` entram em `ESTADOS_REVALIDAVEIS`: revalidar dá o estado da validação (tira o `PRONTO`; para voltar a enviar, prepara-se de novo). Os estados de envio do ficheiro (só em produção) não se revalidam. Ponto 2 do E-100 (versão nova do SAP num ficheiro já enviado em produção): lote 8 | `PLANO.md`, Fase 5, "Revalidação a pedido (E-100)": o plano da E3 decide, com teste |
| F5-T13 | **Fila e dependências.** Página `/envio`: ficheiros `PRONTO` por ano e período, por uma ordem em que cada tipo vem depois daqueles de que depende na Tabela 2 (não é a ordem das linhas da Tabela 2, `docs/PLANO.md` 2.5; corrigido em 2026-12-05, E-188) (CPLC, BA, DDORC, DOREC, DTAS, DR, EC, DODES, BLC, DFC, DAPL, AI, AFT, PI, DPPI), com os trimestrais junto do último mês do trimestre. Uma dependência conta como aceite se houver, **no modo atual**, um `envio` `ACEITE` ou `ACEITE_COM_AVISOS` da última versão do ficheiro de que depende; senão, aviso (nunca bloqueia), com a nota de que envios feitos noutro PC ou no portal não aparecem (D-55) | `PLANO.md` 2.5; A-06; MEGA_PROMPT §8.6 ("Se uma dependência ainda não foi aceite, avisa") |
| F5-T14 | **Prazo** (`app/normas/prazos.py`, reutilizável pela T6.2). Campo novo no `Perfil` (dataclass em código, não tabela): `prorroga_fim_de_semana` (`True` no NT2017, `False` no NT2026). Feriados por `SNCAP_FERIADOS` (datas `AAAA-MM-DD` separadas por vírgulas); nenhum feriado no código. Mensal: mês seguinte ao período; trimestral: mês seguinte ao fim do trimestre; 013, 014 e o CPLC: sem prazo ("sem prazo nas fontes lidas") | PLANO T5.4 ("Cálculo do prazo"); P-35 a P-37 |

## 5. Desenho

### 5.1 Ficheiros novos e alterados

- `app/envio/__init__.py`, `contrato.py` (lote 1), `credenciais.py`, `cliente.py`, `simulador.py` (lote 2), `validados.py` (lote 3), `servico.py` (submissão e consulta, bloqueio; lotes 4 e 5), `fila.py` (lote 4).
- `app/normas/prazos.py` (lote 4); `app/normas/perfis.py`: campo `prorroga_fim_de_semana` (lote 4).
- `app/core/config.py`: campos novos com omissão no fim do `Config` (os `Config(...)` dos testes continuam a funcionar): `modo_envio: str = "simulado"` (deixa de ser a propriedade constante), `s3cp_endereco: str | None = None`, `s3cp_ca: Path | None = None`, `simulador_cenario: str = "aceite"`, `simulador_atraso_s: int = 20`, `feriados: tuple[date, ...] = ()` (lote 0; feriados no lote 4).
- `app/core/modelos.py`: classes `Preparacao` e `Envio`, constantes dos estados do envio; `ESTADOS_REVALIDAVEIS` com `PRONTO` e `VALIDADO_PARA_TDC` (lote 3).
- `app/web/envio.py` (rotas, registadas por `criar_app` como as de `app/web/correcao.py`), templates `envio_fila.html`, `envio_confirmar.html`, `envio_detalhe.html`, `preparar_substituir.html`; `base.html` (faixa do modo); `relatorio.html` (botões "Preparar para envio" e "Enviar…", bloco "Envios") (lotes 3 a 5).
- `tests/conftest.py`: salvaguarda de rede instalada ao carregar o `conftest.py` (lote 0; E-162); fábrica de cliente com simulador e leitor de credenciais falso (lote 2).

`app/envio/` não importa nada de `app/conversao/` nem de `app/correcao/`.

### 5.2 Contrato SOAP (`app/envio/contrato.py`)

- SOAP 1.1 (binding `Catalogo_S3CP_EE3A77Soap`, WSDL l. 108–130). Envelope `http://schemas.xmlsoap.org/soap/envelope/`; namespace dos elementos `http://unileotempuri.org/` (l. 4, `elementFormDefault="qualified"`). Cabeçalhos HTTP: `Content-Type: text/xml; charset=utf-8`, `SOAPAction: "http://unileotempuri.org/Submeter_Ficheiro"` (l. 111) ou `"…/Obter_RelatorioDoFicheiroSubmetido"` (l. 121), com aspas.
- `soap:Header/AuthUser/{UserName, Password}` (l. 23–30, 114, 124).
- `Submeter_Ficheiro/{Ano, TipoFicheiro, Periodo, DesignacaoFicheiro, Documento}` por esta ordem (l. 5–15); `Documento` em base64 dos bytes; todos enviados.
- `Obter_RelatorioDoFicheiroSubmetido/IdentificadorDoFicheiro` (l. 31–37).
- Leitura da submissão: `Submeter_FicheiroResult` (l. 16–22): vazio ou ausente → resposta ilegível (F5-T8).
- Leitura da consulta: a linha do DataSet é o primeiro elemento cujo filho tem o nome local `Resultado` (sem depender dos nomes `NewDataSet`/`Table`, que não se conhecem: D-46); colunas por nome local `Resultado`, `EstadoDoFicheiro`, `NomeDoFicheiro`, `Relatorio`, `Mensagem` (l. 93–102). `Relatorio`: se tiver elementos filhos, usa-se o primeiro; se for texto, analisa-se **codificado em bytes UTF-8** (o `lxml` recusa uma `str` com declaração de codificação).
- SOAP Fault: `faultcode` e `faultstring` lidos para a mensagem.
- Funções puras (sem rede): `envelope_submeter(...) -> bytes`, `envelope_consultar(...) -> bytes`, `ler_submissao(bytes) -> str`, `ler_consulta(bytes) -> LinhaDataSet`, `ler_relatorio(bytes) -> Relatorio` (com a classificação da F5-T7).

### 5.3 Tabelas novas (`app/core/modelos.py`)

`preparacao`: `id`, `ficheiro_id`, `versao_id`, `sha256`, `destino` (caminho relativo a `validados`), `sha256_substituido` (nulo, ou o do ficheiro que lá estava), `autor`, `data_hora`.

`envio`: `id`, `ficheiro_id`, `versao_id`, `modo` (`simulado` | `pre_producao`; `producao` no lote 8), `autor`, `criado_em`, `ano`, `tipo_ficheiro`, `periodo`, `designacao`, `sha256`, `tamanho` (os parâmetros enviados, para o lote 6 e a D-45), `estado`, `identificador` (nulo até haver), `mensagem` (texto do "Erro: …", da falha ou do `Resultado` = 0; nunca a senha nem o envelope), `estado_s3cp` (último `EstadoDoFicheiro`, texto), `n_consultas`, `ultima_consulta_em`, `proxima_consulta_em`, `relatorio_xml` (texto do `<Relatorio>` final), `resposta_bruta` (corpo da última resposta recebida numa consulta, mesmo ilegível, de erro ou de HTTP ≠ 200, ou, numa submissão que falha com resposta, o corpo dessa resposta (nenhuma consulta se segue; `docs/planos/F5_D2_corpo_submissao_plano.md`); nunca o pedido; E-191, `docs/planos/E-191_correcao.md`).

### 5.4 Rotas (todas protegidas pelo middleware existente, sem verificação própria: F4a-T13)

| Método e caminho | Lote | O que faz |
|---|---|---|
| `POST /ficheiros/{ficheiro_id}/preparar` | 3 | T5.7; com `substituir=sim&sha256_existente=…` substitui um ficheiro diferente em `validados` |
| `GET /envio` | 4 | Fila (F5-T13), envios em curso, últimos envios |
| `GET /ficheiros/{ficheiro_id}/enviar` | 4 | Página de confirmação |
| `POST /ficheiros/{ficheiro_id}/enviar` | 4 | Submissão (F5-T8, F5-T9, F5-T11) |
| `GET /envios/{envio_id}` | 5 | Detalhe: parâmetros, estado, `estado_s3cp`, mensagens, relatório por regra |
| `POST /envios/{envio_id}/verificar` | 5 | "Verificar agora" |

Nenhuma destas rotas aceita `GET` para mudar estado (`CLAUDE.md`, F4a-T13, regra 1).

## 6. Lote 0 — configuração dos modos e salvaguarda de rede

**Criar:** em `tests/conftest.py`, a salvaguarda de rede descrita em `docs/planos/E-162_correcao.md` (secções 3 e 4): instalada ao carregar o `conftest.py`, antes de qualquer import de `app`, só aceita `127.0.0.1`, `::1` e `localhost` e levanta `RuntimeError("salvaguarda de rede: …")` para o resto (DT-11; E-162). Em `app/core/config.py`, os campos e a validação da F5-T1 e da F5-T3 (existência e leitura do ficheiro do certificado), mais `SNCAP_SIMULADOR_CENARIO` (um dos cenários da F5-T4) e `SNCAP_SIMULADOR_ATRASO_S` (inteiro ≥ 0). `base.html`: no `simulado`, o texto atual; no `pre_producao`, "Envio: pré-produção do S3CP · testes, não é entrega oficial", com classe própria.

**Testes** (`tests/test_salvaguarda_rede.py`, `tests/test_config.py`):

1. Ligar a `127.0.0.2`, com um socket à escuta nesse endereço, dentro de um teste falha com a mensagem da salvaguarda e nada é aceite; `socket.getaddrinfo("exemplo.invalid", 443, flags=socket.AI_NUMERICHOST)` também; `127.0.0.1` passa (abrir e fechar um socket de escuta local). Nenhum teste da salvaguarda gera tráfego para fora do PC; a lista completa está em `docs/planos/E-162_correcao.md`, secção 5 (E-162).
2. `SNCAP_MODO_ENVIO` ausente → `simulado`; `pre_producao` com endereço `https://` do anfitrião da constante → aceite; `producao`, `real`, `x` → `ConfiguracaoInvalida` com "P-53" na mensagem; `pre_producao` sem endereço, com `http://`, ou com `https://exemplo.invalid/…` → recusa.
3. `SNCAP_S3CP_CA` inexistente → recusa; com o `cacert.pem` do `certifi` (já instalado) → aceite. No `simulado`, um `SNCAP_S3CP_CA` inexistente ignora-se.
4. Cenário desconhecido ou atraso negativo → recusa.
5. Página `/` com `modo_envio="pre_producao"` (Config construído no teste, sem pedidos de envio) mostra o texto da pré-produção e não mostra "Envio: simulado".

**Testes existentes que mudam (só este):** `tests/test_config.py::test_modo_envio_sempre_simulado` (hoje espera que `SNCAP_MODO_ENVIO="real"` dê `simulado`; passa a esperar `ConfiguracaoInvalida`). Renomear para `test_modo_envio_simulado_por_omissao_e_producao_recusada`.

## 7. Lote 1 — contrato SOAP e leitura do relatório (T5.1)

**Criar:** `app/envio/contrato.py` (secção 5.2).

**Testes** (`tests/test_envio_contrato.py`):

6. O esquema de teste extrai-se, **no próprio teste**, do `s:schema` de `docs/webservice/catalogoEE3A77.wsdl`, só com os elementos `Submeter_Ficheiro`, `Submeter_FicheiroResponse`, `AuthUser` (elemento e tipo) e `Obter_RelatorioDoFicheiroSubmetido` (o `Obter_…Response` tem `ref="s:schema"`, que o `lxml` não carrega sem o esquema do XML Schema). O corpo e o cabeçalho dos dois envelopes validam contra ele; os nomes e a ordem dos filhos são os do WSDL.
7. `SOAPAction` dos dois pedidos igual ao `soapAction` do binding SOAP 1.1 lido do WSDL (não escrito no teste).
8. Os dois WSDL têm o mesmo contrato: `wsdl:types`, `portType` (sem `wsdl:documentation`) e `binding` canonicalizados iguais; os `soap:address` diferem só no anfitrião. Falha se a pré-produção mudar.
9. `Documento` decodificado dá os bytes de entrada, byte a byte (incluindo um BOM e um CRLF sintéticos).
10. `ler_submissao`: identificador → texto tal qual (com espaços nas pontas tirados); "Erro: x" e "ERRO x" → erro com o texto; vazio ou sem `Submeter_FicheiroResult` → ilegível; SOAP Fault → erro com `faultstring`.
11. `ler_consulta` sobre DataSets sintéticos em duas formas (com `diffgr:diffgram` e sem): as cinco colunas; `Relatorio` como texto com declaração `<?xml … encoding="utf-8"?>` e como elemento; colunas em falta → `None`.
12. `ler_relatorio` (F5-T7): `Erro` → `REJEITADO`; `Aviso` sem `Erro` → `ACEITE_COM_AVISOS`; só `Informação` e só `informação` → `ACEITE`; `Tipo` com espaços → igual; sem `Registo`, `Tipo` "Outro", XML ilegível → `RELATORIO_POR_LER`; `ReferenteAosIDs` vazio → lista vazia. Casos acrescentados com a alteração da F5-T7 de 2026-12-04: secção 14.
13. **Com os reais** (`pasta_plana`; saltado sem ela): os 43 `*_RELATORIO*.XML` leem-se; nenhum dá `RELATORIO_POR_LER`; o número de `REJEITADO` é igual ao número de ficheiros com um `Tipo` cujo texto é "Erro" contado por expressão regular no próprio teste; não se escreve no teste nenhum nome nem valor dos reais.

## 8. Lote 2 — cliente, credencial, TLS e simulador (T5.2, T5.3)

**Criar:** `app/envio/credenciais.py` (F5-T2: `ler_credencial(nome) -> (utilizador, senha)`; `CredencialEmFalta`), `app/envio/cliente.py` (`Cliente` com `submeter(ano, tipo, periodo, designacao, documento) -> ResultadoSubmissao` e `consultar(identificador) -> LinhaDataSet`; `criar_cliente(config, leitor_credenciais=ler_credencial, simulador=None)`: no `simulado`, `httpx.Client(transport=httpx.MockTransport(simulador.tratar))` com URL fictícia `.invalid`; no `pre_producao`, `httpx.Client(verify=<contexto da F5-T3>)` com o endereço da configuração; tempos: ligação 30 s, leitura 300 s na submissão e 60 s na consulta), `app/envio/simulador.py` (F5-T4). O `submeter` recusa os períodos `013` e `014` antes de construir o envelope (`EnvioProibido`).

**Testes** (`tests/test_envio_cliente.py`, `tests/test_envio_simulador.py`):

14. Ciclo de cada cenário da F5-T4 pelo `Cliente` com o simulador e relógio injetado: o resultado tem o tipo esperado; `falha_rede` → o simulador não regista nada; `falha_depois_de_receber` → regista uma submissão e o cliente devolve falha (não repete).
15. Resposta demorada: antes do atraso, a consulta devolve `Resultado` 1 sem relatório; depois, o relatório final.
16. Um identificador do simulador criado por uma instância é consultado por outra instância nova (reinício) com o mesmo resultado.
17. Período `014` e `013` → `EnvioProibido`; o simulador regista 0.
18. **Senha sentinela:** com um leitor falso que devolve `("utilizador-teste", "SENHA-SENTINELA-F5")` e o `caplog` em `DEBUG` (incluindo `httpx` e `httpcore`), um ciclo completo não deixa a sentinela no log nem em nenhuma exceção, e nada alcançável a partir da `FalhaComunicacao`, do `ErroDoServico` e do `ResultadoSubmissao` (argumentos, atributos, notas, causa, contexto, variáveis locais dos frames de `app/` no traceback) é um pedido, uma resposta ou uma exceção do `httpx`, nem contém a sentinela (E-173; `docs/planos/E-173_correcao.md`); o simulador vê-a no cabeçalho `AuthUser` (prova de que foi enviada).
19. `criar_cliente` no `simulado` nunca chama o leitor de credenciais (leitor falso que falha se for chamado).
20. Contexto TLS: com e sem `SNCAP_S3CP_CA` (o `cacert.pem` do `certifi`), `verify_mode == ssl.CERT_REQUIRED` e `check_hostname is True`; com o certificado, `get_ca_certs()` não vazio. E o `criar_cliente` do `pre_producao` liga ao cliente esse contexto com o `SNCAP_S3CP_CA` da configuração: com um espião no `httpx.Client` (que devolve um cliente com `MockTransport` do simulador) e um leitor falso, o espião é chamado uma vez, sem argumentos posicionais nem `transport`/`mounts`, com `verify` um `ssl.SSLContext` (`CERT_REQUIRED`, `check_hostname is True`) e, com um DER de um só certificado, `get_ca_certs(binary_form=True) == [der]`; uma submissão por esse cliente chega ao simulador (E-172; `docs/planos/E-170_E-172_correcao.md`, secção 5.2). **Nenhum pedido.**
21. Teste estático: nenhum ficheiro de `app/` contém `verify=False`, `CERT_NONE`, `check_hostname = False`, `_create_unverified_context`, `soap:address` lido do WSDL nem o anfitrião de produção (expressão `(?i)(?<!ppr-)ws\.s3cp`; o lote 8 muda esta parte do teste para admitir só a constante de produção); nenhum ficheiro de `tests/` contém `s3cp.unileo.gov.pt` (expressão `(?i)s3cp\.unileo\.gov\.pt`; os testes usam a constante importada). Os padrões do anfitrião e do domínio não distinguem maiúsculas (E-171). A leitura do `soap:address` procura-se no Python de `app/` pela `ast`, sem as docstrings, com as regras A (palavras do endereço em constantes `str` e `bytes`), B (nome do ficheiro WSDL nas constantes, salvo a atribuição `WSDL = …` de `app/envio/simulador.py`) e C (identificador `WSDL`, salvo a atribuição e as leituras dentro de `esquema_do_wsdl` no simulador), com os casos que passam e os que falham e o limite do detetor da secção 3.1 e da tabela 5.1 de `docs/planos/E-170_E-172_correcao.md` (E-170).
22. `ler_credencial` com um nome inexistente (`SNCAP_TESTE_INEXISTENTE_<uuid>`) → `CredencialEmFalta` com o nome na mensagem (só leitura; marcado para correr só no Windows).
23. O simulador recusa (HTTP 500 com SOAP Fault) um envelope sem `AuthUser`, com `SOAPAction` errado ou que não valida no esquema.

## 9. Lotes 3 a 8

### 9.1 Lote 3 — preparação e tabela `envio` (T5.7)

**Criar:** `Preparacao`, `Envio` e constantes (5.3); `app/envio/validados.py` com `preparar(config, fabrica, ficheiro_id, autor, substituir_sha256=None)` exatamente como a T5.7 do `docs/PLANO.md` (linha T5.7: última versão, `VALIDO` ou `COM_AVISOS`, cópia dos bytes do arquivo para `validados\<Versao.nome>` por temporário e `os.replace`, conferência do SHA-256 e do comprimento do caminho como `arquivar`; 013 e 014 → `VALIDADO_PARA_TDC` sem copiar; ficheiro diferente presente → só com confirmação que mostra os dois SHA-256; mesmo conteúdo → não escreve); linha de `preparacao` e auditoria `preparacao`; `ESTADOS_REVALIDAVEIS` alargado (F5-T12). Rota `POST /ficheiros/{id}/preparar`; botão no relatório; página de confirmação da substituição. A preparação também se recusa para um perfil sem catálogo (`Perfil.catalogo is None`: hoje o NT2026), com a mensagem "este perfil ainda não tem regras de conteúdo".

**Testes** (`tests/test_envio_validados.py`, mais os do relatório em `tests/test_web_envio.py`): os da linha T5.7 do `docs/PLANO.md` ("Testes: …"), mais: 24. revalidar um `PRONTO` dá o estado da validação e a auditoria; 25. revalidar `VALIDADO_PARA_TDC` idem; 26. a guarda da revalidação continua a recusar `ENVIADO` (estado posto à mão no teste); 27. um ficheiro de perfil sem catálogo (2027, `RECEBIDO`) não se prepara.

**Testes existentes que mudam:** os que verificam a mensagem ou o conjunto de `ESTADOS_REVALIDAVEIS` (o criador lista-os; só esses). `tests/test_web_origem.py`: o `instantaneo` passa a contar também `preparacao` e `envio` e a listar `validados`; o `amb` ganha um `envio_id` para os parâmetros `{envio_id}` (lote 5).

**Aditamento (2026-12-04, decisões da pessoa, P-54):** a cópia em `validados` sai quando o ficheiro deixa de estar `PRONTO` (revalidação, versão nova recebida), e, se a cópia gravada ao preparar não conferir, repõe-se o que lá estava, com auditoria. Plano: `docs/planos/F5_lote3_validados_plano.md` (decisões técnicas F5-T15 e F5-T16; o envio em produção fica para a P-55, lote 8).

### 9.2 Lote 4 — fila, prazo, confirmação e submissão (T5.4)

**Criar:** `app/normas/prazos.py` e `Perfil.prorroga_fim_de_semana` (F5-T14); `SNCAP_FERIADOS` no `Config`; `app/envio/fila.py` (F5-T13); `app/envio/servico.py::submeter_envio(config, fabrica, cliente, ficheiro_id, versao_id, sha256, autor)` com o bloqueio dos envios (`threading.Lock`), as guardas (estado `PRONTO`; versão e SHA-256 iguais aos da última `preparacao`; bytes de `validados\<nome>` com esse SHA-256; período não 013/014; nenhum envio em curso da mesma versão no mesmo modo) e a sequência da F5-T9; rotas e páginas da secção 5.4 (fila e confirmação). A confirmação mostra: modo (destacado), nome, tipo, ano, período, versão (número e origem), SHA-256, tamanho, resumo da validação (estado, n.º de erros, avisos e regras não verificadas), alterações da versão (lista das `alteracao`, se for `CORRECAO`; "nenhuma: envia-se o original do SAP byte a byte" se for `SAP`), prazo (data, prorrogação e motivo, marca dos feriados, aviso de fora de prazo da P-19), dependências não aceites, tentativas anteriores deste ficheiro com o estado, e a nota da D-55.

**Testes** (`tests/test_prazos.py`, `tests/test_envio_fila.py`, `tests/test_envio_servico.py`, `tests/test_web_envio.py`):

28. Os testes do prazo da linha T5.4 do `docs/PLANO.md` (011/2026 → 21/12/2026 com o motivo; 012 e T004/2026 → 20/01/2027; 004/2027 → 15/05/2027 sábado sem prorrogação; sintético sábado + segunda feriado → terça; sem lista para o ano → marca; nenhum literal de data de feriado em `app/`), mais 014, 013 e CPLC → sem prazo.
29. Fila: ordem da Tabela 2 num período sintético com os 15 tipos; T004 junto de 012; DODES com o DOREC sem envio aceite → aviso; com envio `ACEITE` do DOREC no modo atual → sem aviso; com envio aceite noutro modo → aviso.
30. Os testes da fila da linha T5.4 do `docs/PLANO.md` (014 nunca chega ao cliente; com erros não entra; SHA-256 diferente em `validados` não entra; bytes enviados = SHA-256 do ficheiro em `validados`; segunda versão do CPLC entra e é submetida com o mesmo `DesignacaoFicheiro`).
31. **Byte a byte:** um original do SAP sem alterações: o `Documento` que o simulador recebe é igual, byte a byte, ao ficheiro posto na `entrada`; uma versão `CORRECAO`: igual aos bytes dessa versão no arquivo.
32. Sem `confirmo=sim` → 409, o simulador regista 0, nenhuma linha `envio`; `versao_id` ou `sha256` antigos → 409; `GET` em `/ficheiros/{id}/enviar` não envia nada (o simulador regista 0).
33. Identificador de imediato: com a auditoria do envio forçada a falhar (substituída no teste), a linha `envio` tem o identificador e `ENVIADO`.
34. `erro_submissao` → `ERRO_SUBMISSAO` com o texto; `falha_rede` e `falha_depois_de_receber` → `FALHA_COMUNICACAO`, uma só submissão registada, e uma segunda confirmação mostra a tentativa anterior com o aviso de confirmar no portal; dois `POST` seguidos da mesma versão com o primeiro ainda `ENVIADO` → o segundo 409; um transporte de teste que lança `httpx.ConnectError` com causa `ssl.SSLCertVerificationError` → `FALHA_COMUNICACAO` com a mensagem do certificado da F5-T3.
35. Em `simulado` e `pre_producao` (este com cliente de simulador injetado), depois do envio o `Ficheiro.estado` continua `PRONTO` (F5-T5).
36. Um ficheiro `PRONTO` do período 014 (estado posto à mão) → a rota recusa, o simulador regista 0.
37. Senha sentinela (como o 18) ausente da base (todas as colunas de texto de todas as tabelas), do arquivo, de `validados` e do HTML de todas as páginas do envio.
37a. **Acrescentados em 2026-12-05** (E-184 a E-187; `docs/planos/E-184_E-188_correcao.md`, secção 5): resposta que não se grava (nova tentativa; identificador no resultado, no log, na auditoria e na página; nenhum "nada foi enviado"); o mesmo formulário depois de uma tentativa é recusado e uma confirmação nova envia; duplo clique concorrente com uma só submissão e o bloqueio seguro na verificação e na chamada; a guarda dos parâmetros da D-45 (XML ilegível, `Ano`/`Periodo` mal formados, documento de outro ficheiro); a contagem das não verificadas sem as regras `APP-`; `SNCAP_FERIADOS` recusa as outras formas ISO que o `date.fromisoformat` aceita.

**Testes existentes que mudam:** `tests/test_web.py::test_todas_as_rotas_get_tem_simulado_e_nada_externo` (valores para `{envio_id}` no lote 5; a confirmação recebe, em `valores_por_rota`, o id de um ficheiro `PRONTO`); `tests/test_web_origem.py::test_todas_as_rotas_post_recusam_pedidos_de_fora_e_nada_muda` (só os valores dos parâmetros novos e o `instantaneo` do lote 3; a contagem mínima sobe para as rotas novas).

### 9.3 Lote 5 — consulta em segundo plano e relatório (T5.5)

**Criar:** em `app/envio/servico.py`, `consultar_envio(...)` e `consultar_pendentes(config, fabrica, cliente, agora)` (F5-T7, F5-T10) e a passagem de `A_SUBMETER` a `FALHA_COMUNICACAO` no arranque (F5-T9); a tarefa no `lifespan` de `criar_app` ao lado da leitura periódica; rota `POST /envios/{id}/verificar`; página `GET /envios/{id}` com o relatório por regra (`Tipo`, `NumeroDaRegra` com ligação a `/catalogo` quando o código existe no catálogo do perfil, `Mensagem`, `ReferenteAosIDs` quando preenchido) e o relatório XML guardado; bloco "Envios" no relatório do ficheiro; `CLAUDE.md`, "Comandos": as variáveis novas (`SNCAP_MODO_ENVIO`, `SNCAP_S3CP_ENDERECO`, `SNCAP_S3CP_CA`, `SNCAP_SIMULADOR_CENARIO`, `SNCAP_SIMULADOR_ATRASO_S`, `SNCAP_FERIADOS`) e a credencial `SNCAP_S3CP_PPR`.

**Testes** (`tests/test_envio_consulta.py`, `tests/test_web_envio.py`):

38. Resposta demorada: `ENVIADO` → `EM_VALIDACAO_S3CP` → `ACEITE`, com `n_consultas` e os intervalos 30, 60, 120… entre `proxima_consulta_em` sucessivas; depois de seis consultas sem relatório o intervalo fica em 1800 s.
39. Rejeição → `REJEITADO`, com os `Registo` do relatório na página; `aceite_com_avisos` → `ACEITE_COM_AVISOS`; `tipo_desconhecido` → `RELATORIO_POR_LER`; `resultado_0` → continua pendente com a `Mensagem` guardada.
40. **Reinício a meio:** app A envia e é fechada; app B, com a mesma base e um simulador novo (mesmo relógio), consulta ao arrancar (`TestClient` como gestor de contexto, para o `lifespan` correr) e o envio termina `ACEITE` sem nova submissão.
41. Reinício durante a submissão, ou resposta que não se gravou (E-184): uma linha `A_SUBMETER` na base → ao arrancar, `FALHA_COMUNICACAO` com a mensagem da F5-T9 ("a resposta da submissão não ficou gravada: …"); nenhuma submissão.
42. Um envio `pre_producao` pendente não é consultado numa aplicação em `simulado` (e o contrário), e a página diz porquê.
43. "Verificar agora" consulta logo e redireciona (303) para o detalhe; num envio já final não consulta.
44. Falha de rede numa consulta: o envio continua pendente, com a mensagem, e o simulador não regista nenhuma submissão.

**Ponto de entrega do lote 5 e paragem A.** Além do habitual: capturas de texto (sem valores reais) da fila, da confirmação e do detalhe de um envio rejeitado, todos em `simulado`. A sessão principal mostra à pessoa como experimentar (`SNCAP_SIMULADOR_CENARIO`, `SNCAP_SIMULADOR_ATRASO_S`, com o servidor reiniciado) e pede: (a) a aprovação do ciclo em `simulado`; (b) a resposta às P-52 e P-53; (c) o certificado `inst-informatica CA`.

### 9.4 Lote 6 — testes na pré-produção (feito pela pessoa; nenhum agente contacta o servidor)

Pré-requisitos: lote 5 aprovado; o certificado do servidor, obtido como no guia (secção 7 do plano do certificado), com a impressão SHA-256 confirmada com a eSPap, por um canal que não seja esta rede, e guardado fora do projeto (por exemplo `%LOCALAPPDATA%\SNC-AP_Report\`); a credencial `SNCAP_S3CP_PPR` no PC.

Passos da pessoa (a sessão principal escreve-os para ela, a partir daqui): (1) no `.env`, `SNCAP_MODO_ENVIO=pre_producao`, `SNCAP_S3CP_ENDERECO=https://ppr-ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx`, `SNCAP_S3CP_CA=<caminho>`; (2) reiniciar o servidor e confirmar a faixa "pré-produção"; (3) preparar e enviar **um** ficheiro pequeno de 2026 já entregue (por exemplo o DTAS de 011); (4) esperar o relatório; (5) se correr bem, enviar mais dois ou três tipos (um BA, pelo tamanho); (6) voltar a `simulado` e reiniciar.

Registo (sessão principal, com o planeador): para cada envio, os parâmetros enviados, a forma do identificador, os valores de `EstadoDoFicheiro`, o tempo até ao relatório, se veio `Erro: …` ou SOAP Fault e o texto, e a `resposta_bruta` (copiada para `tests/fixtures_reais/ppr/`, fora do git, se a pessoa autorizar). Com isso fecham-se ou atualizam-se a P-20 (pontos 1 a 4) e as D-43, D-45, D-46. **Uma rejeição por regras cruzadas na pré-produção é esperável** (a pré-produção pode não ter os outros ficheiros da EDIA) e não é falha do cliente; o êxito do lote é o ciclo submissão → identificador → relatório lido. Qualquer diferença face ao contrato (formato de `Periodo`, DataSet, autenticação) é erro a registar em `docs/ERROS.md` e corrige-se com plano antes do lote 8.

### 9.5 Lote 7 — religação de DNS (só com resposta à P-52)

Com a resposta (a) da P-52: `TrustedHostMiddleware` do Starlette em `criar_app`, com `allowed_hosts` = `127.0.0.1`, `localhost` e o `SNCAP_ANFITRIAO` configurado (sem dependência nova); os `TestClient(...)` dos testes passam a `base_url="http://127.0.0.1"` (uma função em `tests/conftest.py`). Testes: `Host: exemplo.invalid` → 400 em `GET` e `POST`, nada muda; `127.0.0.1` e `localhost` → 200. `CLAUDE.md` ("Arquitetura", parágrafo F4a-T13) atualizado pela sessão principal. Pormenor em `docs/planos/E-131_correcao.md` 1.11.

### 9.6 Lote 8 — desbloqueio da produção e guia (só com resposta à P-53, lote 6 bem-sucedido e lote 7 feito)

Descrito para o calendário; o pormenor fecha-se num aditamento a este plano depois da resposta à P-53. Conteúdo previsto: (1) `SNCAP_MODO_ENVIO=producao` aceite só com endereço `https://` do anfitrião de produção (constante), credencial `SNCAP_S3CP_PRD` (nome a confirmar na P-53) e, se a pessoa o indicar, o certificado; (2) faixa de produção no ecrã, que não se confunde com as outras ("PRODUÇÃO: cada envio é uma entrega oficial ao Estado"); (3) no modo de produção, o `Ficheiro.estado` segue o envio (`ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO`), só enquanto a versão enviada for a última; uma versão nova do SAP ou do formulário dá o estado da validação (E-100, ponto 2) e o envio antigo continua a ser consultado sem mexer no ficheiro; o formulário e a revalidação passam a aceitar `REJEITADO`; (4) guia `docs/guia_modo_real.md` (T5.6): o que confirmar antes (P-20, D-43 a D-46 com o que o lote 6 mostrou), como a pessoa liga a produção, como volta a `simulado`, que ficheiros de 2027 não convertidos não se enviam (`PLANO.md` 5.1), e que nenhum passo é feito pela aplicação ou por um agente; (5) testes: a configuração de produção recusa-se sem cada condição; os estados do ficheiro com cliente de simulador injetado num `envio` marcado `producao` (sem nunca construir o transporte real); a ativação continua a ser feita só pela pessoa (restrição 2).

## 10. O que o validador verifica

1. Corre o `pytest` completo e cada teste novo nomeado neste plano; confirma que nenhum foi saltado por falta de reais com a pasta presente.
2. Salvaguarda: corre o teste 1 e, numa cópia no scratchpad, confirma que um teste que tente `httpx.get("https://exemplo.invalid")` falha pela salvaguarda.
3. Procura em `app/` e `tests/` os padrões do teste 21, e a sentinela em todo o repositório fora dos testes que a definem; confirma que nenhum ficheiro do projeto tem um elemento `Password` com conteúdo fora do simulador e desses testes.
4. Confere o contrato contra o WSDL pelas linhas citadas na secção 5.2 (não pela conclusão do criador).
5. Confere que nenhuma tabela existente ganhou colunas (`PRAGMA table_info` numa base criada pela versão anterior e aberta pela nova) e que a base da pessoa não foi aberta.
6. Confere as três guardas dos períodos 013 e 014 e que nenhuma rota nova muda estado com `GET`.
7. Confere que o modo `producao` é recusado e que nada no código o liga.
8. Lote 5: experimenta o ciclo em `simulado` com o `TestClient` (não com o servidor da pessoa), incluindo os cenários de falha.
9. Relata, sem corrigir.

## 11. Condições de paragem

- Fim do lote 5 (paragem A), como em 9.3.
- Qualquer necessidade de contactar o S3CP fora do lote 6, ou de ligar a produção fora do lote 8: pára e relata.
- Uma guarda de segurança (salvaguarda de rede, senha, TLS, períodos 013/014) que não se consiga testar como descrito: pára e relata.
- O mesmo erro a falhar depois de duas correções: bloqueio, relatado à pessoa.

## 12. Riscos

- **AI de T004 de 2026 com a AI-003** (P-48): se o AI de T004 ficar `COM_ERROS` como os de 2025/004 e 2026/003, a aplicação não o deixa preparar nem enviar (MEGA_PROMPT §8.6), e esse ficheiro vai pelo portal, salvo resposta à P-48 antes de 20/01/2027.
- **Sem o certificado**, o lote 6 não se faz e a produção não se desbloqueia (a do servidor de produção pode ter outra autoridade: confirmar no lote 6 ou na P-53).
- **Formatos por confirmar** (D-45, D-46): o lote 6 é o primeiro contacto; uma diferença pede plano de correção antes do lote 8.
- **E7a depois da Fase 5** (decisão de 2026-12-03): o primeiro envio em produção de 012 faz-se sem as regras entre ficheiros do NT2017, que aparecem como "não verificada pela aplicação"; a resposta de 2026-11-30 pedia-as "antes do envio por webservice". Pergunta na P-53, ponto 3.
- **Vários PC** (P-28): a base é de cada PC; um envio feito noutro PC ou no portal não aparece.
- **Ficheiros de 2027:** a preparação recusa perfis sem catálogo (hoje o NT2026). Quando a E4, parte B, ligar o catálogo NT2026 (P-50 (b)), um ficheiro de 2027 "à moda de 2017" pode ficar `VALIDO` e ser enviado, e o S3CP rejeita-o: o plano da parte B da E4 (ou da E5) tem de tratar a preparação desses ficheiros.

## 13. Correções ao `docs/PLANO.md` (para a sessão principal aplicar)

| # | Onde | Correção |
|---|---|---|
| C-F5-1 | Fase 5, "Posição" | Substituir pela decisão de 2026-12-03 (antes da E7a; objetivo P-32 (b); testes na pré-produção); plano de tarefa `docs/planos/F5_plano.md` |
| C-F5-2 | T5.3 | "respostas a partir dos 37 relatórios reais distintos (cópia em `tests/fixtures_reais/relatorios/`)" → relatórios sintéticos fictícios no simulador (F5-T4); os reais (`tests/fixtures_reais/2026_plana/`, 43 ficheiros com os duplicados `(1)`) servem para o teste do leitor (teste 13). Os reais estão fora do git e não existem nos outros PC |
| C-F5-3 | T5.2 e DT-08 | Credencial do Gestor de Credenciais do Windows (F5-T2), não variáveis de ambiente; modo `pre_producao` com endereço da pré-produção (F5-T1); certificado por configuração (F5-T3) |
| C-F5-4 | T5.4, T5.5 | Os estados `ENVIADO` … `REJEITADO` do ficheiro só no modo de produção; nos modos de teste ficam no `envio` (F5-T5) |
| C-F5-5 | "Revalidação a pedido (E-100)" | Decidido: F5-T12 (ponto 1) e lote 8 (ponto 2) |
| C-F5-6 | Riscos da Fase 5 | "sem ambiente de testes" deixa de ser verdade (pré-produção; P-20, nota de 2026-12-03); acrescentar os riscos da secção 12 |
| C-F5-7 | Perguntas da Fase 5 | Acrescentar P-48 (AI de T004), P-52 e P-53; a P-32 está respondida (b) |

## 14. Alteração da F5-T7 (2026-12-04)

Decisão da pessoa (F5-T7, secção 4.2): sem "Erro", um `Tipo` desconhecido dá `RELATORIO_POR_LER` mesmo com "Aviso". Hoje `ler_relatorio` (`app/envio/contrato.py`) testa `"aviso"` antes do desconhecido (I-94). `docs/DECISOES.md` (F5-T7 e nota à I-94) já está atualizado: o criador não lhe mexe.

**Mudar** (só `ler_relatorio` e a sua docstring, `app/envio/contrato.py`): a classificação passa a esta ordem, com `tipos` como hoje (`_tipo_normalizado`):

1. `"erro" in tipos` → `REJEITADO`;
2. `not tipos` → `RELATORIO_POR_LER`, motivo "relatório sem registos";
3. algum `t` fora de {`"erro"`, `"aviso"`, `"informação"`} → `RELATORIO_POR_LER`, motivo "Tipo de registo desconhecido";
4. `"aviso" in tipos` → `ACEITE_COM_AVISOS`;
5. senão → `ACEITE`.

Os motivos mantêm o texto de hoje. Nada mais muda (leitura do XML, `RegistoRelatorio`, `ReferenteAosIDs`).

**Testes** (`tests/test_envio_contrato.py::test_classificacao_do_relatorio`, acrescentar ao `parametrize`; os 13 casos existentes ficam):

| Caso | `tipos` | Estado |
|---|---|---|
| Desconhecido + Aviso | `("Outro", "Aviso")` e `("Aviso", "Outro")` | `RELATORIO_POR_LER` |
| Desconhecido + Erro | `("Outro", "Erro")` e `("Aviso", "Outro", "Erro")` | `REJEITADO` |
| Desconhecido + Informação | `("Outro", "Informação")` | `RELATORIO_POR_LER` |
| Vazio + Aviso | `("Aviso", "")` | `RELATORIO_POR_LER` |
| Só Aviso | `("Aviso",)` | `ACEITE_COM_AVISOS` |

No mesmo teste, quando o estado é `RELATORIO_POR_LER` e há registos, `lido.motivo == "Tipo de registo desconhecido"`.

**Lote 2 (simulador, ainda por fazer):** o relatório do cenário `tipo_desconhecido` traz um `Tipo` desconhecido e um `Aviso`, sem `Erro`; o teste 39 continua a esperar `RELATORIO_POR_LER`.

**Relatórios reais.** O teste 13 (`test_relatorios_reais_leem_se_e_os_rejeitados_batem_com_a_contagem`) não muda e continua a exigir que nenhum dos 43 dê `RELATORIO_POR_LER`. Conferido pelo planeador em 2026-12-04 (leitura de `tests/fixtures_reais/2026_plana/*_RELATORIO*.XML`): os 43 só têm `Tipo` `Informação`/`informação`, `Aviso` e `Erro`, por isso a alteração não muda a classificação de nenhum.

**O que o validador verifica:**

1. `pytest` completo, com `tests/fixtures_reais/` presente; o teste 13 corre (não é saltado) e passa.
2. Mutações, uma de cada vez, numa cópia do projeto no scratchpad (nunca na árvore real), correndo `tests/test_envio_contrato.py`; cada uma tem de fazer falhar pelo menos o caso indicado:
   - M1: passo 4 antes do passo 3 (a ordem de I-94) → falha Desconhecido + Aviso;
   - M2: passo 3 antes do passo 1 → falha Desconhecido + Erro;
   - M3: condição do passo 3 trocada por `False` → falham Desconhecido + Aviso e Desconhecido + Informação;
   - M4: `"informação"` retirado do conjunto do passo 3 → falham os casos `ACEITE` e o teste 13 (com os reais);
   - M5: condição do passo 4 trocada por `False` → falha Só Aviso.
3. Confere que só mudaram `app/envio/contrato.py` e `tests/test_envio_contrato.py`.
