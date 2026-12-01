# E-075 — Plano de correção: regras de um nível que não correu não podem dar "passou" (nem "erro" emprestado)

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo criador (Fase 2, lote 1). O criador resolveu-o sem plano, com a I-27 em `docs/DECISOES.md`, e este plano confirma ou corrige essa decisão.
> Executa: `criador` (código e testes). As alterações de documento já foram aplicadas pelo planeador em `docs/planos/F2_plano.md`: cabeçalho, 4.2 (F2-T11), 5.1, 5.4, 5.7, 6.4 (teste 7b), 6.6, 6.8, 10 e 12. Verifica: `validador`.

## 1. Confirmação

**Confirmado, e o erro é mais largo do que o registo diz.** O planeador correu num script só de leitura, no scratchpad e fora do projeto, o `validar` completo sobre sintéticos dos construtores (`tests/construtores.py`), com o código de 2026-11-29, que já inclui a I-27:

| Sintético (DTAS) | Ocorrências | VG-000 | VG-009 | VG-019 | VG-020 | VG-021 e VG-022 |
|---|---|---|---|---|---|---|
| `Periodo` vazio | VG-000 (nível 1) | erro | passou | **passou** (não correu) | passou | **erro** (emprestado da VG-000 do nível 1) |
| `Periodicidade` vazia | VG-000 (nível 1) | erro | **passou** (não correu) | **passou** (não correu) | passou | **erro** |
| `Entidade` vazia | VG-000 (nível 1) | erro | passou | passou | **passou** (a `Entidade` não se comparou) | **erro** |
| `Periodicidade` `S` (nome `M`) | APP-NOM-01, APP-NOM-02 | não verificada | **passou** (não correu) | **passou** (não correu) | passou | não verificada |
| periodicidade `T` | VG-009 | não verificada | erro | passou (correu) | passou | não verificada |

Os resultados a negrito estão errados.

## 2. Causa

A linha 7 da tabela do `F2_plano.md` 5.4 parte do princípio de que o nível 1 e o nível 2 correram por inteiro. Lida assim: "ocorrência com esse código → erro ou aviso, senão `passou`". Isso falha em três sítios:

1. **Regras de nível 2 com paragem no nível 1.** O XSD não corre. A I-27 resolveu este caso só para quando não há ocorrência, e o motor procura a ocorrência da VG-021 e da VG-022 pelo código VG-000 (`_VIA_VG_000` em `app/validacao/regras/motor.py` l. 38 e 85) sem olhar para o nível. Resultado: uma VG-000 do nível 1, que vem de um cabeçalho em falta ou incompleto (`app/validacao/nomenclatura.py` l. 73 e 84–91), passa a "erro" na VG-021 (classificações orçamentais) e na VG-022 (formato do valor). Nenhuma das duas foi verificada.
2. **Regras de nível 1 cuja verificação o próprio nível 1 não faz.** O `nomenclatura.py` salta verificações quando falta o dado de que dependem:
   - VG-009 precisa da `Periodicidade` e de que esta não seja `S` nem `D` (l. 145–159);
   - VG-019 precisa também do `Periodo` (l. 160–169);
   - a parte da `Entidade` na VG-020 precisa da `Entidade` (l. 97).

   O motor não tem maneira de o saber e dá `passou`.
3. **Falta um invariante no plano.** O `F2_plano.md` tinha a F2-T6 (exceção → `nao_verificada`) e a linha 5 (nível 3 com paragem), mas não a regra geral: "`passou` só quando a verificação correu". Faltando a regra geral, cada caso ficou a ser resolvido um a um.

Por análise do `nomenclatura.py`, todas as verificações saltadas acontecem com um erro do nível 1. Por isso, com paragem no nível 2 ou sem paragem, as VG de nível 1 correram por inteiro e o `passou` delas está certo. Sem perfil (XML mal formado, `Ano` em falta ou ilegível), o motor não corre e não há resultados de regras: nada aparece como `passou`. Este caso está fora do erro.

## 3. Decisão

**A I-27 fica confirmada em parte, corrigida noutra e alargada.** Passa a ser a F2-T11 (`F2_plano.md` 4.2):

| Caso | I-27 | Plano | Porquê |
|---|---|---|---|
| VG-000, paragem no nível 1, com VG-000 do nível 1 | `erro` | **`erro` (confirmado)** | A VG-000 é "qualquer erro de estrutura" (RV p. 5, descrição literal no catálogo). Um cabeçalho em falta ou incompleto é um erro de estrutura verificado |
| VG-000, paragem no nível 1, sem VG-000 do nível 1 | `nao_verificada` | **`nao_verificada` (confirmado)**, "A validação parou no nível 1 (erros de estrutura)" | O XSD não correu |
| VG-021 e VG-022, paragem no nível 1, com VG-000 do nível 1 | `erro` | **`nao_verificada` (corrigido)** | O erro do cabeçalho não prova nada sobre as classificações orçamentais nem sobre os valores. Dar `erro` seria declarar falhada uma regra que não se verificou: um falso erro, que vai contra o critério 3 da Fase 2 e contra o "nada se diz verificado sem o ter sido" |
| VG-021 e VG-022, paragem no nível 1, sem VG-000 | `nao_verificada` | `nao_verificada` (confirmado) | — |
| VG-009, VG-019 e VG-020 quando o nível 1 não fez a verificação | `passou` | **`nao_verificada` (novo)**, com o motivo dado pelo nível 1 | MEGA_PROMPT §8.2: "nunca como 'passou'" |

**Generalização (invariante F2-T11):** `passou` e `passou_parcial` só se dão quando a verificação da regra correu sobre o ficheiro. Uma regra de um nível que não correu, ou cuja verificação o nível não fez, fica `nao_verificada` com o motivo. `erro` e `aviso` só se dão por uma ocorrência do próprio código vinda de um nível que correu. Vale também para o nível 4 da Fase 7.

**Fora deste erro (observação para o gestor, sem alteração).** Com o XSD a correr (paragem no nível 2), a VG-021 e a VG-022 continuam a herdar qualquer VG-000 do nível 2, mesmo quando o erro do XSD não tem a ver com elas (por exemplo, um elemento a mais). É a linha 7 tal como o plano a fixou (DT-06: o S3CP reporta-as como VG-000) e não é um caso de "não correu". Se a pessoa quiser mais precisão, é uma decisão a parte.

## 4. Alterações

### 4.1 Documentos (aplicadas pelo planeador em `docs/planos/F2_plano.md`)

- 4.2: nova decisão F2-T11.
- 5.1: o `nomenclatura.py` passa a constar da lista de ficheiros.
- 5.4: assinatura de `avaliar` com `nao_verificadas_n1`; linha 7 reescrita (7a a 7d); parágrafo "Invariante" com a tabela dos motivos do nível 1.
- 5.7: o dicionário passa do nível 1 para o motor.
- 6.4: teste 7b (invariante).
- 6.6: tabela dos resultados esperados das VG com paragem no nível 1.
- 6.8: o `test_nomenclatura.py` não muda.
- 10: a I-27 fica marcada como substituída.
- 12: ponto 5.

Sem alterações ao `docs/PLANO.md`: a T2.4 já pede "não verificada pela aplicação" com o motivo. Sem alterações ao `docs/DUVIDAS.md`: não é matéria contabilística nem de interpretação da norma. A VG-000 é "qualquer erro de estrutura" pelo texto literal.

### 4.2 Código (criador)

1. **`app/validacao/nomenclatura.py`:** `validar_nomenclatura(raiz_xml, erro_leitura, ident, *, nao_verificadas: dict[str, str] | None = None)`. Quando o dicionário é dado, regista os motivos da tabela do `F2_plano.md` 5.4 ("Invariante"):
   - VG-009 sem `Periodicidade`, ou com `S` ou `D`;
   - VG-019 sem `Periodo` ou sem `Periodicidade`, ou com `S` ou `D`;
   - VG-020 sem `Entidade`.

   Só se regista quando há perfil. As ocorrências, a ordem e o retorno ficam iguais.
2. **`app/validacao/niveis.py`:** `validar` cria `nao_verificadas: dict[str, str] = {}`, passa-o ao `validar_nomenclatura` e, através de `_nivel_3`, ao `avaliar(…, nao_verificadas_n1=nao_verificadas)`, nos três caminhos (paragem em 1, paragem em 2 e sem paragem).
3. **`app/validacao/regras/motor.py`:**
   - `avaliar` ganha `nao_verificadas_n1: Mapping[str, str] | None = None`, só por nome; os parâmetros de teste `catalogo` e `registo` mantêm-se;
   - `_pelo_nivel_1_ou_2` segue a ordem 7a a 7d do 5.4. Em 7a, na VG-021 e na VG-022, só contam as ocorrências VG-000 com `nivel == 2`; nas outras, as do próprio código, de qualquer nível que correu;
   - o motivo de 7c mantém o texto atual, "A validação parou no nível 1 (erros de estrutura)";
   - o comentário de `_VIA_VG_000` passa a dizer que só conta a VG-000 do nível 2.
4. **`docs/DECISOES.md`:**
   - F2-T11 na secção F2-T, "assumida, à espera de aprovação";
   - na I-27, acrescentar ao "Porquê": "Substituída pela F2-T11 (E-075): confirmada para a VG-000; corrigida para a VG-021 e a VG-022, que ficam `nao_verificada` mesmo com VG-000 do nível 1; alargada às VG que o nível 1 não verificou."

   A linha não se apaga.

### 4.3 Testes (criador)

1. **`tests/test_regras_vg.py`:**
   - novo teste parametrizado com os quatro sintéticos e os resultados da tabela do `F2_plano.md` 6.6 (VG com paragem no nível 1), com o motivo verificado pelas palavras indicadas;
   - o `test_vg_estruturais_de_nivel_2_nao_passam_se_o_xsd_nao_correu` mantém-se;
   - os `CASOS` e o `test_vg_021_e_vg_022_tem_o_resultado_da_vg_000` (paragem no nível 2) mantêm-se.
2. **`tests/test_motor.py`:** teste 7b do `F2_plano.md` 6.4 (invariante sobre os seis sintéticos). Os níveis de `implementacao` vêm do catálogo real carregado (`carregar_catalogo(PERFIS["NT2017"])`) e não de uma lista escrita no teste.
3. **Não mudam:**
   - `tests/test_nomenclatura.py`: o parâmetro é opcional; se falhar, é S2;
   - `tests/casos.py`;
   - `tests/test_cobertura_regras.py`.

Os sintéticos usam os construtores, com valores inventados.

## 5. Verificação (validador)

Na raiz do projeto:

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_regras_vg.py tests\test_motor.py tests\test_nomenclatura.py tests\test_cobertura_regras.py -v
& .\.venv\Scripts\python.exe -m pytest      # suite completa: 0 falhas
```

1. **Reprodução independente.** Com um script do validador no scratchpad, que importa `tests/construtores.py` e `tests/casos.py` e corre o `validar` completo sobre os cinco sintéticos da secção 1, os resultados são os da tabela do `F2_plano.md` 6.6. Para o sintético de periodicidade `T`: VG-000, VG-021 e VG-022 `nao_verificada`; VG-009 `erro`; VG-019 e VG-020 `passou`. Nenhum dos resultados a negrito da secção 1 se repete.
2. **Leitura do motor.**
   - Na 7a, a VG-021 e a VG-022 filtram `nivel == 2`.
   - A ordem é 7a → 7b → 7c → 7d.
   - Não há outro caminho que dê `passou` a uma regra `nivel_1` ou `nivel_2`.
   - A linha 5 (nível 3 com paragem) não mudou.
3. **Leitura do `nomenclatura.py`.**
   - Cada `if` que salta a VG-009, a VG-019 ou a comparação da `Entidade` regista o motivo quando o dicionário é dado.
   - Sem o dicionário, o comportamento é igual ao de antes: os testes da Fase 1 passam sem alteração.
4. **Sem regressão nos reais.** Com `tests/fixtures_reais/` presente, `tests/test_reais_fase2.py` passa. Os 99 reais não param em nenhum nível, por isso nada muda neles.
5. **`docs/DECISOES.md`.** Tem a F2-T11 e a I-27 com a nota de substituição.
