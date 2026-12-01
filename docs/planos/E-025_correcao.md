# E-025 — Plano de correção: o PLANO diz que não há `lxml` nem `.venv`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo planeador (plano da Fase 1). Gravidade: menor.
> Executa: **planeador** (o erro está no `docs/PLANO.md`). Verifica: validador.

## 1. Confirmação

**Confirmado.** O `docs/PLANO.md` diz, no presente:

- §1.3 (l. 51): "**Validação XSD com `lxml`:** não há `lxml` nem `.venv`, e esta fase não instala nada. […] Os EC e DPPI reais nunca foram validados contra nenhum XSD";
- §7, R-13 (l. 601): "Validação XSD não repetida nesta fase | Sem `lxml` (1.3)".

Estado em 2026-11-29, verificado pelo planeador só com leitura:

| Verificação | Resultado |
|---|---|
| `Test-Path C:\Dev\EDIA\SNC-AP_Report\.venv` | `True` |
| `.venv\Scripts\python.exe --version` | `Python 3.12.10` |
| `.venv\Scripts\python.exe -c "import lxml.etree as e; print(e.__version__, e.LIBXML_VERSION)"` | `6.2.0 (2, 11, 9)` |
| `requirements.txt` | tem `lxml==6.2.0` (gerado pelo criador na T1.1) |

O próprio `F1_plano.md` (T1.1, l. 140) manda "reutilizar o `.venv` existente (Python 3.12.10, `lxml` 6.2.0)". O texto do PLANO estava certo na Fase 0 e ficou desatualizado.

## 2. Causa

O §1.3 e o R-13 descrevem o estado da Fase 0 no presente e sem data ("não há", "nesta fase"). O PLANO foi atualizado no arranque da Fase 1 (cabeçalho, l. 3) só nos pontos tocados pelas respostas da pessoa; ninguém reviu as frases que descreviam o ambiente.

A mesma causa afeta (Grep `lxml`, `.venv`, `nunca foram validados`, `nunca validados` nos `.md`):

| Onde | Texto | Ação |
|---|---|---|
| `PLANO.md` §1.3 (l. 51) | "não há `lxml` nem `.venv`"; "Os EC e DPPI reais nunca foram validados" | Passo 1 |
| `PLANO.md` §7, R-13 (l. 601) | "não repetida nesta fase"; "Sem `lxml` (1.3)" | Passo 2 |
| `PLANO.md` Fase 1, "Riscos" (l. 490) | "EC e DPPI reais nunca validados (podem falhar no XSD de 2017)" | Passo 3 (desatualizado pela informação da sessão principal, que o gestor transmitiu; ver secção 4) |
| `PLANO.md` §2.11, linha "§9, Fase 1" (l. 360), e §3.6, C-09 (l. 418) | "EC e DPPI, nunca validados" / "EC e DPPI nunca validados" | Passo 4 |
| `PLANO.md` §2.1, linha "Resultado" (l. 74) | "Não reverificado [exige validador] […] EC e DPPI ficam por validar" | Nenhuma: é o registo do que a leitura da Fase 0 mostrou, e continua verdade que nenhum teste da Fase 1 o reverificou ainda; o §1.3 atualizado remete para os testes |
| `PLANO.md` §2.2, n.º 1 e 2 ("[exige validador]") | Previsão para o DPPI e o EC contra o XSD de 2026 | Nenhuma: a marca diz precisamente que se confirma na Fase 1 |
| `docs/planos/E-012_correcao.md` l. 38 | "esta fase não instala nada" (sobre `pdftoppm`, na Fase 0) | Registo de plano verificado: não se edita |
| `CLAUDE.md`, "Estado" | "Não há código nem git." | Não é documento do planeador (a secção "Estado" é do gestor, no fim de cada fase): relatado ao gestor, não corrigido aqui |

## 3. Passos (Edit, planeador)

Cada texto atual tem de aparecer exatamente uma vez; se não, parar. Nenhum passo acrescenta nem retira linhas.

**Passo 1** — `docs/PLANO.md`, §1.3, primeiro ponto:
- atual: `- **Validação XSD com `lxml`:** não há `lxml` nem `.venv`, e esta fase não instala nada. Ficam sem reverificação os resultados do MEGA_PROMPT §4.1 e §4.2. Os EC e DPPI reais nunca foram validados contra nenhum XSD (o §4.1 cobre 13 tipos).`
- novo: `- **Validação XSD com `lxml` (estado na Fase 0):** na Fase 0 não havia `lxml` nem `.venv`, e a fase não instalava nada. Ficaram sem reverificação os resultados do MEGA_PROMPT §4.1 e §4.2, e os EC e DPPI reais não tinham sido validados contra nenhum XSD (o §4.1 cobre 13 tipos).`
- e, no fim do mesmo ponto (depois de "espaços nas pontas de tipos `xs:normalizedString`."), acrescentar na mesma linha: ` **Atualização (Fase 1, 2026-11-29; E-025):** o `.venv` da pasta do projeto existe, com Python 3.12.10 e `lxml` 6.2.0 (libxml2 2.11.9), e o `requirements.txt` fixa `lxml==6.2.0` (verificado pelo planeador). A sessão principal informou, sem que o planeador o tenha reproduzido, que os 3 EC e os 3 DPPI reais validam no XSD de 2017 e que, no de 2026, os EC falham só pelos valores negativos em `PagamentosPrevistosAteFinalAnoCorrente` e os DPPI só pelos quatro campos `Nivel…` (o que 2.2 previa). A confirmação formal é a dos testes da Fase 1 (T1.4 k e l; T1.8).`

**Passo 2** — `docs/PLANO.md`, §7, R-13:
- atual: `| R-13 | Validação XSD não repetida nesta fase | Sem `lxml` (1.3) |`
- novo: `| R-13 | Validação XSD não repetida na Fase 0 | Sem `lxml` na Fase 0 (1.3); desde a Fase 1 há `.venv` com `lxml` 6.2.0 (1.3, atualização; E-025) |`
- a coluna "Mitigação" passa de `É a primeira verificação da Fase 1;` para `É a primeira verificação da Fase 1 (T1.4 k e l; T1.8);` (o resto fica).

**Passo 3** — `docs/PLANO.md`, Fase 1, "Riscos":
- atual: `EC e DPPI reais nunca validados (podem falhar no XSD de 2017);`
- novo: `EC e DPPI reais ainda sem validação pelos testes da fase (a sessão principal informa que passam no XSD de 2017: 1.3, atualização);`

**Passo 4** — `docs/PLANO.md`, §2.11 e §3.6 (registos da divergência C-09, que ficam; só se data a afirmação):
- atual: `| Inclui EC e DPPI, nunca validados, e 7 reportes de 2025 |` → novo: `| Inclui EC e DPPI, não validados na Fase 0 (1.3), e 7 reportes de 2025 |`
- atual: `| EC e DPPI nunca validados; 7 reportes de 2025;` → novo: `| EC e DPPI não validados na Fase 0 (1.3); 7 reportes de 2025;`

## 4. Pressuposto e limite

A informação sobre os EC e os DPPI vem da sessão principal, transmitida pelo gestor; o planeador não a reproduziu (não corre validação: o PowerShell serve-lhe só para inspecionar). Fica escrita como informação, não como facto verificado, até os testes T1.4 (k) e (l) a confirmarem. O PLANO não cita nenhum valor dos ficheiros reais: só o nome do campo, que já estava em 2.3 e 2.9.

## 5. Verificação (validador)

1. `Grep 'não há `lxml`|Sem `lxml` \(1.3\)|nunca foram validados|nunca validados'` em `docs/PLANO.md`: 0 ocorrências.
2. `& C:\Dev\EDIA\SNC-AP_Report\.venv\Scripts\python.exe -c "import lxml.etree as e; print(e.__version__)"` imprime `6.2.0`, igual ao que o §1.3 e o R-13 dizem; `requirements.txt` tem `lxml==6.2.0`.
3. O §1.3 e o R-13 dizem a que fase se refere cada afirmação ("na Fase 0", "desde a Fase 1").
4. Quando o lote A for entregue: o resultado dos testes T1.4 (k) e (l) confere com a frase da sessão principal no §1.3; se não conferir, é uma condição de paragem do `F1_plano.md` (S2 ou S3) e o planeador corrige o §1.3.
5. Os passos não criam nem apagam linhas: cada um substitui texto dentro de uma linha. Os números de linha deste plano são os de antes da correção; a proposta 5.1, escrita na mesma sessão, desloca as linhas do PLANO a partir da secção 5 (o R-13 e os riscos da Fase 1 encontram-se pelo texto).
