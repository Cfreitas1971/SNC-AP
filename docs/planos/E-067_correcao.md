# E-067 — Plano de correção: secção "Armadilhas já verificadas" do `CLAUDE.md` desatualizada

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo gestor (leitura do `CLAUDE.md` no fecho da Fase 1; apontado também pelos validadores). Gravidade indicada: menor.
> Executa: **criador** (`CLAUDE.md`, só as quatro substituições da secção 4). Verifica: validador (secção 5).
> Fora do âmbito: as secções "Estado" (do gestor) e "Comandos" (do criador, atualizada) e as "Restrições invioláveis" (não se mexem).
> Alterações a documentos do planeador (`docs/PLANO.md` 1.3, `docs/DUVIDAS.md` D-41): aplicadas nesta data (secção 6).

## 1. Confirmação

**Confirmado.** No `CLAUDE.md`, secção "Armadilhas já verificadas":

- **l. 93 (abertura):** "as marcadas "[exige validador]" confirmam-se na Fase 1" — fala no futuro de uma confirmação que já foi feita.
- **l. 95 (XSD de 2026):** "nestes dois tipos o XSD de 2026 deve falhar [exige validador]". Confirmado pelos testes T1.4 (l) e T1.8 (teste 6) (`docs/planos/F1_plano.md`, T1.4 e T1.8; `docs/PLANO.md` 1.3). O planeador executou-os nesta data, só para leitura (`-p no:cacheprovider`, sem bytecode), com `tests/fixtures_reais/2026_plana` presente: `test_l_teste_4_2_so_xsd`, `test_teste_4_2_pelo_validador_completo`, `test_criterio_99_reportes_recebidos_sem_erros`, `test_ba_ant_real_tem_erro_em_conta_local` e `test_espaco_a_esquerda_numa_rubrica_e_erro`: **5 passaram, nenhum saltado**. O teste 6 exige que só os 3 DPPI (todos os erros em `Nivel…`) e os 3 EC (todos os erros de `minInclusive` ou padrão em elementos `DecimalS3CPPositivo`) falhem (`tests/test_validacao_xsd.py` l. 279–314).
- **l. 97 (CPLC):** "por esclarecer (D-01 em `docs/DUVIDAS.md`)". A D-01 está **respondida** pela P-03 (`docs/DUVIDAS.md`, D-01 l. 32–35; P-03 l. 700–701): o CPLC de 2027 é `5034501892027000ACPLC.xml`, primeiro da fila; reenvio com o mesmo nome, como versão nova, quando há contas locais novas; a forma com mês e dia aceite com aviso. Ficou em aberto só o CPLC do ano N-1 (CPLC-005): D-26 → P-34, "assumida até resposta". A receção recusa as duas formas do mesmo ano ao mesmo tempo: pressuposto A-19 (não é resposta da pessoa). Testes que o cobrem: `tests/test_nomenclatura.py::test_cplc_com_mes_e_dia_so_da_aviso`, `tests/test_rececao.py::test_cplc_mesmo_nome_conteudo_novo_e_forma_com_data` e `::test_dois_nomes_do_mesmo_reporte_nao_criam_versoes`.

**O E-067 cita uma marca que o `CLAUDE.md` não tem:** "BA `_ant` com `ContaLocal` vazio". No `CLAUDE.md` não há essa armadilha nem essa marca (Grep `ContaLocal` no `CLAUDE.md`: 0). A marca estava no `docs/PLANO.md` 1.3 e na D-41 do `docs/DUVIDAS.md`, documentos do planeador: atualizados nesta data (secção 6). Não se acrescenta ao `CLAUDE.md` (não é armadilha que atravesse sessões: a receção ignora os `_ant`, A-02).

## 2. Causa

A secção foi escrita no fim da Fase 0, com as previsões a confirmar na Fase 1 e as dúvidas em aberto nessa data. Na Fase 1 os testes confirmaram as previsões e a pessoa respondeu à P-03, mas a revisão do `CLAUDE.md` no fecho da fase atualizou só "Estado" e "Comandos". O E-029 (`docs/planos/E-029_correcao.md` l. 34) já tinha relatado ao gestor a marca da l. 95, à espera da T1.8.

## 3. Procura de outras afirmações desatualizadas (fora de "Estado" e "Comandos")

Feita linha a linha no `CLAUDE.md` e por Grep `\b[PDA]-\d\d\b`, `exige validador`, `Fase \d`, `prazo`, `git`, `dados`:

| Linha | Afirmação | Resultado |
|---|---|---|
| 93, 95, 97 | Ver secção 1 | **Corrige-se** (alterações 1 a 3) |
| 98 | "O BA tem […] valores com espaços à esquerda, que o XSD aceita." | **Precisa-se** (alteração 4): a T1.8, teste 4, confirmou (marca [exige validador] do `PLANO.md` 1.3: "espaços nas pontas de tipos `xs:normalizedString`") que o espaço à esquerda **é erro** num campo de texto como a `Rubrica` do DTAS (`RubricaDTAS`, `xs:normalizedString` com enumeração; `app/normas/nt2017/xsd_trabalho/NT2017n1_01_TiposDadosRubricas.xsd` l. 605–607). Os espaços que o XSD aceita são os dos valores numéricos (`Debito`, `Credito` e IDs; `PLANO.md` 2.7, l. 234). Lida como está, a frase pode levar a generalizar |
| 9 | "Meta: entregar o reporte de janeiro de 2027 (prazo 15/02/2027)" | Fica. É o MEGA_PROMPT; o dia 15 é o do perfil NT2026, coerente com a resposta à P-18 (dia 20 só para dados até 2026). A prioridade a dezembro e janeiro (proposta 5.1 do `PLANO.md`) depende das P-29 a P-33, ainda não respondidas |
| 13 | Correções ao MEGA_PROMPT no `PLANO.md` secção 3; dúvidas em `DUVIDAS.md` | Fica: continua certo |
| 51–54 | Hierarquia, `tests/fixtures_reais/` fora do git, nomes em `dados/`, tipos de letra | Fica. Nada diz que `dados/` está fora do git: o A-21 (`dados/` entra no git) não contradiz nenhuma linha fora de "Estado" |
| 81–89 | Arquitetura (estrutura do MEGA_PROMPT §7.2, perfis, XSD de trabalho, níveis, catálogo, conversor, ciclo de vida, envio) | Fica. A estrutura de `app/` segue o §7.2; o `RECEBIDO` sem nível 3 (DT-04, assumida) cabe no ciclo descrito; as "(Fase 7) regras cruzadas" só mudam se a pessoa aprovar a antecipação (proposta 5.1), ainda em aberto |
| 96 | Periodicidades NT2026 e `M`/`T` | Fica: sem referência a dúvidas; coberta por `tests/test_nomenclatura.py` (l. 141–143) |
| 99, 100, 101, 102, 104, 105 | `_ant`/`.HTML`/relatórios, BLC `xs:string`, DTAS, webservice, relatórios do S3CP, contagem de regras | Ficam: factos da leitura das fontes, sem P/D/A nem estado a mudar |
| 103 | `xs:include` e P7 | Fica: coberta pela T1.4 (g); não tinha marca |
| — | P-18 (prazo ao dia 20) e P-35 (fim de semana) | Fora de "Estado" o `CLAUDE.md` não fala do dia 20 nem da prorrogação: nada a corrigir. Não se acrescenta linha (o pedido é corrigir o desatualizado, não acrescentar) |

## 4. Passos (criador)

Aplicar com `Edit`, texto exato. Não mexer em mais nenhuma linha.

**Alteração 1 — l. 93 (abertura da secção).**

Antes:

```
As que vêm do MEGA_PROMPT §4 foram testadas com `lxml` sobre os ficheiros reais; as marcadas "(Fase 0)" vêm da leitura das fontes (`docs/PLANO.md`) e as marcadas "[exige validador]" confirmam-se na Fase 1. Não as redescubras; transforma-as em testes.
```

Depois:

```
As que vêm do MEGA_PROMPT §4 foram testadas com `lxml` sobre os ficheiros reais; as marcadas "(Fase 0)" vêm da leitura das fontes (`docs/PLANO.md`); as marcadas "(Fase 1)" foram confirmadas pelos testes da Fase 1, que se citam. Não as redescubras; as que ainda não têm teste, transforma-as em testes.
```

**Alteração 2 — l. 95 (XSD de 2026), só a última frase.**

Antes:

```
Exceções (Fase 0): o DPPI real traz os quatro campos `Nivel…`, eliminados em 2026, e o EC real tem valores negativos que `DecimalS3CPPositivo` recusa; nestes dois tipos o XSD de 2026 deve falhar [exige validador].
```

Depois:

```
Exceções (Fase 0; confirmadas na Fase 1): o DPPI real traz os quatro campos `Nivel…`, eliminados em 2026, e o EC real tem valores negativos que `DecimalS3CPPositivo` recusa; com o `Ano` mudado para 2027, só os 3 DPPI e os 3 EC reais falham no XSD de 2026, e só por essas causas (`tests/test_xsd_trabalho.py::test_l_teste_4_2_so_xsd`; `tests/test_validacao_xsd.py::test_teste_4_2_pelo_validador_completo`).
```

**Alteração 3 — l. 97 (CPLC), a linha inteira.**

Antes:

```
- O CPLC real chama-se `5034501892026000ACPLC.xml` e o S3CP aceitou-o com esse nome em 20/02/2026 (relatório na subpasta `Report\`). Não coincide com a regra escrita na norma (`NIF+AAAA+MM+DD+CPLC`): por esclarecer (D-01 em `docs/DUVIDAS.md`).
```

Depois:

```
- O CPLC real chama-se `5034501892026000ACPLC.xml` e o S3CP aceitou-o com esse nome em 20/02/2026 (relatório na subpasta `Report\`), embora a regra escrita na norma seja `NIF+AAAA+MM+DD+CPLC`. Resposta da pessoa (P-03, que resolve a D-01): o CPLC de 2027 é `5034501892027000ACPLC.xml`, o primeiro da fila no arranque do ano; volta a enviar-se com o mesmo nome, como versão nova, sempre que houver contas locais novas; a forma com mês e dia é aceite com aviso. As duas formas do mesmo ano na `entrada` ao mesmo tempo → nenhuma é recebida até ficar só uma (pressuposto A-19). Em aberto: se no arranque do ano se envia também um CPLC do ano N-1 (CPLC-005; P-34, D-26). Testes (Fase 1): `tests/test_nomenclatura.py::test_cplc_com_mes_e_dia_so_da_aviso`, `tests/test_rececao.py::test_dois_nomes_do_mesmo_reporte_nao_criam_versoes`.
```

**Alteração 4 — l. 98 (BA), a linha inteira.**

Antes:

```
- O BA tem cerca de 4 MB numa só linha e valores com espaços à esquerda, que o XSD aceita.
```

Depois:

```
- O BA tem cerca de 4 MB numa só linha e valores numéricos com espaços à esquerda (`Debito`, `Credito`, IDs), que o XSD aceita. Num campo de texto, como a `Rubrica` do DTAS (`xs:normalizedString`), o espaço à esquerda é erro (Fase 1: `tests/test_validacao_xsd.py::test_espaco_a_esquerda_numa_rubrica_e_erro`).
```

Nenhuma destas linhas acrescenta valores dos ficheiros reais além dos que o `CLAUDE.md` e a resposta à P-03 já têm (nomes do CPLC e data do relatório): P-27 respeitada.

## 5. Verificação (Grep no `CLAUDE.md`)

| # | Padrão | Esperado |
|---|---|---|
| 1 | `exige validador` | 0 |
| 2 | `por esclarecer` | 0 |
| 3 | `confirmam-se na Fase 1` | 0 |
| 4 | `deve falhar` | 0 |
| 5 | `as marcadas "\(Fase 1\)" foram confirmadas` | 1 |
| 6 | `P-03, que resolve a D-01` | 1 |
| 7 | `P-34, D-26` | 1 |
| 8 | `pressuposto A-19` | 1 |
| 9 | `test_l_teste_4_2_so_xsd` e `test_teste_4_2_pelo_validador_completo` (dois Grep) | 1 linha cada, a mesma (l. 95) |
| 10 | `valores numéricos com espaços à esquerda` | 1 |
| 11 | `^## ` | 8 títulos, os mesmos de antes (nenhuma secção criada nem apagada) |
| 12 | `^[1-9]\. ` e `^1[01]\. ` (dois Grep) | 11 no total (as restrições invioláveis, sem alteração) |

E ainda:

- Cada teste citado existe: Grep `def (test_l_teste_4_2_so_xsd|test_teste_4_2_pelo_validador_completo|test_espaco_a_esquerda_numa_rubrica_e_erro|test_cplc_com_mes_e_dia_so_da_aviso|test_dois_nomes_do_mesmo_reporte_nao_criam_versoes)\b` em `tests/` → 5.
- As secções "Estado", "Restrições invioláveis" e "Comandos" ficam iguais byte a byte: antes de editar, o criador guarda uma cópia do `CLAUDE.md` no diretório temporário da sessão; depois, `Compare-Object` das linhas das duas versões mostra só as quatro linhas das alterações 1 a 4 (l. 93, 95, 97, 98), antes e depois.
- Sem código alterado: não é preciso correr o `pytest` por esta correção.

## 6. Alterações a documentos do planeador (aplicadas em 2026-11-29)

- `docs/PLANO.md` 1.3, parágrafo "Validação XSD com `lxml`": acrescentada a "Atualização (2026-11-29; E-067)", com as quatro marcas [exige validador] confirmadas e os testes que as confirmam. As marcas em 2.2 e 3.6 (C-09, C-10) ficam como registo da Fase 0 (como decidido no E-025 e no E-029).
- `docs/DUVIDAS.md`, D-41: a marca "[exige validador]" passa a "confirmado na Fase 1" com o teste (T1.8, teste 3). A D-41 continua aberta (→ P-16): a confirmação é só do facto do XSD.
