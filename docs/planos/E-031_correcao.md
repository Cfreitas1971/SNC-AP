# E-031 — Plano de correção: o que o `.gitignore` não cobre

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E3). Gravidade indicada: menor.
> Executa: **criador** (`.gitignore`, `app/core/config.py`, `tests/test_esqueleto.py`, `tests/test_config.py`, `docs/DECISOES.md`, secção "Comandos" do `CLAUDE.md`). Verifica: validador.
> Aplicar depois do E-030 e do E-033 (mesmo ficheiro `config.py`).

## 1. Confirmação

**Confirmado.** Na raiz, em 2026-11-29 (só leitura):

```
git check-ignore -v sub/entrada/x.xml app/entrada/x.xml snc_ap.sqlite3-journal snc_ap.sqlite3-wal snc_ap.sqlite3-shm .env.local entrada/x.xml snc_ap.sqlite3 x.db-wal
```

Saída: só `entrada/x.xml` (`.gitignore:11:/entrada/`) e `snc_ap.sqlite3` (`.gitignore:8:*.sqlite3`). Os outros sete caminhos não estão ignorados.

Com as omissões não há exposição: a base fica em `%LOCALAPPDATA%` (fora do projeto) e as pastas de trabalho por omissão são `/entrada/`, `/validados/` e `/arquivo/`, que estão ignoradas.

## 2. Causa

Duas causas diferentes:

1. **O plano não previu os ficheiros auxiliares nem as variantes.** A lista da T1.1 (`docs/planos/F1_plano.md` l. 115–131) não inclui os ficheiros que o SQLite cria ao lado da base (`-journal`, `-wal`, `-shm`) nem variantes do `.env`. O criador seguiu a lista.
2. **A configuração aceita qualquer pasta dentro do projeto.** A restrição 9 manda ter as pastas de trabalho e a base no `.gitignore`. O `.gitignore` só pode listar sítios fixos, mas `carregar_config` aceita uma pasta de trabalho ou uma base em qualquer sítio dentro da `raiz` (`app/core/config.py` l. 100–101 e 103–107). Uma configuração assim põe dados reais fora do `.gitignore` sem aviso.

Outros sítios com a mesma causa:

| Onde | Efeito | Ação |
|---|---|---|
| E-030: uma pasta vazia dava a `raiz` | Arquivo ou entrada na raiz, fora do `.gitignore` | Corrigido pelo E-030; o passo 2 deste plano também o apanha |
| Base dentro do projeto (por exemplo `SNCAP_BASE_DADOS=bd\x.dat`) | Fora do `.gitignore` se a extensão não for `.db`, `.sqlite` ou `.sqlite3`. Em produção o projeto está numa partilha (P-01) e, se for uma unidade mapeada (`P:\…`), a recusa de UNC da F1-D2 não a apanha | Coberto pelo passo 2 |
| `app/rececao/leitura.py`, `app/web/main.py`, `arrancar.py` (lote B) | Usam o `Config`; não decidem caminhos | Nenhuma |
| `tests/` | Usam pastas temporárias fora do projeto (`tmp_path`, `config_temporaria`) | Nenhuma |

## 3. Opções para a causa 2 (decisão técnica)

| | O quê | Cobre | Custo |
|---|---|---|---|
| **A** | Só documentação: a secção "Comandos" diz que uma pasta de trabalho ou uma base dentro do projeto tem de ir para o `.gitignore` | Nada por si; depende de alguém se lembrar | Uma frase |
| B | Tirar a âncora às três linhas (`entrada/` em vez de `/entrada/`, idem as outras duas) | Só subpastas com esses três nomes (`sub/entrada/`, `app/entrada/`); não cobre `SNCAP_PASTA_ARQUIVO=historico` | Esconderia do git, sem aviso, qualquer pasta de testes ou de código futura com esses nomes (por exemplo `tests/fixtures/…/entrada/`) |
| **C, recomendada** | A configuração recusa (`ConfiguracaoInvalida`) uma pasta de trabalho dentro do projeto que não seja uma das três pastas por omissão nem esteja dentro de uma delas, e recusa a base dentro do projeto | Todos os casos: o que fica dentro do projeto é sempre o que o `.gitignore` já exclui | Cerca de 10 linhas; muda o teste 5 da T1.2 |

Recomendo a C. A restrição 9 é inviolável e a C é a única opção que não depende de alguém se lembrar. A configurabilidade pedida na P-02 mantém-se: as pastas podem ir para qualquer sítio fora do projeto. Que a base fique fora da pasta do projeto já é o que diz o `docs/PLANO.md` T1.2 (l. 544: "fora do OneDrive e fora da pasta do projeto"). A C mantém as âncoras do `.gitignore`. Se o gestor escolher a A, faz-se só o passo 1 e a frase do passo 4.

## 4. Passos (opção C)

**Passo 1 — `.gitignore`.** Acrescentar, sem mudar nem reordenar as 13 linhas atuais:

```
.env.*
*.db-*
*.sqlite-*
*.sqlite3-*
```

(`*.sqlite3-*` cobre `-journal`, `-wal` e `-shm`. Não se acrescenta nenhuma exceção para um `.env.exemplo`: não existe.)

**Passo 2 — `app/core/config.py`.** Em `carregar_config`, depois de calcular as três pastas e a base, e antes de construir o `Config`:

- `raiz_resolvida = raiz.resolve()`; `omissoes = [(raiz / n).resolve() for n in ("entrada", "validados", "arquivo")]`.
- Para cada pasta de trabalho (`SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_VALIDADOS`, `SNCAP_PASTA_ARQUIVO`): se o caminho resolvido for a `raiz_resolvida` ou estiver dentro dela, e não for uma das `omissoes` nem estiver dentro de uma delas, levantar `ConfiguracaoInvalida` com o nome da variável, o caminho e o motivo, em português. Por exemplo: "SNCAP_PASTA_ARQUIVO aponta para <caminho>, dentro da pasta do projeto mas fora das pastas que o .gitignore exclui (entrada, validados, arquivo). Use uma destas ou uma pasta fora do projeto."
- Base: se o caminho resolvido estiver dentro da `raiz_resolvida`, levantar `ConfiguracaoInvalida`: "A base de dados não pode ficar dentro da pasta do projeto: <caminho>. Use o disco local do PC (por omissão, %LOCALAPPDATA%\SNC-AP_Report)."
- "Dentro" = `alvo == raiz_resolvida or raiz_resolvida in alvo.parents` (o mesmo critério do teste atual `test_base_por_omissao`, l. 52).

**Passo 3 — testes.**

`tests/test_esqueleto.py`: acrescentar `".env.*"`, `"*.db-*"`, `"*.sqlite-*"` e `"*.sqlite3-*"` à lista `LINHAS_GITIGNORE` (falham antes do passo 1).

`tests/test_config.py`:

1. **Mudar** `test_caminho_relativo_conta_a_partir_da_raiz` (l. 43–45), que hoje usa `outra` (dentro da raiz, passaria a ser recusado): `SNCAP_PASTA_ENTRADA=r"..\fora_do_projeto"` dá `(tmp_path.parent / "fora_do_projeto").resolve()`. Continua a provar que o caminho relativo conta a partir da `raiz`.
2. `test_pasta_dentro_do_projeto_fora_das_omissoes_recusada`: `SNCAP_PASTA_ENTRADA="outra"`, `SNCAP_PASTA_ARQUIVO=r"sub\arquivo"` e `SNCAP_PASTA_VALIDADOS=str(tmp_path)` (absoluto, a própria raiz): cada uma dá `ConfiguracaoInvalida`.
3. `test_pasta_dentro_de_uma_omissao_aceite`: `SNCAP_PASTA_ARQUIVO=r"arquivo\2027"` é aceite; `SNCAP_PASTA_ENTRADA=str(tmp_path.parent / "fora")` (absoluto, fora) é aceite.
4. `test_base_dentro_do_projeto_recusada`: `SNCAP_BASE_DADOS=r"bd\x.sqlite3"` e `SNCAP_BASE_DADOS=str(tmp_path / "x.dat")` dão `ConfiguracaoInvalida`.

Os testes 2 e 4 falham antes do passo 2. Os testes atuais `test_pastas_por_omissao`, `test_base_por_omissao` e o teste 5 de `tests/test_web.py` (pastas em `tmp_path`, fora da raiz real) não mudam.

**Passo 4 — secção "Comandos" do `CLAUDE.md`, parágrafo "Configuração".** A seguir a "Caminhos relativos contam a partir da raiz do projeto, não do diretório corrente." acrescentar: "Dentro do projeto só se aceitam as pastas `entrada`, `validados` e `arquivo` (ou subpastas delas), que o `.gitignore` exclui; a base de dados nunca fica dentro do projeto."

**Passo 5 — `docs/DECISOES.md`.** Próximo `I-` livre: "A configuração recusa uma pasta de trabalho dentro do projeto que não seja `entrada`, `validados` ou `arquivo` (ou subpasta delas) e recusa a base dentro do projeto; o `.gitignore` cobre também `.env.*` e os ficheiros auxiliares do SQLite. | E-031: a restrição 9 não pode depender de o `.gitignore` adivinhar caminhos configurados."

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_esqueleto.py tests\test_config.py
git check-ignore tests/fixtures_reais/x.xml .env app.db docs/leituras/L6_ficheiros_reais_design.md entrada/x.xml validados/x.xml arquivo/x.xml
git check-ignore snc_ap.sqlite3-journal snc_ap.sqlite3-wal snc_ap.sqlite3-shm x.db-journal x.sqlite-wal .env.local
git status --porcelain --untracked-files=all
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: os testes passam; o primeiro `git check-ignore` imprime as sete linhas da T1.1 e o segundo as seis; o `git status` não mostra nada novo além das alterações a `.gitignore`, `config.py`, aos dois ficheiros de teste, ao `CLAUDE.md` e ao `DECISOES.md`; a suite completa passa.

Nota para a reverificação: na opção C, `sub/entrada/x.xml` e `app/entrada/x.xml` **continuam** sem `git check-ignore`. Por desenho, a configuração já não deixa lá pôr uma pasta de trabalho (testes 2 e 3 do passo 3).

## 6. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`:

- T1.1, bloco do `.gitignore` (l. 116–130): acrescentar, a seguir a `/arquivo/`, as quatro linhas do passo 1. Na nota a seguir (l. 131), acrescentar: "`.env.*` e `*.db-*`, `*.sqlite-*`, `*.sqlite3-*` (ficheiros auxiliares do SQLite): E-031."
- T1.1, "Testes" (l. 155): "o `.gitignore` tem cada uma das linhas acima" passa a abranger as 17.
- T1.2, a seguir ao item da recusa da base (l. 226), acrescentar: "- Uma pasta de trabalho dentro da `raiz` só é aceite se for `<raiz>\entrada`, `<raiz>\validados` ou `<raiz>\arquivo`, ou estiver dentro de uma delas; a base é recusada se ficar dentro da `raiz`. Mensagem em português com a variável e o caminho (E-031; restrição 9)."
- T1.2, teste 5 (l. 234): "`SNCAP_PASTA_ENTRADA=..\fora_do_projeto` dá `<pasta-mãe de tmp_path>\fora_do_projeto`". Acrescentar o teste "12. pasta de trabalho dentro da raiz fora das três por omissão → `ConfiguracaoInvalida`; dentro de uma delas → aceite; base dentro da raiz → `ConfiguracaoInvalida` (E-031)".
- §8, parágrafo "Configuração" (l. 567): acrescentar a frase do passo 4.

`docs/PLANO.md`, T1.2, coluna "O que criar e onde" (l. 544): "A configuração recusa uma base de dados num caminho UNC (`\\…`) ou com `OneDrive` no caminho" passa a "A configuração recusa uma base de dados num caminho UNC (`\\…`), com `OneDrive` no caminho ou dentro da pasta do projeto, e uma pasta de trabalho dentro do projeto que não seja `entrada`, `validados` ou `arquivo` (E-031)". T1.1 (l. 543): acrescentar `.env.*` e os ficheiros auxiliares do SQLite à lista do `.gitignore`.
