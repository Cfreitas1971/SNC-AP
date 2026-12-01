# E-070 — Plano de correção: `.claude\` entra no primeiro commit sem registo

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (reverificação final, N-3). Gravidade indicada: menor (registar antes do primeiro commit).
> Executa: **planeador** (`docs/DUVIDAS.md`, `docs/PLANO.md`, `docs/planos/F1_plano.md`, `docs/planos/E-056_correcao.md`; aplicado nesta data). Verifica: validador (secção 6).
> Não se dá resposta pela pessoa: fica como pressuposto para aceitação (A-22), como o A-21. Nenhum código, `.gitignore` ou ficheiro de `.claude\` muda.

## 1. Confirmação

**Confirmado** (só leitura, 2026-11-29):

- `git status --porcelain --untracked-files=all` lista `.claude/settings.json` e `.claude/agents/criador.md`, `gestor-projeto.md`, `planeador.md`, `validador.md` como `??`: entram no primeiro commit. O `.gitignore` do projeto (17 linhas) não fala de `.claude`.
- `.claude\settings.json` (78 bytes) só liga um plugin do Claude Code. As quatro definições de agentes (2 a 4 KB cada) são instruções de trabalho. Grep `(?i)password|senha|token|apikey|api_key|secret|https?://` em `.claude\`: 0. As únicas menções a caminhos são "a pasta do OneDrive" e `dados/`, sem valores dos ficheiros reais.
- Nenhum documento do planeador o regista: Grep `\.claude|settings\.local|settings\.json` em `docs/**/*.md`, `CLAUDE.md`, `MEGA_PROMPT.md`, `.gitignore`: só a linha do E-070 no `docs/ERROS.md` e o `docs/planos/E-026_correcao.md` l. 23 e 25, onde o planeador já tinha relatado ao gestor, "fora do âmbito", que `.claude\` não estava ignorada e que nenhum plano dizia se entrava no git. A DT-09 (`PLANO.md` secção 4), a P-27, o A-21 (`DUVIDAS.md`) e o `F1_plano.md` 3.1 não falam de `.claude\`.
- Não existe `.claude\settings.local.json`. `git check-ignore -v .claude/settings.local.json` mostra que, **neste PC**, já seria ignorado por uma regra `**/.claude/settings.local.json` da configuração global do git do utilizador (fora do repositório). Essa regra não acompanha o repositório: noutro posto, ou noutra conta, um `settings.local.json` apareceria no `git status`.

## 2. Causa

A mesma do E-056: o que entra no primeiro commit foi decidido por omissão (tudo o que o `.gitignore` não exclui), e os documentos só registaram o que a restrição 9 e a P-27 nomeiam. O E-056 tratou `dados\` e não procurou as outras pastas que o `git status` mostra; o aviso do E-026 sobre `.claude\` ficou "fora do âmbito", entregue ao gestor, sem passar a P-xx nem a A-xx.

## 3. Procura de outros sítios (`git status`, só leitura)

Lista completa de `git -c core.quotepath=false status --porcelain --untracked-files=all` (2026-11-29), agrupada pela primeira pasta, e o documento que prevê cada grupo:

| Entrada | Ficheiros | Onde está previsto |
|---|---|---|
| `.claude/` | 5 | **Nenhum** (este erro) → A-22 |
| `.gitattributes`, `.gitignore`, `requirements.txt`, `pytest.ini`, `arrancar.py` | 5 | `F1_plano.md` §4 e T1.1, T1.9 (F1-D7, F1-D8) |
| `CLAUDE.md`, `MEGA_PROMPT.md` | 2 | `F1_plano.md` §0 regra 5 ("raiz") e §9 ponto 3 (a procura dos valores reais exclui só `docs/` e o `MEGA_PROMPT.md`); P-27 (o `MEGA_PROMPT.md` "que o `.gitignore` da T1.1 não exclui") |
| `app/` | 107 | `F1_plano.md` §4 (com o `erro.html`, E-071), T1.4 (17 + 17 XSD, 22 + 22 tabelas, conferidos no disco), T1.9 (estáticos, incluindo `img/edia.jpg`) |
| `dados/` | 108 | A-21 (E-056) |
| `docs/` (fora de `leituras/`, ignorada) | `DECISOES.md`, `DUVIDAS.md`, `ERROS.md`, `PLANO.md`, `planos/*.md`, `webservice/catalogoEE3A77.wsdl` | Resposta à P-27, opção (b): "o resto de `docs/` entra como está"; DT-09. O WSDL está em `docs/` e foi descarregado com autorização da pessoa (`CLAUDE.md`, "Fontes de verdade") |
| `scripts/` | 2 | `F1_plano.md` §4, T1.4 e 5.1-bis |
| `tests/` | 13 (`conftest.py`, 9 `test_*.py`, 3 sintéticos) | `F1_plano.md` §4, T1.8 (sintéticos) |

Não aparece mais nenhuma pasta nem ficheiro versionável que os documentos não prevejam. Ficam fora do `git status` (ignorados pelo `.gitignore`): `.venv\`, `.pytest_cache\`, os `__pycache__\` (também um na raiz) e `tests\fixtures_reais\`.

## 4. Forma escolhida

**A-22** (item de aceitação), e não pergunta, pela mesma razão do A-21: é uma escolha técnica do repositório; não é interpretação da norma nem matéria contabilística, e a restrição 9 (dados reais) e a 8 (credenciais) não abrangem estes ficheiros. Liga-se à DT-09, à P-27 e ao A-21, que não falam de `.claude\`. Se a pessoa o recusar, passa a pergunta e bloqueia o primeiro commit.

**Um eventual `.claude\settings.local.json`: proposta, não decisão.** O A-22 propõe acrescentar `.claude/settings.local.json` ao `.gitignore` do projeto, porque é a configuração pessoal do Claude Code em cada posto e não é para partilhar, e porque a regra que hoje o ignora é a global deste PC, que não acompanha o repositório. A linha **não** se acrescenta enquanto a pessoa não aceitar a proposta. Se a aceitar, o criador acrescenta a linha (alteração de uma linha no `.gitignore`, com a verificação `git check-ignore -v .claude/settings.local.json` a mostrar `.gitignore` como origem); o planeador escreve esse passo quando a resposta chegar.

## 5. Correção (aplicada pelo planeador)

`docs/DUVIDAS.md`:

- Lista "Pressupostos para aceitação": **A-22** novo, com as cinco colunas: dúvida "— (DT-09, P-27 e A-21, parte que não cobrem; `F1_plano.md` 3.1; E-070)"; pressuposto (os 5 ficheiros, sem credenciais nem valores reais; a proposta do `settings.local.json`, marcada "Proposta, não decidida"); natureza (escolha técnica do repositório; restrições 8 e 9; P-27; DT-09); "Se for recusado, bloqueia" (fecho da Fase 1, primeiro commit; consequência de recusar a proposta).
- P-27, "Estado": remete também para o A-22.
- Contagens: cabeçalho (nota de atualização), l. 5, l. 19 ("22 (A-01 a A-22)"), introdução das perguntas e título da lista.

`docs/PLANO.md`: cabeça (l. 3, nota; l. 4, A-01 a A-22); linha "Pressupostos" da Fase 1 (A-22); secção 8, "Atualização" (entrou o A-22).

`docs/planos/F1_plano.md`: 3.1, linha nova de `.claude\` (A-22; o criador não acrescenta a linha do `settings.local.json` sem a aceitação); l. 4 (A-22) e l. 5 (cabeça); §4, nota do E-071 (`.claude\` entre o que já existia).

`docs/planos/E-056_correcao.md`: nota datada a seguir à verificação 4 (a contagem passou a 22).

## 6. Verificação (validador)

1. `docs/DUVIDAS.md`: a linha A-22 existe a seguir à A-21, com as cinco colunas preenchidas, cita a DT-09, a P-27, o A-21 e o E-070, e marca a parte do `settings.local.json` como "Proposta, não decidida".
2. Contagens: Grep `22 \(A-01 a A-22\)` em `docs/DUVIDAS.md`: 1 (l. 19). Grep `A-01 a A-21` em `docs/DUVIDAS.md` e `docs/PLANO.md`: só na nota histórica datada do `PLANO.md` §8 (frase do E-056).
3. A P-27 ("Estado") remete para o A-22; a linha "Pressupostos" da Fase 1 do `PLANO.md` e o `F1_plano.md` 3.1 têm o A-22.
4. `.gitignore` sem alterações (17 linhas, as de hoje) e `.claude\` sem alterações; `git check-ignore -v .claude/settings.local.json` continua a mostrar a regra global, não o `.gitignore` do projeto.
5. Repetir a lista da secção 3 com `git status --porcelain --untracked-files=all`: as entradas são as da tabela (salvo os ficheiros de planos novos em `docs/planos/`).
6. Nenhum texto novo tem valores dos ficheiros reais (P-27) nem o nome da conta do utilizador.
