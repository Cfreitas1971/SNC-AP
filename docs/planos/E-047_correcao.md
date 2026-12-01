# E-047 — Plano de correção: `id_registo` dá o `ID_DetalheResumo` em vez do `ID_Registo`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote B, B3). Gravidade indicada: corrigir antes de fechar.
> Executa: **criador** (`app/validacao/xsd.py`, `tests/fixtures/sinteticos/5034501892026001MBA.xml`, `tests/test_validacao_xsd.py`, `docs/DECISOES.md`, I-12). Verifica: validador.
> O criador está a mexer em `app/validacao/xsd.py` (E-032, função `esquema`); este plano só muda a função `_id_registo`. Referências por função.

## 1. Confirmação

**Confirmado.**

- `_id_registo` (`app/validacao/xsd.py`) devolve o primeiro filho `ID_…` do antepassado mais próximo que o tenha, começando no próprio elemento. No BA, o `DetalheResumo` tem como filhos `ID_DetalheResumo` e depois `ID_Registo` (`NT2017n1_01_BA.xsd` de trabalho, l. 76–77; `NT2026n1_01_BA.XSD` de trabalho, l. 81–82). Um erro num valor de um `DetalheResumo` dá `ID_DetalheResumo=n`.
- Nos 10 BA mensais reais da pasta plana (verificação do planeador em 2026-11-29, só leitura, PowerShell sobre `tests/fixtures_reais/2026_plana/*MBA.xml`): em **todos** os registos, os `ID_DetalheResumo` seguem a mesma numeração, recomeçada em cada `Registo`; e, em todos os `DetalheResumo`, o `ID_Registo` é igual ao do `Registo` que o contém. O `ID_DetalheResumo` não identifica a linha: repete-se em todos os registos do ficheiro, que vem numa só linha (L6 2.1.3).
- O PLANO T1.8 pede "`ID_Registo` mais próximo" e o MEGA_PROMPT §8.2, n.º 2, "a linha e o ID do registo".
- O sintético BA numera `ID_DetalheResumo` de 1 a 8 no ficheiro todo, e os negativos da T1.8 mudam sempre o 1.º `DetalheResumo` do 1.º `Registo`, onde `ID_DetalheResumo` e `ID_Registo` valem os dois 1: o teste esperava `ID_DetalheResumo=1` e não podia distinguir.

## 2. Causa

- **Erro do plano.** A T1.8 do `docs/planos/F1_plano.md` traduziu "`ID_Registo` mais próximo" (PLANO) por "o primeiro filho `ID_…` do antepassado mais próximo que o tenha". O criador seguiu-a e registou o efeito na I-12.
- **Fixture.** O sintético BA não reproduz a numeração real do `ID_DetalheResumo` e esconde a diferença.

Outros sítios com a mesma causa (estruturas sem `Registo`, onde a regra de recurso continua a valer):

| Estrutura | O que a regra de recurso dá | Situação |
|---|---|---|
| `LstResumo/Resumo` (BA, AI, PI, DPPI) e resumos de DTAS, BLC, DR, DFC, DDORC, DOREC, DODES | `ID_Resumo…` do resumo | Identifica o resumo; certo |
| CPLC, `ContaCentral` e `ContaLocal` | `ID_ContaCentral` ou `ID_ContaLocal` | Únicos no CPLC real (verificado); certo |
| EC, `Contrato` e listas internas (`RegistoCPV`, `RegistoPagamento`, …) | `ID_Contrato` ou `ID_Registo…` da lista | **Não únicos** nos EC reais (D-04, P-05: `ID_Contrato` repetido). O `caminho` (com os índices de posição que o `libxml2` dá) é que localiza o elemento. Não se muda aqui: o EC não tem `Registo` e o MEGA_PROMPT não diz que ID usar; volta-se a ver com a resposta à P-05 (Fase 2) |

Em todos os XSD de trabalho, o `ID_Registo` está sempre num elemento `Registo` (e, no BA, também na cópia dentro do `DetalheResumo`) (Grep `name="ID_Registo"` nos dois perfis).

## 3. Passos

**Passo 1 — `app/validacao/xsd.py`, `_id_registo`.** Nova regra, pela ordem:

1. A partir do elemento de `entrada.path`, incluindo-o, subir até ao primeiro elemento cuja etiqueta seja `Registo`. Se o encontrar: devolver `ID_Registo=<texto>` do seu filho `ID_Registo` (sem espaços, como hoje, até 60 carateres); se esse `Registo` não tiver `ID_Registo`, devolver `None` (a falta do `ID_Registo` é ela própria um erro de XSD, reportado à parte).
2. Se não houver `Registo` no caminho até à raiz: a regra atual (primeiro filho `ID_…` do antepassado mais próximo que o tenha, começando no próprio elemento).

Atualizar a docstring da função e a do módulo ("o `ID_Registo` do registo; fora de um `Registo`, o `ID_…` do elemento mais próximo"). Nada mais muda em `validar_xsd`.

**Passo 2 — `tests/fixtures/sinteticos/5034501892026001MBA.xml`.** No 2.º `Registo`, os quatro `ID_DetalheResumo` passam de 5, 6, 7, 8 a 1, 2, 3, 4 (a mesma numeração do 1.º `Registo`, como nos BA reais). Nada mais muda no ficheiro (os valores são os sintéticos de sempre: regra 5 do `F1_plano.md`).

**Passo 3 — `tests/test_validacao_xsd.py`.**

1. Em `CASOS`, os três casos "letra num valor", "três casas decimais" e "valor negativo" passam a esperar `"ID_Registo=1"`.
2. Caso novo em `CASOS`, "valor no 2.º registo": mutação `raiz.findall("Registos/Registo")[1].findall("DetalheResumo")[2].find("Debito").text = "1.0A"`; elemento `"Debito"`; esperado `"ID_Registo=2"`. Antes do passo 1 dá `ID_DetalheResumo=3` (com o sintético do passo 2) e falha. O caso entra também no teste 7 (tradução), que percorre `CASOS`.
3. Teste novo `test_sintetico_ba_numera_detalhe_por_registo()`: no sintético BA, a lista de textos de `DetalheResumo/ID_DetalheResumo` de cada `Registo` é a mesma em todos os registos, e cada `DetalheResumo/ID_Registo` é igual ao `ID_Registo` do seu `Registo`.
4. Teste novo `test_ba_reais_numeram_detalhe_como_o_sintetico(pasta_plana)` (saltado sem a pasta): para cada `*MBA.xml` da pasta plana, a lista de `ID_DetalheResumo` de cada `Registo` é igual à lista de cada `Registo` do sintético (lida do sintético, não escrita no teste), e cada `DetalheResumo/ID_Registo` é igual ao do seu `Registo`. Assim o sintético fica preso à forma do real sem copiar valores reais.

Os casos `"ID_Resumo=1"` (LstResumo com 5) e `"ID_ContaCentral=1"` (CPLC) não mudam: provam a regra de recurso.

**Passo 4 — `docs/DECISOES.md`, I-12.** Substituir o texto por: "O `id_registo` de uma ocorrência de XSD é o `ID_Registo` do `Registo` mais próximo, incluindo o próprio elemento (num `DetalheResumo` do BA, o do `Registo` que o contém); fora de um `Registo`, o primeiro filho `ID_…` do antepassado mais próximo que o tenha. | E-047: o `ID_DetalheResumo` repete-se em todos os registos do BA real e não identifica a linha; o PLANO T1.8 e o MEGA_PROMPT §8.2 pedem o ID do registo. Nos EC, sem `Registo`, os IDs não são únicos (D-04): localiza-se pelo `caminho`."

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_validacao_xsd.py tests\test_web.py tests\test_rececao.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa, sem saltados no PC com `tests/fixtures_reais/`. O validador confirma que o caso "valor no 2.º registo" falha com o passo 1 desfeito, e repete o seu ensaio num BA real com um valor errado num `DetalheResumo` de um registo que não seja o primeiro: a ocorrência traz o `ID_Registo` desse registo.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md` T1.8: regra do `id_registo` reescrita (o `ID_Registo` do `Registo` mais próximo; recurso fora de `Registo`); descrição do sintético BA (numeração por registo); teste 2 com o `ID_Registo` desse `Registo` e um caso no 2.º `Registo`. O `docs/PLANO.md` T1.8 já dizia "`ID_Registo` mais próximo": não muda.
