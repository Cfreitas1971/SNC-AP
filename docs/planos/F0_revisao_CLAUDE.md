# F0 — Revisão do CLAUDE.md

> Plano de tarefa do planeador para o criador. Fase 0, 2026-11-29.
> Objetivo: alterações cirúrgicas ao `CLAUDE.md` que a leitura das fontes justifica, para que as sessões futuras não sigam factos desatualizados do MEGA_PROMPT.
> Fontes: `docs/PLANO.md` (secções 2 e 3), `docs/DUVIDAS.md`, `docs/webservice/catalogoEE3A77.wsdl`, notas `docs/leituras/L1` a `L6`.

## Regras para o criador

Nas verificações, "`Select-String …`" abrevia `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md`.

- Usar a ferramenta Edit com o **texto atual exato** de cada passo. Se o texto atual não for encontrado tal como está, **parar** e relatar (o ficheiro mudou desde este plano).
- **Não tocar na secção "## Estado"** (é do gestor). Antes de editar, copiar para o relatório o texto dessa secção; depois de editar, mostrar que ficou igual.
- Não alterar mais nada: nem a ordem das secções, nem as restrições invioláveis, nem os "Comandos".
- Os passos são independentes; a ordem abaixo é a do ficheiro.

---

## Passo 1 — Remissão para as correções ao MEGA_PROMPT

- **Secção:** abertura (parágrafo que começa "A especificação completa").
- **Texto atual exato:**

```text
**A especificação completa é o [MEGA_PROMPT.md](MEGA_PROMPT.md).** Este ficheiro guarda só o que tem de estar presente em todas as sessões. Antes de trabalhar numa área, lê a secção correspondente do MEGA_PROMPT (§4 factos verificados, §7 arquitetura, §8 requisitos, §9 fases).
```

- **Texto novo exato** (o parágrafo atual mantém-se; acrescenta-se uma linha em branco e um parágrafo):

```text
**A especificação completa é o [MEGA_PROMPT.md](MEGA_PROMPT.md).** Este ficheiro guarda só o que tem de estar presente em todas as sessões. Antes de trabalhar numa área, lê a secção correspondente do MEGA_PROMPT (§4 factos verificados, §7 arquitetura, §8 requisitos, §9 fases).

**Correções ao MEGA_PROMPT.** A leitura das fontes na Fase 0 corrigiu factos do §4, do §7.1, do §8 e do §11. Estão em [docs/PLANO.md](docs/PLANO.md), secção 3, e prevalecem sobre o MEGA_PROMPT até a pessoa o atualizar (a hierarquia das fontes manda). As dúvidas e as perguntas em aberto estão em [docs/DUVIDAS.md](docs/DUVIDAS.md).
```

- **Justificação:** cinco erros registados no §4, §7.1 e §11 (`docs/ERROS.md`, E-001 a E-005) e outras divergências (PLANO 3.6); o MEGA_PROMPT só muda pela mão da pessoa.
- **Verificação:** `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -SimpleMatch -Pattern '**Correções ao MEGA_PROMPT.**'` devolve 1 linha; `Select-String … -SimpleMatch -Pattern 'docs/PLANO.md'` devolve pelo menos 1 linha.

## Passo 2 — Fontes de verdade: relatórios e WSDL

- **Secção:** "## Fontes de verdade", tabela.
- **Texto atual exato** (duas linhas da tabela):

```text
| XML reais entregues em 2026 (e relatórios de aceitação do S3CP) | `C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026` |
| Referência de design | `C:\Dev\EDIA\DKPI` (`DESIGN-SYSTEM.md`, `static\style.css`, `static\fonts\`) |
```

- **Texto novo exato:**

```text
| XML reais entregues em 2026 (e, na subpasta `Report\`, relatórios de aceitação do S3CP) | `C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026` |
| Referência de design | `C:\Dev\EDIA\DKPI` (`DESIGN-SYSTEM.md`, `static\style.css`, `static\fonts\`) |
| WSDL do webservice do S3CP (descarregado com autorização da pessoa; não voltar a descarregar sem nova confirmação) | `docs\webservice\catalogoEE3A77.wsdl` |
```

- **Justificação:** os 43 relatórios estão em `Report\` (L6 2.7; E-001); o WSDL é a fonte das operações do webservice (E-002).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'docs\webservice\catalogoEE3A77.wsdl'` devolve 1 linha dentro da tabela; `Select-String … -SimpleMatch -Pattern '(e, na subpasta'` devolve 1 linha.

## Passo 3 — Arquitetura: identificador devolvido pela submissão

- **Secção:** "## Arquitetura — o que atravessa vários módulos", ponto "Envio".
- **Texto atual exato:**

```text
- **Envio.** Modo `simulado` por omissão e sempre visível no ecrã. Guarda-se o `Id_Ficheiro` de imediato e consulta-se o estado em segundo plano, de forma que sobreviva a um reinício. Em falha de rede **não há reenvio automático**.
```

- **Texto novo exato:**

```text
- **Envio.** Modo `simulado` por omissão e sempre visível no ecrã. Guarda-se de imediato o identificador devolvido por `Submeter_Ficheiro` e consulta-se o estado em segundo plano com `Obter_RelatorioDoFicheiroSubmetido`, de forma que sobreviva a um reinício. Em falha de rede **não há reenvio automático**.
```

- **Justificação:** WSDL linhas 5–22 e 31–51: o retorno é `Submeter_FicheiroResult` e o parâmetro da consulta é `IdentificadorDoFicheiro`; não existe `Id_Ficheiro` (E-002).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'Id_Ficheiro'` não devolve nada; `Select-String … -SimpleMatch -Pattern 'Guarda-se de imediato o identificador devolvido por'` devolve 1 linha.

## Passo 4 — Armadilhas: origem de cada armadilha

- **Secção:** "## Armadilhas já verificadas", frase de abertura.
- **Texto atual exato:**

```text
Testadas com `lxml` sobre os ficheiros reais (MEGA_PROMPT §4). Não as redescubras; transforma-as em testes.
```

- **Texto novo exato:**

```text
As que vêm do MEGA_PROMPT §4 foram testadas com `lxml` sobre os ficheiros reais; as marcadas "(Fase 0)" vêm da leitura das fontes (`docs/PLANO.md`) e as marcadas "[exige validador]" confirmam-se na Fase 1. Não as redescubras; transforma-as em testes.
```

- **Justificação:** os passos 5 a 10 acrescentam armadilhas que não foram testadas com `lxml` (as leituras da Fase 0 não tinham `lxml`; PLANO 1.3).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'As que vêm do MEGA_PROMPT §4 foram testadas'` devolve 1 linha; `Select-String … -CaseSensitive -SimpleMatch -Pattern 'Testadas com'` não devolve nada (`Select-String` ignora maiúsculas por omissão: o `-CaseSensitive` é necessário, porque o texto novo tem "testadas com").

## Passo 5 — Armadilhas: exceções à deteção pelo XSD de 2026

- **Texto atual exato:**

```text
- **O XSD de 2026 não deteta ficheiros "à moda de 2017"**: os campos novos são facultativos no esquema e a obrigatoriedade está nas regras de conteúdo. A deteção do formato antigo faz-se pela ausência dos campos novos.
```

- **Texto novo exato:**

```text
- **O XSD de 2026 não deteta ficheiros "à moda de 2017"**: os campos novos são facultativos no esquema e a obrigatoriedade está nas regras de conteúdo. A deteção do formato antigo faz-se pela ausência dos campos novos. Exceções (Fase 0): o DPPI real traz os quatro campos `Nivel…`, eliminados em 2026, e o EC real tem valores negativos que `DecimalS3CPPositivo` recusa; nestes dois tipos o XSD de 2026 deve falhar [exige validador].
```

- **Justificação:** L6 2.4.1 (EC: `PagamentosPrevistosAteFinalAnoCorrente` negativo em 1162 de 1456 registos de 008) e 2.4.2 (DPPI: os quatro `Nivel…` presentes); L5 2.3 (XSD de 2026); PLANO 2.2 e C-10.
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'Exceções (Fase 0): o DPPI real'` devolve 1 linha.

## Passo 6 — Armadilhas: trimestralidade só a partir dos dados de 2027

- **Texto atual exato:**

```text
- BLC, DR, DAPL e DFC passam a trimestrais em 2026 mas **mantêm o `M`** no nome do ficheiro. AI, AFT e PI usam `T`.
```

- **Texto novo exato:**

```text
- Na NT 2026 (dados a partir de 2027), BLC, DR, DAPL e DFC passam a trimestrais (períodos obrigatórios 003, 006, 009, 012 e 014; os outros meses são facultativos) mas **mantêm o `M`** no nome do ficheiro. AI, AFT e PI usam `T` (001 a 004 e 014). Nos dados de 2026 (perfil NT2017) os quatro são mensais.
```

- **Justificação:** "em 2026" pode ler-se como "nos dados de 2026", o que levaria o perfil NT2017 a tratar estes mapas como trimestrais. Requisitos 2026 p. 9 e p. 24–29 ("5 períodos", "Os períodos 01, 02, 04, 05, 07, 08, 10 e 11 são de envio facultativo") (L1 2.3); NT 1/2017 p. 3, pt 11 (mensais) (L4 2.8); tabela `Periodo` (`T`: 001 a 004 e 014) (L5 2.7).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'Na NT 2026 (dados a partir de 2027), BLC, DR, DAPL e DFC'` devolve 1 linha; `Select-String … -SimpleMatch -Pattern 'passam a trimestrais em 2026'` não devolve nada.

## Passo 7 — Armadilhas: CPLC aceite pelo S3CP

- **Texto atual exato:**

```text
- O CPLC real chama-se `5034501892026000ACPLC.xml`, o que não coincide com a regra escrita na norma. Por esclarecer.
```

- **Texto novo exato:**

```text
- O CPLC real chama-se `5034501892026000ACPLC.xml` e o S3CP aceitou-o com esse nome em 20/02/2026 (relatório na subpasta `Report\`). Não coincide com a regra escrita na norma (`NIF+AAAA+MM+DD+CPLC`): por esclarecer (D-01 em `docs/DUVIDAS.md`).
```

- **Justificação:** `Report\5034501892026000ACPLC_RELATORIO.XML`, "O ficheiro submetido foi processado com sucesso.", `DataDeValidacao` 2026-02-20T15:02:03.937 (L6 2.7.8); regra escrita nos requisitos 2026 p. 47 (L1 2.2).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'aceitou-o com esse nome em 20/02/2026'` devolve 1 linha.

## Passo 8 — Armadilhas: o que mais está na pasta real

- **Texto atual exato:**

```text
- Há extensões `.XML` em maiúsculas, ficheiros `_ant` e `.HTML` na pasta real: a receção ignora o que não é reporte e lista o que ignorou.
```

- **Texto novo exato:**

```text
- Há extensões `.XML` em maiúsculas, ficheiros `_ant` e `.HTML` na pasta real: a receção ignora o que não é reporte e lista o que ignorou. Há também (Fase 0) 43 relatórios do S3CP (`*_RELATORIO.XML`, alguns com `(1)`) na subpasta `Report\`, reportes de 2025, e um `.HTML` que é na verdade XML de DODES. A pasta tem 3 EC e 3 DPPI (períodos 008 a 010).
```

- **Justificação:** L6 2.1.1, 2.1.2, 2.6, 2.7.2; E-001; D-03.
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'A pasta tem 3 EC e 3 DPPI'` devolve 1 linha.

## Passo 9 — Armadilhas: fronteira do dia 90 no DTAS

- **Texto atual exato:**

```text
- No DTAS, o antigo intervalo "< 90 dias" não se reparte por dedução para os três intervalos novos: é a equipa que preenche.
```

- **Texto novo exato:**

```text
- No DTAS, o antigo intervalo "< 90 dias" não se reparte por dedução para os três intervalos novos: é a equipa que preenche. O novo `Maior90Dias` também não é a soma exata dos três antigos de 90 dias para cima: o dia 90 passou para `]60–90]` (Fase 0).
```

- **Justificação:** layout 2017 (p. 23): "< 90", "[90 - 180[" (L3 2.5); layout 2026 (p. 21): "]60 - 90]", "> 90 dias" (L1 2.5, DTAS, nota 4); PLANO C-02; D-31.
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'o dia 90 passou para'` devolve 1 linha.

## Passo 10 — Armadilhas: webservice, XSD de trabalho, relatórios e contagem de regras

- **Onde:** acrescentar quatro pontos no fim da secção "## Armadilhas já verificadas", logo depois do ponto alterado no passo 9 e antes de "## Forma de trabalhar".
- **Texto atual exato:** (nenhum; inserção depois do texto novo do passo 9)
- **Texto novo exato:**

```text
- Webservice (Fase 0): manda o WSDL `docs/webservice/catalogoEE3A77.wsdl`. `Submeter_Ficheiro(Ano, TipoFicheiro, Periodo, DesignacaoFicheiro, Documento)` devolve texto (o identificador, ou `Erro: …`); `Obter_RelatorioDoFicheiroSubmetido(IdentificadorDoFicheiro)` devolve um DataSet (`Resultado`, `EstadoDoFicheiro`, `NomeDoFicheiro`, `Relatorio`, `Mensagem`). A autenticação é o cabeçalho SOAP `AuthUser` (`UserName`, `Password`), não WS-Security. O `soap:address` do WSDL é `http://`: nunca usar esse endereço; o do modo real vem da configuração, em `https://`.
- XSD de trabalho (Fase 0): os `xs:include` de 2017 têm duas grafias (`.XSD` em 13 ficheiros, `.xsd` em AFT e AI); na P7, `Programa` só é numérico no DOREC (em BA e DODES já é `StringAlfaNum3`).
- Relatórios reais do S3CP (Fase 0): `ReferenteAosIDs` vem sempre vazio; não há campo de aceite ou rejeitado (rejeitado = há um `Registo/Tipo` `Erro`); `Tipo` aparece como `Informação`, `informação`, `Aviso` e `Erro`; o aviso de sequencialidade vem com `NumeroDaRegra` `0`; as regras identificam-se pelo código, nunca pelo texto.
- Regras de 2026 (Fase 0): 272 regras mais VG-000 a VG-022. Os 275 do MEGA_PROMPT §8.2 contam DOREC-017, DPPI-004 e DPPI-005, que foram eliminadas.
```

- **Justificação:** ponto 1: WSDL linhas 5–51, 108–161 (E-002); ponto 2: `Grep 'schemaLocation='` e `Grep 'name="(Programa|Medida|FonteFinanciamento)"'` em `dados\NT2017` (E-003, E-004); ponto 3: os 43 relatórios (L6 2.7.1, 2.7.5); ponto 4: L2 2.2 (PLANO 2.8, C-05).
- **Verificação:** `Select-String … -SimpleMatch -Pattern 'Webservice (Fase 0)'`, `'XSD de trabalho (Fase 0)'`, `'Relatórios reais do S3CP (Fase 0)'` e `'Regras de 2026 (Fase 0)'` devolvem 1 linha cada, todas entre "## Armadilhas já verificadas" e "## Forma de trabalhar" (comparar os números de linha).

---

## Verificação final (validador)

1. Os títulos de nível 2 são os mesmos e pela mesma ordem: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -Pattern '^## '` devolve "O que é", "Estado", "Restrições invioláveis", "Fontes de verdade", "Comandos", "Arquitetura — o que atravessa vários módulos", "Armadilhas já verificadas", "Forma de trabalhar".
2. A secção "## Estado" é igual à que o criador copiou para o relatório antes de editar.
3. As verificações dos passos 1 a 10 passam.
4. As restrições invioláveis 1 a 11 estão iguais (comparar com o texto citado no MEGA_PROMPT §6 e com a lista atual: 11 linhas numeradas entre "## Restrições invioláveis" e "## Fontes de verdade").
5. Nenhum outro ficheiro foi alterado pelo criador nesta tarefa.
