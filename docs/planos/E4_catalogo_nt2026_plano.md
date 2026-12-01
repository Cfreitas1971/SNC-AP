# Plano de tarefa — E4, catálogo NT2026 (T2.2), adiantado em paralelo com a E6a

> Planeador, 2026-12-01. Executa: um segundo `criador` (parte A já; parte B depois da paragem da E6a). Verifica: `validador`.
> Origem: resposta da pessoa à P-49, em 2026-12-01, opção "(c) Adiantar em paralelo": "adiantar em paralelo o que não colide (ex.: catálogo NT2026), mantendo a prioridade NT2017". A prioridade continua a ser a E6a (formulários DDORC e DFC do NT2017, `docs/planos/F4a_lotes2e3_plano.md`).
> Fontes lidas para este plano: `CLAUDE.md`; `MEGA_PROMPT.md` §7.3, §8.2, §9 (Fase 2); `docs/PLANO.md` 2.8, 5.1 (linhas E4 e E6a, ordem desde 30/11) e 6 (Fase 2, T2.1 a T2.7); `docs/planos/F2_plano.md` 4.2, 5.2, 5.4, 5.9; `docs/planos/F4a_lotes2e3_plano.md` 3, 4, 6.1; `docs/leituras/L2_regras_2026.md` (1.2, 1.3, 2.1 a 2.7, 3, 5, 7 e Anexo A); `docs/leituras/L1_requisitos_2026.md` 2.9 (Tabela 7) e 2.10; `docs/DUVIDAS.md` (D-11, D-12, D-14, D-15, D-16; P-04, P-06, P-41, P-49; A-05, A-07); `docs/DECISOES.md` (F2-T4, F2-T5, I-36, F4a-T1); o código de `app/normas/` (`catalogo.py`, `perfis.py`, `nt2017/regras.yaml`, `nt2026/`), `app/validacao/regras/motor.py` e `__init__.py`, `app/web/main.py` (página `/catalogo`), `scripts/gerar_xsd_trabalho.py` (l. 369–378) e os testes `test_catalogo_nt2017.py`, `test_cobertura_regras.py`, `test_xsd_trabalho.py` (l. 192–259), `test_perfis.py`, `test_esqueleto.py`, `test_motor.py`, `test_web.py`, `test_validacao_xsd.py`, em 2026-12-01.
> Citação de páginas do documento de regras de 2026 (`dados\NT2026\NT2026n1_Regras de Validacao.cleaned.pdf`): "p. N" = página do PDF; o número impresso é N − 2 (L2, convenção da cabeça).
> Este ficheiro entra no git: não contém valores dos ficheiros reais (só texto da norma e contagens).
> Numeração própria: decisões técnicas `E4-T…`; decisões do criador `I-E4-…`; para integrar no `DUVIDAS.md` e no `PLANO.md` (secção 13): `E4-D…`, `E4-P…`, `E4-A…`, `C-E4-…`.

## 0. Regras desta tarefa (para o criador)

1. **Nunca** contactar o webservice do S3CP nem descarregar o WSDL. Nada nesta tarefa toca no envio.
2. `dados\` e a pasta do OneDrive são **só leitura**. O PDF lê-se com um script próprio, com `python -I`, numa pasta nova da área temporária do criador (fora do projeto).
3. Não tocar no servidor da pessoa em `127.0.0.1:8000` nem na base dela (`%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3`). Esta tarefa não arranca o servidor.
4. **Não decidir matéria contabilística nem leitura da norma.** O catálogo transcreve e classifica pelo que este plano fixa (secção 5); uma classificação que o plano não fixe e a fonte não resolva para a tarefa (secção 10).
5. **Parte A: só os ficheiros da secção 3.1.** Nenhum outro ficheiro do projeto se cria, altera, move ou apaga, nem para "arrumar". Em particular: `app/normas/catalogo.py`, `app/normas/perfis.py`, `app/normas/nt2026/` (nada lá dentro), `app/validacao/`, `app/web/`, `app/correcao/`, `app/core/`, `tests/` fora do ficheiro novo, `pytest.ini`, `requirements.txt`, `docs/DECISOES.md`, `CLAUDE.md`, `MEGA_PROMPT.md`, `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/ERROS.md`, `docs/planos/`, `docs/leituras/`.
6. O criador da parte A **não** escreve no `docs/DECISOES.md` (o criador da E6a está a escrever lá). As suas decisões (`I-E4-1`, …) vão no relatório de entrega; entram no `DECISOES.md` na parte B (secção 8, B6).
7. **Sem commits.** PowerShell 5.1: sem `&&` nem `||`; `& .\.venv\Scripts\python.exe` por extenso.
8. Nenhum valor real em ficheiros versionáveis: o catálogo só tem texto do documento de regras, das leituras L1 e L2 e deste plano.

## 1. Âmbito, contagem e critério

**Âmbito (PLANO 6, T2.2; 5.1, linha E4):** o catálogo NT2026, `regras.yaml` do perfil NT2026, com **298 registos**, e o seu teste. Fora: T2.1 com as tabelas do NT2026, T2.5, T2.6 (regras implementadas) e T2.7 alargada ao NT2026 além do que a parte B pede, conversor (E5), formulários do NT2026 (E6b). Nenhuma regra do NT2026 fica implementada no nível 3 por esta tarefa.

**Contagem (conferida, PLANO 2.8):**

| | Registos | Fonte |
|---|---|---|
| Linhas de regra na tabela de 2026 (15 ficheiros) | 272 | L2 2.2 (contagem por ficheiro e por página) |
| VG-000 a VG-022 | 23 | L2 2.2; p. 5–6 |
| Códigos eliminados da tabela (DOREC-017, p. 13; DPPI-004 e DPPI-005, p. 27) | 3 | L2 2.2 e A.17 (notas das p. 13 e 27) |
| **Total** | **298** | 275 códigos (o "275" do MEGA_PROMPT §8.2) + 23 VG |

Conferência feita hoje pelo planeador, só de leitura, sobre a extração do PDF que a leitura L2 deixou na área temporária (`…\scratchpad\L2\struct.txt`, árvore de estrutura do PDF, uma linha por linha de tabela): 295 linhas com código (272 + 23), 295 códigos distintos, 49 com `*`, e por ficheiro VG 23, CPLC 11, BA 28, DDORC 14, DOREC 25, DODES 40, DTAS 7, BLC 60, DR 27, DAPL 2, DFC 5, EC 8, AI 11, AFT 11, PI 17, DPPI 6; a distribuição (estado, tipo de mensagem) das 272 bate com a L2 2.4. É conferência de segunda mão (o PDF não abre na ferramenta de leitura deste PC: verificado hoje, falta o `pdftoppm`; I-36): o criador refá-la com a sua extração (A2) e o validador com a dele (secção 9).

**Critério desta tarefa (parte do critério da Fase 2, MEGA_PROMPT §9, metade NT2026):** catálogo completo (298), com descrições literais, verificado pelo teste da secção 7 e pelo validador. **A revisão pela pessoa não é desta tarefa:** faz-se na paragem de E4 (PLANO 5.1, "Paragens"); a parte B põe-no na página `/catalogo` para isso.

## 2. A divisão em parte A e parte B, e porque é que a parte A não usa `app/normas/nt2026/regras.yaml`

**O caminho final não pode ser usado em paralelo.** O teste `tests/test_xsd_trabalho.py::test_i_geracao_deterministica_e_igual_ao_guardado` (l. 223–226) exige que, na pasta de cada perfil, fora de `xsd_trabalho/` e `tabelas/`, só existam os ficheiros que `perfil.catalogo` e `perfil.formularios` nomeiam. É uma guarda de propósito (E-074; `docs/planos/F2_plano.md` 5.9: "Se o ficheiro for criado sem preencher `perfil.catalogo`, o teste falha, e é esse o comportamento pretendido"). Criar `app/normas/nt2026/regras.yaml` sem mudar `perfis.py` faz falhar esse teste no `pytest` completo do criador da E6a; mudar `perfis.py` (`catalogo="regras.yaml"` no NT2026) liga o motor ao perfil NT2026 e muda o estado dos ficheiros de 2027 (`RECEBIDO` → `VALIDO`, F2-T4), o que faz falhar testes de ficheiros que a E6a está a mexer (`tests/test_web.py` l. 358–366 e 407–414) e outros (secção 8, B5). `perfis.py` está, além disso, na lista dos que a E6a pode mexer. **Por isso a parte A escreve o catálogo numa pasta de rascunho fora das pastas dos perfis** (E4-T1), que nenhum teste nem o gerador dos XSD de trabalho olham (verificado: `_gerados` só conta `CORRECOES.md` e `<perfil>/xsd_trabalho|tabelas`, `_fora_dos_gerados` só a pasta de cada perfil, `test_literal_2027_so_em_normas` só `.py`, `.html` e `.css`, e o gerador só substitui `xsd_trabalho/` e `tabelas/` de cada perfil e o `CORRECOES.md`, `scripts/gerar_xsd_trabalho.py` l. 369–378).

**O carregador existente chega para a parte A.** `carregar_catalogo_de_bytes(perfil, dados)` (`app/normas/catalogo.py` l. 234) valida um YAML de qualquer caminho contra o perfil dado: com `PERFIS["NT2026"]`, as `tabela_fonte` são conferidas contra as tabelas do NT2026. Aceita já os esquemas `trimestral`, `dois_primeiros_meses`, `datado`, `em_branco`, `NA`, os estados `eliminada`, `desativada`, `em_branco`, `NA`, o nível `INF`, `desativada_desde`, `vigencia` e as chaves `asterisco`, `nova_ou_alterada` e `fonte_alteracao` (l. 17–34; F2_plano 5.9). Limite: estas três últimas chaves são aceites mas **não ficam no objeto `Regra`** (l. 47–72, 201–226); a parte A lê-as no teste com `yaml.safe_load` (E4-T2), e a parte B passa-as para o `Regra`.

| Parte | O que faz | Toca em código partilhado? | Quando |
|---|---|---|---|
| **A** | Transcreve e classifica os 298 registos num YAML de rascunho; teste próprio com o carregador existente | **Não** | Já, em paralelo com a E6a (secção 11) |
| **B** | Move o YAML para `app/normas/nt2026/regras.yaml`, liga-o ao perfil, guarda os três campos no `Regra`, mostra-o em `/catalogo`, ajusta os testes que mudam | Sim (`perfis.py`, `catalogo.py`, `app/web/`, testes da E6a) | Só depois da paragem da E6a e com indicação do gestor (E4-P2) |

**A parte A pode correr em paralelo sem colisão:** cria dois ficheiros novos que ninguém mais escreve, não altera nenhum ficheiro existente e o seu teste só lê o seu YAML e importa `app.normas.catalogo` e `app.normas.perfis` sem os alterar. As duas únicas interações com o trabalho da E6a, e como se neutralizam, estão na secção 4.

## 3. Ficheiros

### 3.1 Parte A (só estes; ambos novos)

```
app\normas\rascunho_nt2026\regras.yaml   (novo; o catálogo NT2026, 298 registos; E4-T1)
tests\test_catalogo_nt2026.py            (novo; o teste da secção 7)
```

Fora do projeto, na área temporária do criador: o script de extração do PDF, as duas reconstruções (A2), o gerador do YAML (A4), o manifesto da secção 4 (A0) e as cópias de trabalho dos dois ficheiros acima.

### 3.2 Parte B (depois da paragem da E6a)

```
app\normas\rascunho_nt2026\regras.yaml   -> movido para app\normas\nt2026\regras.yaml (bytes iguais); a pasta de rascunho apaga-se
app\normas\perfis.py                     (NT2026: catalogo="regras.yaml"; comentário do campo)
app\normas\catalogo.py                   (Regra + asterisco, nova_ou_alterada, fonte_alteracao, validados; docstrings "NT2026 até E4")
app\validacao\regras\motor.py            (só a docstring de `avaliar`, l. 207: "NT2026 até E4")
app\web\main.py, app\web\templates\catalogo.html   (coluna "2026": `*`, nova ou alterada, com a fonte)
tests\test_catalogo_nt2026.py            (caminho pelo perfil; testes dos três campos no `Regra`; carregar_catalogo(NT2026))
tests\test_catalogo_nt2017.py            (l. 267–269, test_perfil_nt2026_sem_catalogo: sai; a afirmação passa ao teste NT2026)
tests\test_motor.py                      (l. 226–234, test_perfil_nt2026_nao_tem_catalogo_e_fica_recebido)
tests\test_web.py                        (l. 358–366 e 407–414; teste novo da página NT2026)
tests\test_validacao_xsd.py              (l. 306)
docs\DECISOES.md                         (E4-T1 a E4-T7 e as I-E4 da parte A)
```

Se a parte B precisar de mudar qualquer outro ficheiro, ou outro teste existente, é condição de paragem (secção 10, S-B1).

### 3.3 O que nenhuma das partes toca

`app/normas/nt2017/` (catálogo e formulários do NT2017), `app/correcao/`, `app/web/correcao.py`, `app/web/templates/formulario.html`, `app/web/static/`, `tests/construtores.py`, `tests/casos.py`, `tests/test_correcao_*.py`, `tests/test_web_formulario.py`, `pytest.ini`, `requirements.txt`, `scripts/`, `app/validacao/regras/nt2017.py` e `verificadores.py`. Não se cria `app/validacao/regras/nt2026.py` (é da T2.6).

## 4. Isolamento entre os dois criadores

1. **A parte A nunca corre o `pytest` completo** enquanto a E6a não parar. Corre só os seus testes e os três ficheiros que a pasta de rascunho poderia afetar, sempre com `-p no:cacheprovider` (para não disputar o `.pytest_cache` com o outro criador):
   `& .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider tests\test_catalogo_nt2026.py tests\test_xsd_trabalho.py tests\test_perfis.py`
   (nenhum destes três importa ficheiros da lista da E6a.)
2. **Nada incompleto entra no projeto.** O criador A trabalha nas cópias da sua área temporária e corre lá o teste, apontando o `pytest` para o `pytest.ini` do projeto:
   `& .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -c pytest.ini --rootdir . <área temporária>\test_catalogo_nt2026.py`
   (o teste aceita o caminho do YAML só pela constante `CAMINHO`, que na cópia de trabalho aponta para o YAML de trabalho; se o `pytest` não aceitar o ficheiro fora da raiz, o criador corre as funções `test_*` da cópia com um pequeno script seu, na área temporária, com a raiz do projeto no `sys.path`, e regista-o como I-E4). Só copia para o projeto quando passa inteiro: primeiro o YAML (que nenhum teste lê ainda), depois o teste, cada um numa só escrita; a seguir corre o comando do ponto 1. As correções pedidas pelo validador fazem-se da mesma forma (na cópia, depois cópia inteira).
3. **O teste novo entra no `pytest` completo da E6a**, que o recolhe (`tests/test_*.py`) e o compila (`tests/test_esqueleto.py::test_codigo_compila_sem_avisos`). Por isso, antes de o copiar: `& .\.venv\Scripts\python.exe -W error -c "import sys; compile(open(sys.argv[1], 'rb').read(), sys.argv[1], 'exec')" <cópia do teste>` sem avisos. Se, mesmo assim, o `pytest` completo da E6a falhar no `test_catalogo_nt2026.py`, o criador da E6a não lhe mexe: diz ao gestor, e o criador A corrige pelo ponto 2.
4. **Um ficheiro da E6a a meio da edição** (por exemplo `perfis.py`) pode fazer falhar o import no teste A. O criador A espera e volta a correr; nunca edita esse ficheiro.
5. **Manifesto (A0).** Antes de começar, o criador A guarda na sua área temporária o SHA-256 de: `app/normas/catalogo.py`, `app/normas/tabelas.py`, `app/normas/nt2017/regras.yaml`, todos os `.py` de `app/validacao/`, de `scripts/`, e `tests/test_catalogo_nt2017.py`, `test_xsd_trabalho.py`, `test_perfis.py`, `test_cobertura_regras.py`, `casos.py` (ficheiros que a parte A podia ser tentada a mexer e que a E6a não mexe). Na entrega recalcula-os: têm de ser iguais. A lista de hashes vai no relatório de entrega (não são dados reais).
6. **A verificação completa** (o `pytest` inteiro com os ficheiros da parte A presentes) é a do validador da E6a na paragem da E6a, que já os inclui, e depois a da parte B (secção 9, B).
7. **O validador** da parte A também corre só os comandos do ponto 1 (secção 9); falhas noutros testes durante a E6a não são da parte A.

## 5. Formato do registo e regras de preenchimento

O formato é o do NT2017 (`docs/planos/F2_plano.md` 5.2; `app/normas/catalogo.py` l. 17–34), com o que muda abaixo. Ficheiro em UTF-8 sem BOM, fins de linha LF (como o `nt2017/regras.yaml`; `.gitattributes`: `app/normas/** -text`). Descrições escritas entre aspas JSON (I-36). Períodos sempre entre aspas (`'008'`, `'009'`: o NT2017 tem-nos sem aspas, o que só funciona por acaso do YAML).

**Cabeçalho (comentário):** origem ("Regras de Validação Aplicadas às Estruturas de Integração de Informação Orçamental e Económico-financeira Preparada Segundo o SNC-AP", versão 1.0, agosto de 2026, `dados/NT2026/NT2026n1_Regras de Validacao.cleaned.pdf`); `pagina` = página do PDF (impressa = PDF − 2); resumos da leitura L2 (Anexo A); valores por omissão (como no NT2017); "Parte A do plano `docs/planos/E4_catalogo_nt2026_plano.md`: fica em `rascunho_nt2026/` até a parte B o mover para `nt2026/` e o ligar ao perfil".

**Ordem:** a do documento (VG, CPLC, BA, DDORC, DOREC, DODES, DTAS, BLC, DR, DAPL, DFC, EC, AI, AFT, PI, DPPI), com os três eliminados no seu lugar numérico (DOREC-017 entre 016 e 018; DPPI-004 e 005 entre 003 e 006).

### 5.1 Campos e de onde vêm

| Campo | Regra de preenchimento | Fonte |
|---|---|---|
| `codigo` | O código sem `*` e sem espaços | PDF |
| `codigo_original` | Só se o código impresso diferir de `codigo` por outra coisa que não o `*` (o criador lista os casos; a L2 não encontrou nenhum) | PDF |
| `ficheiro` | Tipo de ficheiro; `todos` nas VG | PDF |
| `pagina` | Página do PDF onde a linha começa (BA-007 → 7; DODES-003 → 13); eliminados: a página da nota (13; 27) | PDF; L2 2.2 |
| `resumo` | O "Resumo" da L2 Anexo A (A.1 a A.16); eliminados: o `resumo` do registo NT2017 do mesmo código, mais " (eliminada no documento de 2026)" | L2 Anexo A |
| `descricao`, `descricao_transcrita: true` | Texto literal (secção 6); eliminados: a frase da nota (5.6) | PDF |
| `estado`, `estado_literal` | Tabela 5.2 | PDF |
| `vigencia`, `desativada_desde` | Tabela 5.2 | PDF |
| `tipo_mensagem` | Tabela 5.2 | PDF |
| `periodos` | 5.4 | PDF |
| `nivel`, `nivel_secundario`, `cruza_com`, `lote` | 5.3 | L2 2.7 e Anexo A |
| `aplicabilidade` | 5.5 | L2 2.6 |
| `tabela_fonte` | 5.7 | NT2017 + correspondência de nomes |
| `implementacao`, `motivo` | 5.8 | este plano |
| `asterisco` | `true` nas 49 com `*` (L2 2.3); omitido nas outras | PDF |
| `nova_ou_alterada`, `fonte_alteracao` | 5.9 | L1 2.9 (Tabela 7); L2 2.3 e 2.4 |
| `notas` | Nota de rodapé (número), lapsos de redação (D-L2-23), imagens não transcritas, dúvidas abertas que tocam a regra (D-14, D-15, D-19, D-61, D-63, …) | — |

### 5.2 Estado, vigência e tipo de mensagem (as 272 linhas)

Os números de nota de rodapé vêm colados às células na extração (`Ativa2`, `Erro/Aviso7`): saem do literal e vão para `origem` e `notas` ("nota N").

| Estado impresso (sem a nota) | Tipo impresso | N.º | `estado` / `estado_literal` | `vigencia` / `desativada_desde` | `tipo_mensagem` |
|---|---|---|---|---|---|
| Ativa | Erro | 153 | `ativa` / "Ativa" | — | `fixo` `erro`, origem "documento 2026" |
| Ativa (a partir do relato de 2027) (na DTAS-007 sem o parêntese de fecho: literal como impresso) | Erro | 36 | `ativa` / literal | `vigencia: {desde: {ano: 2027, periodo: '001'}, origem: "documento 2026, Âmbito (p. 4): regras com * aplicadas a partir do relato de janeiro de 2027"}` | `fixo` `erro` |
| Ativa | Erro/Aviso (notas 5, 7, 10) | 54 | `ativa` / "Ativa" | — | `trimestral`, origem "documento 2026, nota N" |
| Ativa (a partir do relato de 2027) | Erro/Aviso (nota 7) | 3 | `ativa` / literal | como acima | `trimestral`, origem "documento 2026, nota 7" |
| Ativa | Aviso | 9 | `ativa` / "Ativa" | — | `fixo` `aviso` |
| Ativa | Erro/Aviso (notas 1, 9) | 2 | `ativa` / "Ativa" | — | `dois_primeiros_meses`, origem "documento 2026, nota N" (A-05) |
| Ativa (a partir do relato de outubro de 2026), notas 2, 4, 6, 8 | Erro (Será aplicada com aviso no último trimestre de 2026) | 6 | `ativa` / literal | `vigencia: {desde: {ano: 2026, periodo: '010'}, origem: "documento 2026, nota N"}` | `datado`: `[{desde: {ano: 2026, periodo: '010'}, valor: aviso}, {desde: {ano: 2027, periodo: '001'}, valor: erro}]`, origem "documento 2026, nota N" (E4-A3) |
| Ativa (a partir da prestação anual de contas de 2026), nota 3 | Erro (Será aplicada com aviso em 2026) | 1 (BA-024) | `ativa` / literal | `vigencia: {desde: {ano: 2026, periodo: '014'}, origem: "documento 2026, nota 3"}` | `datado`: `[{desde: {ano: 2026, periodo: '014'}, valor: aviso}, {desde: {ano: 2027, periodo: '014'}, valor: erro}]` (E4-A3) |
| Desativada a partir do relato de 2027 | Aviso | 2 (BA-022, DODES-037) | `desativada` / literal | `desativada_desde: {ano: 2027, periodo: '001'}` | `fixo` `aviso` |
| Inativa | (em branco) | 2 (BA-006, BA-007) | `inativada` / "Inativa" | — | `em_branco`, origem "documento 2026 (em branco)" (A-07) |
| NA | NA | 3 (CPLC-003, 004, 005) | `NA` / "NA" | — | `NA`, origem "documento 2026" |
| (em branco) | (em branco) | 1 (DTAS-004) | `em_branco` / "" | — | `em_branco`, origem "documento 2026 (em branco)" (A-07) |

No perfil NT2026 (dados de 2027 em diante) as linhas "datado" dão sempre `erro`; ficam datadas para guardar o que o documento diz (E4-A3). A D-L2-04 (D-11: "a partir do ano de 2027" pelo `Ano` ou pela data de envio) não muda nada neste perfil.

### 5.3 Nível

| Nível na L2 (2.7 e Anexo A) | No catálogo | N.º |
|---|---|---|
| D, "D (D-L2-07)", "D (D-L2-19)" | `D` | 116 |
| D+EXT (BA-009, BA-010, BA-015) | `D` com `nivel_secundario: EXT` | 3 |
| EXT (DOREC-024, DODES-009, EC-001, EC-002) | `EXT` | 4 |
| INF (CPLC-003, 004, 005) | `INF` | 3 |
| X-BA | `X-BA`, `lote: fase7` | 128 |
| "X-BA e P" (DODES-011) | `X-BA`, `nivel_secundario: P`, `lote: fase7` | 1 |
| X-CPLC (BA-019), X-DOREC (DODES-010), X-DR (BLC-002), X-BLC (DAPL-001, AI-004, AFT-004, PI-004), X-DDORC (DFC-001, DFC-002) | `X-ficheiro`, `cruza_com` = CPLC, DOREC, DR, BLC, DDORC; `lote: fase7` | 9 |
| P (BA-006, BA-007, BA-025, DDORC-001, DDORC-002, AI-001, AFT-001, PI-001) | `P`, `lote: fase7` | 8 |

**VG (23):** `nivel`, `implementacao`, `tipo_mensagem`, `tabela_fonte` (pela 5.7) e `motivo` copiados do registo NT2017 do mesmo código (E4-A1), com a `origem` a dizer "documento 2026" em vez de "documento 2017" (por exemplo `'documento 2026, VG-013 (informação que não cumpre a forma ou o conteúdo é rejeitada)'`), menos a VG-002, que fica `implementacao: nao` (5.8). Dá D 4 (VG-002, 009, 015, 019), XSD 4 (VG-000, 018, 021, 022), EXT 3 (VG-001, 003, 005), PROC 12. A L2 A.1 classifica algumas VG de outra forma (`INF`, `NOM`, `CAL`, `ENVIO`; VG-017 `P`): fica registado em `notas` só onde a L2 difere e vai à E4-D1.

**Eliminados (3):** `nivel` do registo NT2017 (DOREC-017 `X-BA`; DPPI-004 e 005 `D`).

**Totais esperados (298):** D 125, X-BA 130, X-ficheiro 9, P 8, EXT 7, INF 3, PROC 12, XSD 4.

### 5.4 Períodos (`periodos`)

Só estes 13 códigos têm `periodos`; os outros ficam "todos". Os conjuntos são os do catálogo NT2017 para os mesmos códigos, e o criador confere que a cláusula de período do texto de 2026 é a mesma (E4-A7); se não for, condição de paragem S5.

| Código | Períodos | Texto de 2026 (L2) |
|---|---|---|
| BA-004 | 001 a 013 | "Períodos 01 a 13" (A.3) |
| BA-005, BA-024 | 014 | "Período 14" (A.3) |
| BA-006 | 001 a 004 | "Janeiro a abril" (A.3) |
| BA-007 | 005 a 014 | "Maio em diante" (A.3; como o NT2017) |
| BA-008 | 001 a 013 | "períodos 1 a 13" (A.3; A-05) |
| DOREC-005 | 001 a 012 | "nos períodos 01 a 12 […] só […] no período 14" (A.5; D-16, P-25) |
| DOREC-016, DODES-024, DODES-025, BLC-027 | 014 | "aplicável no período 14" / "aplicável apenas ao período 14" (A.5, A.6, A.8) |
| DODES-007, DODES-008 | 001 a 012 | "nos períodos 01 a 12" (A.6) |

### 5.5 Aplicabilidade

Pela L2 2.6: `AC` em BA-022, BA-026, BA-028, DOREC-024, DOREC-025, DODES-009, DODES-038, DODES-040 (8); `AC (2.ª parte)` em BA-010 e DODES-037 (2); `AP` em BA-027, DOREC-026, DODES-039, DTAS-007 (4, "todas as entidades pertencentes às administrações públicas"; E4-A5); as outras ficam `todas` (omitido). A EDIA é Administração Central (D-21): nenhuma regra se exclui por aqui.

### 5.6 Os três códigos eliminados

`estado: eliminada`, `estado_literal: ""`, `descricao` = a frase literal da nota ("A regra de validação DOREC-017 encontra-se desativada desde 2019, pelo que foi eliminada desta tabela." na p. 13; a das DPPI-004 e 005 na p. 27, igual nos dois registos), `descricao_transcrita: true`, `tipo_mensagem: {esquema: NA, origem: "documento 2026: código eliminado da tabela (nota da p. N)"}`, `implementacao: nao`, `motivo: Regra eliminada no documento de 2026`, `notas` com a descrição do documento de 2017 citada pelo catálogo NT2017. O motor dá-lhes "não aplicável", "Regra eliminada" (`catalogo.aplica`, l. 286–287). (E4-A2.)

### 5.7 `tabela_fonte`

Só nos 28 códigos que a têm no catálogo NT2017, com o nome da tabela correspondente do NT2026 (todas existem em `PERFIS["NT2026"].tabelas` e em `app/normas/nt2026/tabelas/`, listado hoje):

| NT2017 | NT2026 | Códigos |
|---|---|---|
| `NT2017n1_PlanosContas.xml` | `NT2026n1_PlanosContas_Desde2018.xml` | VG-002 |
| `NT2017n1_Periodicidade.xml`, `NT2017n1_TiposFicheiros.xml` | `NT2026n1_Periodicidade_Desde2018.xml`, `NT2026n1_TiposFicheiros_Desde2018.xml` | VG-009 (lista, por esta ordem) |
| `NT2017n1_Periodo.xml` | `NT2026n1_Periodo_Desde2018.xml` | VG-019 |
| `NT2017n1_TiposContasCPLC.xml`, `NT2017n1_PlanoContasCentral_Desde2022.xml` | `NT2026n1_TiposContasCPLC_Desde2018.xml`, `NT2026n1_PlanoContasCentral_Desde2022.xml` | CPLC-008 (lista, por esta ordem) |
| `NT2017n1_PlanoContasCentral_Desde2022.xml` | `NT2026n1_PlanoContasCentral_Desde2022.xml` | CPLC-009 |
| `NT2017n1_TipoReceitaDespesa.xml` | `NT2026n1_TipoReceitaDespesa_Desde2018.xml` | BA-016 |
| `NT2017n1_RubricasDDORC_2019.xml` | `NT2026n1_RubricasDDORC_Desde 2019.xml` (com espaço; entre aspas no YAML) | DDORC-003 a 010, DDORC-012 |
| `NT2017n1_RubricasDTAS.xml` | `NT2026n1_RubricasDTAS_Desde2018.xml` | DTAS-005 |
| `NT2017n1_RubricasBLC_2019.xml` | `NT2026n1_RubricasBLC_Desde2019.xml` | BLC-044, BLC-060 |
| `NT2017n1_RubricasDR_Desde2022.xml` | `NT2026n1_RubricasDR_Desde2022.xml` | DR-001, DR-025, DR-027 |
| `NT2017n1_RubricasDAPL_2019.xml` | `NT2026n1_RubricasDAPL_Desde2019.xml` | DAPL-002 |
| `NT2017n1_RubricasDFC_2019.xml` | `NT2026n1_RubricasDFC_aPartirDe2027.xml` | DFC-004 |
| `NT2017n1_RubricasEC_2019.xml` | `NT2026n1_RubricasEC_Desde2019.xml` | EC-003 |
| `NT2017n1_RubricasAI.xml` | `NT2026n1_RubricasAI_Desde2018.xml` | AI-005 |
| `NT2017n1_RubricasAFT.xml` | `NT2026n1_RubricasAFT_Desde2018.xml` | AFT-005 |
| `NT2017n1_RubricasPI.xml` | `NT2026n1_RubricasPI_Desde2018.xml` | PI-005 |
| `NT2017n1_RubricasDPPI_2019.xml` | `NT2026n1_RubricasDPPI_Desde2019.xml` | DPPI-006 |

Os códigos novos (DDORC-013, DDORC-014, DFC-005, AI/AFT/PI-006 a 017, …) ficam sem `tabela_fonte`: quem a fixa é o plano da T2.6 do NT2026, quando os implementar (o teste `test_cada_regra_consulta_so_a_tabela_do_catalogo` obriga a isso). (E4-A8.)

### 5.8 Implementação e motivo

- `implementacao`: `nivel_1` em VG-009, 018, 019, 020; `nivel_2` em VG-000, 021, 022 (os níveis 1 e 2 já correm sobre os ficheiros do NT2026 desde a Fase 1; a parte B confirma-o com teste, secção 8, B5); `nao` em todos os outros (291). Nenhum `nivel_3`.
- `motivo` explícito:
  - nível `D` sem outro motivo abaixo (incluindo a VG-002, BA-009, BA-010 e as D-L2-07, BA-028 e DODES-040): "Ainda não implementada no perfil NT2026 (etapa E4)" (E4-T6);
  - BA-002, BA-004, BA-015, BA-016, BA-018: o motivo do NT2017 ("Redação com mais de uma leitura: a ler com a pessoa na revisão do catálogo (P-06)");
  - CPLC-002, CPLC-007, CPLC-010: o motivo do NT2017 ("Redação com mais de uma leitura: a ler com a pessoa (F2-D3)"; D-61, P-43);
  - VG-015, VG-016, EC-002: o motivo do NT2017;
  - eliminados: 5.6.
  Se o texto de 2026 de algum dos códigos com motivo copiado do NT2017 diferir do texto do NT2017 (fora espaços, aspas e a referência à Norma Técnica), mantém-se o motivo e o caso vai na entrega (I-E4).
- `X-BA`, `X-ficheiro`, `P`, `EXT`, `INF`, `PROC`: sem `motivo` (vale o motivo por omissão do nível, `catalogo.motivo_nao_verificada`, l. 263–279), salvo os copiados acima.

### 5.9 `asterisco`, `nova_ou_alterada` e `fonte_alteracao`

- `asterisco: true` nas 49 da L2 2.3: BA-024, 026, 027, 028; DDORC-013, 014; DOREC-001, 002, 003, 004, 025, 026; DODES-001, 002, 003, 004, 005, 007, 008, 038, 039, 040; DTAS-006, 007; DFC-005; AI-006 a 011; AFT-006 a 011; PI-006 a 017.
- `nova_ou_alterada: nova` nas 37 que não existem no documento de 2017: BA-026, 027, 028; DDORC-013, 014; DOREC-025, 026; DODES-038, 039, 040; DTAS-006, 007; DFC-005; AI-006 a 011; AFT-006 a 011; PI-006 a 017. `fonte_alteracao`: "requisitos 2026, Tabela 7 (7.N)" com a linha da L1 2.9; na DFC-005, "documento de regras 2026, marca * (não consta da Tabela 7: D-15)".
- `nova_ou_alterada: alterada` nas 31 que a Tabela 7 nomeia uma a uma, ou que o documento de regras marca com `*`, ou que a nota 9 muda (E4-A4): BA-008 (7.2), BA-009 e BA-015 (7.3), BA-010 (7.4), BA-022 (7.5), BA-024 (7.6, 7.7; `*`), BA-025 (7.7); DODES-007 e 008 (7.10; `*`), DODES-009 (7.11), DODES-037 (7.12); DOREC-024 (7.15); DOREC-001 a 004 (7.17; `*`); DODES-001 a 005 (7.18; `*`); EC-004 a 008 (7.21); DTAS-001 a 004 (7.24; sem `*`, D-15); BLC-002 ("documento de regras 2026, nota 9"; não consta da Tabela 7, D-15). `fonte_alteracao` com o que mudou e a linha ("requisitos 2026, Tabela 7 (7.3): ativada, estava inativa").
- As linhas 7.19 e 7.20 ("a maior parte das regras" do DOREC e do DODES passa a aviso fora dos trimestres) não nomeiam regras: não marcam nenhuma; o cabeçalho do YAML di-lo.
- Nas outras, as três chaves omitem-se.

## 6. Transcrição literal das descrições

A ferramenta de leitura de PDF não funciona neste PC (verificado hoje: falta o `pdftoppm`; I-36, L2 1.2). Faz-se como no NT2017 (I-36) e como na leitura L2 (L2 1.2):

1. O criador escreve (ou copia para uma pasta sua, se ainda existir, o extrator da L2 `…\scratchpad\L2\pdftext.py`, só biblioteca padrão) um extrator e corre-o com `& .\.venv\Scripts\python.exe -I <script> "dados\NT2026\NT2026n1_Regras de Validacao.cleaned.pdf" <pasta de saída na área temporária>`. Nada se instala.
2. **Duas reconstruções independentes** (o PDF é etiquetado: 84 tabelas, L2 1.2): (a) pela árvore de estrutura, célula a célula; (b) pela posição do texto na página, com os limites das linhas pelos filetes horizontais (I-36). Têm de dar o mesmo conjunto de 295 códigos, os mesmos 49 `*`, as mesmas células de estado e tipo e, por código, a mesma descrição depois de normalizar os espaços. Cada diferença resolve-se lendo o conteúdo da página; a que não se resolver é S2.
3. Regras de normalização (as do I-36, mais as que este documento pede):
   - as linhas de uma célula juntam-se com um espaço; sem espaços duplos; sem espaços nas pontas;
   - **linhas de continuação**: uma linha de tabela sem código continua a regra anterior. Na reconstrução (a) da L2 o texto destas linhas aparece na **quarta** célula (p. 8, fim da BA-007; p. 14, fim da DODES-003): junta-se à descrição, não ao tipo;
   - números de nota de rodapé colados às células de estado e tipo saem do literal (5.2) e listam-se na entrega; o criador confirma que nenhuma descrição traz um número de nota colado;
   - o marcador de lista privado U+F0B7 escreve-se "•"; letras matemáticas (U+1D400 a U+1D7FF; a fórmula da BA-006) escrevem-se em letras simples: "MAm = MAm−1 − Sim−1 + Mm + Sim" (como no NT2017), mantendo o "−" (U+2212) e o resto como extraído; marcas de cor da extração saem;
   - mantêm-se as gralhas, as aspas e a pontuação do documento: a aspa solta no início da VG-018; o estado da DTAS-007 sem parêntese de fecho; "indicadas TRCBLC" na BLC-010; a DPPI-007 sem ponto final (D-L2-23);
   - as imagens não se transcrevem: o exemplo da BA-006 (p. 7, imagem; L2 1.2) fica em `notas`.
4. **O que fica por conferir, e quem o faz:** a leitura visual das páginas (células em branco da DTAS-004, BA-006 e BA-007; a marca `*`; L2 1.3) e o exemplo em imagem da BA-006 não se conferem neste PC; a ordem do texto dentro de uma célula de várias linhas confere-se só pelo acordo das duas reconstruções. Fica para a revisão da pessoa na paragem de E4, e diz-se assim na entrega e no relatório do validador.
5. **Textos esperados, pela extração da L2** (a confirmar pela do criador; se as duas reconstruções do criador concordarem entre si e diferirem destes, vale a do criador e o caso vai na entrega, para o validador decidir pela sua):
   - DTAS-005: "Todas as rubricas previstas para as DTAS devem constar obrigatoriamente neste ficheiro, mesmo que apresentem valor igual a zero."
   - DFC-005: "O valor apresentado em cada rubrica agregadora deve ser coerente com os valores apresentados nas correspondentes rubricas."
   - DDORC-014: "O “Saldo global” deve corresponder à diferença entre a receita efetiva e a despesa efetiva."
   - DPPI-006: "As rubricas orçamentais constantes no DPPI têm de estar em conformidade com a tabela fonte de rubricas orçamentais para o DPPI."
   - VG-018 começa por `"O “Ano”`; VG-008 contém "Norma Técnica 1/2026"; BA-006 contém "MAm = MAm−1 − Sim−1 + Mm + Sim"; BA-007 acaba em "e não a partir do mês de maio."; DODES-003 acaba em "(classificação orgânica, classificação funcional, programa, medida, classificação económica). Aplicável à periodicidade mensal."; BA-024 contém "• 0153 (Liquidações recebidas)"; DPPI-007 acaba em "[coluna 21]".

## 7. Parte A — tarefas

| # | O que fazer | Verificação |
|---|---|---|
| A0 | Manifesto (secção 4, ponto 5) | Lista de hashes guardada antes de A1 |
| A1 | Pasta de trabalho na área temporária do criador; cópias de trabalho dos dois ficheiros | — |
| A2 | Extração e duas reconstruções (secção 6) | Relatório de concordância: 295 códigos, 49 `*`, contagens por ficheiro e por página = L2 2.2, distribuição (estado, tipo) = L2 2.4; diferenças entre as reconstruções e como se resolveram |
| A3 | Tabela de classificação por código (secções 5.2 a 5.9), num ficheiro de trabalho, a partir da L2 Anexo A, da L1 2.9 e do catálogo NT2017 (só leitura) | Feita por script, não à mão; cada valor com a fonte |
| A4 | Gerador do YAML (script na área temporária) que junta A2 e A3 e escreve o YAML de trabalho | O YAML carrega com `carregar_catalogo_de_bytes(PERFIS["NT2026"], …)` |
| A5 | O teste `test_catalogo_nt2026.py` (abaixo) | Passa na área temporária (secção 4, ponto 2); compila sem avisos (ponto 3) |
| A6 | Cópia para o projeto (YAML, depois teste) | Passa o comando da secção 4, ponto 1; manifesto igual; relatório de entrega |

**O teste (`tests/test_catalogo_nt2026.py`)** — constantes no topo:

```python
CAMINHO = PASTA_NORMAS / "rascunho_nt2026" / "regras.yaml"   # parte B: NT2026.pasta / NT2026.catalogo
NT2026 = PERFIS["NT2026"]
DADOS = CAMINHO.read_bytes()
CATALOGO = cat.carregar_catalogo_de_bytes(NT2026, DADOS)
BRUTO = {r["codigo"]: r for r in yaml.safe_load(DADOS)["regras"]}   # asterisco, nova_ou_alterada, fonte_alteracao (E4-T2)
```

Valores esperados escritos no teste, à letra (não calculados a partir do catálogo NT2017, que pode mudar):

1. `len == 298`; por ficheiro: todos 23, CPLC 11, BA 28, DDORC 14, DOREC 26, DODES 40, DTAS 7, BLC 60, DR 27, DAPL 2, DFC 5, EC 8, AI 11, AFT 11, PI 17, DPPI 8.
2. Linhas da tabela (sem VG nem eliminados) por ficheiro = L2 2.2 (DOREC 25, DPPI 6), total 272.
3. Eliminados: exatamente DOREC-017, DPPI-004, DPPI-005, páginas 13, 27, 27; `cat.aplica(r, 2027, "001") == (False, "Regra eliminada")`.
4. Códigos únicos e sem saltos (VG de 000; os outros de 001), como no NT2017; ordem dos prefixos a do documento.
5. Páginas: conjunto de códigos por página = L2 2.2 (p. 5 VG-000 a 014; p. 6 VG-015 a 022 e CPLC; p. 7 BA-001 a 007; p. 8 BA-008 a 015; p. 9 BA-016 a 025; p. 10 BA-026 a 028 e DDORC-001 a 011; p. 11 DDORC-012 a 014 e DOREC-001 a 005; p. 12 DOREC-006 a 021 sem a 017; p. 13 DOREC-017 e 022 a 026, DODES-001 a 003; p. 14 DODES-004 a 014; p. 15 DODES-015 a 029; p. 16 DODES-030 a 040; p. 17 DTAS e BLC-001 a 004; p. 18 BLC-005 a 026; p. 19 BLC-027 a 047; p. 20 BLC-048 a 060 e DR-001 a 004; p. 21 DR-005 a 018; p. 22 DR-019 a 027, DAPL, DFC-001 e 002; p. 23 DFC-003 a 005 e EC; p. 24 AI; p. 25 AFT e PI-001; p. 26 PI-002 a 013; p. 27 PI-014 a 017 e DPPI).
6. `asterisco` = as 49 (5.9); `nova` = as 37; `alterada` = as 31; `fonte_alteracao` não vazia exatamente nessas 68; toda a `nova` tem `asterisco`.
7. Distribuição das 272 por `(estado, vigencia_desde, esquema, valor)` = tabela 5.2 (153, 36, 54, 3, 9, 2, 6, 1, 2, 2, 3, 1); `estado_literal` só com os literais da tabela 5.2 (e "" nas VG e nos eliminados); "Ativa (a partir do relato de 2027" só na DTAS-007.
8. Tipos (PLANO T2.2): DOREC-004 `aviso` em 2027/001 e `erro` em 2027/003 e 2027/014; DOREC-006 `erro` em 001, 003 e 014; DOREC-001 `aviso` em 001, 003 e 014; BA-008 `aviso` em 001 e 002, `erro` em 003, e `aplica(…, 2027, "014")` falso; BLC-002 `aviso` em 001, `erro` em 003; DODES-037 `aplica(r, 2027, "001") == (False, "Desativada a partir de 2027/001")`; BA-009 `erro` e aplicável em 2027/001; BA-024 aplicável só em 014 e `erro` em 2027/014; DTAS-007 aplicável e `erro` em 2027/001.
9. Níveis: totais da 5.3; `nivel_secundario` EXT em BA-009, 010, 015 e P em DODES-011, e em mais nenhuma; `cruza_com` dos 9 `X-ficheiro` = 5.3.
10. Aplicabilidade = 5.5.
11. Períodos: os 13 códigos da 5.4 com os conjuntos exatos; os outros `None`.
12. Implementação: `nivel_1` = {VG-009, 018, 019, 020}; `nivel_2` = {VG-000, 021, 022}; os outros `nao`; nenhum `nivel_3`; todos os `nao` com `cat.motivo_nao_verificada(r)`; os motivos copiados da 5.8 nos códigos indicados.
13. `tabela_fonte` = o dicionário dos 28 códigos da 5.7.
14. Descrições: todas `descricao_transcrita` e não vazias; sem U+F0B7, sem carateres de U+E000 a U+F8FF nem de U+1D400 a U+1D7FF, sem espaços duplos nem nas pontas; os textos da secção 6, ponto 5.
15. Ficheiro em UTF-8 sem BOM e sem `\r\n`.

**Relatório de entrega da parte A:** os dois ficheiros com o SHA-256; a saída do comando da secção 4, ponto 1; o relatório de concordância de A2; os casos de normalização (notas de rodapé retiradas, continuações juntas, símbolos trocados); os códigos com motivo copiado cujo texto de 2026 difere do de 2017 (5.8); o manifesto antes e depois; as decisões I-E4-n; o que ficou por conferir (secção 6, ponto 4).

## 8. Parte B — tarefas (depois da paragem da E6a, com indicação do gestor)

| # | O que fazer | Verificação |
|---|---|---|
| B1 | `Move-Item` de `app\normas\rascunho_nt2026\regras.yaml` para `app\normas\nt2026\regras.yaml`; apagar a pasta de rascunho (vazia); atualizar a última frase do cabeçalho do YAML (a única mudança de bytes; recalcula-se o SHA-256) | A pasta de rascunho não existe; o YAML difere do da parte A só no cabeçalho |
| B2 | `perfis.py`: NT2026 com `catalogo="regras.yaml"`; comentário do campo sem "NT2026 até E4" | `test_xsd_trabalho.py::test_i_…` passa sem mudar (a guarda do E-074 aceita agora o ficheiro) |
| B3 | `catalogo.py`: `Regra` ganha `asterisco: bool = False`, `nova_ou_alterada: str \| None = None`, `fonte_alteracao: str \| None = None`; o carregador valida (`asterisco` booleano; `nova_ou_alterada` em `("nova", "alterada")`; `fonte_alteracao` texto não vazio se e só se há `nova_ou_alterada`); docstrings sem "NT2026 até E4"; `motor.py` l. 207 idem (E4-T4) | Casos novos na parametrização de recusas (no teste NT2026: um por regra de validação nova); o catálogo NT2017 carrega igual (o seu SHA-256 não muda) |
| B4 | `/catalogo`: coluna "2026" com `*`, "nova" ou "alterada" e a fonte, mostrada só quando o catálogo do perfil tem algum registo com esses campos (E4-T5). O texto "O catálogo deste perfil ainda não existe (etapa E4)" mantém-se para um perfil sem catálogo | `TestClient`: `/catalogo?perfil=NT2026` lista 298 ("298 regras (de 298)"), filtros por ficheiro (DTAS 7), por nível (`INF` 3) e por implementação (`nivel_3` 0); `/catalogo` (NT2017) continua com 261 e sem a coluna |
| B5 | Testes que mudam (só estes): `test_catalogo_nt2026.py` (`CAMINHO` pelo perfil; `carregar_catalogo(NT2026)` com 298 e o SHA-256 do ficheiro; testes 6 e B3 lidos do `Regra`); `test_catalogo_nt2017.py` l. 267–269 sai (a afirmação contrária passa ao teste NT2026); `test_motor.py` l. 226–234 (`avaliar` no NT2026 devolve resultados: as D `nao_verificada` com o motivo E4-T6, as VG de nível 1 e 2 pelo nível; o DTAS sintético de 2027 fica com o estado que a E4-P1 decidir); `test_web.py` l. 358–366 (idem, e o cartão "Regras de conteúdo (nível 3)" com "Catálogo NT2026") e l. 407–414 (o perfil sem catálogo testa-se com um perfil injetado por `monkeypatch`; o filtro inválido mantém-se); `test_validacao_xsd.py` l. 306 (aceita o estado que a E4-P1 decidir, além de `RECEBIDO`) | `pytest` completo: só estes mudam; os testes da E6a (`test_correcao_*.py`, `test_web_formulario.py`) passam sem mudar, em especial `test_web_formulario.py::test_corrigir_no_formulario_nao_aparece_num_ba_num_dtas_de_2027_nem_em_corrigido` e `test_correcao_gravacao.py` l. 480; com `tests/fixtures_reais/`, nenhum salto |
| B6 | `docs/DECISOES.md`: E4-T1 a E4-T7 e as I-E4 da parte A, "assumida, à espera de aprovação" | — |

**Estado dos ficheiros de 2027 depois da parte B (E4-P1).** Com o catálogo ligado e nenhuma regra de nível 3 implementada no NT2026, um ficheiro de 2027 que passe nos níveis 1 e 2 deixa de ficar `RECEBIDO` e passa a `VALIDO`, com o número de regras não verificadas à vista (F2-T4, F2-T5). Um ficheiro "à moda de 2017" com `Ano` 2027 passa no XSD de 2026 (CLAUDE.md, "Armadilhas") e ficaria `VALIDO` até as sete regras dos campos novos (BA-026, 027, DOREC-025, 026, DODES-038, 039, DTAS-007; L2 7) estarem implementadas. **PRESSUPOSTO até resposta: (b)** abaixo, porque nenhum ficheiro de 2027 chega à aplicação antes da E5 e de fevereiro de 2027, e a E4 (T2.6, lote 1) vem antes. Alternativas: (a) a parte B espera pelas primeiras regras do NT2026 (T2.6, lote 1, com plano próprio) e a revisão da pessoa faz-se sobre o YAML até lá; (c) a parte B liga o catálogo e acrescenta a regra "sem nenhuma regra de nível 3 implementada para o tipo, o ficheiro fica `RECEBIDO` com o texto da Fase 1" (mais código em `app/validacao/niveis.py`, fora da lista da 3.2: só com correção deste plano).

## 9. O que o validador verifica

**Parte A** (só com os comandos da secção 4, ponto 1, enquanto a E6a não parar):

1. Os dois ficheiros da 3.1 existem e são os únicos que a entrega declara; o manifesto (secção 4, ponto 5) recalculado é igual ao da entrega; não existe `app/normas/nt2026/regras.yaml`.
2. O comando da secção 4, ponto 1, passa.
3. **Extração própria do validador** (script seu, biblioteca padrão, `python -I`, fora do projeto; não usa o do criador): os 295 códigos, os 49 `*`, a página, o estado e o tipo de cada código batem com o YAML.
4. **20 descrições escolhidas pelo validador** (PLANO T2.2), comparadas com a sua extração: pelo menos uma de cada tipo de ficheiro e das VG, e obrigatoriamente BA-006, BA-007, DODES-003 (passam de página), BA-024 (marcadores), VG-018 e DTAS-007 (lapsos).
5. Classificação: 20 registos à escolha comparados com a L2 Anexo A (nível, aplicabilidade, tipo, estado), a L1 2.9 (nova, alterada) e o catálogo NT2017 (VG, motivos copiados, `tabela_fonte`).
6. Nenhum valor real: o YAML só tem texto da norma e das leituras (procura do NIF da EDIA e de valores com duas casas decimais que não estejam no texto da norma).
7. Diz no relatório o que não conferiu (secção 6, ponto 4).

**Parte B:** o `pytest` completo, com e sem `tests/fixtures_reais/` (com a pasta, nenhum salto); a lista dos testes que mudaram = B5; o YAML movido igual ao da parte A fora do cabeçalho; o catálogo NT2017 com o mesmo SHA-256; `/catalogo?perfil=NT2026` com 298 linhas; um DTAS sintético de 2027 com o estado da E4-P1 e "Catálogo NT2026" no relatório; o botão "Corrigir no formulário" não aparece num DTAS de 2027.

## 10. Condições de paragem (o criador para e relata ao gestor)

- **S1** A extração não dá 295 códigos, 49 `*`, as contagens por ficheiro e página da L2 2.2, ou a distribuição da L2 2.4: é erro num facto do PLANO 2.8 ou da L2, a relatar, não a corrigir.
- **S2** As duas reconstruções discordam numa descrição e a leitura da página não resolve; ou um texto fica ilegível.
- **S3** O carregador existente recusa um valor que este plano pede (por exemplo, um estado ou um esquema que não esteja nas listas de `catalogo.py`): não se mexe no `catalogo.py` na parte A.
- **S4** Uma classificação que este plano não fixa e a fonte não resolve (por exemplo, um nível da L2 que não caiba na 5.3).
- **S5** A cláusula de período do texto de 2026 de um dos 13 códigos da 5.4 difere da do NT2017, ou outro código de 2026 tem uma cláusula de período que a 5.4 não lista.
- **S6** O PDF não se consegue extrair com a biblioteca padrão. Não se transcreve à mão a partir dos resumos da L2.
- **S7** Para cumprir a parte A seria preciso criar ou alterar um ficheiro fora da 3.1.
- **S-B1** (parte B) Muda um teste ou um ficheiro fora da 3.2, ou falha um teste da E6a.

## 11. Calendário

Dias de semana, sem feriados (D-57, P-37: os dias que o criador e o validador não trabalhem empurram as datas). Estimativas do planeador, sem medição. **A E6a tem prioridade em tudo:** se o validador for o mesmo, verifica primeiro a E6a (`F4a_lotes2e3_plano.md` 3: lote 2a quinta 03/12; lote 2 segunda 07/12 a terça 08/12; lote 3 sexta 11/12 a segunda 14/12).

| Passo | Quem | Data-alvo |
|---|---|---|
| Plano (este) | planeador | terça 01/12 |
| A0 a A6, entrega da parte A | criador A | quarta 02/12 a quinta 03/12 (entrega quinta 03/12) |
| Verificação da parte A | validador | sexta 04/12 (dia sem verificação da E6a) |
| Correções | criador A | segunda 07/12 |
| Nova verificação | validador | quarta 09/12 (depois da verificação do lote 2 da E6a) |
| **Parte A fechada** | — | **quarta 09/12** (sem paragem própria: o gestor di-lo à pessoa na paragem da E6a, a propósito da P-49) |
| Paragem da E6a | gestor | terça 15/12 |
| Parte B (B1 a B6) e verificação | criador, validador | 3 dias de semana, só com indicação do gestor (E4-P2). Se for logo a seguir à paragem: quarta 16/12 a sexta 18/12, atrasando a E7a esses 3 dias se a pessoa a mandar arrancar |

A paragem de E4 (catálogo revisto pela pessoa; regras do NT2026) não é desta tarefa: vem no fim da E4 (PLANO 5.1).

## 12. Decisões técnicas deste plano (registam-se no `docs/DECISOES.md` na parte B, B6)

| # | Decisão | Porquê |
|---|---|---|
| E4-T1 | Na parte A o catálogo fica em `app/normas/rascunho_nt2026/regras.yaml`; a parte B move-o para `app/normas/nt2026/regras.yaml` | A guarda do E-074 (`test_xsd_trabalho.py` l. 223–226) faz falhar o `pytest` completo se o ficheiro estiver na pasta do perfil sem `perfil.catalogo`; e `perfil.catalogo` não se pode mudar em paralelo (secção 2) |
| E4-T2 | Na parte A o teste lê `asterisco`, `nova_ou_alterada` e `fonte_alteracao` com `yaml.safe_load`; na parte B passam para o `Regra` | O carregador aceita as chaves mas não as guarda; mudá-lo é código partilhado |
| E4-T3 | As decisões do criador da parte A não se escrevem no `docs/DECISOES.md` até à parte B | O criador da E6a escreve nesse ficheiro agora |
| E4-T4 | `Regra` com os três campos, validados (B3) | MEGA_PROMPT §8.2 ("nova ou alterada em 2026"); D-15 ("regista a marca `*` como está no documento e, num campo à parte, se a regra é nova ou alterada, com a fonte") |
| E4-T5 | A página `/catalogo` mostra a coluna "2026" só quando o catálogo do perfil tem esses campos | A revisão do catálogo NT2026 pela pessoa (critério da Fase 2) precisa de os ver; o NT2017 não os tem |
| E4-T6 | Motivo das regras `D` do NT2026 ainda não implementadas: "Ainda não implementada no perfil NT2026 (etapa E4)" | O motivo por omissão do `lote: 2` fala do lote 2 do NT2017 e seria falso aqui |
| E4-T7 | Na parte A só correm os testes da tarefa e os três que a pasta de rascunho podia afetar, com `-p no:cacheprovider`; nada incompleto entra no projeto (secção 4) | Dois criadores no mesmo repositório |

## 13. Para integrar no `DUVIDAS.md` e no `PLANO.md` (números provisórios)

Este plano não edita o `DUVIDAS.md` nem o `PLANO.md` (outro planeador está a editá-los). O que se segue é para quem os integrar.

### 13.0 Correspondência com os números definitivos (integrado em 2026-12-01)

O texto das secções 1 a 14 mantém os números provisórios. Nos relatos, nos planos de correção e no `docs/DECISOES.md`, cita-se o número definitivo.

| Provisório | Definitivo | Onde |
|---|---|---|
| E4-D1 | D-73 | `DUVIDAS.md`, secção N (assumida → A-46) |
| E4-D2 | D-74 | idem (assumida → A-47) |
| E4-D3 | D-75 | idem (assumida → A-49; remete para a D-15, que continua aberta → P-25) |
| E4-D4 | D-76 | idem (aberta → P-50) |
| E4-P1 | P-50 | `DUVIDAS.md`, perguntas, no fim da tabela (por número; não urgente); pressuposto (b) |
| E4-P2 | P-51 | idem; pressuposto: só com indicação do gestor, sem ela depois da E7a. Vai também à pessoa (a escolha mexe na data da E7a) |
| E4-A1 a E4-A9 | A-46 a A-54 (pela mesma ordem: E4-A1 = A-46, E4-A2 = A-47, E4-A3 = A-48, E4-A4 = A-49, E4-A5 = A-50, E4-A6 = A-51, E4-A7 = A-52, E4-A8 = A-53, E4-A9 = A-54) | `DUVIDAS.md`, pressupostos para aceitação |
| C-E4-1 | aplicada | `PLANO.md` 5.1, linha E4 (a parte A "feita pelo criador em 2026-12-01 e em verificação"; a parte B com a P-51 e a P-50) |
| C-E4-2 | aplicada | `PLANO.md` Fase 2 (plano de tarefa, depois do critério) e T2.2 |
| C-E4-3 | aplicada | `PLANO.md` T2.7 |
| C-E4-4 | já estava aplicada (sem mudança) | `DUVIDAS.md` P-49 ("Resposta (2026-12-01…)") e Resumo; a P-49 ganhou só a remissão para este plano e o A-45 não muda |
| E4-T1 a E4-T7 | sem mudança | `docs/DECISOES.md`, na parte B (B6) |
| I-E4-1 a I-E4-9 (do criador da parte A) | sem mudança | `docs/DECISOES.md`, na parte B (B6), pelo criador |
| 13.5 (para o `CLAUDE.md`) | sem mudança | fica neste plano; o gestor leva-a ao `CLAUDE.md` |

### 13.1 Dúvidas novas

- **E4-D1 — Nível das VG no catálogo NT2026.** A L2 A.1 classifica VG-001, 006, 007, 008, 013, 014 como `INF`, VG-004, 010, 011, 012 como `CAL`, VG-016 e 020 como `ENVIO`, VG-009, 015, 019 como `NOM` e VG-017 como `P`; o catálogo NT2017 (aprovado para avançar, não revisto) tem `EXT`, `PROC`, `D` e `XSD`. Interpretações: (a) as mesmas do NT2017 (o texto das VG quase não muda de 2017 para 2026); (b) as da L2. Não muda nenhum resultado (nenhuma VG nova fica implementada). Pressuposto E4-A1.
- **E4-D2 — Como guardar os três códigos eliminados.** Interpretações: (a) registo com estado `eliminada` e a frase da nota como descrição; (b) registo com a descrição de 2017; (c) sem registo (295). Pressuposto E4-A2 (a); a (c) faria um relatório do S3CP com esses códigos aparecer como "regra desconhecida" (L2 7).
- **E4-D3 — O que conta como "alterada em 2026".** Interpretações: (a) as nomeadas uma a uma na Tabela 7, as marcadas com `*` e a BLC-002 (nota 9) (31); (b) só as `*` que já existiam (12) e as de redação alterada da Tabela 7 (DTAS-001 a 004) (16); (c) também "a maior parte" das DOREC e DODES (7.19, 7.20), que a Tabela 7 não nomeia. Pressuposto E4-A4 (a).
- **E4-D4 — Estado de um ficheiro de 2027 com o catálogo ligado e sem regras do NT2026 implementadas** (secção 8, fim). Pergunta E4-P1.

### 13.2 Perguntas

- **E4-P1 (gestor ou pessoa; técnica, não contabilística):** na parte B, (a) espera-se pelas primeiras regras do NT2026; (b) liga-se já o catálogo e um ficheiro de 2027 que passe nos níveis 1 e 2 fica `VALIDO` com o número de regras não verificadas à vista; (c) liga-se e acrescenta-se uma regra para ficar `RECEBIDO` enquanto não houver regra de nível 3 implementada para o tipo? PRESSUPOSTO: (b). Bloqueia: a parte B.
- **E4-P2 (gestor):** quando corre a parte B face à E7a (logo a seguir à paragem da E6a, atrasando a E7a 3 dias de semana, ou depois da E7a)? Ambas mexem no código partilhado (a E7a no motor e nos testes do motor), por isso não correm a par. PRESSUPOSTO: só com indicação do gestor; sem ela, depois da E7a.

### 13.3 Pressupostos para aceitação

| # | Pressuposto | Porquê |
|---|---|---|
| E4-A1 | VG do NT2026 com nível, implementação, tipo, tabela e motivo do registo NT2017 do mesmo código (menos a VG-002, `nao`) | E4-D1; consistência entre perfis |
| E4-A2 | Eliminados: estado `eliminada`, descrição = frase da nota, tipo `NA`, "não aplicável" | E4-D2 |
| E4-A3 | As 6 regras "ativas desde outubro de 2026" e a BA-024 com tipo `datado` (aviso em 2026, erro em 2027) em vez de `fixo` `erro` | Guarda o que o documento diz; no perfil NT2026 o resultado é o mesmo |
| E4-A4 | "Alterada" = as 31 da secção 5.9 | E4-D3 |
| E4-A5 | `aplicabilidade: AP` nas 4 regras "todas as entidades pertencentes às administrações públicas" | L2 2.6; PLANO T2.2 ("AC, AP") |
| E4-A6 | `pagina` = página do PDF (impressa = PDF − 2) | L2, convenção; L2 2.2 |
| E4-A7 | `periodos` dos 13 códigos da 5.4 iguais aos do NT2017 | Mesmas cláusulas de período nos textos de 2026 (a conferir, S5); DOREC-005 pela D-16 |
| E4-A8 | `tabela_fonte` só nos 28 códigos que a têm no NT2017; os novos ficam sem até serem implementados | O catálogo diz o quê (F2-T2); a tabela de cada regra nova fixa-se quando se implementa |
| E4-A9 | BA-009, BA-010 e BA-015: `D` com `nivel_secundario: EXT` (L2), quando no NT2017 a BA-009 é `EXT` | L2 2.7 (D+EXT) |

### 13.4 Correções ao `PLANO.md`

- **C-E4-1 (5.1, linha E4):** "a T2.2 só corre antes em paralelo com indicação da pessoa (P-49 (c))" passa a: a pessoa respondeu à P-49 em 2026-12-01 com a (c); a T2.2 adianta-se em duas partes (`docs/planos/E4_catalogo_nt2026_plano.md`): parte A de 02/12 a 09/12, em paralelo com a E6a; parte B depois da paragem da E6a, com indicação do gestor (E4-P2). A ordem da 5.1 para o resto da E4 (depois da E3) não muda por este plano.
- **C-E4-2 (6, T2.2):** o ficheiro só fica em `app/normas/nt2026/regras.yaml` na parte B; até lá, `app/normas/rascunho_nt2026/regras.yaml` (E4-T1). Os níveis "D+EXT" e "X-ficheiro" escrevem-se como no NT2017 (`D` com `nivel_secundario: EXT`; `X-ficheiro` com `cruza_com`), e as VG usam também `PROC` e `XSD` (E4-A1). A verificação ganha: 31 "alterada" (E4-A4); conjunto de códigos por página; o validador confere as 20 descrições contra a sua extração do PDF, porque a ferramenta de leitura de PDF não funciona neste PC (I-36).
- **C-E4-3 (6, T2.7):** a página lista 298 no NT2026 na parte B (B4), com a coluna "2026".
- **C-E4-4 (P-49):** a resposta de 2026-12-01, opção (c), à letra: "adiantar em paralelo o que não colide (ex.: catálogo NT2026), mantendo a prioridade NT2017" (citada pelo gestor ao planeador; a integrar com a data na P-49 e no Resumo do `DUVIDAS.md`).

### 13.5 Para o `CLAUDE.md` (pelo gestor)

Na secção "Estado": a parte A do catálogo NT2026 em curso, em paralelo com a E6a, num ficheiro de rascunho (`app/normas/rascunho_nt2026/regras.yaml`) que ainda não está ligado ao perfil; os ficheiros de 2027 continuam `RECEBIDO` até à parte B.

## 14. O que o planeador não conseguiu ler ou confirmar

- O PDF das regras de 2026 não abre na ferramenta de leitura (verificado hoje: falta o `pdftoppm`). As contagens da secção 1 e os textos da secção 6, ponto 5, vêm da extração que a leitura L2 deixou na área temporária (`…\scratchpad\L2\struct.txt`), lida hoje, e da L2; não de uma leitura nova do PDF.
- Não se confirmou visualmente nada do PDF (células em branco, `*`, imagem da BA-006): fica para a pessoa (secção 6, ponto 4).
- Não se confirmou que os níveis 1 e 2 produzem para o NT2026 exatamente as mesmas VG que para o NT2017 (só pelo código, que não depende do perfil): a parte B confirma-o com teste (B5).
- Não se leram as `regras` das tabelas fonte do NT2026 para os códigos novos (DDORC-013, DFC-005, …): não são precisas para o catálogo (E4-A8).
