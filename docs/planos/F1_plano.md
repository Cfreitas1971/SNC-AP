# Plano de tarefa — Fase 1: Fundação e validação estrutural

> Planeador, 2026-11-29. Executa: `criador`. Verifica: `validador`.
> Fontes: MEGA_PROMPT §6, §7, §8.1, §8.2, §9; `docs/PLANO.md` §2.1, §2.4, §2.7, §4 (DT-01 a DT-12 quando este plano foi escrito; a DT-13, de 2026-11-29, é da Fase 5), §6 (Fase 1, T1.1 a T1.9); `docs/DUVIDAS.md` (respostas às P-01, P-02, P-03 e P-27 e, depois, à P-18, todas de 2026-11-29; D-01, D-02, D-03, D-06, D-08, D-50, D-54, D-55; A-01 a A-04, A-14 e, depois, A-19, A-20, A-21 e A-22); notas `docs/leituras/L5_xsd_tabelas_fonte.md` (L5) e `docs/leituras/L6_ficheiros_reais_design.md` (L6); originais em `dados\NT2017` e `dados\NT2026` (números de linha verificados nesta data com `Grep`).
> Atualizado em 2026-11-29, depois da validação dos documentos, com as correções E-030 a E-035 (T1.1, T1.2, T1.3, T1.4 (m), T1.8, F1-D1, secção 8), E-041 (F1-D4), E-042 (T1.5) e, antes da correção do código, E-045, E-047, E-048 e E-049 (T1.7, T1.8, T1.9; planos em `docs/planos/`). Depois, ainda em 2026-11-29: E-046, opção C escolhida pelo gestor (F1-D4, T1.6), e E-050 (T1.6); e E-052 e E-053 (este cabeçalho e o pressuposto do autor em 3.1, agora A-20). Depois da reverificação final, ainda em 2026-11-29: E-056 (3.1, `dados\` no git, agora A-21), E-059 (3.2 e F1-D1), E-061 (F1-D3, T1.6), E-062 (T1.2), E-063 (T1.9), E-064 (T1.1), E-065 (F1-D1, T1.2), E-066 (T1.4 (a), (k) e (l)) e secção 8 (E-059, E-061, E-062). No fecho da fase, ainda em 2026-11-29: E-070 (3.1, `.claude\` no git, A-22), E-071 (§4 e templates da T1.9, com o `erro.html` do E-049) e E-072 (T1.8, testes 3 e 4, e S6: notas de confirmação das marcas [exige validador]).
> Este ficheiro entra no git: **não contém nenhum valor dos ficheiros reais** (os enumerados na P-27). Onde um teste precisa de um valor real, lê-o de `tests/fixtures_reais/`.

## 0. Regras desta fase

1. **Nunca** contactar o webservice do S3CP nem descarregar o WSDL. Não há código de envio nesta fase; o modo de envio é a constante `simulado`.
2. `dados\`, a pasta do OneDrive (`C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026`) e `C:\Dev\EDIA\DKPI` são **só leitura**: abrir para ler, copiar; nunca escrever, mover, renomear nem apagar.
3. Os XSD originais nunca se editam; as cópias de trabalho só se geram pelo script da T1.4. Nunca editar as cópias à mão.
4. O criador não escreve em `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/` nem `docs/leituras/`, nem no `MEGA_PROMPT.md`. No `CLAUDE.md` escreve só a secção "Comandos" (secção 8 deste plano). Cria `docs/DECISOES.md` (secção 3.2).
5. Nenhum ficheiro que vá para o git (`app/`, `tests/` fora de `tests/fixtures_reais/`, `scripts/`, raiz) contém valores tirados dos ficheiros reais. Os testes sintéticos usam valores inventados (contas `01`, `01.1`; montantes `0.00` e `10.00`; descrições "Conta sintética"; NIF de entidade parceira `999999990`). O NIF da EDIA (`503450189`) e os nomes oficiais dos ficheiros não são valores reais no sentido da P-27.
6. Valores monetários: nesta fase não se fazem contas; nenhuma coluna `Float` na base.
7. **Condições de paragem** (secção 6): quando uma acontece, o criador para, não ajusta nada para o resultado "passar" e relata ao gestor com a evidência (ficheiro, elemento, mensagem). O registo em `docs/DUVIDAS.md` é feito pelo planeador.
8. Nada de funcionalidades que o MEGA_PROMPT e o PLANO não pedem para a Fase 1: sem regras de conteúdo (Fase 2), sem conversão, sem formulários, sem envio, sem salvaguarda de rede nos testes (DT-11 é da Fase 5).

## 1. Critério de aceitação

MEGA_PROMPT §9: os 34 XSD carregam; todos os XML reais de 2026 passam no perfil NT2017; há testes negativos por tipo de erro estrutural.

Leitura do critério (PLANO §6, Fase 1; A-03, assumido): "todos os XML reais de 2026" são os **99 reportes distintos** que a receção reconhece na cópia plana da pasta real (incluindo os 7 de 2025, os 3 EC e os 3 DPPI); os 2 `_ant`, os 2 `.HTML` e os 43 relatórios são ignorados e listados. Se um EC ou um DPPI real falhar no XSD de 2017, para-se (secção 6, S2).

## 2. Ordem de execução e pontos de entrega

Dois lotes, como proposto pelo gestor, com uma alteração: **a T1.5 faz-se antes da T1.4**, porque a lista de tabelas fonte de cada perfil fica definida uma só vez em `app/normas/perfis.py` (T1.5) e o script da T1.4 importa-a para saber o que copiar (DT-12; L5 7, Fase 2: "cada perfil declare explicitamente a lista").

**Lote A — fundação e XSD de trabalho**

1. T1.1 (esqueleto, `.gitignore`, `.gitattributes`, `git init`).
2. Cópia dos ficheiros reais para `tests/fixtures_reais/2026_plana/` (secção 5.1-bis), **só depois** de o `.gitignore` existir e de `git check-ignore` o confirmar.
3. T1.2 (configuração).
4. T1.3 (base de dados e auditoria).
5. T1.5 (perfis).
6. T1.4 (script dos XSD de trabalho e das tabelas), com a verificação antecipada dos reportes reais contra o XSD de 2017 e do teste do §4.2 (só XSD).

**Ponto de entrega A.** O criador entrega com: a saída de `pytest` (passados, saltados, falhados), a saída do script da T1.4, o `app/normas/CORRECOES.md`, a saída de `git status --porcelain --untracked-files=all` e o resultado das verificações antecipadas (T1.4, testes k e l). Se alguma condição de paragem aconteceu, o lote B não começa sem nova indicação.

Razão para antecipar as verificações k e l (escrita antes do lote A): o MEGA_PROMPT §4.1 e §4.2 ainda não tinham sido reverificados com `lxml` (PLANO 1.3, R-13), e os EC e DPPI reais ainda não tinham sido validados por nenhum teste; se falhassem, sabia-se antes de construir a receção. Resultado no ponto de entrega A (2026-11-29; E-029): os testes k e l passaram. Os 99 reportes, incluindo os 3 EC e os 3 DPPI, validam no NT2017; com `Ano` 2027, no NT2026 falham só os 3 DPPI (elementos `Nivel…`) e os 3 EC (valores negativos em campos `DecimalS3CPPositivo`).

**Lote B — receção, validação e interface**

7. T1.6 (receção, sem validação ligada).
8. T1.7 (nível 1).
9. T1.8 (nível 2 e ligação da validação à receção).
10. T1.9 (interface mínima, leitura periódica, `arrancar.py`).
11. Secção "Comandos" do `CLAUDE.md` e `docs/DECISOES.md`.

**Ponto de entrega B (fim da fase).** O criador entrega com a saída completa de `pytest` (com os ficheiros reais presentes não pode haver testes saltados), a verificação manual da interface (secção 5, T1.9) e `git status`. Depois o validador verifica (secção 9) e o gestor fecha a fase com a pessoa.

## 3. Pressupostos e decisões técnicas desta fase

### 3.1 Pressupostos (já registados; a pessoa pode recusar)

| Pressuposto | Origem |
|---|---|
| Autor = conta Windows da sessão (`getpass.getuser()`) | A-20 (a resposta à P-01 não fala da identificação; E-052) |
| Python 3.12 e acesso ao PyPI em cada posto; ambiente em `%LOCALAPPDATA%\SNC-AP_Report\venv` | D-54, P-28 |
| Histórico em cada PC; arquivo comum endereçado pelo conteúdo, sem sobrescrever | D-55, P-28 |
| CPLC: `000A` válido; forma com mês e dia aceite com aviso; o mesmo nome com conteúdo novo é versão nova | P-03 (respondida), D-01 |
| Dois nomes ou mais do mesmo reporte na `entrada` na mesma leitura: nenhum é recebido até ficar só um (F1-D4) | A-19, D-01 (E-046) |
| Pares (`Periodo`, `Periodicidade`) admissíveis = tabela `Periodo` do perfil (`014T` sim, `013T` não) | A-01, D-02 |
| É reporte só o nome oficial com `.xml` ou `.XML`; o resto é ignorado com motivo, sem abrir | A-02, D-03 |
| P5 = `([A-Z0-9]{9})?` | D-06 (assumida → P-07) |
| P7 replica no NT2017 os tipos do XSD de 2026 (7 elementos; `totalDigits` 18 em `DecimalS3CP` e `DecimalS3CPPositivo`) | A-04, D-08 |
| Estilo: componentes do `style.css` do DKPI; tokens e tipografia do `DESIGN-SYSTEM.md` | A-14, D-50 |
| DT-04, DT-06, DT-07, DT-09, DT-12 como no PLANO §4 | assumidas até resposta |
| `dados\` entra no git (são as normas publicadas, não dados da EDIA; a restrição 9 não as inclui) | A-21 (a DT-09 e a resposta à P-27 não falam de `dados\`; E-056) |
| `.claude\` entra no git (o `settings.json` e as definições dos quatro agentes; sem credenciais nem valores reais). Um eventual `.claude\settings.local.json` só passa ao `.gitignore` se a pessoa aceitar essa proposta do A-22: até lá o criador não acrescenta a linha | A-22 (a DT-09, a resposta à P-27 e o A-21 não falam de `.claude\`; E-070) |

### 3.2 Decisões técnicas deste plano (o criador regista-as em `docs/DECISOES.md`, com a marca "assumida, à espera de aprovação", junto das DT-04, DT-06, DT-07, DT-09 e DT-12; quando um plano de correção muda uma F1-Dx, o plano traz o passo para o `docs/DECISOES.md` e a linha cita o E-xxx: E-059)

| # | Decisão | Porquê |
|---|---|---|
| F1-D1 | Configuração por variáveis de ambiente `SNCAP_*` e, em segundo lugar, por um `.env` na raiz; as variáveis de ambiente prevalecem; leitor de `.env` próprio (linhas `CHAVE=valor`, `#` comenta, sem aspas nem expansão); o `.env` está em UTF-8, com ou sem BOM, e outra codificação dá `ConfiguracaoInvalida` (E-033), tal como um `.env` com bytes nulos, que é o que fica de um UTF-16 ou UTF-32 sem BOM lido como UTF-8 (E-065); `SNCAP_PORTA` entre 1 e 65535 (E-033); sem dependência nova | T1.2; mínimo de dependências |
| F1-D2 | Base por omissão em `%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3`; a configuração recusa um caminho UNC (`\\…`) ou com `onedrive` (sem distinguir maiúsculas) | Resposta à P-01: disco local de cada PC, fora do OneDrive; o SQLite não deve ficar numa partilha |
| F1-D3 | Arquivo endereçado pelo conteúdo: `<arquivo>\<ano>\<período>\<sha256>\<nome tal como chegou>`; o caminho guardado na base é relativo à pasta do arquivo. O caminho mais longo que o arquivo cria (o temporário `.<uuid>.tmp`, 112 carateres a mais do que a pasta do arquivo) não pode passar de 259 carateres, o limite do Windows sem caminhos longos: a pasta do arquivo tem, no máximo, 147 carateres; se não couber, não se cria nada e o erro diz a causa (E-061) | D-55: pasta comum a vários PC; nunca sobrescrever; o caminho relativo não depende da letra de unidade de cada PC. O limite é fixo, e não o de cada PC, porque a pasta é comum a PC que podem não ter os caminhos longos ligados (`LongPathsEnabled` = 0 no PC de desenvolvimento; E-061) |
| F1-D4 | Identidade de um `Ficheiro` = (tipo, ano, período, periodicidade). O CPLC na forma com mês e dia conta como (`CPLC`, ano, `000`, `A`). O nome exato (com a caixa da extensão) guarda-se em cada `Versao`. Dois nomes ou mais da mesma identidade na mesma leitura: nenhum é recebido; todos vão para `erros` (E-046; consequência para a equipa no A-19 do `DUVIDAS.md`) | P-03: "o mesmo nome, como versão nova"; um CPLC por ano, o do próprio ano. A P-03 não fala do CPLC do ano N-1 "em ficheiros separados" (CPLC-005): fica como PRESSUPOSTO (D-26, P-34; E-041). Um CPLC do ano N-1 teria outro `Ano`, logo outra identidade: a regra de identidade não muda. Dois nomes da mesma identidade recebidos ao mesmo tempo: escolher um seria decidir em silêncio qual é o reporte, e comparar só com a última versão criava duas versões novas em cada leitura (E-046) |
| F1-D5 | Códigos das ocorrências: `VG-000` para XML mal formado, cabeçalho ilegível e erros de XSD (DT-06, alargada); os VG que o PLANO T1.7 cita (`VG-009`, `VG-018`, `VG-019`, `VG-020`); e `APP-NOM-01` a `APP-NOM-04` para verificações da aplicação sem regra da norma (secção 5, T1.7). Os `APP-` nunca aparecem como regras da norma | O relatório precisa de um código; não se inventam códigos com aspeto de regra oficial |
| F1-D6 | Leitura periódica por uma tarefa `asyncio` criada no arranque (`lifespan`), com `SNCAP_INTERVALO_LEITURA_S` (por omissão 300; `0` desliga); a leitura a pedido e a periódica passam pelo mesmo `threading.Lock` | §8.1 ("a pedido e periodicamente"); a mesma técnica da DT-10; o lock também evita usar o mesmo `XMLSchema` em duas threads |
| F1-D7 | Arranque por `arrancar.py` na raiz (`python <raiz>\arrancar.py`), que funciona a partir de qualquer diretório corrente | Resposta à P-01: o código corre a partir da partilha |
| F1-D8 | `.gitattributes` com `-text` para `dados/**`, `app/normas/**` e `tests/fixtures/**` | O git do PC tem `core.autocrlf=true` (verificado): sem isto, um checkout mudaria os fins de linha das cópias de trabalho e das fixtures, e os testes de bytes (T1.4 h, i) falhariam |
| F1-D9 | As cópias de trabalho têm o nome do original e um comentário de origem a seguir à declaração XML | Rastreabilidade; os `xs:include` de 2026 continuam a apontar para nomes que existem (L5 7, Fase 1) |
| F1-D10 | Sem migrações nesta fase: `Base.metadata.create_all` | A base da Fase 1 só tem histórico de receção; as migrações decidem-se quando o modelo mudar |

## 4. Estrutura no fim da fase

```
SNC-AP_Report\
├─ .gitignore  .gitattributes  requirements.txt  pytest.ini  arrancar.py
├─ app\
│  ├─ __init__.py
│  ├─ core\       __init__.py  config.py  modelos.py  auditoria.py
│  ├─ normas\     __init__.py  perfis.py  CORRECOES.md (gerado)
│  │  ├─ nt2017\  xsd_trabalho\ (17, gerados)  tabelas\ (22, copiadas)
│  │  └─ nt2026\  xsd_trabalho\ (17, gerados)  tabelas\ (22, copiadas)
│  ├─ rececao\    __init__.py  nomes.py  leitura.py
│  ├─ validacao\  __init__.py  ocorrencias.py  nomenclatura.py  xsd.py  niveis.py
│  └─ web\        __init__.py  main.py  templates\ (base, lista, relatorio, erro)  static\ (style.css, fonts\, img\)
├─ scripts\       gerar_xsd_trabalho.py  copiar_fixtures_reais.py
├─ tests\         conftest.py  test_*.py  fixtures\sinteticos\*.xml
│  └─ fixtures_reais\  (fora do git) 2026_plana\ e 2026_plana_manifesto.tsv
├─ docs\DECISOES.md (novo)
├─ .venv\  (T1.1; fora do git)
└─ entrada\  validados\  arquivo\  (criadas quando a aplicação as usar; fora do git)
```

Nota (2026-11-29; E-071): estrutura conferida contra o disco no fecho da fase. Já existiam antes da fase e ficam, sem se listarem acima: `CLAUDE.md` (a fase escreve só a secção "Comandos"), `MEGA_PROMPT.md`, `.claude\` (entra no git: A-22), `dados\` (entra no git: A-21) e o resto de `docs\` (`PLANO.md`, `DUVIDAS.md`, `ERROS.md`, `planos\`, `webservice\` e `leituras\`, esta fora do git). Os `__pycache__\` e o `.pytest_cache\` geram-se ao correr o Python e o `pytest` e estão no `.gitignore`.

Nada se cria em `app/conversao`, `app/correcao` nem `app/envio` nesta fase.

## 5. Tarefas

Todos os comandos correm no PowerShell 5.1, **na raiz do projeto** (`C:\Dev\EDIA\SNC-AP_Report`), sem `&&` nem `||`. `$py` abrevia `.\.venv\Scripts\python.exe`; escrevê-lo por extenso em cada comando (as variáveis não passam de um comando para o outro).

### T1.1 — Esqueleto, `.gitignore`, `.gitattributes`, `git init`

**Criar:**

- `.gitignore` com, pelo menos, estas linhas:
  ```
  .venv/
  __pycache__/
  *.pyc
  .pytest_cache/
  .env
  *.db
  *.sqlite
  *.sqlite3
  tests/fixtures_reais/
  docs/leituras/
  /entrada/
  /validados/
  /arquivo/
  .env.*
  *.db-*
  *.sqlite-*
  *.sqlite3-*
  ```
  (`/entrada/`, `/validados/`, `/arquivo/` são as pastas de trabalho por omissão na raiz: resposta à P-02; `docs/leituras/`: resposta à P-27, opção b; `.env.*` e `*.db-*`, `*.sqlite-*`, `*.sqlite3-*` (ficheiros auxiliares do SQLite): E-031.)
- `.gitattributes` (F1-D8):
  ```
  dados/** -text
  app/normas/** -text
  tests/fixtures/** -text
  ```
- `git init` na raiz, **depois** dos dois ficheiros acima. Sem remoto, sem commit, sem alterar a configuração global do git (secção 7).
- Pacotes vazios com `__init__.py`: `app`, `app/core`, `app/normas`, `app/rececao`, `app/validacao`, `app/web`. Pastas `scripts/`, `tests/`, `tests/fixtures/sinteticos/`.
- Dependências: reutilizar o `.venv` existente (Python 3.12.10, `lxml` 6.2.0). Instalar `fastapi`, `uvicorn`, `jinja2`, `sqlalchemy`, `httpx`, `pytest` (sem extras: `uvicorn` simples, não `uvicorn[standard]`). Fixar **todas** as versões instaladas com `pip freeze`, gravando em ASCII (no PowerShell 5.1 o `>` grava em UTF-16):
  ```
  & .\.venv\Scripts\python.exe -m pip install fastapi uvicorn jinja2 sqlalchemy httpx pytest
  & .\.venv\Scripts\python.exe -m pip freeze | Out-File -Encoding ascii requirements.txt
  ```
  O `requirements.txt` fica só com linhas `pacote==versão` (incluindo `lxml==6.2.0`). Não se acrescentam outros pacotes nesta fase.
- `pytest.ini`:
  ```
  [pytest]
  testpaths = tests
  pythonpath = .
  addopts = -rs
  ```
  (`-rs` mostra no resumo cada teste saltado e o motivo: resposta à P-27. `pythonpath = .` põe a raiz no caminho de importação, para o `pytest` correr a partir de qualquer diretório e também pelo `pytest.exe` (E-035).)
- `tests/conftest.py` com `RAIZ = Path(__file__).resolve().parents[1]` e a fixture `pasta_plana`, que devolve `RAIZ/"tests"/"fixtures_reais"/"2026_plana"` ou chama `pytest.skip("sem tests/fixtures_reais/2026_plana: ficheiros reais fora do git")`. Fixture `pasta_reais`, igual, para `tests/fixtures_reais/` (usada pelo teste do `_ant`).

**Testes (`tests/test_esqueleto.py`):** o `.gitignore` tem cada uma das 17 linhas acima; o `.gitattributes` tem as três linhas; cada linha de `requirements.txt` tem a forma `nome==versão` e os 7 pacotes (`fastapi`, `uvicorn`, `jinja2`, `lxml`, `sqlalchemy`, `httpx`, `pytest`) estão lá; os 6 pacotes de `app` têm `__init__.py`; um `pytest` filho, com o diretório corrente fora da raiz, corre um teste de `test_config.py` sem erro de importação (E-035); todos os `.py` de `app/`, `tests/`, `scripts/` e o `arrancar.py` compilam sem nenhum aviso (`SyntaxWarning` como erro; E-064).

**Verificação:**
```
& .\.venv\Scripts\python.exe -m pytest tests\test_esqueleto.py
git check-ignore tests/fixtures_reais/x.xml .env app.db docs/leituras/L6_ficheiros_reais_design.md entrada/x.xml validados/x.xml arquivo/x.xml
git remote -v
git status --porcelain --untracked-files=all
```
Esperado: testes passam; `git check-ignore` imprime as **sete** linhas; `git remote -v` não imprime nada; `git status` não lista nada de `tests/fixtures_reais/`, `docs/leituras/`, `.venv/`, `entrada/`, `validados/`, `arquivo/`.

### 5.1-bis — Cópia dos ficheiros reais (entre a T1.1 e a T1.2)

**Criar `scripts/copiar_fixtures_reais.py`:** `python scripts\copiar_fixtures_reais.py "<pasta de origem>"`.

- Destino fixo: `tests/fixtures_reais/2026_plana/`. Antes de copiar, corre `git check-ignore -q tests/fixtures_reais/2026_plana/x.xml` (por `subprocess`) e **aborta** se o destino não estiver ignorado.
- Percorre a origem recursivamente (`os.walk`), só ficheiros, e só lê (`open(…, "rb")`). Para cada ficheiro: SHA-256 dos bytes lidos; se o destino com o mesmo nome não existe, grava os mesmos bytes; se existe com o mesmo SHA-256, não grava e conta como "repetido igual"; se existe com SHA-256 diferente, **aborta** sem sobrescrever e lista os dois caminhos de origem.
- Depois de gravar, relê o destino e confere o SHA-256.
- Grava `tests/fixtures_reais/2026_plana_manifesto.tsv` (fora da pasta plana, para não contar como ficheiro da `entrada`): nome, SHA-256, bytes, caminho de origem relativo, uma linha por ficheiro da origem.
- Imprime: lidos, copiados, repetidos iguais.

**Verificação (origem intocada):** antes e depois da cópia, guardar no scratchpad a lista de hashes da origem e comparar:
```
$o = 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'; Get-ChildItem -LiteralPath $o -Recurse -File | ForEach-Object { "{0}|{1}|{2}" -f $_.FullName, $_.LastWriteTimeUtc.Ticks, (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } | Out-File -Encoding utf8 "<scratchpad>\origem_antes.txt"
& .\.venv\Scripts\python.exe scripts\copiar_fixtures_reais.py 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'
$o = 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'; Get-ChildItem -LiteralPath $o -Recurse -File | ForEach-Object { "{0}|{1}|{2}" -f $_.FullName, $_.LastWriteTimeUtc.Ticks, (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash } | Out-File -Encoding utf8 "<scratchpad>\origem_depois.txt"
Compare-Object (Get-Content "<scratchpad>\origem_antes.txt") (Get-Content "<scratchpad>\origem_depois.txt")
(Get-ChildItem tests\fixtures_reais\2026_plana -File).Count
```
Esperado: `Compare-Object` sem saída; o script diz **149 lidos, 146 copiados, 3 repetidos iguais** (L6 2.1 e 2.1.2; confirmado pelo planeador em 2026-11-29: 149 ficheiros, 146 nomes distintos); a pasta plana tem 146 ficheiros. Se os números forem outros (por exemplo, chegaram os ficheiros de novembro), **parar antes de continuar** (S5).

### T1.2 — Configuração (`app/core/config.py`)

**Interface:**

```python
RAIZ: Path                      # Path(__file__).resolve().parents[2]: a pasta do código, não o diretório corrente
MODO_ENVIO: str = "simulado"    # constante; nesta fase nenhuma configuração a muda

class ConfiguracaoInvalida(Exception): ...

@dataclass(frozen=True)
class Config:
    raiz: Path
    pasta_entrada: Path
    pasta_validados: Path
    pasta_arquivo: Path
    base_dados: Path
    anfitriao: str
    porta: int
    intervalo_leitura_s: int
    @property
    def modo_envio(self) -> str: ...   # devolve sempre MODO_ENVIO

def ler_ficheiro_env(caminho: Path) -> dict[str, str]: ...
def carregar_config(ambiente: Mapping[str, str] | None = None, raiz: Path | None = None) -> Config: ...
```

| Variável | Por omissão | Notas |
|---|---|---|
| `SNCAP_PASTA_ENTRADA` | `<raiz>\entrada` | P-02 |
| `SNCAP_PASTA_VALIDADOS` | `<raiz>\validados` | P-02 (só configurada nesta fase; ninguém escreve lá) |
| `SNCAP_PASTA_ARQUIVO` | `<raiz>\arquivo` | P-02 |
| `SNCAP_BASE_DADOS` | `<LOCALAPPDATA>\SNC-AP_Report\snc_ap.sqlite3` | P-01, F1-D2; sem `LOCALAPPDATA` nem `SNCAP_BASE_DADOS` → `ConfiguracaoInvalida` (nunca cair em silêncio para a pasta do projeto) |
| `SNCAP_ANFITRIAO` | `127.0.0.1` | restrição 10 |
| `SNCAP_PORTA` | `8000` | 1 a 65535 (E-033) |
| `SNCAP_INTERVALO_LEITURA_S` | `300` | F1-D6; `0` desliga |

- `ambiente=None` usa `os.environ`; `LOCALAPPDATA` lê-se do mesmo `ambiente` (os testes injetam-no).
- Ordem: `ambiente` > `.env` em `<raiz>\.env` > omissão.
- Um valor vazio ou só com espaços conta como não definido nessa fonte e passa-se à seguinte (E-030). Os valores usam-se sem espaços nas pontas.
- Um caminho relativo resolve-se a partir de `raiz`, nunca do diretório corrente.
- A base é recusada (`ConfiguracaoInvalida`, mensagem em português que diz porquê) se o caminho, depois de resolvido, começar por `\\` ou contiver `onedrive` (sem distinguir maiúsculas).
- Uma pasta de trabalho dentro da `raiz` só é aceite se for `<raiz>\entrada`, `<raiz>\validados` ou `<raiz>\arquivo`, ou estiver dentro de uma delas; a base é recusada se ficar dentro da `raiz`. Mensagem em português com a variável e o caminho (E-031; restrição 9).
- As três pastas de trabalho são separadas: duas iguais, ou uma dentro de outra, dão `ConfiguracaoInvalida`, com as duas variáveis e os dois caminhos; a base dentro de uma pasta de trabalho também (E-062; DT-07: a receção nunca escreve na `entrada`).
- Não se cria nenhuma pasta aqui; cria-as quem as usa.

**Testes (`tests/test_config.py`), todos com `ambiente` injetado e `raiz=tmp_path`:**
1. anfitrião por omissão `127.0.0.1`; porta `8000`; intervalo `300`;
2. `modo_envio == "simulado"`, também com `SNCAP_MODO_ENVIO=real` no ambiente;
3. pastas por omissão = `tmp_path\entrada`, `tmp_path\validados`, `tmp_path\arquivo`;
4. com `monkeypatch.chdir` para outra pasta temporária, as pastas por omissão não mudam;
5. `SNCAP_PASTA_ENTRADA=..\fora_do_projeto` dá `<pasta-mãe de tmp_path>\fora_do_projeto` (E-031: uma pasta dentro da raiz, fora das três por omissão, é recusada);
6. base por omissão = `<LOCALAPPDATA injetado>\SNC-AP_Report\snc_ap.sqlite3` e não fica dentro de `raiz`;
7. base `\\servidor\partilha\x.sqlite3` → `ConfiguracaoInvalida`; base `C:\OneDrive\x\x.sqlite3` → `ConfiguracaoInvalida`;
8. sem `LOCALAPPDATA` e sem `SNCAP_BASE_DADOS` → `ConfiguracaoInvalida`;
9. `.env` em `tmp_path` com `SNCAP_PORTA=9000` dá `9000`; com `SNCAP_PORTA=9100` também no ambiente dá `9100`; linhas vazias e `#` ignoradas;
10. `RAIZ` do módulo é a pasta que contém `app\`;
11. valores vazios ou só com espaços em `SNCAP_ANFITRIAO`, `SNCAP_PASTA_*`, `SNCAP_BASE_DADOS`, `SNCAP_PORTA` e `SNCAP_INTERVALO_LEITURA_S`, no ambiente e no `.env`, dão a omissão; um vazio no ambiente deixa valer o `.env` (E-030);
12. pasta de trabalho dentro da raiz fora das três por omissão → `ConfiguracaoInvalida`; dentro de uma delas → aceite; base dentro da raiz → `ConfiguracaoInvalida` (E-031);
13. `.env` em UTF-16 ou em ANSI com acentos → `ConfiguracaoInvalida`; UTF-8 com BOM aceite; `SNCAP_PORTA` 70000 → `ConfiguracaoInvalida` (E-033); `.env` em UTF-16-LE, UTF-16-BE e UTF-32-LE **sem** BOM, e um `.env` UTF-8 com um byte nulo → `ConfiguracaoInvalida` com "UTF-8" na mensagem (E-065);
14. pastas de trabalho iguais ou encaixadas (arquivo = `entrada`; arquivo dentro da `entrada`; `entrada` = arquivo; `validados` = `entrada`; `entrada` dentro do arquivo; o mesmo com pastas fora da raiz) → `ConfiguracaoInvalida` com as duas variáveis na mensagem; base dentro de uma pasta de trabalho fora da raiz → `ConfiguracaoInvalida`; três pastas separadas fora da raiz → aceites (E-062).

Nota: o antigo teste "nenhum caminho por omissão contém `OneDrive`" (PLANO, versão anterior da T1.2) deixa de fazer sentido para as pastas de trabalho, que agora dependem do sítio onde o projeto está; para a base de dados passa a ser a recusa do teste 7.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_config.py`

### T1.3 — Base de dados e auditoria (`app/core/modelos.py`, `app/core/auditoria.py`)

**Modelos** (SQLAlchemy 2.x, `DeclarativeBase`, só tipos portáveis: `Integer`, `String(n)`, `Text` e, para datas, `DataHoraUTC` (`TypeDecorator` sobre `DateTime(timezone=True)` que grava em UTC, recusa datas sem fuso e lê com fuso UTC; o SQLite deita fora o fuso: E-034); datas em UTC, `datetime.now(timezone.utc)`):

| Modelo | Colunas |
|---|---|
| `Ficheiro` | `id`; `tipo` String(5); `ano` Integer; `periodo` String(3); `periodicidade` String(1); `perfil` String(6), anulável; `estado` String(20); `criado_em`. Único (`tipo`, `ano`, `periodo`, `periodicidade`) (F1-D4) |
| `Versao` | `id`; `ficheiro_id` FK; `numero` Integer (1, 2, … por ficheiro); `origem` String(10) (`SAP`; `CONVERSAO` e `CORRECAO` ficam previstos, não usados); `nome` String(64) (nome tal como chegou); `sha256` String(64); `tamanho` Integer; `caminho_arquivo` String(400) (relativo à pasta do arquivo, F1-D3); `recebida_em`; `autor` String(100). Único (`ficheiro_id`, `numero`) |
| `ResultadoValidacao` | `id`; `versao_id` FK; `nivel` Integer; `codigo` String(20); `tipo` String(10) (`erro` ou `aviso`); `mensagem` Text; `caminho` String(400) anulável; `linha` Integer anulável; `id_registo` String(60) anulável; `detalhe_tecnico` Text anulável |
| `Auditoria` | `id`; `data_hora`; `autor` String(100); `acao` String(40); `ficheiro_id` FK anulável; `versao_id` FK anulável; `detalhe` Text |

Constantes de estado: as do MEGA_PROMPT §7.4 (`RECEBIDO`, `CONVERTIDO`, `COM_ERROS`, `COM_AVISOS`, `VALIDO`, `CORRIGIDO`, `PRONTO`, `ENVIADO`, `EM_VALIDACAO_S3CP`, `ACEITE`, `ACEITE_COM_AVISOS`, `REJEITADO`, `VALIDADO_PARA_TDC`). Nesta fase só se usam `RECEBIDO` e `COM_ERROS` (DT-04).

**Funções:** `criar_motor(caminho: Path) -> Engine` (cria a pasta-mãe; `sqlite:///…`; liga `PRAGMA foreign_keys=ON` em cada ligação; cria as tabelas com `create_all`, F1-D10); `fabrica_sessoes(motor) -> sessionmaker`. Em `auditoria.py`: `autor_atual() -> str` (`getpass.getuser()`, A-20) e `registar(sessao, acao: str, detalhe: str, autor: str | None = None, ficheiro=None, versao=None) -> Auditoria` (autor por omissão = `autor_atual()`).

**Testes (`tests/test_modelos.py`):** base numa pasta temporária que ainda não existe (é criada); regista um `Ficheiro`, uma `Versao` e uma `Auditoria` com autor e lê-os de volta numa sessão nova; dois `Ficheiro` com a mesma chave → `IntegrityError`; nenhuma coluna de nenhuma tabela é `sqlalchemy.Float` (percorrer `Base.metadata.tables`); `autor_atual()` == `getpass.getuser()` e não é vazio; `registar` sem autor usa `autor_atual()`; as três datas lidas numa sessão nova têm fuso UTC e comparam com `agora()`; uma data com outro fuso grava o mesmo instante; uma data sem fuso é recusada; nenhuma coluna usa `DateTime` diretamente; a DDL em PostgreSQL tem `TIMESTAMP WITH TIME ZONE` (E-034).

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_modelos.py`

### T1.5 — Perfis (`app/normas/perfis.py`)

**Interface:**

```python
TIPOS: tuple[str, ...]          # os 15: CPLC, BA, DDORC, DOREC, DODES, DTAS, BLC, DR, DAPL, DFC, EC, AI, AFT, PI, DPPI
ANO_INICIO_NT2026: int          # 2027 — o único sítio de app/ com este literal, além dos dados de app/normas

@dataclass(frozen=True)
class Perfil:
    codigo: str                                  # "NT2017" | "NT2026"
    pasta_origem: str                            # "dados/NT2017" | "dados/NT2026" (relativo à raiz; só o script da T1.4 a usa)
    pasta: Path                                  # app/normas/nt2017 | app/normas/nt2026
    xsd_por_tipo: Mapping[str, str]              # tipo -> nome do XSD (o mesmo do original)
    xsd_tipos_dados: tuple[str, str]             # os dois TiposDados
    tabelas: tuple[str, ...]                     # nomes dos originais copiados
    tabela_periodo: str                          # "NT2017n1_Periodo.xml" | "NT2026n1_Periodo_Desde2018.xml" (está em tabelas)
    periodicidade_por_tipo: Mapping[str, str]    # "M" | "T" | "A"
    periodos_obrigatorios: Mapping[str, frozenset[str]]
    periodos_facultativos: Mapping[str, frozenset[str]]
    dia_prazo: int
    @property
    def pasta_xsd(self) -> Path: ...             # pasta / "xsd_trabalho"
    @property
    def pasta_tabelas(self) -> Path: ...         # pasta / "tabelas"

PERFIS: Mapping[str, Perfil]
def perfil_para_ano(ano: int) -> Perfil: ...     # ano < ANO_INICIO_NT2026 -> NT2017; senão NT2026
```

**Dados (com a fonte):**

- `xsd_por_tipo`, nomes exatos (as extensões não são uniformes em 2017; listado em `dados\NT2017` em 2026-11-29): NT2017 — `NT2017n1_01_BA.xsd`, `NT2017n1_01_CPLC.xsd`, `NT2017n1_01_DTAS.xsd`, e `NT2017n1_01_<TIPO>.XSD` para os outros 12; `xsd_tipos_dados` = `NT2017n1_01_TiposDadosS3CP.xsd`, `NT2017n1_01_TiposDadosRubricas.xsd`. NT2026 — `NT2026n1_01_<TIPO>.XSD` para os 15 e `NT2026n1_01_TiposDadosS3CP.XSD`, `NT2026n1_01_TiposDadosRubricas.XSD`.
- `tabelas` (L5 2.8; D-25: sem `FontesFinanciamento`, que se valida só pelo formato):
  - NT2017 (22): `NT2017n1_RubricasAFT.xml`, `NT2017n1_RubricasAI.xml`, `NT2017n1_RubricasBA.xml`, `NT2017n1_RubricasDTAS.xml`, `NT2017n1_RubricasPI.xml`, `NT2017n1_RubricasBLC_2019.xml`, `NT2017n1_RubricasDAPL_2019.xml`, `NT2017n1_RubricasDDORC_2019.xml`, `NT2017n1_RubricasDFC_2019.xml`, `NT2017n1_RubricasDPPI_2019.xml`, `NT2017n1_RubricasEC_2019.xml`, `NT2017n1_RubricasDR_Desde2022.xml`, `NT2017n1_RubricasContasBLC_Desde2022.xml`, `NT2017n1_RubricasContasDR_2019.xml`, `NT2017n1_PlanoContasCentral_Desde2022.xml`, `NT2017n1_Periodo.xml`, `NT2017n1_Periodicidade.xml`, `NT2017n1_TiposFicheiros.xml`, `NT2017n1_PlanosContas.xml`, `NT2017n1_TipoReceitaDespesa.xml`, `NT2017n1_TiposContasCPLC.xml`, `NT2017n1_GruposFontesFinanciamento.xml`.
  - NT2026 (22): todos os `.xml` de `dados\NT2026` (incluindo `NT2026n1_RubricasDDORC_Desde 2019.xml`, com espaço, e `NT2026n1_RubricasDFC_aPartirDe2027.xml`), escritos um a um na lista, não descobertos por listagem.
- `periodicidade_por_tipo` (os dois perfis; PLANO 2.4; XSD `Periodicidade<TIPO>`, L5 2.7): AI, AFT, PI → `T`; CPLC → `A`; os outros 11 → `M`. (`S` e `D` nunca: MEGA_PROMPT §5.3.)
- Períodos (PLANO 2.4):
  - NT2017: CPLC `000`; BA `001`–`014`; DDORC, DOREC, DODES, DTAS, BLC, DR, DAPL, DFC, EC, DPPI `001`–`012` e `014`; AI, AFT, PI `001`–`004` e `014`. Nenhum facultativo.
  - NT2026: CPLC `000`; BA `001`–`014`; DDORC, DOREC, DODES, DTAS, EC, DPPI `001`–`012` e `014`; BLC, DR, DAPL, DFC obrigatórios `003`, `006`, `009`, `012`, `014` e facultativos `001`, `002`, `004`, `005`, `007`, `008`, `010`, `011` (D-05, P-23 assumida); AI, AFT, PI `001`–`004` e `014`.
- `dia_prazo`: NT2017 20 (P-18, respondida em 2026-11-29), NT2026 15. Nesta fase não se usa; fica como dado do perfil (PLANO T1.5).

**Testes (`tests/test_perfis.py`):** 2025 e 2026 → NT2017; 2027 e 2030 → NT2026; NT2017 tem `NT2017n1_RubricasDFC_2019.xml` e não tem nenhuma `aPartirDe2027`; NT2026 tem `NT2026n1_RubricasDFC_aPartirDe2027.xml`; 22 tabelas em cada perfil e cada uma existe em `pasta_origem`; nenhuma `FontesFinanciamento`; os 15 + 2 XSD de cada perfil existem em `pasta_origem` com o nome exato; periodicidades como acima; `BLC` em NT2026: `001` facultativo, `003` obrigatório, `013` em nenhum; `DDORC` em NT2017: `013` em nenhum; `BA`: `013` obrigatório nos dois; `AI`: `014` obrigatório, `013` em nenhum; nenhum ficheiro `.py`, `.html` ou `.css` de `app/` fora de `app/normas/` contém o texto `2027`.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_perfis.py`

### T1.4 — XSD de trabalho e tabelas (`scripts/gerar_xsd_trabalho.py`)

**Interface:** `python scripts\gerar_xsd_trabalho.py` (sem argumentos) gera em `app/normas/`. Função testável: `gerar(pasta_dados: Path, destino: Path) -> Relatorio` (o `destino` faz de `app/normas`; os testes usam pastas temporárias). Saída ≠ 0 com mensagem em português se alguma verificação falhar; nesse caso não deixa ficheiros a meio (gera numa pasta temporária ao lado e só no fim substitui `xsd_trabalho/` e `tabelas/` de cada perfil; não toca em mais nada de `app/normas/`). A substituição nunca deixa um perfil sem `xsd_trabalho/` ou `tabelas/`. Cada pasta antiga passa primeiro a uma reserva ao lado (`<destino>.gerar_antigo`) e volta ao lugar se a troca falhar. Cada `os.replace` tenta de novo durante pouco tempo se o Windows o recusar (acrescentado em 2026-12-05, E-190; `docs/planos/E-190_correcao.md`).

**Passos:**

1. Para cada perfil de `PERFIS`: os 17 XSD (`xsd_por_tipo` + `xsd_tipos_dados`) e as 22 tabelas, lidos de `pasta_origem` só para leitura.
2. SHA-256 de cada XSD original; os 16 primeiros carateres hexadecimais têm de ser iguais aos da tabela da L5 2.1 (34 valores, que o criador copia da L5 para o script: são impressões digitais das normas publicadas, não dados da EDIA). Diferença → falha (S4).
3. Ler os bytes; detetar o BOM UTF-8 (`EF BB BF`); descodificar UTF-8; aplicar as correções do perfil **por substituição de texto exato, com contagem obrigatória** (se o número de substituições for diferente do esperado, falha); voltar a codificar em UTF-8, com BOM só se o original o tinha (32 dos 34 têm; os dois EC não, L5 2.1); manter os fins de linha do original (CRLF, L5 2.1). Não se reserializa com `lxml` (mudaria a forma do ficheiro).
4. Acrescentar, a seguir à linha da declaração XML, um comentário de origem (F1-D9): `<!-- Cópia de trabalho gerada por scripts/gerar_xsd_trabalho.py a partir de dados/<perfil>/<nome> (SHA-256 <hex completo>). Correções: <lista>. Não editar à mão. -->`, com o fim de linha do ficheiro.
5. Gravar em `<destino>/<nt2017|nt2026>/xsd_trabalho/<nome original>`.
6. Copiar as 22 tabelas de cada perfil byte a byte para `<destino>/<perfil>/tabelas/<nome original>` e conferir o SHA-256 (DT-12).
7. Gravar `<destino>/CORRECOES.md`, **sem data nem hora** (para duas execuções darem bytes iguais): por perfil, uma linha por XSD com o original, o SHA-256 do original, o SHA-256 da cópia e as correções aplicadas com a contagem (por exemplo `P1 ×2, P2 ×2, P7 ×2`); uma linha por tabela com o SHA-256; e, no topo, a tabela P1 a P7 abaixo, com a justificação.

**Correções, exatamente como nas fontes** (linhas dos originais verificadas em 2026-11-29; texto a substituir copiado do original, incluindo espaços duplos):

| # | Perfil | Ficheiros e linhas dos originais | Substituição | Contagem esperada | Fonte e justificação |
|---|---|---|---|---|---|
| P1 | NT2017 | Os 17 XSD de `dados\NT2017`, linha 2 (`xmlns:xsi="https://www.w3.org/2001/XMLSchema-instance"` e `xmlns:xs="https://www.w3.org/2001/XMLSchema"`) | `https://www.w3.org/2001/XMLSchema` → `http://www.w3.org/2001/XMLSchema` (cobre também o `-instance`) | 2 por ficheiro, 34 no total | MEGA_PROMPT §4.1; L5 2.1, 3 (P1); PLANO 2.1. Os 17 de 2026 já usam `http://` |
| P2 | NT2017 | Os 15 XSD de mapa, linhas 3–4. Grafia `.XSD` em 13 ficheiros; `.xsd` em `NT2017n1_01_AFT.XSD` e `NT2017n1_01_AI.XSD` | `schemaLocation="TiposDadosS3CP.XSD"` e `schemaLocation="TiposDadosS3CP.xsd"` → `schemaLocation="NT2017n1_01_TiposDadosS3CP.xsd"`; idem `TiposDadosRubricas` → `NT2017n1_01_TiposDadosRubricas.xsd` | 2 por ficheiro, 30 no total | MEGA_PROMPT §4.1; E-004; L5 2.1, 4.1; PLANO 2.1 e 3.4. Os `xs:include` de 2026 já apontam para nomes que existem: não se mexem |
| P3 | os dois | `NT2017n1_01_TiposDadosS3CP.xsd` l. 112; `NT2026n1_01_TiposDadosS3CP.XSD` l. 113 (tipo `StringNaoVazia`) | `value="^(?!\s*$).+"` → `value="[\s\S]*\S[\s\S]*"` | 1 por ficheiro | MEGA_PROMPT §4.1; L5 2.4 n.º 1 |
| P4 | os dois | 2017: l. 17 (`InteiroMaiorQueZero`), 121 (`StringNIF`), 132 (`Data`), 139 (`DataHora`); 2026: l. 18, 122, 133, 140 | Retirar o `^` inicial e o `$` final do `value` destes quatro `xs:pattern` (o resto do padrão fica igual) | 4 por ficheiro | MEGA_PROMPT §4.1; L5 2.4 n.º 1 (não há outros padrões com `^`, `$` ou lookahead) |
| P5 | NT2026 | `NT2026n1_01_TiposDadosS3CP.XSD`: o tipo `StringAlfaNum9`, usado em `NT2026n1_01_BA.XSD` l. 63, `NT2026n1_01_DODES.XSD` l. 81 e `NT2026n1_01_DOREC.XSD` l. 72, não existe | Inserir, antes de `<xs:simpleType name="StringAlfaNum10">` (l. 87), um `xs:simpleType name="StringAlfaNum9"` com `xs:restriction base="xs:string"` e `xs:pattern value="([A-Z0-9]{9})?"`, com a indentação e os fins de linha do ficheiro e um comentário "Correção P5 (hipótese, D-06)" | 1 | MEGA_PROMPT §4.1 (hipótese); D-06 (assumida → P-07); L5 2.4 n.º 2 (é o único tipo em falta) |
| P6 | NT2026 | `NT2026n1_01_TiposDadosRubricas.XSD` l. 450–451 | `<xs:enumeration value="DFC42" minOccurs="0"/>` → `<xs:enumeration value="DFC42"/>`; idem `DFC43` | 1 cada | MEGA_PROMPT §4.1; L5 2.4 n.º 4 (único atributo inválido); D-07 |
| P7 | NT2017 | `NT2017n1_01_BA.xsd` l. 65 (`Medida`), 66 (`FonteFinanciamento`); `NT2017n1_01_DODES.XSD` l. 83, 84; `NT2017n1_01_DOREC.XSD` l. 74 (`Programa`), 75, 76; `NT2017n1_01_TiposDadosS3CP.xsd` l. 26 (`DecimalS3CP`) e l. 35 (`DecimalS3CPPositivo`) | Nos 7 elementos, `type="StringNum3"` → `type="StringAlfaNum3"` (substituir a linha inteira do elemento, por exemplo `<xs:element name="Medida"  type="StringNum3" />`, com os dois espaços do original); no `TiposDadosS3CP`, `<xs:totalDigits value="14" />` → `value="18"` **só** dentro de `DecimalS3CP` e de `DecimalS3CPPositivo`. O `totalDigits` 14 de `InteiroMaiorQueZero` (l. 16) **não muda**. O `Programa` de BA (l. 64) e DODES (l. 82) já é `StringAlfaNum3` e não se toca | 7 elementos (2 + 2 + 3) e 2 `totalDigits` | E-003; A-04, D-08 (assumida); o XSD de 2026 tem exatamente estes tipos: `NT2026n1_01_BA.XSD` l. 65–67, `DODES` l. 83–85, `DOREC` l. 73–75, `NT2026n1_01_TiposDadosS3CP.XSD` l. 27 e 36; requisitos 2026, Tabela 6 (6.1, 6.8, 6.9), "Já implementado há algum tempo" (L1 2.9); L5 2.5 |

**Testes (`tests/test_xsd_trabalho.py`)** — salvo (h), (i) e (m), sobre as cópias de `app/normas/`:

- (a) os 34 carregam pelo `app.validacao.xsd.esquema()`, o carregamento da aplicação (parser com o resolver do E-032), sem depender de `tests/fixtures_reais`: os 15 XSD de mapa de cada perfil (30) por `esquema(perfil, tipo)`, depois de retirar da cache a entrada desse par, para o carregamento se fazer no teste; os 4 `TiposDados` por `esquema` com um perfil de ensaio (`dataclasses.replace`, como no teste (m)), retirado da cache no fim (E-066);
- (b) nenhuma cópia de 2017 contém `https://www.w3.org`;
- (c) os 60 `schemaLocation` (30 por perfil) apontam para um ficheiro que existe na mesma pasta, com o nome exato;
- (d) nenhum `value` de `xs:pattern`, nas 34 cópias, começa por `^`, acaba em `$` ou contém `(?!`;
- (e) a cópia de `NT2026n1_01_TiposDadosS3CP.XSD` define `StringAlfaNum9` com o padrão `([A-Z0-9]{9})?`;
- (f) nenhum `xs:enumeration` tem atributos além de `value`;
- (g) NT2017: `Medida` e `FonteFinanciamento` de BA, DODES e DOREC e `Programa` do DOREC são `StringAlfaNum3`; `Programa` de BA e DODES continua `StringAlfaNum3`; o número de `type="StringNum3"` em cada uma das três cópias é o do original menos 2, 2 e 3; `totalDigits` = 18 em `DecimalS3CP` e `DecimalS3CPPositivo` e = 14 em `InteiroMaiorQueZero`; NT2026: o `CORRECOES.md` não lista nenhuma P1, P2 nem P7;
- (h) SHA-256 de todos os ficheiros de `dados\NT2017` e `dados\NT2026` igual antes e depois de `gerar()` para uma pasta temporária, e os 34 prefixos iguais aos da L5 2.1;
- (i) duas execuções de `gerar()` para duas pastas temporárias dão árvores iguais byte a byte, e iguais às que estão em `app/normas/` (as cópias guardadas são as que o script gera); *(E-074, Fase 2: "as que estão em `app/normas/`" são as que o script escreve, isto é `<perfil>/xsd_trabalho/`, `<perfil>/tabelas/` e `CORRECOES.md`; o catálogo `regras.yaml` fica na pasta do perfil e é o único ficheiro aceite fora dessas pastas; pormenor em `docs/planos/F2_plano.md` 6.8)*;
- (j) o `CORRECOES.md` tem uma linha por XSD com as correções e contagens da tabela acima, e uma por tabela;
- (k) **verificação antecipada** (usa `pasta_plana`; saltado sem ela): cada um dos 99 reportes da pasta plana (nome oficial com `.xml` ou `.XML`, sem `_ant` nem `_RELATORIO`; a contagem é verificada no teste) valida sem erros contra o XSD de trabalho NT2017 escolhido pelo elemento raiz, carregado por `xsd.esquema` (E-066). Inclui os BA de 009 e 010, com códigos de `FonteFinanciamento` alfanuméricos (L6 2.9 n.º 1), que só passam com a P7;
- (l) **teste do §4.2, só XSD** (usa `pasta_plana`): para cada um dos 99, mudar em memória o texto de `Cabecalho/Ano` para `2027` e validar contra o XSD de trabalho NT2026 escolhido pela raiz, carregado por `xsd.esquema` (E-066). Resultado esperado (PLANO 2.2; C-10; L6 2.4): **todos passam, exceto os 3 DPPI e os 3 EC**; nos DPPI, todos os erros são sobre os elementos `Nivel…` (eliminados em 2026); nos EC, todos os erros são de valor (faceta `minInclusive` ou padrão de `DecimalS3CPPositivo`) em campos monetários. Qualquer outro resultado → S3;
- (m) leitura sem rede, pelo código do projeto e com um servidor HTTP local em `127.0.0.1` que conta pedidos: `app.validacao.xsd.esquema` recusa um XSD com `xs:include` por HTTP sem fazer nenhum pedido (o `no_network=True` do `lxml` não cobre os includes do `XMLSchema`: E-032), com um controlo que mostra que o `lxml` por omissão faria o pedido; `app.validacao.niveis.validar` não resolve entidades externas (ficheiro e HTTP), com controlo. Não depende da DT-11 (Fase 5).
- (n) **(E-190; acrescentado em 2026-12-05)** troca das pastas geradas com o `os` do script trocado por um falso que recusa o `replace` (`PermissionError`). Uma troca recusada sempre dá `ErroGeracao` e repõe a pasta antiga. Se a reposição também for recusada, a pasta antiga fica na reserva e a mensagem diz onde; a execução seguinte gera tudo de novo. Num destino vazio, não deixa restos. Uma recusa passageira tenta de novo e gera (troca, reserva e `CORRECOES.md`). Uma reserva de uma execução anterior apaga-se no início. Fora da reposição recusada, `<destino>.gerar_tmp` e `<destino>.gerar_antigo` não ficam.

**Verificação:**
```
& .\.venv\Scripts\python.exe scripts\gerar_xsd_trabalho.py; if ($?) { & .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py }
git status --porcelain dados
```
Esperado: o script termina com 0 e lista 34 XSD e 44 tabelas; testes (a) a (m) passam (k e l não saltados no PC de desenvolvimento); `git status --porcelain dados` sem alterações a ficheiros de `dados\` (antes do primeiro commit aparece só `?? dados/`).

### T1.6 — Receção (`app/rececao/nomes.py`, `app/rececao/leitura.py`)

**`nomes.py`:**

```python
PADRAO = re.compile(r"^(?P<nif>\d{9})(?P<ano>\d{4})(?P<periodo>\d{3})(?P<periodicidade>[A-Z])"
                    r"(?P<tipo>CPLC|BA|DDORC|DOREC|DODES|DTAS|BLC|DR|DAPL|DFC|EC|AI|AFT|PI|DPPI)\.(?P<ext>xml|XML)$")
PADRAO_CPLC_DATA = re.compile(r"^(?P<nif>\d{9})(?P<ano>\d{4})(?P<mes>\d{2})(?P<dia>\d{2})CPLC\.(?P<ext>xml|XML)$")

@dataclass(frozen=True)
class IdentificacaoNome:
    nome: str; nif: str; ano: int; periodo: str; periodicidade: str; tipo: str
    forma_cplc_data: bool          # True na forma NIF+AAAA+MM+DD+CPLC; então periodo="000", periodicidade="A" (F1-D4)
    mes: str | None; dia: str | None

@dataclass(frozen=True)
class Ignorado:
    nome: str; motivo: str

MOTIVO_PASTA, MOTIVO_EXTENSAO, MOTIVO_ANT, MOTIVO_RELATORIO, MOTIVO_NOME  # textos em português
def identificar(nome: str) -> IdentificacaoNome | Ignorado: ...
```

Os padrões aplicam-se com `fullmatch` (o `$` do Python aceitaria um fim de linha no fim do nome). Ordem dos motivos de exclusão (D-03, A-02): (1) extensão diferente de `.xml`/`.XML` → `MOTIVO_EXTENSAO`; (2) nome sem extensão acaba em `_ant` → `MOTIVO_ANT`; (3) contém `_RELATORIO` → `MOTIVO_RELATORIO`; (4) não cumpre nenhum dos dois padrões → `MOTIVO_NOME`. Uma subpasta da `entrada` → `MOTIVO_PASTA` (DT-07: só o primeiro nível). A identificação não abre o ficheiro e aceita qualquer letra de periodicidade (`S` e `D` recusam-se no nível 1).

**`leitura.py`:**

```python
@dataclass
class ResultadoLeitura:
    data_hora: datetime
    novos: list[str]; versoes_novas: list[str]; sem_alteracao: list[str]
    ignorados: list[Ignorado]; erros: list[tuple[str, str]]     # (nome, mensagem)

def arquivar(dados: bytes, sha256: str, ident: IdentificacaoNome, pasta_arquivo: Path) -> Path: ...  # devolve o caminho relativo
def ler_entrada(config: Config, fabrica_sessoes, autor: str | None = None) -> ResultadoLeitura: ...
```

- `ler_entrada` lista só o primeiro nível de `config.pasta_entrada` (cria a pasta se não existir), por ordem alfabética, e **nunca escreve, move nem apaga** nada na `entrada`.
- Antes de ler qualquer reporte, agrupa os nomes identificados pela chave (F1-D4). Grupo com dois nomes ou mais: **nenhum é recebido** nessa leitura; cada nome vai para `erros` com a mensagem "Há mais de um ficheiro na pasta de entrada para o mesmo reporte (<tipo> <ano>, período <período>, periodicidade <periodicidade>): <nomes, separados por vírgula>. Nenhum foi recebido nesta leitura; deixe na pasta só o que deve ser recebido." Não se leem os bytes desses nomes nem se toca na base (E-046; o caso típico são as duas formas do CPLC, A-19).
- Para cada reporte: lê os bytes uma vez; SHA-256 desses bytes; procura o `Ficheiro` pela chave (F1-D4); compara com a última `Versao` de origem `SAP`: igual → `sem_alteracao` (sem versão nova); diferente ou inexistente → cria o `Ficheiro` se preciso (estado `RECEBIDO`), cria a `Versao` (`numero` seguinte, `origem="SAP"`, `nome`, `sha256`, `tamanho`, `autor`), arquiva, regista `Auditoria` (`acao="rececao"`, detalhe com nome, número da versão e SHA-256) e põe o nome em `novos` ou `versoes_novas`.
- `arquivar` (F1-D3): destino `<pasta_arquivo>\<ano>\<periodo>\<sha256>\<nome>` (`periodo` = `000` na forma do CPLC com data); se o destino já existe com o mesmo SHA-256, não grava; se existe com outro, não sobrescreve e devolve erro (vai para `erros`); senão grava num ficheiro temporário na mesma pasta e faz `os.replace`; relê e confere o SHA-256; se não conferir, apaga o destino que acabou de gravar (só ele) e levanta `ErroArquivoNaoConfere` (subclasse de `ErroArquivo`), cujo `detalhe` quem chama regista na auditoria `arquivo_nao_confere`; se não o conseguir apagar, levanta-o também, com a mensagem que manda apagá-lo à mão (P-56; E-178; `docs/planos/E-178_correcao.md`, passo 3). Se a própria releitura levantar `OSError`, a exceção sai como está, sem remoção, e o destino fica (E178-T1, assumida; E-189). Grava exatamente os bytes que foram lidos e cujo hash se calculou. **Antes de tudo** (antes de olhar para o destino e de criar pastas), se o destino ou o temporário passarem de 259 carateres (`LIMITE_CAMINHO`; F1-D3), levanta `ErroArquivo` com uma mensagem que diz o comprimento, o limite, o comprimento máximo da pasta do arquivo e que se configure `SNCAP_PASTA_ARQUIVO` com um caminho mais curto, e não cria nada (E-061).
- Mensagens de `erros` sempre em português, escritas pela aplicação; nunca o texto de uma exceção do Python, do sistema ou da base (E-050). As exceções de `arquivar` são `ErroArquivo(OSError)`, com texto da aplicação, e passam como estão; um `OSError` ao ler os bytes dá `MENSAGEM_LEITURA`; qualquer outra exceção no registo dá `MENSAGEM_REGISTO`. Nos dois últimos casos, o detalhe técnico (`<classe>: <primeira linha do texto>`) vai só para a auditoria da leitura. Textos em `docs/planos/E-050_correcao.md`.
- No fim, uma `Auditoria` `acao="leitura_entrada"` com o resumo: contagens, nomes ignorados com o motivo e nomes com erro com a mensagem e, quando houver, o detalhe técnico (`erros (<n>): <nome> (<mensagem>[; detalhe técnico: …])`, ou `nenhum`; E-050). Assim, "conteúdo igual → sem versão nova, registado" fica registado sem uma linha de auditoria por ficheiro em cada leitura periódica.
- Um `threading.Lock` de módulo envolve `ler_entrada` inteira (F1-D6).
- Nesta tarefa a validação ainda não está ligada: o estado fica `RECEBIDO`. A T1.8 liga-a (no ponto onde se cria a versão).

**Testes (`tests/test_rececao.py`):**

1. `identificar`: nomes oficiais sintéticos dos 15 tipos com `M`, `T` e `A`; `.XML` aceite; `.Xml` e `.HTML` → extensão; `…_ant.xml` → `_ant`; `…_RELATORIO.XML` e `…_RELATORIO (1).XML` → relatório; `503450189202701MBA.xml` (período com 2 dígitos) → nome; forma `NIF+2027+01+15+CPLC.xml` → `forma_cplc_data=True`, `periodo="000"`, `periodicidade="A"`; `…001SBA.xml` identificado (a recusa é do nível 1).
2. Pasta plana (`pasta_plana`; numa fixture de sessão que lê uma vez para uma base e um arquivo temporários): **99** reportes (`novos`), **47** ignorados — 2 por extensão, 2 `_ant`, 43 relatórios —, cada um com motivo; 0 erros; os SHA-256 e as datas de modificação dos 146 ficheiros da pasta plana iguais antes e depois; para cada `Versao`, o ficheiro arquivado tem o SHA-256 da `Versao` e do original; uma segunda leitura dá 0 novos, 0 versões novas e 99 sem alteração.
3. Versão nova (sintético, `entrada` temporária): ler o BA sintético; mudar um byte do `Cabecalho/Data`; ler → o mesmo `Ficheiro`, 2 versões, dois arquivados em pastas de SHA-256 diferentes, o primeiro intocado.
4. CPLC (P-03): `5034501892027000ACPLC.xml` sintético lido, depois o mesmo nome com outro conteúdo → um `Ficheiro`, 2 versões, ambas com o mesmo `nome`; um CPLC na forma com data do mesmo ano entra como versão do mesmo `Ficheiro` (o teste apaga antes o `…000ACPLC.xml` da `entrada` temporária, para haver um só nome de cada vez; E-046).
5. Subpasta na `entrada` com um nome válido lá dentro → ignorada com `MOTIVO_PASTA`; o ficheiro dentro dela não é lido.
6. Arquivo que não sobrescreve: criar antes, no caminho de destino, um ficheiro com outro conteúdo → a leitura põe o nome em `erros`, com a mensagem da aplicação ("… não é sobrescrito …"), a auditoria `leitura_entrada` tem o nome (E-050), e o ficheiro pré-existente fica igual.
7. Auditoria: cada versão nova tem uma linha `rececao` com o autor; cada leitura tem uma linha `leitura_entrada`.
8. Dois nomes da mesma identidade na `entrada` (as duas formas do CPLC de 2027, conteúdos diferentes): três leituras, cada uma com 0 novos, 0 versões novas e 2 erros, cada mensagem com os dois nomes; no fim 0 `Ficheiro`, 0 `Versao`, 0 auditorias `rececao`, 3 `leitura_entrada`, cada uma com os dois nomes (E-046, E-050).
9. Segundo nome com versão anterior: lido só o `…000ACPLC.xml` (1 versão), entra a forma com data → duas leituras com 2 erros e 1 versão; retirado o `…000ACPLC.xml` → a forma com data entra como versão nova (2 versões) (E-046).
10. Exceção inesperada no registo (`arquivar` substituído por uma função que levanta `PermissionError`): o nome vai para `erros` com `MENSAGEM_REGISTO`, sem `Permission denied` nem `Errno`; 0 versões; a auditoria `leitura_entrada` tem o nome e o detalhe técnico (E-050).
11. Ficheiro ilegível (`Path.read_bytes` substituído, só para a `entrada`, por uma função que levanta `PermissionError`): `MENSAGEM_LEITURA`, sem texto técnico; a auditoria tem o nome e o detalhe técnico (E-050).
12. Caminho longo no arquivo (E-061): pasta do arquivo com 148 carateres → `arquivar` levanta `ErroArquivo` com `259`, `147` e `SNCAP_PASTA_ARQUIVO` na mensagem e a pasta do arquivo fica sem nada; com 147 carateres → arquiva; pela `ler_entrada`, o nome vai para `erros` com essa mensagem (não a `MENSAGEM_REGISTO`), 0 versões, e a auditoria `leitura_entrada` tem o nome.
13. Arquivado que, depois de gravado, não confere (acrescentado em 2026-12-04, E-178; `docs/planos/E-178_correcao.md`): com o `os` do módulo trocado por um falso cujo `replace` estraga o destino, `arquivar` levanta `ErroArquivo`; pela `ler_entrada`, o nome vai para `erros` com essa mensagem, sem versão nem mudança de estado, com a `entrada` igual e sem temporários no arquivo. Uma falha ao gravar no arquivo (`replace` que levanta `PermissionError`) dá `MENSAGEM_REGISTO` e não deixa ficheiro no arquivo. O que fica no destino (decisão da pessoa, P-56, opção (b)): a cópia que não confere é apagada, só ela, e fica uma auditoria `arquivo_nao_confere`; a leitura seguinte, já sem o falso, recebe o ficheiro, com o arquivado com o SHA-256 certo. Se o apagar falhar (falso cujo `remove` levanta `PermissionError`), a cópia fica, a mensagem diz que se apague à mão, sem texto técnico, a auditoria diz que ficou, e a leitura seguinte dá "não é sobrescrito" sem versão.
14. Arquivado que não se consegue reler depois de gravado (acrescentado em 2026-12-05, E-189; `docs/planos/E-180_E-189_correcao.md`; fixa a E178-T1, assumida): com o `os` do módulo trocado por um falso cujo `replace` faz a troca e tranca o destino, a `ler_entrada` dá `MENSAGEM_REGISTO`, sem versão nem auditoria `arquivo_nao_confere`, sem chamar `remove`; o destino fica no arquivo com os bytes certos, e a leitura seguinte, sem o falso, recebe o ficheiro sem o regravar.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py`

### T1.7 — Validação nível 1 (`app/validacao/ocorrencias.py`, `app/validacao/nomenclatura.py`)

```python
@dataclass(frozen=True)
class Ocorrencia:
    nivel: int; codigo: str; tipo: str          # tipo: "erro" | "aviso"
    mensagem: str                                # em português, para a equipa
    caminho: str | None = None; linha: int | None = None
    id_registo: str | None = None; detalhe_tecnico: str | None = None

def validar_nomenclatura(raiz_xml: etree._Element | None, erro_leitura: str | None,
                         ident: IdentificacaoNome) -> tuple[list[Ocorrencia], Perfil | None]: ...
```

O perfil escolhe-se pelo `Ano` do **cabeçalho** (`perfil_para_ano`); se o `Ano` não se ler, não há perfil e o nível 1 dá erro. Valores do cabeçalho comparados sem espaços nas pontas.

| # | Verificação | Tipo | Código | Fonte |
|---|---|---|---|---|
| N1 | O ficheiro é XML bem formado | erro | `VG-000` | F1-D5 (DT-06) |
| N2 | Há `Cabecalho` com `Entidade`, `Ano`, `Periodicidade`, `Periodo` | erro | `VG-000` | L5 2.1 (cabeçalho comum) |
| N3 | `Entidade` do cabeçalho = `503450189` | erro | `VG-020` | VG-016, VG-020; PLANO T1.7 |
| N4 | NIF do nome = `503450189` | erro | `VG-020` | idem |
| N5 | `Ano` do cabeçalho é um inteiro | erro | `VG-018` | VG-018 |
| N6 | Ano, período e periodicidade do nome = cabeçalho (na forma do CPLC com data: só o ano) | erro | `APP-NOM-01` | MEGA_PROMPT §8.1 |
| N7 | Elemento raiz = tipo do nome | erro | `APP-NOM-01` | §8.2 n.º 1 |
| N8 | Periodicidade `S` ou `D` | erro | `APP-NOM-02` | MEGA_PROMPT §5.3; L5 4.4-f |
| N9 | Periodicidade admitida para o tipo no perfil | erro | `VG-009` | VG-009; perfil |
| N10 | Par (`Periodo`, `Periodicidade`) do cabeçalho existe na tabela `Periodo` copiada do perfil (`perfil.pasta_tabelas / perfil.tabela_periodo`; raiz `PeriodosRoot`, elementos `Periodos/Periodo` e `Periodos/Periodicidade`; 439 entradas, L5 2.7) | erro | `VG-019` | A-01, D-02; L5 2.7 |
| N11 | Período fora dos obrigatórios e dos facultativos do tipo no perfil | aviso | `APP-NOM-03` | PLANO T1.7 ("assinalado") |
| N12 | CPLC na forma com mês e dia: aviso "forma escrita na norma; o S3CP aceitou em 2026 a forma 000A"; mês 01–12 e dia 01–31, senão erro `APP-NOM-04` | aviso / erro | `APP-NOM-04` | D-01, P-03 |

As mensagens dizem o valor do nome e o do cabeçalho quando divergem. Todas as mensagens são em português: a do N1 diz a linha e a coluna do erro de sintaxe quando o `lxml` as dá, e o texto do `libxml2` fica só em `detalhe_tecnico` (E-048).

**Testes (`tests/test_nomenclatura.py`):** XML mínimos construídos no teste (raiz + `Cabecalho`; o nível 1 não precisa do ficheiro completo) e os sintéticos da T1.8:

- pasta plana (`pasta_plana`): nos 99 reportes, **zero** ocorrências de nível 1 (L6 2.2);
- uma ocorrência com o código e o tipo certos para cada caso: `Entidade` diferente; NIF do nome diferente; ano, período e periodicidade divergentes (um teste cada); raiz diferente do tipo do nome; `Ano` = `20X6` → `VG-018`; XML truncado → `VG-000`; `Cabecalho` sem `Periodo` → `VG-000`; AI `013T` → `VG-019`; BA `015M` → `VG-019`; BA `001S` → `APP-NOM-02`; DTAS com `T` no nome e no cabeçalho → `VG-009`; DDORC `013M` de 2026 → aviso `APP-NOM-03`; BLC `001M` de 2027 → nenhuma ocorrência (facultativo); BLC `001M` de 2026 → nenhuma; `014T` de 2026 num AI → nenhuma; CPLC `NIF+2027+01+15+CPLC.xml` com cabeçalho `000`/`A` → só o aviso `APP-NOM-04`; CPLC com mês `13` → erro `APP-NOM-04`;
- o perfil devolvido: `Ano` 2026 → NT2017; 2027 → NT2026.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_nomenclatura.py`

### T1.8 — Validação nível 2 e ligação à receção (`app/validacao/xsd.py`, `app/validacao/niveis.py`)

```python
# xsd.py
def esquema(perfil: Perfil, tipo: str) -> etree.XMLSchema: ...        # em cache por (perfil.codigo, tipo); parser com resolver que recusa URL fora de `file:` (E-032)
def validar_xsd(arvore: etree._ElementTree, perfil: Perfil, tipo: str) -> list[Ocorrencia]: ...

# niveis.py
@dataclass
class RelatorioValidacao:
    perfil: str | None; ocorrencias: list[Ocorrencia]; nivel_parado: int | None; estado: str   # "RECEBIDO" | "COM_ERROS"
def validar(dados: bytes, ident: IdentificacaoNome) -> RelatorioValidacao: ...
```

- Leitura com `etree.XMLParser(resolve_entities=False, no_network=True)` a partir dos bytes; a árvore serve aos dois níveis.
- Níveis: 1 (T1.7) e, **só se o nível 1 não tiver erros**, 2. `nivel_parado` = o nível onde houve erros (MEGA_PROMPT §8.2). Estado (DT-04): algum erro → `COM_ERROS`; sem erros → `RECEBIDO` (os avisos não mudam o estado); a interface mostra "estrutura válida; regras de conteúdo não verificadas pela aplicação".
- Cada entrada do `error_log` dá uma `Ocorrencia` de nível 2, código `VG-000` (DT-06), com: `linha` = `entrada.line`; `caminho` = `entrada.path`; `id_registo` = o `ID_Registo` do `Registo` mais próximo, a partir do elemento em `entrada.path` e incluindo-o (por exemplo `ID_Registo=123`, sem espaços), porque o BA vem numa só linha (L6 2.1.3) e o MEGA_PROMPT §8.2 pede "a linha e o ID do registo"; num `DetalheResumo` do BA é o `ID_Registo` do `Registo` que o contém, nunca o `ID_DetalheResumo`, que nos BA reais se repete em todos os registos (E-047). Fora de um `Registo` (por exemplo em `LstResumo`, no CPLC ou no EC, que não têm `Registo`), o primeiro filho `ID_…` do antepassado mais próximo que o tenha; `detalhe_tecnico` = a mensagem original do `libxml2`; `mensagem` = tradução para português por tipo de erro (`entrada.type_name`). Mínimo a traduzir (os nomes exatos dos tipos tiram-se do `error_log` dos testes negativos): elemento não esperado (fora do sítio ou a mais), elemento em falta, valor que não cumpre o formato (padrão ou tipo base), valor fora da lista (enumeração), valor abaixo do mínimo (`minInclusive`: "não admite valores negativos" só quando o mínimo é 0; com outro mínimo, diz o mínimo, como no `Ano`, E-048), casas decimais a mais, dígitos a mais. Cada tradução nomeia o elemento e, quando há, o valor. Os outros tipos: "Erro de estrutura" + a mensagem original.
- **Ligação à receção:** ao criar uma versão, `ler_entrada` chama `validar`, grava cada ocorrência em `ResultadoValidacao`, e atualiza `Ficheiro.estado` e `Ficheiro.perfil`.

**Ficheiros sintéticos** (`tests/fixtures/sinteticos/`, no git, valores inventados, regra 5): `5034501892026001MBA.xml` (4 `Resumo`, 2 `Registo` com 4 `DetalheResumo` cada, numerados `ID_DetalheResumo` 1 a 4 dentro de cada `Registo`, como nos BA reais (E-047); estrutura de 2017 com `TipoOrcamento`), `5034501892026001MDTAS.xml` (1 `ResumoMacroRubrica`, 1 `ResumoRubricaAgregadora`, 1 `Registo`, com os 4 intervalos antigos), `5034501892026000ACPLC.xml` (1 `ContaCentral` com 1 `ContaLocal`). Estrutura pelos XSD e pela L5, Anexo A. Teste de base: os três validam sem erros contra o XSD de trabalho dos dois perfis.

**Testes (`tests/test_validacao_xsd.py`):**

1. **Critério da fase** (`pasta_plana`, pela fixture de sessão da T1.6, agora com a validação ligada): os 99 `Ficheiro` ficam `RECEBIDO`, perfil `NT2017`, **sem nenhuma ocorrência de erro**. Uma falha → S2.
2. **Negativos por tipo de erro estrutural**, a partir dos sintéticos (mutação com `lxml` no teste), cada um com código `VG-000`, tipo `erro`, `mensagem` em português que nomeia o elemento, `caminho` preenchido e, quando o erro está dentro de um `Registo` (também num `DetalheResumo` do BA), `id_registo` igual ao `ID_Registo` desse `Registo` (E-047; pelo menos um caso no 2.º `Registo`, para distinguir do `ID_DetalheResumo`): ordem trocada (dois irmãos de um `Registo` do BA); elemento em falta (`ContaLocal`); elemento a mais (`<Extra/>` num `Registo`); letra num valor (`Debito` = `1.0A`); três casas decimais (`Debito` = `1.000`); `LstResumo` do BA com 3 e com 5 `Resumo`; `Registos` sem `Registo`; `Ano` = `20X6` (pelo `validar_xsd` direto; pelo `validar`, o nível 1 dá `VG-018` e para antes); rubrica fora da enumeração (DTAS `Rubrica` = `DTAS999`); BA com `ContaLocal` vazio.
3. **[exige validador]** BA `_ant` real de 010 (`pasta_plana`; nome `5034501892026010MBA_ant.xml`; validar só pelo `validar_xsd` com o NT2017, porque a receção o ignora): esperado erro em `ContaLocal` (vazio não cumpre `StringContaLocal`; L6 2.5.2, PLANO T1.8). Outro resultado → S6. Confirmado em 2026-11-29: `test_ba_ant_real_tem_erro_em_conta_local` passa, com `tests/fixtures_reais/` presente (PLANO 1.3, atualização E-067; E-072).
4. **[exige validador]** espaço à esquerda numa rubrica (DTAS sintético, `Rubrica` = ` DTAS111`): esperado erro (`xs:normalizedString` não retira espaços das pontas; L5 2.4 n.º 6). Outro resultado → S6. Confirmado em 2026-11-29: `test_espaco_a_esquerda_numa_rubrica_e_erro` passa (PLANO 1.3, atualização E-067; E-072).
5. **Paragem no primeiro nível:** sintético com erro de nível 1 (`Entidade` diferente) **e** erro de XSD → só ocorrências de nível 1; `nivel_parado == 1`.
6. **Teste do §4.2 pelo validador completo** (`pasta_plana`): para cada um dos 99, bytes com `Cabecalho/Ano` = `2027` e nome com o ano `2027` → `validar` dá perfil `NT2026`, sem ocorrências de nível 1 (nos reportes de BLC, DR, DAPL e DFC de meses intermédios não há aviso: são facultativos), e `RECEBIDO` em todos exceto os 3 DPPI e os 3 EC, que ficam `COM_ERROS` no nível 2 com as causas do teste (l) da T1.4. Outro resultado → S3.
7. **Tradução:** nenhuma `mensagem` dos negativos começa pelo texto inglês do `libxml2` (`Element '`); o `detalhe_tecnico` guarda-o.

**Verificação:** `& .\.venv\Scripts\python.exe -m pytest tests\test_validacao_xsd.py tests\test_rececao.py`

### T1.9 — Interface mínima (`app/web/`) e arranque (`arrancar.py`)

**`app/web/main.py`:** `criar_app(config: Config | None = None) -> FastAPI` (sem aplicação criada ao importar o módulo), com `docs_url=None`, `redoc_url=None` e `openapi_url=None`: sem `/docs`, `/redoc` nem `/openapi.json`, que carregam recursos de fora, em inglês e sem "Envio: simulado" (E-045). As respostas de erro (404 de uma rota que não existe, 405, 422 e 500) são páginas HTML em português com o cabeçalho de todas as páginas e "Envio: simulado" (E-049). Guarda em `app.state` a configuração, a fábrica de sessões e a última `ResultadoLeitura` (em memória). `lifespan`: se `intervalo_leitura_s > 0`, cria a tarefa da leitura periódica (F1-D6: `await asyncio.to_thread(ler_entrada, …)`; uma exceção regista-se no log e o ciclo continua); cancela-a ao sair. Monta `/static`.

| Rota | O quê |
|---|---|
| `GET /` | Lista de ficheiros: nome da última versão, tipo, ano, período, periodicidade, perfil, estado (selo), número de versões, data da última receção; resumo e lista de ignorados (nome, motivo) da última leitura; botão "Ler a pasta de entrada agora" |
| `POST /ler-entrada` | Corre `ler_entrada` (em thread) e redireciona com 303 para `/` |
| `GET /ficheiros/{id}` | Versões (número, origem, nome, SHA-256, data, autor) e, para a última versão (ou `?versao=n`), a tabela de ocorrências: nível, código, tipo, mensagem, caminho, linha, ID; se o estado for `RECEBIDO` sem erros, o texto "Estrutura válida; regras de conteúdo não verificadas pela aplicação"; 404 em português se não existir, também para um `id` fora de 1 a 2 147 483 647 (o maior valor de uma coluna `Integer` em PostgreSQL), que não chega à base (E-063) |

**Templates** (`app/web/templates/`: `base.html`, `lista.html`, `relatorio.html` e, desde o E-049, `erro.html`, a página das respostas de erro; Jinja2, sem JavaScript obrigatório): cabeçalho (`header`, `.marca` com o logótipo, `.identidade` com `.eyebrow`), à direita o utilizador (`autor_atual()`) e **"Envio: simulado"** (o valor de `config.modo_envio`), em todas as páginas; filete `.canal`; conteúdo em `.vista` com `.cartao`; tabelas `.tabela` dentro de `.tabela-envolve`; selos `.selo-estado` — `RECEBIDO` `.neutro`, `COM_ERROS` `.erro` (L6 2.8.3); mensagens `.aviso`; rodapé `.edia-rodape`. Português de Portugal.

**Estáticos** (copiados, nunca ligados para fora; A-14, D-50; L6 2.8):

- `app/web/static/style.css`: excerto do `C:\Dev\EDIA\DKPI\static\style.css` só com o necessário — `:root` (tokens claros), `body`, `header`, `.marca`, `.identidade`, `.eyebrow`, `.canal`, `.vista`, `.cartao`, `.tabela`, `.tabela-envolve`, `td.num`, `.selo-estado` e variantes, `.aviso`, `.erro`, `button`, `button.ligeiro`, `.sub`, `.mono`, `.edia-rodape`, `:focus-visible` —, com um comentário de origem no topo; o `@import` passa a `@import "fonts/fontes.css";` (relativo).
- `app/web/static/fonts/`: `manrope-latin.woff2`, `manrope-latin-ext.woff2`, `public-sans-latin.woff2`, `public-sans-latin-ext.woff2` e um `fontes.css` só com os `@font-face` de Manrope e Public Sans do original (DKPI `fontes.css`, a partir da l. 159), com `url("manrope-latin.woff2")` (relativo) em vez de `url("/fonts/…")`.
- `app/web/static/img/edia.jpg` (copiado do DKPI).

**`arrancar.py`** (raiz; F1-D7): `def main() -> None` carrega a configuração, cria a app e chama `uvicorn.run(app, host=config.anfitriao, port=config.porta)`; `if __name__ == "__main__": main()`. Não liga nenhum modo de envio.

**Testes (`tests/test_web.py`)**, com `TestClient` e uma configuração em pastas temporárias (`intervalo_leitura_s=0`, `LOCALAPPDATA` injetado numa pasta temporária):

1. `entrada` com o BA sintético válido, o DTAS sintético com um erro de XSD e um `x_ant.xml`; `POST /ler-entrada` → 303; `GET /` → 200, com os dois nomes, o `x_ant.xml` na lista de ignorados com o motivo, e "simulado";
2. `GET /ficheiros/{id do DTAS}` → 200, contém `VG-000` e o `ID_Registo` do registo errado; `GET /ficheiros/{id do BA}` contém "regras de conteúdo não verificadas"; `GET /ficheiros/99999` → 404; `GET /ficheiros/` com `0`, `-1`, `2147483648`, `9223372036854775808`, `-9223372036854775809` e `99999999999999999999999999` → 404 em português com "Envio: simulado", nunca 500 (E-063);
3. "simulado" aparece em `/`, nos dois relatórios e na página 404;
4. nenhum ficheiro de `app/web/templates/` nem `.css` de `app/web/static/` contém `http://` ou `https://`; os 4 `woff2` existem;
5. `arrancar.main()` com `uvicorn.run` substituído (monkeypatch) recebe `host="127.0.0.1"` e a porta da configuração;
6. com `intervalo_leitura_s=1` e `ler_entrada` substituída por uma função que assinala um `threading.Event`, a leitura periódica corre pelo menos uma vez em 5 s dentro do contexto do `TestClient`; com `0` não corre;
7. todas as rotas `GET` da aplicação (percorridas em `app.routes`, não numa lista escrita no teste) devolvem HTML com "Envio: simulado" e sem `http://` nem `https://`; `/docs`, `/redoc` e `/openapi.json` não existem (E-045);
8. `/nao-existe` (404), `GET /ler-entrada` (405), `/ficheiros/abc` (422) e uma exceção numa rota (500) dão páginas HTML em português com "Envio: simulado", sem JSON nem texto do FastAPI em inglês (E-049).

**Verificação:**
```
& .\.venv\Scripts\python.exe -m pytest tests\test_web.py
```
Arranque real, uma vez, com pastas e base no scratchpad (para não criar a base em `%LOCALAPPDATA%`, que é o sítio da base do posto, nem pastas de trabalho no projeto), em segundo plano:
```
$s = '<scratchpad>\f1'; $env:SNCAP_BASE_DADOS = "$s\snc_ap.sqlite3"; $env:SNCAP_PASTA_ENTRADA = "$s\entrada"; $env:SNCAP_PASTA_VALIDADOS = "$s\validados"; $env:SNCAP_PASTA_ARQUIVO = "$s\arquivo"; & .\.venv\Scripts\python.exe arrancar.py
```
Com o servidor a correr: `(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/).Content` contém "simulado"; `(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/static/fonts/manrope-latin.woff2).StatusCode` é 200; copiar o BA sintético para `<scratchpad>\f1\entrada`, `Invoke-WebRequest -UseBasicParsing -Method Post http://127.0.0.1:8000/ler-entrada` e confirmar que `/` passa a listar o ficheiro; `Get-NetTCPConnection -LocalPort 8000 -State Listen` mostra só `127.0.0.1`. Parar o servidor. A verificação visual (cores, tipos, cabeçalho) fica para a pessoa, na aprovação da fase.

### Fecho do lote B

- Escrever a secção "Comandos" do `CLAUDE.md` (secção 8) e o `docs/DECISOES.md` (secção 3.2).
- Correr tudo: `& .\.venv\Scripts\python.exe -m pytest` → todos passam, **0 saltados** no PC com `tests/fixtures_reais/`.
- `git status --porcelain --untracked-files=all` como na T1.1.

## 6. Condições de paragem

| # | Quando | O que o criador faz |
|---|---|---|
| S1 | Algum dos 34 XSD não carrega depois de P1 a P7 | Para; relata o ficheiro e a mensagem do `libxml2`. Não acrescenta correções além de P1 a P7: uma correção nova é um plano novo (P8) e uma entrada em `DUVIDAS.md` |
| S2 | Um reporte real falha no XSD de trabalho do NT2017 (T1.4 k ou T1.8 teste 1) | Para; relata o ficheiro, o elemento e a mensagem. **Não ajusta o XSD para o fazer passar.** Se for EC ou DPPI, é o caso previsto em A-03: analisa-se com a pessoa. Se for outro tipo, contradiz o MEGA_PROMPT §4.1: o gestor regista-o como erro |
| S3 | O teste do §4.2 dá outro resultado (T1.4 l ou T1.8 teste 6): um tipo além de DPPI e EC falha, um DPPI ou EC passa, ou as causas são outras | Para; relata a lista por ficheiro com as mensagens. O teste **não** se altera para coincidir com o resultado; o planeador regista em `DUVIDAS.md` (C-10) e a pessoa decide |
| S4 | Um SHA-256 de um XSD original não coincide com a L5 2.1, ou um ficheiro de `dados\` mudou durante a execução | Para; não gera nada |
| S5 | A pasta real não tem 149 ficheiros (146 nomes distintos), ou a cópia encontra o mesmo nome com conteúdo diferente | Para antes de copiar ou sem sobrescrever; relata a diferença. As contagens dos testes (99 e 47) não se mudam sem o planeador |
| S6 | Um teste "[exige validador]" (T1.8, 3 e 4) dá o contrário do esperado | Não para o lote; relata o resultado observado com a mensagem; o teste fica a falhar até o planeador registar e a pessoa decidir. Não aconteceu: os testes 3 e 4 deram o esperado (2026-11-29; E-067, E-072) |

## 7. Git

- `git init` na T1.1, depois de `.gitignore` e `.gitattributes` existirem; antes da cópia dos ficheiros reais.
- Sem remoto (`git remote -v` vazio), sem `push`, sem alterar a configuração global (`core.autocrlf`, `user.name`).
- **O criador não faz commits nesta fase.** Em cada ponto de entrega mostra `git status --porcelain --untracked-files=all`, para se ver o que entraria.
- O primeiro commit faz-se no fecho da Fase 1, depois de a pessoa aprovar, só local, e quem o faz é indicado pelo gestor com o acordo da pessoa (a identidade do autor configura-se no repositório, não globalmente). Antes dele, o validador faz a procura dos valores reais (secção 9, ponto 3).

## 8. Secção "Comandos" do `CLAUDE.md` (o criador substitui o texto atual dessa secção por isto, ajustando só o que a execução mostrar diferente)

```markdown
## Comandos

Desenvolvimento (na raiz do projeto, PowerShell 5.1; não há `&&` nem `||`):

- Ambiente: `py -3.12 -m venv .venv` (ou o `python.exe` do Python 3.12 do PC); depois `& .\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
- XSD de trabalho e tabelas dos perfis (gera `app\normas\nt2017`, `app\normas\nt2026` e `app\normas\CORRECOES.md`; só lê `dados\`): `& .\.venv\Scripts\python.exe scripts\gerar_xsd_trabalho.py`.
- Ficheiros reais para os testes (só lê a origem; destino `tests\fixtures_reais\2026_plana`, fora do git): `& .\.venv\Scripts\python.exe scripts\copiar_fixtures_reais.py 'C:\OneDrive\EDIA\snc-ap-edia - Documentos\Reporte Unileo\2026'`.
- Servidor: `& .\.venv\Scripts\python.exe arrancar.py` (escuta em `127.0.0.1:8000`; envio sempre `simulado`).
- Todos os testes: `& .\.venv\Scripts\python.exe -m pytest` (sem `tests\fixtures_reais\`, os testes com ficheiros reais são saltados e contados no resumo).
- Um teste: `& .\.venv\Scripts\python.exe -m pytest tests\test_config.py::test_<nome>`.

Configuração: variáveis `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_VALIDADOS`, `SNCAP_PASTA_ARQUIVO`, `SNCAP_BASE_DADOS`, `SNCAP_ANFITRIAO`, `SNCAP_PORTA`, `SNCAP_INTERVALO_LEITURA_S`, ou um `.env` na raiz (as variáveis prevalecem). Por omissão: pastas `entrada`, `validados`, `arquivo` dentro do projeto; base em `%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3`. Caminhos relativos contam a partir da raiz do projeto, não do diretório corrente. Dentro do projeto só se aceitam as pastas `entrada`, `validados` e `arquivo` (ou subpastas delas), que o `.gitignore` exclui; a base de dados nunca fica dentro do projeto. As três pastas são separadas (nenhuma igual a outra nem dentro de outra) e a base não fica dentro de nenhuma delas (E-062). O `.env` grava-se em UTF-8 (no PowerShell 5.1, `Out-File -Encoding utf8`; o `>` grava em UTF-16, que a aplicação recusa); `SNCAP_PORTA` vai de 1 a 65535 (E-033, E-059, E-065). O caminho da pasta do arquivo tem, no máximo, 147 carateres (limite de 260 do Windows; E-061).

Posto de trabalho (o código está numa partilha de rede; cada pessoa corre a aplicação no seu PC):

- O `.venv` da pasta do projeto não serve noutro PC (guarda o caminho do Python que o criou). Em cada PC, uma vez: `py -3.12 -m venv "$env:LOCALAPPDATA\SNC-AP_Report\venv"`; depois `& "$env:LOCALAPPDATA\SNC-AP_Report\venv\Scripts\python.exe" -m pip install -r "<raiz na partilha>\requirements.txt"`.
- Arrancar: `& "$env:LOCALAPPDATA\SNC-AP_Report\venv\Scripts\python.exe" "<raiz na partilha>\arrancar.py"`.
- A base fica no disco local do PC; as pastas de trabalho são as da partilha (D-55). Pressupostos por confirmar: P-28.
```

## 9. O que o validador verifica

1. Cada teste listado nas T1.1 a T1.9 existe e passa; com `tests/fixtures_reais/` presente, `pytest` não salta nenhum; sem ela (por exemplo, renomeando a pasta temporariamente), os testes com ficheiros reais aparecem como saltados com o motivo, e os outros passam.
2. As correções P1 a P7 nas cópias conferem com a tabela da T1.4 (ficheiro, linha do original, contagem), por amostragem direta nos ficheiros gerados e pelo `CORRECOES.md`; o `InteiroMaiorQueZero` continua com `totalDigits` 14; os originais têm o SHA-256 da L5 2.1.
3. **Valores reais fora do git:** procura (Grep) dos valores e códigos que a P-27 enumera (`docs/DUVIDAS.md`, P-27; os mesmos que o PLANO T1.1 manda procurar) em todos os ficheiros que o `git status --porcelain --untracked-files=all` mostra e nos já versionados de `app/`, `tests/` e `scripts/`: nenhuma ocorrência fora de `docs/` e do `MEGA_PROMPT.md`.
4. `git check-ignore` devolve as sete linhas da T1.1; `git remote -v` vazio; nenhum commit feito pelo criador.
5. A origem real está intocada (comparação da secção 5.1-bis) e nenhum ficheiro de `dados\` mudou (`git status` e o teste h).
6. O critério da fase: os 34 XSD carregam (teste a); os 99 reportes passam no NT2017 (T1.8 teste 1); há um teste negativo por tipo de erro estrutural (T1.8 teste 2). Resultado do §4.2 conforme ou parado em S3.
7. A interface: "simulado" em todas as páginas; nenhum `http://` ou `https://` nos templates e no CSS; arranque em `127.0.0.1`.
8. Nada foi criado fora do âmbito (sem `app/conversao`, `app/correcao`, `app/envio`; sem regras de conteúdo; sem dependências além das 7 e das que elas trazem).
