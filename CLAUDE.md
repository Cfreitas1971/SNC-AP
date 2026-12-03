# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

> Interface, mensagens, código, comentários e documentação em **português de Portugal**. Os termos do domínio mantêm os nomes oficiais dos XML (`Organica`, `FonteFinanciamento`, `ID_Registo`, …).

## O que é

Aplicação interna da equipa de SNC-AP da EDIA (NIF `503450189`) para o reporte ao S3CP (UniLEO): recebe os XML gerados pelo SAP, valida-os (nomenclatura, XSD, regras de conteúdo), converte-os da NT 1/2017 para a NT 1/2026 enquanto o SAP não é adaptado, permite corrigir DTAS, DDORC e DFC por formulário e envia-os por webservice, sempre com confirmação humana. Meta: entregar o reporte de janeiro de 2027 (prazo 15/02/2027) sem editar XML à mão.

**A especificação completa é o [MEGA_PROMPT.md](MEGA_PROMPT.md).** Este ficheiro guarda só o que tem de estar presente em todas as sessões. Antes de trabalhar numa área, lê a secção correspondente do MEGA_PROMPT (§4 factos verificados, §7 arquitetura, §8 requisitos, §9 fases).

**Correções ao MEGA_PROMPT.** A leitura das fontes na Fase 0 corrigiu factos do §4, do §7.1, do §8 e do §11. Estão em [docs/PLANO.md](docs/PLANO.md), secção 3, e prevalecem sobre o MEGA_PROMPT até a pessoa o atualizar (a hierarquia das fontes manda). As dúvidas e as perguntas em aberto estão em [docs/DUVIDAS.md](docs/DUVIDAS.md).

## Estado

**Atualização de 2026-12-03 (prevalece sobre o parágrafo seguinte onde o contradiz):** a pessoa aprovou a E6a (DDORC e DFC). Nova prioridade: a Fase 5 (envio por webservice) avança já, com testes na pré-produção (restrição 1), com o objetivo da P-32 (b), enviar dezembro de 2026 por webservice. A E7a fica depois. WSDL da pré-produção em `docs/webservice/catalogoEE3A77_ppr.wsdl`, com o mesmo contrato do de produção (só muda o anfitrião). Pendente antes do primeiro envio de teste: o certificado `inst-informatica CA` (MFII), por canal fidedigno, para o cliente validar o `https://` (ver as notas de 2026-12-03 na P-20 de `docs/DUVIDAS.md`). Por fazer: atualizar o `docs/PLANO.md` §5.1 e a P-32 com esta decisão. A pessoa tem poucos tokens: trabalho em passos curtos.

Em 2026-12-01 a **etapa E6a (Fase 4, parte NT2017: formulários; planos `docs/planos/F4a_plano.md` e `docs/planos/F4a_lotes2e3_plano.md`) tem o formulário DTAS do NT2017 feito, verificado e aprovado pela pessoa para 011, e os lotes 2 (DDORC) e 3 (DFC) em execução, autorizados pela pessoa em 2026-12-01**: DDORC editável só na coluna n-1 das 76 rubricas (resposta da pessoa, leitura (c) da D-71); DFC só `DFCX08` e `DFCX09` na coluna N-1 (correção da pessoa em 2026-12-01, I-84: «o saldo que se pretende alterar é o n-1 (saldo de gerencia anterior) OU SEJA O n1»). A pessoa respondeu à P-49 com (c): o catálogo NT2026 (E4, parte A, `docs/planos/E4_catalogo_nt2026_plano.md`) adianta-se em paralelo sem colidir com a E6a, que tem prioridade. **A parte A está feita e verificada**: 298 registos em `app/normas/rascunho_nt2026/regras.yaml` (rascunho não ligado a nenhum perfil; descrições literais conferidas por duas extrações do PDF), com o teste `tests/test_catalogo_nt2026.py`; a parte B (ligar ao perfil, página `/catalogo`) espera pela paragem da E6a e pelas P-50 e P-51. **Os lotes 2 e 3 da E6a estão feitos e verificados em 2026-12-01, com as correções E-149 a E-157 fechadas (`pytest` completo: 1165 passaram, 0 saltados, com os reais presentes, em 9 corridas do validador). A E6a está na paragem: a pessoa experimenta o DDORC e o DFC no navegador e decide se os aprova.** Resposta da pessoa de 2026-11-30, citada à letra por inteiro em `docs/DUVIDAS.md` (nota "Estado em 2026-11-30, mais tarde"; em parte na P-33 e na D-71): DDORC e DFC só com os campos do ano anterior; regras entre ficheiros do NT2017 antes do envio por webservice; NT2026 depois. Nova ordem (`docs/PLANO.md` §5.1): E6a (DDORC, DFC) → E7a (regras entre ficheiros do NT2017) → E3 (Fase 5) → E4, E5, E6b; a E7a só arranca com nova indicação. A pessoa mandou arrancar a E6a em 2026-11-30, o que vale como aprovação da E2 para avançar, sem dar por aceites a revisão do catálogo, a análise do `analise_nt2017.tsv`, as P-36 a P-41 e P-43 a P-48, os A-23 a A-38, as F2-T1 a F2-T12 e as I-26 a I-54. Respondeu também à P-42 (DAPL-002 passa a aviso no NT2017) e à P-39, ponto 4 ((4.1)(a) a E6a começa já; (4.2)(b) o formulário DTAS tem de servir os dados de novembro, 011). Fases 0 e 1 fechadas; E2 (Fase 2, NT2017) feita a 30/11. **Feito na E6a: lote 0 (P-42), lote 1 (mecanismo comum `app/correcao/` e formulário DTAS) e as correções E-143 a E-146 (botão «Revalidar» também sem resultados de regras; só dígitos ASCII em nomes, valores e `versao_base`). Feitos e verificados: tarefa 0 (aviso P-38 fora do DTAS), lotes 2 e 3; não avançar para a E7a, para a parte B da E4 nem para a Fase 5 sem nova indicação.** P-40: [E] e [H] do DTAS calculados é pressuposto aceite tacitamente, por confirmar; muda-se pelo `app/normas/nt2017/formularios.yaml` e pelas expectativas dos 21 testes marcados `p40`. As decisões F4a-T1 a F4a-T13 e as I-55 a I-73 estão assumidas, à espera de aprovação; F4a-T14 a F4a-T20 estão no plano dos lotes 2 e 3.

- Código em `app/` (`core`, `normas`, `rececao`, `validacao` com `regras/`, `correcao`, `web`), `scripts/` (gerador dos XSD de trabalho, cópia dos reais, `validar_reais.py`), `arrancar.py` e `tests/` (1165 testes no último `pytest` completo, que já incluem os 25 de `tests/test_catalogo_nt2026.py`; sem `tests/fixtures_reais/` os dos reais são saltados). Os formulários DTAS, DDORC e DFC abrem-se no relatório de um ficheiro do perfil NT2017 ("Corrigir no formulário"; DTAS aprovado para 011, DDORC e DFC por aprovar); a versão de correção mantém a forma do ficheiro de partida, byte a byte, fora dos campos alterados. Os pedidos vindos de outros sítios com método que não seja GET, HEAD ou OPTIONS são recusados (F4a-T13); o servidor que já está a correr só assume o código novo depois de reiniciado. Verificado pelo validador: catálogo NT2017 com 261 regras (`app/normas/nt2017/regras.yaml`, descrições literais), 72 implementadas no nível 3, cada uma com um caso que passa e um que falha, mais `APP-TAB-01` e `APP-ID-01`; nenhuma regra não implementada aparece como "passou"; página `/catalogo`; revalidação a pedido. Nos 99 reportes reais: 0 erros de estrutura; VALIDO 66, COM_AVISOS 31, COM_ERROS 2 (AI-003 em 2 AI, à espera de análise com a pessoa: P-48; os 9 DAPL ficam `COM_AVISOS` pela DAPL-002, decisão P-42); os avisos DOREC-001 e DODES-037 dos relatórios do S3CP reproduzem-se. A lista com valores está só em `tests/fixtures_reais/fase2_nt2017/` (fora do git).
- O catálogo NT2026 (T2.2) está em rascunho (E4, parte A); a ligação ao perfil e as regras do NT2026 ficam para a parte B e para a E4.
- `docs/planos/F1_plano.md`, `docs/planos/F2_plano.md`, `docs/planos/F4a_plano.md`, `docs/planos/F4a_lotes2e3_plano.md` e `docs/planos/E4_catalogo_nt2026_plano.md`: planos de tarefa. `docs/DECISOES.md`: F2-T1 a F2-T12, I-26 a I-54, F4a-T1 a F4a-T13 e I-55 a I-73, assumidas à espera de aprovação.
- `docs/PLANO.md`: plano das Fases 1 a 7 e §5.1 revisto com a resposta da pessoa de 2026-11-30 (ordem E6a → E7a → E3 → E4, E5, E6b → E7).
- `docs/DUVIDAS.md`: 76 dúvidas, perguntas P-01 a P-51 e pressupostos A-01 a A-54 (contagens e estados de cada pergunta no "Resumo" do próprio ficheiro).
- `docs/ERROS.md`: o registo de erros (E-001 a E-148).
- `docs/leituras/` (fora do git) e `docs/webservice/` (o WSDL).

Git local criado, sem remoto e **sem commits**: o primeiro commit espera pela identidade git e pelas respostas aos A-21 e A-22 (`dados/` e `.claude/` no git). Atualiza esta secção no fim de cada fase.

## Restrições invioláveis

1. **Nunca invocar os métodos do webservice real (produção) do S3CP**: uma submissão é uma entrega oficial ao Estado. O único contacto admissível com a produção é descarregar o WSDL, e só depois de a pessoa o confirmar nessa sessão. **Exceção (pessoa, 2026-12-03):** a pré-produção `https://ppr-ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx`, com o utilizador `503450189_teste`, não conta como entrega e pode usar-se para testar o envio (Fase 5). A senha nunca se escreve em ficheiros: vem do Gestor de Credenciais do Windows. Testes automáticos (`pytest`) usam só o simulador local.
2. O modo real é ligado **pela pessoa**, por configuração. Nunca o ligues, nem em testes.
3. `dados/` e a pasta do OneDrive são **só leitura**.
4. **O original do SAP é intocável**: guarda-se como chegou, com SHA-256. Um ficheiro sem alterações é enviado byte a byte; qualquer alteração cria uma versão nova.
5. **Nada é corrigido em silêncio**: cada conversão ou correção regista campo, valor anterior, valor novo, autor, data e justificação.
6. **Nunca inventar dados contabilísticos.** Mapeamento ou valor em falta bloqueia e pede-se à equipa; não há valores por omissão em campos de negócio sem aprovação.
7. Valores monetários em `Decimal`, nunca `float`. Saída com ponto decimal e exatamente 2 casas.
8. Credenciais fora do código, do repositório e dos logs (Gestor de Credenciais do Windows ou variáveis de ambiente).
9. Dados reais fora do git: `tests/fixtures_reais/`, pastas de trabalho, base de dados e `.env` no `.gitignore`.
10. O servidor web escuta em `127.0.0.1` por omissão.
11. Períodos 13 e 14 são validados e **nunca enviados** por webservice (seguem para o Tribunal de Contas pelo eContas).

## Fontes de verdade

| Fonte | Caminho |
|---|---|
| Normas, XSD e tabelas fonte | `dados\NT2017` e `dados\NT2026` |
| XML reais entregues em 2026 (e, na subpasta `Report\`, relatórios de aceitação do S3CP) | `C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026` |
| Referência de design | `C:\Dev\EDIA\DKPI` (`DESIGN-SYSTEM.md`, `static\style.css`, `static\fonts\`) |
| WSDL do webservice do S3CP (descarregado com autorização da pessoa; não voltar a descarregar sem nova confirmação) | `docs\webservice\catalogoEE3A77.wsdl` |

- **Hierarquia em caso de conflito:** documentos da NT 2026 > documentos da NT 2017 > MEGA_PROMPT. Se um ficheiro real aceite pelo S3CP contradisser um documento, não escolhas: regista em `docs/DUVIDAS.md` e pergunta.
- Os XML reais copiam-se para `tests/fixtures_reais/` (fora do git) antes de serem usados.
- Os nomes em `dados/` não são uniformes: extensões `.xsd` e `.XSD` misturadas, um ficheiro com espaço no nome (`RubricasDDORC_Desde 2019.xml`) e um PDF duplicado com `(1)`. Não assumas um padrão de nome; lista a pasta.
- Design: os tipos de letra do DKPI estão vendorizados em `static\fonts\`. Adotar um tipo é copiá-lo, nunca um `<link>` para fora — a aplicação corre sem Internet.

## Comandos

Desenvolvimento (na raiz do projeto, PowerShell 5.1; não há `&&` nem `||`):

- Ambiente: `py -3.12 -m venv .venv` (ou o `python.exe` do Python 3.12 do PC); depois `& .\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
- XSD de trabalho e tabelas dos perfis (gera `app\normas\nt2017`, `app\normas\nt2026` e `app\normas\CORRECOES.md`; só lê `dados\`): `& .\.venv\Scripts\python.exe scripts\gerar_xsd_trabalho.py`.
- Ficheiros reais para os testes (só lê a origem; destino `tests\fixtures_reais\2026_plana`, fora do git; aborta se o destino não estiver ignorado): `& .\.venv\Scripts\python.exe scripts\copiar_fixtures_reais.py 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'`.
- Validar os reportes reais pelo catálogo (Fase 2): `& .\.venv\Scripts\python.exe scripts\validar_reais.py` (escreve só em `tests\fixtures_reais\fase2_nt2017\`, fora do git; `--registo` cria a lista para análise se não existir e, se já existir, só acrescenta as combinações novas). O PyYAML do catálogo vem do `requirements.txt`: não há passo novo no ambiente.
- Servidor: `& .\.venv\Scripts\python.exe arrancar.py` (escuta em `127.0.0.1:8000`; envio sempre `simulado`; lê a pasta de entrada ao arrancar e depois a cada `SNCAP_INTERVALO_LEITURA_S` segundos; o botão "Ler a pasta de entrada agora" lê a pedido; a página `/catalogo` mostra o catálogo de regras e, no relatório de cada ficheiro, o botão «Revalidar com o catálogo atual» revalida a última versão a partir do arquivo; no relatório de um DTAS, DDORC ou DFC do perfil NT2017, «Corrigir no formulário» abre o formulário de correção, que grava uma versão `CORRECAO`, com justificação, e a revalida).
- Atalhos de duplo clique na raiz: `arrancar_servidor.bat` (usa o venv de `%LOCALAPPDATA%\SNC-AP_Report\venv` ou, na falta dele, o `.venv`; lê anfitrião e porta da configuração; não arranca se a porta estiver ocupada; abre o navegador) e `parar_servidor.bat` (só para o processo do `arrancar.py` que escuta nessa porta).
- Todos os testes: `& .\.venv\Scripts\python.exe -m pytest` (sem `tests\fixtures_reais\`, os testes com ficheiros reais são saltados e contados no resumo).
- Um teste: `& .\.venv\Scripts\python.exe -m pytest tests\test_config.py::test_<nome>`.

Configuração (`app\core\config.py`): variáveis `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_VALIDADOS`, `SNCAP_PASTA_ARQUIVO`, `SNCAP_BASE_DADOS`, `SNCAP_ANFITRIAO`, `SNCAP_PORTA`, `SNCAP_INTERVALO_LEITURA_S`, ou um `.env` na raiz (as variáveis prevalecem). Por omissão: pastas `entrada`, `validados`, `arquivo` dentro do projeto; base em `%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3`. Caminhos relativos contam a partir da raiz do projeto, não do diretório corrente. Dentro do projeto só se aceitam as pastas `entrada`, `validados` e `arquivo` (ou subpastas delas), que o `.gitignore` exclui; a base de dados nunca fica dentro do projeto. As três pastas são separadas (nenhuma igual a outra nem dentro de outra) e a base não fica dentro de nenhuma delas. O `.env` grava-se em UTF-8 (no PowerShell 5.1, `Out-File -Encoding utf8`; o `>` grava em UTF-16, que a aplicação recusa); `SNCAP_PORTA` vai de 1 a 65535. O caminho da pasta do arquivo tem, no máximo, 147 carateres (limite de 260 do Windows).

Posto de trabalho (o código está numa partilha de rede; cada pessoa corre a aplicação no seu PC):

- O `.venv` da pasta do projeto não serve noutro PC (guarda o caminho do Python que o criou). Em cada PC, uma vez: `py -3.12 -m venv "$env:LOCALAPPDATA\SNC-AP_Report\venv"`; depois `& "$env:LOCALAPPDATA\SNC-AP_Report\venv\Scripts\python.exe" -m pip install -r "<raiz na partilha>\requirements.txt"`.
- Arrancar: `& "$env:LOCALAPPDATA\SNC-AP_Report\venv\Scripts\python.exe" "<raiz na partilha>\arrancar.py"`.
- A base fica no disco local do PC; as pastas de trabalho são as da partilha (D-55). Pressupostos por confirmar: P-28.

O que já está decidido: Python 3.12 (instalado: 3.12.10), FastAPI + Uvicorn, Jinja2 com JavaScript simples, `lxml`, SQLAlchemy com SQLite por omissão (fora do OneDrive, modelo compatível com PostgreSQL), `pytest`.

O shell é o PowerShell 5.1: não há `&&` nem `||`; encadeia com `;` ou `if ($?) { … }`.

## Arquitetura — o que atravessa vários módulos

A estrutura de pastas proposta está no MEGA_PROMPT §7.2. As ideias que a organizam:

- **Perfis de norma.** A norma aplicável decide-se pelo `Ano` do cabeçalho: até 2026 → NT2017, a partir de 2027 → NT2026 (a prestação de contas de 2026, períodos 13 e 14, fica no perfil antigo). Cada perfil junta XSD de trabalho, tabelas fonte, catálogo de regras, prazos e periodicidades. Nenhum `if ano >= 2027` espalhado pelo código.
- **XSD de trabalho.** Os XSD originais não carregam num validador standard (foram escritos para o motor de regex do .NET). Valida-se contra cópias corrigidas, **geradas por script** a partir dos originais, com cada correção documentada (P1 a P7, MEGA_PROMPT §4.1). Nunca editar os originais nem as cópias à mão.
- **Validação por níveis**, parando no primeiro com erros estruturais: nomenclatura e cabeçalho → XSD → regras dentro do ficheiro → (Fase 7) regras cruzadas.
- **Catálogo de regras** com todas as regras dos dois documentos, implementadas ou não. Uma regra não implementada aparece no relatório como **"não verificada pela aplicação"**, nunca como "passou".
- **Conversor 2017 → 2026 isolado e removível**, ligado por tipo de ficheiro. É uma ponte de meses: nada fora de `conversao/` deve depender dele.
- **Ciclo de vida e versões.** `RECEBIDO` → (`CONVERTIDO`) → `COM_ERROS` | `COM_AVISOS` | `VALIDO` → (`CORRIGIDO`) → `PRONTO` → `ENVIADO` → `EM_VALIDACAO_S3CP` → `ACEITE` | `ACEITE_COM_AVISOS` | `REJEITADO`; os períodos 13 e 14 terminam em `VALIDADO_PARA_TDC`. O nome do ficheiro é sempre o oficial: as versões distinguem-se na base de dados e no arquivo, nunca por sufixos.
- **Envio.** Modo `simulado` por omissão e sempre visível no ecrã. Guarda-se de imediato o identificador devolvido por `Submeter_Ficheiro` e consulta-se o estado em segundo plano com `Obter_RelatorioDoFicheiroSubmetido`, de forma que sobreviva a um reinício. Em falha de rede **não há reenvio automático**.
- **Pedidos de outros sítios (F4a-T13, E-131).** Um só middleware em `criar_app` (`app/web/main.py`; a regra em `app/web/origem.py`) recusa com 403, antes de a rota correr, os pedidos com método que não seja `GET`, `HEAD` ou `OPTIONS` vindos de outra página: aceita só `Sec-Fetch-Site` `same-origin` ou `none` e, na falta dele, `Origin` igual a `<esquema>://<Host>`; sem nenhum dos dois (o `TestClient`, um script local) aceita. Regras de desenho que daqui decorrem: (1) nenhuma rota que mude estado aceita `GET` (os `GET`, `HEAD` e `OPTIONS` passam sem verificação); (2) nenhuma página define `Referrer-Policy: no-referrer` nem `<meta name="referrer" content="no-referrer">` (um navegador sem `Sec-Fetch-Site` mandaria `Origin: null` nos pedidos da própria aplicação, e seriam recusados); (3) uma rota `POST` nova, como a do envio da Fase 5, não leva verificação própria: fica protegida pelo middleware e entra sozinha em `tests/test_web_origem.py::test_todas_as_rotas_post_recusam_pedidos_de_fora_e_nada_muda`. Não protege contra a religação de DNS (`docs/planos/E-131_correcao.md` 1.11): tratar antes do envio real, com decisão da pessoa.

## Armadilhas já verificadas

As que vêm do MEGA_PROMPT §4 foram testadas com `lxml` sobre os ficheiros reais; as marcadas "(Fase 0)" vêm da leitura das fontes (`docs/PLANO.md`); as marcadas "(Fase 1)" foram confirmadas pelos testes da Fase 1, que se citam; as marcadas "(Fase 2)" vêm da implementação das regras de conteúdo e remetem para `docs/DUVIDAS.md` e `docs/ERROS.md`. Não as redescubras; as que ainda não têm teste, transforma-as em testes.

- **O XSD de 2026 não deteta ficheiros "à moda de 2017"**: os campos novos são facultativos no esquema e a obrigatoriedade está nas regras de conteúdo. A deteção do formato antigo faz-se pela ausência dos campos novos. Exceções (Fase 0; confirmadas na Fase 1): o DPPI real traz os quatro campos `Nivel…`, eliminados em 2026, e o EC real tem valores negativos que `DecimalS3CPPositivo` recusa; com o `Ano` mudado para 2027, só os 3 DPPI e os 3 EC reais falham no XSD de 2026, e só por essas causas (`tests/test_xsd_trabalho.py::test_l_teste_4_2_so_xsd`; `tests/test_validacao_xsd.py::test_teste_4_2_pelo_validador_completo`).
- Na NT 2026 (dados a partir de 2027), BLC, DR, DAPL e DFC passam a trimestrais (períodos obrigatórios 003, 006, 009, 012 e 014; os outros meses são facultativos) mas **mantêm o `M`** no nome do ficheiro. AI, AFT e PI usam `T` (001 a 004 e 014). Nos dados de 2026 (perfil NT2017) os quatro são mensais.
- O CPLC real chama-se `5034501892026000ACPLC.xml` e o S3CP aceitou-o com esse nome em 20/02/2026 (relatório na subpasta `Report\`), embora a regra escrita na norma seja `NIF+AAAA+MM+DD+CPLC`. Resposta da pessoa (P-03, que resolve a D-01): o CPLC de 2027 é `5034501892027000ACPLC.xml`, o primeiro da fila no arranque do ano; volta a enviar-se com o mesmo nome, como versão nova, sempre que houver contas locais novas; a forma com mês e dia é aceite com aviso. As duas formas do mesmo ano na `entrada` ao mesmo tempo → nenhuma é recebida até ficar só uma (pressuposto A-19). Em aberto: se no arranque do ano se envia também um CPLC do ano N-1 (CPLC-005; P-34, D-26). Testes (Fase 1): `tests/test_nomenclatura.py::test_cplc_com_mes_e_dia_so_da_aviso`, `tests/test_rececao.py::test_dois_nomes_do_mesmo_reporte_nao_criam_versoes`.
- O BA tem cerca de 4 MB numa só linha e valores numéricos com espaços à esquerda (`Debito`, `Credito`, IDs), que o XSD aceita. Num campo de texto, como a `Rubrica` do DTAS (`xs:normalizedString`), o espaço à esquerda é erro (Fase 1: `tests/test_validacao_xsd.py::test_espaco_a_esquerda_numa_rubrica_e_erro`).
- Há extensões `.XML` em maiúsculas, ficheiros `_ant` e `.HTML` na pasta real: a receção ignora o que não é reporte e lista o que ignorou. Há também (Fase 0) 43 relatórios do S3CP (`*_RELATORIO.XML`, alguns com `(1)`) na subpasta `Report\`, reportes de 2025, e um `.HTML` que é na verdade XML de DODES. A pasta tem 3 EC e 3 DPPI (períodos 008 a 010).
- No BLC de 2026 a `Rubrica` é `xs:string`: a validade verifica-se contra a tabela fonte, não pelo esquema.
- No DTAS, o antigo intervalo "< 90 dias" não se reparte por dedução para os três intervalos novos: é a equipa que preenche. O novo `Maior90Dias` também não é a soma exata dos três antigos de 90 dias para cima: o dia 90 passou para `]60–90]` (Fase 0).
- Webservice (Fase 0): manda o WSDL `docs/webservice/catalogoEE3A77.wsdl`. `Submeter_Ficheiro(Ano, TipoFicheiro, Periodo, DesignacaoFicheiro, Documento)` devolve texto (o identificador, ou `Erro: …`); `Obter_RelatorioDoFicheiroSubmetido(IdentificadorDoFicheiro)` devolve um DataSet (`Resultado`, `EstadoDoFicheiro`, `NomeDoFicheiro`, `Relatorio`, `Mensagem`). A autenticação é o cabeçalho SOAP `AuthUser` (`UserName`, `Password`), não WS-Security. O `soap:address` do WSDL é `http://`: nunca usar esse endereço; o do modo real vem da configuração, em `https://`.
- XSD de trabalho (Fase 0): os `xs:include` de 2017 têm duas grafias (`.XSD` em 13 ficheiros, `.xsd` em AFT e AI); na P7, `Programa` só é numérico no DOREC (em BA e DODES já é `StringAlfaNum3`).
- Relatórios reais do S3CP (Fase 0): `ReferenteAosIDs` vem sempre vazio; não há campo de aceite ou rejeitado (rejeitado = há um `Registo/Tipo` `Erro`); `Tipo` aparece como `Informação`, `informação`, `Aviso` e `Erro`; o aviso de sequencialidade vem com `NumeroDaRegra` `0`; as regras identificam-se pelo código, nunca pelo texto.
- Regras de 2026 (Fase 0): 272 regras mais VG-000 a VG-022. Os 275 do MEGA_PROMPT §8.2 contam DOREC-017, DPPI-004 e DPPI-005, que foram eliminadas.
- DAPL (Fase 2): os 9 DAPL reais da pasta (8 de 2026 e 1 de 2025) não trazem `DAPL17` nem `DAPL18`, que a tabela do perfil tem e a DAPL-002 exige (mesmo a zero). Só há relatório do S3CP para os de 2026/008, 009 e 010, os três aceites (o de 008 não está na pasta); os outros 7 não têm relatório. Por decisão da pessoa (P-42, 2026-11-30), a DAPL-002 é aviso no perfil NT2017: estes DAPL ficam `COM_AVISOS` (D-60).
- DDORC (Fase 2): as fórmulas que nenhuma regra numerada escreve não fecham nos DDORC reais de 001, 002 e 010. Não se corrigem nem se tornam regra (D-17, D-39).
- CPLC (Fase 2): a CPLC-002 lida à letra (cada antepassado de uma conta local existe como conta local) dá erro em 33 contas locais do CPLC real, que o S3CP aceitou; a CPLC-007 e a CPLC-010, lidas à letra, já são garantidas pelo XSD. As três ficam "não verificada pela aplicação" até se lerem com a pessoa (D-61, P-43).
- AI (Fase 2): em 2 dos 3 AI reais (2025/004, sem relatório; 2026/003, aceite pelo S3CP), a linha do total do quadro das diminuições não acompanha as rubricas, e a AI-003, que a inclui, dá erro nos dois, só nessa linha. Leitura da norma por esclarecer; a regra fica como está (D-67, P-48; E-106).
- Linhas de XSD (Fase 2): ao citar uma linha, diz de que ficheiro é. O XSD de trabalho tem uma linha a mais no início do que o original de `dados\` (E-101, E-102).

## Forma de trabalhar

- O trabalho segue as fases do MEGA_PROMPT §9. No fim de cada uma: correr os testes, atualizar a documentação, mostrar o que ficou feito e **parar à espera de aprovação**.
- As decisões do MEGA_PROMPT §5 estão tomadas; não voltar a perguntar.
- Declarar pressupostos; se houver mais de uma interpretação, apresentá-las. Matérias contabilísticas ou de interpretação da norma perguntam-se à pessoa.
- Decisões em `docs/DECISOES.md`, dúvidas em `docs/DUVIDAS.md`.
- O mínimo de código que cumpre o requisito, e alterações cirúrgicas.
- Nunca dizer que uma coisa funciona sem a ter executado.
- **Equipa.** A sessão principal coordena (não há agente gestor desde 2026-12-02): delega no `planeador` (planos de tarefa e de correção), no `criador` (executa planos: código, testes, scripts) e no `validador` (verifica e relata, não corrige; recebe ficheiros e critérios, nunca a conclusão), fala com a pessoa, mantém o `docs/ERROS.md` e a secção "Estado" deste ficheiro. Indica-se o ficheiro do plano em vez de o resumir.
- **Ciclo de correção, proporcional ao erro.** Todos os erros se registam em `docs/ERROS.md` e só fecham quando o `validador` os confirma corrigidos. O caminho entre o registo e a reverificação depende do erro:
  - **Correção direta** (sem plano do `planeador`), só quando se verificam as três condições: (1) a correção é uma só e evidente a partir do relatório do `validador`, sem escolha a fazer; (2) não toca leitura da norma, matéria contabilística nem as restrições invioláveis; (3) não muda o que a aplicação valida, converte, grava ou envia (texto de documentos, contagens e referências desatualizadas, comentários, gralhas). Corrige quem é dono do ficheiro (documentos: `planeador` ou sessão principal; código e testes: `criador`), a partir do registo do erro. Na coluna do plano escreve-se "correção direta".
  - **Correção com plano** (`validador` → registo → `planeador` → `criador` → `validador`) em todos os outros casos, na dúvida, e sempre que uma correção direta falhe a reverificação.
  - O mesmo erro a falhar depois de duas correções é bloqueio: pára e relata-se à pessoa.
  - Uma divergência entre as fontes e o `MEGA_PROMPT.md` não é erro deste ciclo: vai para o `docs/PLANO.md` §3 e, se pedir decisão, para o `docs/DUVIDAS.md`.
- Mutações de teste sempre numa cópia do projeto no scratchpad, com caminhos absolutos, e nunca na árvore real (E-156; `docs/PLANO.md` §6). Cada ficheiro mantém os seus fins de linha; ao escrever com Python, modo binário ou `newline=""` (E-153).
