# MEGA PROMPT — App de validação, conversão e envio do reporte SNC-AP da EDIA (S3CP / UniLEO)

> **Como usar (para a pessoa):** guarda este ficheiro em `C:\Dev\EDIA\SNC-AP_Report\MEGA_PROMPT.md`, abre o Claude Code nessa pasta e escreve: *"Lê o MEGA_PROMPT.md na íntegra e começa pela Fase 0."*
> Versão de 28/11/2026. Tudo o que está abaixo desta linha é dirigido ao Claude Code.

---

## 1. Papel e objetivo

És o engenheiro responsável por construir, de raiz, uma aplicação interna para a equipa de SNC-AP da EDIA. A aplicação tem de:

1. **Receber** os ficheiros XML de reporte gerados pelo SAP.
2. **Validar** cada ficheiro com as regras da UniLEO (nomenclatura, esquema XSD, regras de conteúdo).
3. **Converter**, numa fase transitória, os ficheiros que o SAP ainda gera no formato da Norma Técnica 1/2017 para o formato da Norma Técnica 1/2026.
4. **Permitir corrigir** por formulário os mapas que precisam de ajustes manuais (DTAS, DDORC e DFC).
5. **Enviar** os ficheiros validados por webservice ao S3CP, sempre com confirmação humana, e **recolher a resposta** de validação do servidor.
6. **Controlar** prazos, estados e histórico de tudo o que foi recebido, alterado e enviado.

O critério de sucesso é prático: a equipa consegue entregar o reporte de **janeiro de 2027 (prazo 15/02/2027)** pela aplicação, sem editar XML à mão e sem rejeições evitáveis.

## 2. Contexto

- **Entidade:** EDIA, S.A., NIF `503450189`. É uma entidade pública reclassificada (EPR) da Administração Central e reporta em SNC-AP ao Sistema Central de Contabilidade e Contas Públicas (S3CP), que faz parte do portal SIGFinP.
- **Hoje:** o SAP gera os XML no formato da NT 1/2017 e a equipa submete-os manualmente no portal. Quando um mapa precisa de correção, o XML é editado à mão e a versão anterior guardada com o sufixo `_ant`.
- **O que muda:** a NT 1/2026 (agosto de 2026) aplica-se ao reporte a partir dos dados de janeiro de 2027. Altera esquemas, regras, prazos e periodicidades.
- **Fase transitória:** o SAP vai ser adaptado à NT 1/2026, mas só daqui a alguns meses. Até lá, a aplicação faz a ponte. O conversor é, portanto, **temporário**: tem de ser simples, isolado e fácil de desligar por tipo de ficheiro.
- **Equipa:** vários utilizadores, todos com o mesmo nível de acesso. Não há perfis, mas cada ação tem de ficar associada a quem a fez.

## 3. Fontes de verdade

| Fonte | Caminho | Regras de uso |
|---|---|---|
| Normas, XSD e tabelas fonte | `C:\Dev\EDIA\SNC-AP_Report\dados\NT2017` e `...\dados\NT2026` | Só leitura. São os originais publicados. Nunca os alteres. |
| XML reais entregues em 2026 | `C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026` | Só leitura. Copia o que precisares para `tests/fixtures_reais/` (fora do git). A equipa vai colocar aqui também relatórios de aceitação do S3CP. |
| Referência de design | `C:\Dev\EDIA\DKPI` | Só leitura. Replica cores, tipografia e componentes. |

Documentos que tens de ler na íntegra antes de escrever código:

- `NT2026\NT2026n1_Requisitos para a Integracao de Informacao Orcamental e Economico-Financeira_SNC-AP.cleaned.pdf` (58 páginas; o Anexo I lista as alterações face a 2017).
- `NT2026\NT2026n1_Regras de Validacao.cleaned.pdf` (28 páginas).
- `NT2017\NT2017n1_UniLEO_S3CP_Requisitos_Integracao_Informacao_Contabilistica.cleaned.pdf` (72 páginas) e `NT2017\NT2017n1_UniLEO_S3CP_Regras_Validacao.pdf` (18 páginas).
- Os 17 XSD de cada norma e as tabelas fonte em XML (`Rubricas*`, `PlanoContasCentral*`, `Periodo*`, `Periodicidade*`, `TiposFicheiros*`, `GruposFontesFinanciamento*`).

**Hierarquia em caso de conflito:** documentos da NT 2026 > documentos da NT 2017 > este prompt. Se um ficheiro real aceite pelo S3CP contradisser um documento, não escolhas sozinho: regista em `docs/DUVIDAS.md` e pergunta.

## 4. Factos já verificados

Estes pontos foram testados com `lxml` sobre os ficheiros das pastas acima. Não os redescubras; transforma-os em testes automáticos.

### 4.1 Os XSD originais não funcionam num validador XSD standard

Foram escritos para o motor de expressões regulares do .NET. Precisas de **cópias de trabalho corrigidas** (por exemplo em `app/normas/<norma>/xsd_trabalho/`), geradas por script a partir dos originais, com cada correção documentada.

| # | Onde | Problema | Correção |
|---|---|---|---|
| P1 | 17 XSD de 2017 | Namespace `https://www.w3.org/2001/XMLSchema` (e `-instance`) | Trocar para `http://` |
| P2 | 15 XSD de 2017 | `xs:include` aponta para `TiposDadosS3CP.XSD` e `TiposDadosRubricas.XSD`, nomes que não existem | Apontar para os ficheiros reais `NT2017n1_01_TiposDados*.xsd` |
| P3 | `TiposDadosS3CP` de 2017 e 2026 | Padrão `^(?!\s*$).+` (lookahead não existe em XSD) | `[\s\S]*\S[\s\S]*` |
| P4 | `TiposDadosS3CP` de 2017 e 2026 | 4 padrões com âncoras `^…$`, que em XSD são caracteres literais (IDs, NIF, data, data-hora) | Remover as âncoras |
| P5 | `TiposDadosS3CP` de 2026 | O tipo `StringAlfaNum9`, usado no campo `Organica` de BA, DODES e DOREC, não está definido | Definir por analogia com `StringAlfaNum3/5/10`: `([A-Z0-9]{9})?` (**hipótese a confirmar**) |
| P6 | `TiposDadosRubricas` de 2026 | `minOccurs="0"` em `xs:enumeration` (DFC42, DFC43), atributo inválido | Remover o atributo |
| P7 | Perfil 2017 | O XSD de 2017 exige `Medida`, `FonteFinanciamento` e `Programa` numéricos e decimais até 14 dígitos, mas o S3CP já aceita alfanuméricos e 18 dígitos | Alinhar o perfil 2017 com o que o servidor aceita |

Resultado com P1 a P5 aplicadas: os 34 XSD carregam; 16 ficheiros reais de 2026 (CPLC, BA, BLC, DR, DAPL, DDORC, DFC, DODES, DOREC, DTAS, AI, AFT, PI) validam contra o esquema de 2017, com uma única exceção: 11 registos do BA com `FonteFinanciamento` = `31E` (é o caso da P7).

### 4.2 O XSD de 2026 não deteta ficheiros "à moda de 2017"

Os mesmos 16 ficheiros validam **sem erros** contra o XSD de 2026, porque os campos novos são facultativos no esquema. A obrigatoriedade está nas regras de conteúdo (BA-026, BA-027, DODES-038, DODES-039, DOREC-025, DOREC-026, DTAS-007). Conclusão: a validação XSD sozinha não chega, e a deteção "este ficheiro ainda está no formato antigo" tem de ser feita pela ausência dos campos novos.

### 4.3 Diferenças 2017 → 2026 que o conversor tem de tratar

| Ficheiro | Alteração | Origem dos dados |
|---|---|---|
| BA | Novos `Organica`, `DescricaoEconomica`, `Regionalizacao`; `TipoOrcamento` passa a facultativo | Tabelas de mapeamento |
| DOREC | Novos `Organica`, `DescricaoEconomica`; eliminados `RecebimentosDiferidos` e `TotalRecebimentosDiferidos` | Tabelas de mapeamento |
| DODES | Novos `Organica`, `DescricaoEconomica`, `Regionalizacao` | Tabelas de mapeamento |
| DTAS | Novo `Passivo` (e `TotalPassivo` nos dois resumos); 4 novos intervalos de dívida vencida: `…MenorOuIgual30Dias`, `…De30a60Dias`, `…De60a90Dias`, `…Maior90Dias` (com prefixo `Total` nos resumos); os 4 intervalos antigos passam a facultativos | Formulário de correção |
| DFC | Rubricas DFC42 e DFC43 eliminadas a partir de 2027 (os ficheiros reais de 2026 têm-nas) | Decisão da equipa no formulário |
| EC | `PrecoContratual` eliminado; `PrecoContratualComIVA` e `PrecoContratualSemIVA` obrigatórios; valores passam a não negativos | Sem amostra real |
| DAPL | 4 campos descontinuados eliminados, 4 tornados obrigatórios | Os ficheiros reais já cumprem |
| DPPI | Eliminados os campos `Nivel(De)ExecucaoFinanceiraAnual/Global` | Sem amostra real; envio facultativo |
| DDORC, AI, AFT, PI, BLC, DR, CPLC | Esquema sem alterações de estrutura | — |

Notas:

- Os campos novos têm posição fixa na sequência do XSD. Insere-os no sítio certo.
- No DTAS, `Maior90Dias` pode ser proposto como a soma dos três intervalos antigos acima de 90 dias. O antigo "< 90 dias" tem de ser repartido por três intervalos e **isso não se deduz do ficheiro**: é preenchido pela equipa. Atenção à fronteira: o antigo é "< 90" e o novo `]60–90]` inclui o dia 90.
- No BLC de 2026 o campo `Rubrica` é `xs:string` (deixou de ser enumeração): a validade da rubrica tem de ser verificada contra a tabela fonte.
- Regras novas ou alteradas em 2026 (marcadas com `*` no documento): BA-026 a BA-028, DODES-038 a DODES-040, DOREC-025 e DOREC-026, DTAS-006 e DTAS-007, DDORC-013 e DDORC-014, DFC-005, AI-006 a AI-011, AFT-006 a AFT-011, PI-006 a PI-017, além de várias ativadas, desativadas ou reescritas (Anexo I, Tabela 7).

### 4.4 Prazos, periodicidade e obrigações (NT 2026)

- Informação mensal e BA: até ao **dia 15** do mês seguinte. Informação trimestral: até ao dia 15 do mês seguinte ao fim do trimestre. **Fora de prazo, o S3CP rejeita.**
- BLC, DR, DAPL e DFC passam a trimestrais, mas **mantêm o `M` no nome** do ficheiro. AI, AFT e PI são trimestrais com `T`.
- O período abre no dia 1 do mês seguinte. Havendo vários envios para o mesmo período, conta o mais recente.
- Todos os ficheiros são obrigatórios, mesmo a zeros, exceto EC e DPPI quando não há movimentos.
- Em DOREC, DODES e EC, a maior parte das regras dá **erro** nos períodos 003, 006, 009, 012 e 014 e **aviso** nos restantes. Há regras com vigência datada (por exemplo, inativas até certa data, depois aviso, depois erro).
- A sequência de períodos é validada apenas com aviso.
- Os IDs de cada estrutura (`ID_Registo`, `ID_DetalheResumo`, …) têm de ser únicos.
- Períodos 13 e 14: seguem para o Tribunal de Contas pela plataforma eContas. **A aplicação valida-os, mas nunca os envia por webservice.**
- A EDIA não envia ficheiros semanais. Ficam fora do âmbito.

### 4.5 Ordem de dependências (Tabela 2 dos requisitos de 2026)

Leitura da tabela, a confirmar no PDF: CPLC → BA → DDORC, DOREC, DTAS, EC, DR; DODES depende de BA e DOREC; BLC depende de BA e DR; DFC depende de BA e DDORC; DAPL, AI, AFT e PI dependem do BLC; DPPI não tem dependências.

### 4.6 Webservice

- Endereço documentado: `https://ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx`. Tecnologia: Web Services Enhancements 2.0, sobre SSL, com o utilizador e a senha do portal.
- Dois métodos. O de submissão recebe `Ficheiro` (array de bytes) e devolve um `Id_ficheiro` ou um texto iniciado por `Erro`. O de consulta recebe `Id_Ficheiro` e devolve o estado, o nome e o XML do relatório.
- Os documentos usam nomes diferentes para os mesmos métodos (`CarregarFicheiro` / "Submeter Ficheiro"; `ObterEstadoFicheiro` / `Obter_RelatorioDoFicheiroSubmetido`). O WSDL é que manda.
- Estrutura do relatório: `<Relatorio>` com `Processamento`, `NomeDoFicheiro`, `DataDeValidacao` e `Registos/Registo` (`Tipo`, `NumeroDaRegra`, `Mensagem`, `ReferenteAosIDs`).
- **Não existe ambiente de testes.** Alguns mapas demoram bastante tempo a ser validados no servidor.
- A EDIA já fez testes a este webservice. Pede à pessoa o que resultou desses testes (pedido SOAP de exemplo, forma de autenticação).

### 4.7 O que os ficheiros reais mostram

- Nomes: `503450189` + ano + período (3 dígitos) + periodicidade + tipo, por exemplo `5034501892026009MBA.xml` e `5034501892026003TAFT.xml`. Algumas extensões vêm em maiúsculas (`.XML`).
- O CPLC real chama-se `5034501892026000ACPLC.xml` (período `000`, periodicidade `A`), o que **não coincide** com a regra escrita na norma (`NIF+AAAA+MM+DD+CPLC`). A esclarecer.
- O BA tem cerca de 4 MB, vem numa só linha e traz valores com espaços à esquerda (`<Debito>             0.00</Debito>`), que o XSD aceita.
- As correções manuais de outubro ao DDORC alteraram 3 valores nos registos e 20 totais do resumo em cascata, sem mexer na estrutura. É este o trabalho que o formulário tem de substituir.
- A pasta de 2026 não tem ficheiros EC nem DPPI, e a organização por mês não é rigorosa (há ficheiros repetidos e subpastas trocadas).

## 5. Decisões já tomadas (não voltes a perguntar)

1. Aplicação web local em **Python + FastAPI** com interface HTML, no estilo dos outros projetos da EDIA.
2. Utilizadores da equipa de SNC-AP, todos com o mesmo acesso. Sem perfis.
3. Reporte **mensal e trimestral** de todos os tipos de ficheiro. Sem semanais.
4. **Duas pastas** configuráveis: `entrada` (ficheiros vindos do SAP, para validar) e `validados` (ficheiros prontos para entrega por webservice).
5. Períodos 13 e 14 são validados e nunca enviados.
6. O conversor 2017 → 2026 é uma ponte de alguns meses.
7. Os dados que faltam aos ficheiros de 2017 vêm de **constantes e tabelas de mapeamento geridas na aplicação**, editáveis e com inserção manual.
8. O envio é **sempre com confirmação**. O resultado da validação do S3CP é obtido por consulta ao webservice, de forma assíncrona.
9. Primeira versão da validação: nomenclatura, XSD e regras dentro de cada ficheiro. As regras cruzadas entre ficheiros e entre períodos vêm depois.
10. Correção por formulário para **DTAS (prioritário), DDORC e DFC**.
11. Funcionalidades de controlo aprovadas: calendário de prazos com alertas, fila de envio pela ordem das dependências, arquivo de enviados e respostas, painel de estado por período, relatório de erros em Excel e PDF, notificações por email ou Teams.
12. Interface em português de Portugal, com o design do projeto DKPI.

## 6. Restrições invioláveis

1. **Nunca invoques os métodos do webservice real.** Não há ambiente de testes: qualquer chamada de submissão é uma entrega oficial ao Estado. Todo o desenvolvimento e todos os testes usam um simulador local. O único contacto admissível com o servidor real é descarregar o WSDL (leitura), e só depois de a pessoa confirmar nessa sessão.
2. O modo real é ligado **pela pessoa**, por configuração. Tu nunca o ligas, nem em testes.
3. **Nunca alteres** os ficheiros de `dados\` nem os da pasta do OneDrive.
4. **O original do SAP é intocável.** Guarda-o tal como chegou (com hash SHA-256). Um ficheiro que não precisa de alterações é enviado byte a byte. Qualquer alteração cria uma nova versão.
5. **Nada é corrigido em silêncio.** Toda a conversão ou correção fica registada: campo, valor anterior, valor novo, autor, data e justificação.
6. **Nunca inventes dados contabilísticos.** Se falta um mapeamento ou um valor, a aplicação bloqueia e pede-o à equipa. Não assumas valores por omissão para campos de negócio sem aprovação.
7. Valores monetários sempre em `Decimal`, nunca em vírgula flutuante. Formato de saída: ponto decimal e exatamente 2 casas.
8. Credenciais fora do código e do repositório (Gestor de Credenciais do Windows ou variáveis de ambiente). Nunca as escrevas em logs.
9. Dados reais fora do git: `.gitignore` para `tests/fixtures_reais/`, pastas de trabalho, base de dados e `.env`.
10. O servidor web escuta em `127.0.0.1` por omissão.

## 7. Arquitetura

### 7.1 Stack

- Python 3.12+, FastAPI, Uvicorn, templates Jinja2 com JavaScript simples (sem framework de frontend pesado).
- `lxml` para análise e validação XSD.
- SQLAlchemy. **SQLite por omissão**, num caminho local fora do OneDrive, com modelo compatível com PostgreSQL (a EDIA tem a base `sigediabd`) para uma eventual instalação em servidor. *Pressuposto a confirmar na Fase 0.*
- Cliente SOAP a escolher depois de veres o WSDL (ponto de partida: `zeep` com cabeçalho WS-Security `UsernameToken`; **hipótese a confirmar**).
- `pytest` para testes.

### 7.2 Módulos (proposta; ajusta se justificares)

```
SNC-AP_Report/
├─ CLAUDE.md               regras permanentes do projeto (cria na Fase 0)
├─ dados/                  normas originais (só leitura)
├─ docs/                   PLANO.md, DECISOES.md, DUVIDAS.md
├─ app/
│  ├─ core/                configuração, modelos, auditoria, identidade do utilizador
│  ├─ normas/              perfis NT2017 e NT2026: XSD de trabalho, tabelas fonte, catálogo de regras
│  ├─ rececao/             leitura da pasta de entrada e identificação dos ficheiros
│  ├─ validacao/           nomenclatura, XSD, motor de regras
│  ├─ conversao/           2017 → 2026 (isolado e removível)
│  ├─ correcao/            formulários DTAS, DDORC, DFC
│  ├─ envio/               cliente WS, simulador, fila, consulta de estado
│  └─ web/                 rotas, templates, estáticos
└─ tests/
```

### 7.3 Perfis de norma

A norma aplicável decide-se pelo `Ano` do cabeçalho: **até 2026 → perfil NT2017; a partir de 2027 → perfil NT2026**. Isto inclui a prestação de contas de 2026 (períodos 13 e 14), que segue o perfil antigo. Cada perfil junta XSD de trabalho, tabelas fonte aplicáveis ao ano, catálogo de regras, prazos e periodicidades. Nada disto fica espalhado em `if ano >= 2027` pelo código.

### 7.4 Ciclo de vida de um ficheiro

`RECEBIDO` → (`CONVERTIDO`) → `COM_ERROS` | `COM_AVISOS` | `VALIDO` → (`CORRIGIDO` → revalidação) → `PRONTO` (cópia em `validados`) → `ENVIADO` (com `Id_Ficheiro`) → `EM_VALIDACAO_S3CP` → `ACEITE` | `ACEITE_COM_AVISOS` | `REJEITADO`.

Os períodos 13 e 14 terminam em `VALIDADO_PARA_TDC`. O nome do ficheiro é sempre o oficial; as versões distinguem-se na base de dados e no arquivo, nunca por sufixos no nome.

### 7.5 Modelo de dados mínimo

Ficheiro (tipo, ano, período, periodicidade, norma, estado), Versão (origem: SAP, conversão ou correção; hash; caminho), Resultado de validação (regra, tipo de mensagem, mensagem, IDs afetados), Alteração (campo, antes, depois, autor, data, justificação), Envio (data, autor, `Id_Ficheiro`, estado, relatório), Regra (catálogo), Mapeamento, Auditoria.

## 8. Requisitos funcionais

### 8.1 Receção

- Lê a pasta `entrada` a pedido e periodicamente. Identifica tipo, ano, período e periodicidade pelo nome **e** pelo cabeçalho, e acusa divergências entre os dois.
- Aceita extensões `.xml` e `.XML`. Ignora o que não for reporte (`.HTML`, `_ant`) e lista o que ignorou.
- Reenvio do mesmo ficheiro pelo SAP: nova versão, com a anterior preservada.

### 8.2 Validação

Por níveis, parando no primeiro nível com erros estruturais:

1. **Nomenclatura** do ficheiro e coerência com o cabeçalho (NIF, ano, período, periodicidade, elemento raiz).
2. **XSD** do perfil aplicável. As mensagens técnicas do validador são traduzidas para linguagem da equipa, com a linha e o ID do registo.
3. **Regras dentro do ficheiro**: somas, coerência entre resumos e registos, rubricas obrigatórias, unicidade de IDs, valores admissíveis pelas tabelas fonte, campos novos obrigatórios.
4. *(Fase 7)* Regras cruzadas com outros ficheiros do mesmo período e com o período anterior.

**Catálogo de regras.** Transcreve **todas** as regras dos dois documentos de regras para um catálogo estruturado (YAML ou tabela), um registo por regra: código, ficheiro, descrição literal, estado e vigência, tipo de mensagem por período, aplicabilidade (subsetor), nível (dentro do ficheiro, cruzada com BA, cruzada com outro ficheiro, entre períodos), nova ou alterada em 2026, implementada (sim/não). Contagem de controlo para 2026: CPLC 11, BA 28, DDORC 14, DOREC 26, DODES 40, DTAS 7, BLC 60, DR 27, DAPL 2, DFC 5, EC 8, AI 11, AFT 11, PI 17, DPPI 8 (275 no total), mais VG-000 a VG-022. Se a tua contagem diferir, explica.

As regras que ainda não estão implementadas aparecem no relatório como **"não verificada pela aplicação"**. Nunca como "passou".

O relatório de validação mostra, por ficheiro: erros, avisos, regras não verificadas, e para cada ocorrência o código da regra, a descrição, os IDs afetados e os valores em causa. Exporta para Excel e PDF.

### 8.3 Conversão 2017 → 2026

- Ativa por tipo de ficheiro, por configuração. Quando o SAP passar a gerar um tipo já em 2026, desliga-se esse tipo.
- Só converte ficheiros de 2027 em diante que estejam no formato antigo (deteção da secção 4.2).
- Aplica as transformações da secção 4.3. Para cada campo acrescentado, vai buscar o valor às tabelas de mapeamento. **Mapeamento em falta bloqueia** a conversão e lista o que falta.
- Produz um relatório do que mudou e revalida o resultado com o perfil NT2026.
- No DTAS e no DFC, o que não é dedutível (repartição dos intervalos, `Passivo`, destino das rubricas DFC42 e DFC43) fica pendente para o formulário de correção.

### 8.4 Tabelas de mapeamento

Editáveis na interface, com inserção manual, importação e exportação em Excel, e histórico de alterações:

- **Orgânica:** valor da entidade, com exceções se existirem.
- **Descrição da classificação económica:** por tipo (receita ou despesa) e código. Os códigos reais têm 10 caracteres (por exemplo `0702010178`); prevê correspondência pelo prefixo mais longo e entradas manuais. Verifica se os Excel de correspondência em `dados\` servem de carga inicial.
- **Regionalização:** só para contas da classe 0 de despesa.
- Outras constantes que a leitura das normas mostre necessárias.

### 8.5 Correção por formulário

Para DTAS, DDORC e DFC. Cada formulário reproduz o **layout oficial do mapa** (linhas com a designação das rubricas, lida das tabelas fonte; colunas do layout dos requisitos).

- Edita-se o detalhe; **os totais e resumos são recalculados** automaticamente e validados em tempo real.
- Mostra lado a lado o valor do SAP e o valor corrigido, com as diferenças destacadas e a possibilidade de reverter.
- Guardar exige justificação e cria nova versão do XML, que é revalidada.
- **DTAS:** colunas Passivo [A], vincenda de curto [B] e de médio/longo prazo [C], quatro intervalos de dívida vencida [D], Exceções [E], Pagamentos em atraso [F] e totais calculados [G] = [B]+[D], [H] = [C], [I] = [G]+[H]. Verifica DTAS-001, DTAS-002, DTAS-006 e DTAS-007.
- **DDORC:** colunas por grupo de fontes de financiamento, total e ano anterior. Verifica DDORC-003 a DDORC-010 e DDORC-012 a DDORC-014.
- **DFC:** registos, rubricas agregadoras e conciliação. Verifica DFC-004 e DFC-005.

Constrói os formulários sobre um mecanismo comum, para ser barato acrescentar outro mapa.

### 8.6 Envio por webservice e resposta

- Só se envia a partir de `validados`, e só ficheiros sem erros.
- **Confirmação explícita** antes de cada envio, com: nome do ficheiro, período, versão, hash, resumo da validação, alterações feitas e prazo.
- A fila respeita a ordem de dependências (4.5). Se uma dependência ainda não foi aceite, avisa. Depois do prazo, avisa que o S3CP rejeita.
- Envio bloqueado para os períodos 13 e 14.
- **Resposta assíncrona:** guarda o `Id_Ficheiro` de imediato e consulta o estado em segundo plano, com intervalos crescentes e sem limite rígido de tempo. A consulta sobrevive ao reinício da aplicação. Há um botão "verificar agora".
- Guarda o relatório XML devolvido, apresenta-o por regra e liga cada mensagem aos registos pelo ID.
- Distingue claramente "Erro" devolvido na submissão, falha de rede e rejeição após validação. Em falha de rede **não reenvia automaticamente**: mostra o que aconteceu e deixa a decisão à pessoa.
- **Simulador local** com os dois métodos, atrasos configuráveis e respostas construídas a partir dos relatórios reais que a equipa fornecer. Modo `simulado` por omissão; o modo ativo está sempre visível no ecrã.

### 8.7 Controlo

- **Painel:** matriz período × tipo de ficheiro com o estado de cada um, o que falta entregar e os dias até ao prazo.
- **Calendário de prazos** calculado pelo perfil de norma, com alertas configuráveis. Não assumas prorrogação quando o dia 15 calha ao fim de semana; assinala-o.
- **Arquivo** organizado por ano e período: original, versões, relatórios de validação e respostas do S3CP.
- **Auditoria** consultável de todas as ações.
- **Notificações** por email ou Teams (canal a definir).

## 9. Fases e critérios de aceitação

No fim de cada fase: corre os testes, atualiza a documentação, mostra-me o que ficou feito e **pára à espera de aprovação**. As Fases 0 a 5 são o mínimo para o reporte de janeiro de 2027.

**Fase 0 — Descoberta e plano (sem código de aplicação)**
Lê as fontes. Escreve `docs/PLANO.md`, `docs/DUVIDAS.md` e `CLAUDE.md`. Faz as perguntas da secção 11.
*Aceitação:* plano aprovado e dúvidas respondidas ou assumidas por escrito.

**Fase 1 — Fundação e validação estrutural**
Esqueleto do projeto, configuração, base de dados, XSD de trabalho gerados por script, receção, validação de nomenclatura e XSD, interface mínima com lista de ficheiros e relatório.
*Aceitação:* os 34 XSD carregam; todos os XML reais de 2026 passam no perfil NT2017; há testes negativos por tipo de erro estrutural.

**Fase 2 — Catálogo e regras dentro do ficheiro**
*Aceitação:* catálogo completo e revisto por mim; cada regra implementada tem um teste que passa e um que falha; os XML reais não geram falsos erros (cada erro encontrado é analisado comigo).

**Fase 3 — Mapeamentos e conversor**
*Aceitação:* um mês real completo convertido valida no perfil NT2026, incluindo as regras dos campos novos; mapeamento em falta bloqueia com mensagem clara; relatório de conversão legível.

**Fase 4 — Correção por formulário**
*Aceitação:* consigo reproduzir no formulário a correção real de outubro de 2026 ao DDORC (do `_ant` para o final) e obter o mesmo conteúdo; DTAS de 2027 preenchível de ponta a ponta; tudo auditado.

**Fase 5 — Envio e resposta**
*Aceitação:* ciclo completo contra o simulador, incluindo resposta demorada, rejeição, falha de rede e reinício a meio; nenhum teste toca no servidor real; guia escrito para a primeira ativação do modo real, feita por mim.

**Fase 6 — Painel, prazos, arquivo, exportações e notificações**

**Fase 7 — Regras cruzadas entre ficheiros e entre períodos**

## 10. Forma de trabalhar

- **Pensa antes de codificar.** Declara os pressupostos. Se houver mais de uma interpretação, apresenta-as em vez de escolher em silêncio.
- **Simplicidade.** O mínimo de código que cumpre o requisito. Nada de funcionalidades, abstrações ou configurações que eu não pedi.
- **Alterações cirúrgicas.** Não mexas no que não faz parte da tarefa.
- **Objetivos verificáveis.** Cada tarefa tem um teste ou uma verificação que prova que está feita.
- Regista decisões em `docs/DECISOES.md` e dúvidas em `docs/DUVIDAS.md`. Nas matérias contabilísticas ou de interpretação da norma, pergunta-me.
- Interface, mensagens e documentação em português de Portugal. Os termos do domínio mantêm os nomes oficiais dos XML.
- Nunca digas que uma coisa funciona sem a teres executado. Se não conseguiste verificar, diz.

## 11. Perguntas a fazer-me na Fase 0

1. **Orgânica:** a EDIA tem um único código? Qual?
2. **Regionalização:** que valores usar, e como se representa "não aplicável"?
3. **DTAS em 2027:** os quatro intervalos antigos saem do ficheiro ou ficam a zeros? Há critério por omissão para repartir o antigo "< 90 dias"?
4. **DFC42 e DFC43:** o que acontece aos valores destas rubricas quando deixam de existir?
5. **CPLC:** qual é o nome que o portal aceita de facto (secção 4.7)?
6. **EC e DPPI:** onde estão os ficheiros reais? O DPPI é enviado?
7. **Webservice:** o que resultou dos testes já feitos? Há um pedido de exemplo? Posso descarregar o WSDL?
8. **Instalação:** cada pessoa corre a aplicação no seu PC, ou fica num servidor interno? Confirma SQLite ou PostgreSQL. Como identificar o utilizador (conta Windows)?
9. **Pastas:** caminhos de `entrada`, `validados` e do arquivo.
10. **Notificações:** email, Teams, ou ambos? Para quem?
11. **Relatórios de aceitação do S3CP:** quando estarão na pasta, para alimentar o simulador?
