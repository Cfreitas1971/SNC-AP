# Plano de correção — E-130 (percurso das rotas GET e a página do formulário)

> Planeador, 2026-11-30. Executa: `criador` (teste) e planeador (documentos, já aplicado: secção 6). Verifica: `validador`.
> Origem: `docs/ERROS.md`, E-130 (criador, lote 1b da E6a, condição S1 do `docs/planos/F4a_plano.md`).
> Fontes: `tests/test_web.py` (`_entrada_de_teste`, `_ids`, `app_e_cliente`, `test_todas_as_rotas_get_tem_simulado_e_nada_externo`, l. 105–131); `app/web/correcao.py` (`abrir_formulario`, l. 306–313); `app/correcao/gravacao.py` (`_carregar`, l. 157–215); `app/core/modelos.py` (`Ficheiro`, l. 78–91); `tests/construtores.py` (`dtas`, l. 114); `tests/test_web_formulario.py` (`Ambiente`); `app/normas/nt2017/formularios.yaml` (l. 19–24); `docs/planos/F4a_plano.md` (5.7, 7.5 teste 25, 7.7, 7.9, 10, 11); `docs/planos/E-124_correcao.md` (2.4, 2.5, 7.4, 8). Tudo lido pelo planeador nesta data.
> Este ficheiro entra no git: não contém valores dos ficheiros reais (só se usam ficheiros sintéticos).

## 1. Confirmação

Reproduzido pelo planeador com o `.venv` do projeto, sem escrever caches no projeto (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`):

```
pytest tests/test_web.py::test_todas_as_rotas_get_tem_simulado_e_nada_externo
E  AssertionError: /ficheiros/1/formulario
E  assert 409 == 200
1 failed
```

O 409 é o que o plano manda: `_carregar` recusa com "O perfil NT2017 não tem formulário de correção para o ficheiro BA" (`gravacao.py` l. 167–168; F4a_plano 7.5 teste 25, 7.7 teste 31). O comportamento da rota está certo; o que falta é o teste saber que esta rota só serve certos ficheiros.

## 2. Causa

**Erro do plano (7.9).** O teste E-045 percorre todas as rotas GET da aplicação com um só valor para `{ficheiro_id}`, o id do BA, e exige 200. Até ao lote 1b todas as rotas GET com `{ficheiro_id}` serviam qualquer ficheiro; a rota `GET /ficheiros/{id}/formulario` (5.7) é a primeira que, por desenho, só dá 200 para alguns (DTAS do NT2017, num estado da validação, com versão SAP, sem erros de nível 1 ou 2, que se reproduz byte a byte). A 7.9 não previu que o teste de percurso a apanharia.

**Agravante que torna a primeira sugestão do criador insuficiente tal como está:** o `app_e_cliente` só tem dois ficheiros, o BA e um DTAS a que `_entrada_de_teste` mete um erro de XSD (`DTAS999`, registo 1). Esse DTAS também dá 409 no formulário ("tem erros de nomenclatura, de cabeçalho ou de esquema", `gravacao.py` l. 187–191). Confirmado no protótipo (secção 5): `GET /ficheiros/2/formulario` → 409. O teste precisa de um **DTAS válido**.

**A mesma causa noutros sítios.** Procurado em `tests/`: só este teste percorre `app.routes` (l. 112 e 129). Os lotes 2 e 3 (DDORC, DFC) usam a mesma rota, sem rota GET nova. Fica a regra para planos futuros (secção 6): um plano que crie uma rota GET que não sirva qualquer ficheiro diz que id ela recebe no percurso.

## 3. As duas saídas do criador

| Saída | Avaliação |
|---|---|
| (a) Um id por rota, para as rotas que só servem certos ficheiros | **Escolhida.** A página do formulário continua percorrida, com 200, "Envio: simulado" e sem `http(s)://`; qualquer outra rota GET, nova ou futura, continua a receber o id do BA e a ter de dar 200, e um parâmetro novo continua a dar `pytest.fail` |
| (b) Excluir a rota do percurso | Recusada: deixa a página do formulário fora da verificação genérica de "simulado" e de recursos externos, e uma lista de exclusões é o sítio onde uma rota futura se esconde sem ninguém reparar |

Também recusado: mudar o `_entrada_de_teste` (o DTAS com erro de XSD é usado por `test_relatorios` e `test_simulado_em_todas_as_paginas`, e `_ids` junta por tipo: um segundo DTAS na fixture mudaria qual id esses testes recebem).

## 4. Correção (criador): só `tests/test_web.py::test_todas_as_rotas_get_tem_simulado_e_nada_externo`

Nada muda em `app/`, na fixture `app_e_cliente`, em `_entrada_de_teste`, em `_ids` nem noutro teste.

1. **Um DTAS sintético válido, só neste teste.** Antes do `cliente.post("/ler-entrada")`, escrever `construtor.dtas("002")` em `app.state.config.pasta_entrada / "5034501892026002MDTAS.xml"` (constante nova no módulo, por exemplo `DTAS_VALIDO`; período 002 para não colidir com o DTAS 001 da fixture, `UniqueConstraint("tipo", "ano", "periodo", "periodicidade")` em `Ficheiro`).
2. **O id desse DTAS pela base, não por `_ids`** (que junta por tipo): `select(Ficheiro).where(Ficheiro.tipo == "DTAS", Ficheiro.periodo == "002")`, `.one()`; afirmar que o estado é `VALIDO` (se não for, o 200 do formulário deixa de ser o que se testa e o teste deve dizê-lo logo).
3. **Valores por rota.** Manter `valores = {"ficheiro_id": str(ids["BA"])}` como valor por omissão e acrescentar um dicionário explícito, com um comentário a citar o E-130 e o porquê:

   ```python
   # rotas que só servem certos ficheiros recebem o id de um que serve (E-130); as outras, o do BA
   valores_por_rota = {"/ficheiros/{ficheiro_id}/formulario": {"ficheiro_id": str(id_dtas_valido)}}
   ```

   No ciclo, para cada rota GET: guardar `rota.path` num conjunto `caminhos_get`; usar `{**valores, **valores_por_rota.get(rota.path, {})}` na substituição dos parâmetros (o `pytest.fail` de parâmetro sem valor fica igual, sobre este dicionário combinado). As quatro asserções sobre a resposta (200, `text/html`, "Envio: simulado", sem `https?://`) ficam **iguais** e valem para todas as rotas, incluindo a do formulário.
4. **O dicionário não pode apodrecer.** Depois do ciclo: `assert set(valores_por_rota) <= caminhos_get` (uma entrada para uma rota que deixou de existir falha; implica também que a rota do formulário foi percorrida). O `assert percorridas >= 2` passa a `>= 4` (`/`, `/ficheiros/{ficheiro_id}`, `/catalogo`, `/ficheiros/{ficheiro_id}/formulario`: as quatro rotas GET de hoje, confirmadas no protótipo).
5. A docstring ganha uma frase: "E-130: uma rota que só serve certos ficheiros recebe, numa lista explícita, o id de um que serve; as outras recebem o id do BA."
6. Sem marca `p40` (secção 7).

## 5. Protótipo do planeador (2026-11-30, scratchpad, fora do projeto, só ficheiros sintéticos)

Com `config_temporaria` numa pasta temporária, a entrada da fixture mais o DTAS válido do ponto 4.1, e o ciclo do ponto 4.3:

| Rota | Caminho pedido | Estado | "Envio: simulado" | `http(s)://` |
|---|---|---|---|---|
| `/` | `/` | 200 | sim | não |
| `/ficheiros/{ficheiro_id}` | `/ficheiros/1` (BA) | 200 | sim | não |
| `/catalogo` | `/catalogo` | 200 | sim | não |
| `/ficheiros/{ficheiro_id}/formulario` | `/ficheiros/3` (DTAS 002, `VALIDO`) | 200 | sim | não |

`set(valores_por_rota) <= caminhos_get` verdadeiro. O formulário do BA e do DTAS 001 com erro de XSD: 409 nos dois.

## 6. Documentos do planeador alterados (aplicado em 2026-11-30)

| Documento | O quê |
|---|---|
| `docs/planos/F4a_plano.md` | Cabeçalho: nota de correção do E-130. 7.9: linha nova para `tests/test_web.py::test_todas_as_rotas_get_tem_simulado_e_nada_externo` e a regra para rotas GET novas. 10.8: a página do formulário fica coberta pelo teste de percurso |

Não tocados: `MEGA_PROMPT.md`, `CLAUDE.md`, `docs/ERROS.md`, `docs/DECISOES.md`, `docs/PLANO.md`, `docs/DUVIDAS.md`, `docs/planos/E-124_correcao.md`, `app/`, `tests/`, `scripts/`, `pytest.ini`. Nenhuma dúvida nem pergunta nova: não há matéria contabilística nem leitura da norma.

## 7. Interação com o `docs/planos/E-124_correcao.md`

- **Marca `p40`: não leva.** O teste não afirma valores, campos nem colunas, só o estado, o tipo de conteúdo, "simulado" e a ausência de `http(s)://`. Confirmado no protótipo: com o `formularios.yaml` do perfil e nas três variantes da E-124 2.1 (sem `formula` em [E], em [H], nas duas; carregadas com `carregar_formularios_de_bytes`), a página do formulário do DTAS válido dá 200, com "Envio: simulado" e sem `http(s)://` (140, 160, 160 e 180 campos `v:`). Pela regra da E-124 2.4 ("marcado se e só se falha com alguma das três variantes"), fica sem marca, e o `pytest -m "not p40"` da E-124 2.5.2 tem de o passar nas três variantes.
- **E-129 (recusa da forma não reproduzível).** O DTAS deste teste é o do construtor (forma A1), que a E-124 7.4 exige que se reproduza byte a byte (`test_sem_mudancas_a_arvore_fica_igual`, forma A1). Depois do E-124, se a reprodução da A1 falhasse, este teste falharia com 409 no formulário: é um sinal certo, não um conflito.
- **Ordem.** Indiferente; sugerida a do gestor: E-124 primeiro, depois E-130, e um só `pytest` completo no fim. O E-130 não mexe em nenhum ficheiro que o E-124 muda (`tests/test_web.py` não está na secção 8 do E-124).
- **Lista dos testes que mudam.** No ponto de entrega conjunto, a lista "testes existentes que mudaram" tem os da secção 8 do E-124 **mais** este (agora na 7.9 do F4a). Não é condição S1.

## 8. Verificação (validador)

1. `pytest` completo passa (com `tests/fixtures_reais/` presente, 0 saltados). O teste corre e passa; `-v` mostra-o uma vez.
2. **Leitura do teste:** a fixture, `_entrada_de_teste` e `_ids` sem mudanças; as quatro asserções sobre cada resposta iguais às de antes e sem condição por rota; `valores_por_rota` com uma só entrada, a do formulário; a verificação `set(valores_por_rota) <= caminhos_get`; `percorridas >= 4`; o id do DTAS obtido pelo período e com o estado `VALIDO` afirmado; sem marca `p40`.
3. **Mutações** (numa cópia fora do repositório, uma de cada vez; cada uma tem de fazer falhar este teste):
   1. tirar a entrada do formulário de `valores_por_rota` → falha com `409 == 200` em `/ficheiros/<id do BA>/formulario` (prova que a página é percorrida e que a exceção é precisa);
   2. acrescentar à aplicação uma rota GET nova `/ficheiros/{ficheiro_id}/teste` que devolve 409 → falha nessa rota (uma rota esquecida continua apanhada);
   3. acrescentar uma rota GET com um parâmetro novo (`/versoes/{versao_id}`) → `pytest.fail` "parâmetro sem valor de teste";
   4. pôr `https://exemplo.invalid` no texto de `formulario.html` → falha em `/ficheiros/<id do DTAS>/formulario`;
   5. fazer `formulario.html` deixar de mostrar "Envio: simulado" (por exemplo, a página sem o bloco do cabeçalho comum) → falha na mesma rota;
   6. retirar a rota `GET /ficheiros/{ficheiro_id}/formulario` da aplicação, deixando o teste igual → falha na verificação `set(valores_por_rota) <= caminhos_get`.
4. **P-40:** na verificação da E-124 2.5.2 (as três variantes do YAML, `pytest -m "not p40"`), este teste passa nas três.
5. **Isolamento:** o teste escreve só em `tmp_path` (pela `config_temporaria` da fixture); procura no diff por `carregar_config(`, `criar_app()`, `LOCALAPPDATA` e pelas pastas de trabalho do projeto, sem ocorrências novas.
