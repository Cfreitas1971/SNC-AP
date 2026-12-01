# E-048 — Plano de correção: mensagens que não dizem a verdade ou não estão em português

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote B, B5). Gravidade indicada: menor.
> Executa: **criador** (`app/validacao/xsd.py`, `app/validacao/nomenclatura.py`, `tests/test_validacao_xsd.py`, `tests/test_nomenclatura.py`). Verifica: validador.
> O criador está a mexer em `app/validacao/xsd.py` (E-032, função `esquema`); este plano só muda a função `traduzir` desse ficheiro e a função `validar_nomenclatura` de `nomenclatura.py`.

## 1. Confirmação

**Confirmado**, nos dois pontos. Ensaio do planeador em 2026-11-29 (`lxml` do `.venv`, no scratchpad, `-B -I`), mensagens exatas do `libxml2`:

| Caso | `type_name` | Mensagem do `libxml2` |
|---|---|---|
| `Ano` = `0000` (tipo com `minInclusive` 2015) | `SCHEMAV_CVC_MININCLUSIVE_VALID` | `Element 'Ano': [facet 'minInclusive'] The value '0000' is less than the minimum value allowed ('2015').` |
| `Debito` = `-1.00` (`DecimalS3CPPositivo`, `minInclusive` 0) | idem | `… The value '-1.00' is less than the minimum value allowed ('0').` |
| `Ano` = `2051` (`maxInclusive` 2050) | `SCHEMAV_CVC_MAXINCLUSIVE_VALID` | `… is greater than the maximum value allowed ('2050').` |
| XML mal formado | `XMLSyntaxError` | `Opening and ending tag mismatch: b line 1 and a, line 1, column 11 (<string>, line 1)` |

(a) `traduzir` responde sempre "… é inferior ao mínimo admitido (este campo não admite valores negativos)" ao `minInclusive`: falso para o `Ano` (mínimo 2015).
(b) `validar_nomenclatura`, N1: `mensagem = f"O ficheiro não é um XML bem formado ({erro_leitura})."`, com o texto inglês do `libxml2`, que já fica em `detalhe_tecnico`.

Nos XSD de trabalho há só dois `minInclusive` (0 em `DecimalS3CPPositivo`; 2015 no tipo do `Ano`) e um `maxInclusive` (2050), nos dois perfis (Grep em `app/normas/*/xsd_trabalho`). O `fractionDigits` é sempre 2: a tradução "(o formato exige 2)" está certa.

## 2. Causa

- (a) A tradução foi escrita a pensar só no caso dos valores monetários; o F1_plano T1.8 listava "valor negativo onde não é admitido (`minInclusive`)", sem lembrar o `Ano`. Erro do plano e do código.
- (b) O N1 junta o pormenor técnico à mensagem para a equipa, quando a `Ocorrencia` tem um campo próprio para ele.

Outros sítios com a mesma causa (texto técnico em inglês em mensagens para a equipa):

| Onde | Situação | Ação |
|---|---|---|
| `xsd.traduzir`, tipos não traduzidos: "Erro de estrutura: <texto do libxml2>" | É o que a T1.8 manda para os tipos sem tradução | Nenhuma (o teste 7 da T1.8 garante que nenhum caso conhecido lá cai) |
| `leitura._ler_entrada`, `erros` com `str(exc)` | Mensagem técnica numa exceção inesperada; não há outro sítio para a guardar (não há versão). Começa em português no caso da leitura do ficheiro ("Não foi possível ler o ficheiro: …") e nas mensagens de `arquivar` | Nenhuma neste erro (observação para o gestor) |

## 3. Passos

**Passo 1 — `app/validacao/xsd.py`, `traduzir`.**

- Função auxiliar `_limite(texto)`: `re.search(r"value allowed \('([^']*)'\)", texto)` → o valor ou `None`.
- `SCHEMAV_CVC_MININCLUSIVE_VALID`: com `minimo = _limite(texto)`; se `minimo` for um número igual a zero (`Decimal(minimo) == 0`, com o `InvalidOperation` tratado como "não é zero"), "… é inferior ao mínimo admitido (este campo não admite valores negativos)."; senão, se houver `minimo`, "… é inferior ao mínimo admitido (<minimo>)."; sem `minimo`, "… é inferior ao mínimo admitido."
- `SCHEMAV_CVC_MAXINCLUSIVE_VALID`: "… é superior ao máximo admitido (<maximo>)." quando houver, senão como hoje.

**Passo 2 — `app/validacao/nomenclatura.py`, `validar_nomenclatura`, N1.** Mensagem sem o texto do `libxml2`: com `m = re.search(r"line (\d+), column (\d+)", erro_leitura or "")`, "O ficheiro não é um XML bem formado (erro de sintaxe na linha <l>, coluna <c>)." e `linha=int(l)` na `Ocorrencia`; sem correspondência, "O ficheiro não é um XML bem formado." O `detalhe_tecnico` continua a guardar o texto completo. A assinatura não muda.

**Passo 3 — testes.**

`tests/test_validacao_xsd.py`:

1. `test_minimo_diferente_de_zero_diz_o_minimo`: `validar_xsd` direto no BA sintético com `Cabecalho/Ano` = `0000` (NT2017): a mensagem contém `2015` e não contém "negativos". Antes do passo 1 falha.
2. `test_minimo_zero_diz_negativos`: o caso "valor negativo" de `CASOS` já existe; acrescentar que a mensagem contém "negativos" (guarda contra regressão).
3. `test_maximo_diz_o_maximo`: `Ano` = `2051` → a mensagem contém `2050`.

`tests/test_nomenclatura.py`:

4. No teste do XML truncado (`VG-000`), acrescentar: a `mensagem` não contém o `detalhe_tecnico`; não contém nenhuma das palavras `tag`, `mismatch`, `line`, `column`, `Premature`, `expected` (sem distinguir maiúsculas); `detalhe_tecnico` não é vazio. Antes do passo 2 falha.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_validacao_xsd.py tests\test_nomenclatura.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`: T1.7, frase a seguir à tabela (mensagens em português; linha e coluna no N1; texto do `libxml2` só em `detalhe_tecnico`); T1.8, lista das traduções (`minInclusive` diz o mínimo quando não é 0).
