# E-072 — Plano de correção: marcas "[exige validador]" sem nota de confirmação

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (reverificação final, N-5). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`, `docs/planos/F1_plano.md`; aplicado nesta data) e **criador** (`tests/test_validacao_xsd.py`, dois comentários; secção 4). Verifica: validador (secção 5).

## 1. Confirmação

**Confirmado.** Grep `exige validador` (2026-11-29, antes da correção), fora dos planos de correção e do `docs/ERROS.md`:

| Sítio | Texto | Tinha nota de confirmação? |
|---|---|---|
| `docs/PLANO.md` l. 6 | definição da marca: "(só se confirma com `lxml` na Fase 1)" | Não (definição, sem dizer que as marcas já estão confirmadas) |
| `docs/PLANO.md` l. 51 (1.3) | as quatro marcas da Fase 0 | Sim (atualização E-067) |
| `docs/PLANO.md` l. 74 (2.1, "Resultado") | "Na Fase 0: não reverificado [exige validador]" | Em parte: a atualização E-042 diz que falta a T1.8 |
| `docs/PLANO.md` l. 82, 83 (2.2), l. 418, 419 (3.6, C-09 e C-10) | registo da Fase 0 | Ficam como registo da Fase 0 (decidido no E-025, E-029 e E-067) |
| `docs/PLANO.md` l. 550 (T1.8) | "BA com `ContaLocal` vazio [exige validador]" | **Não** |
| `docs/planos/F1_plano.md` l. 503, 504 (T1.8, testes 3 e 4) | "**[exige validador]**" | **Não** |
| `docs/planos/F1_plano.md` l. 567 (S6) | "Um teste "[exige validador]" (T1.8, 3 e 4) dá o contrário do esperado" | **Não** |
| `docs/planos/F0_revisao_CLAUDE.md` l. 89, 106 | texto proposto para o `CLAUDE.md` na Fase 0 | Fica: é o registo do plano da Fase 0; o `CLAUDE.md` atual já não tem a marca (E-067) |
| `tests/test_validacao_xsd.py` l. 235, 249 | comentários de secção dos testes 3 e 4 | **Não** (ficheiro do criador) |

Os dois testes estão confirmados: o planeador executou-os em 2026-11-29, com `tests/fixtures_reais/` presente, e passaram, nenhum saltado (`docs/planos/E-067_correcao.md`, secção 1; `docs/PLANO.md` 1.3, atualização E-067); o validador relata no E-072 que passam. A D-41 (`docs/DUVIDAS.md`) já diz "confirmado na Fase 1". Grep `exige validador` em `docs/DUVIDAS.md`: 0.

## 2. Causa

A do E-025, E-029 e E-042: estados provisórios escritos no presente ficam desatualizados quando o estado muda. O E-067 atualizou o `CLAUDE.md`, o `PLANO.md` 1.3 e a D-41, e procurou a marca só no `CLAUDE.md` e nos sítios que o erro nomeava; não procurou a marca em todo o repositório (documentos do planeador e comentários dos testes).

**Outros sítios (procura feita):** Grep `exige validador` em todo o repositório (tabela acima). Também se procuraram estados pendentes da mesma confirmação, sem a marca: Grep `T1\.8|confirma-se na Fase 1|confirmam-se na Fase 1` em `docs/PLANO.md` e `docs/DUVIDAS.md`. Encontrados: o "Resultado" do 2.1 (l. 74, "a confirmação pelo validador completo é a da T1.8") e os riscos da Fase 1 (l. 553, "a confirmação pelo validador completo é a da T1.8 (testes 1 e 6) […] conferida pelo validador no fecho da fase"). O R-13 (l. 666) diz onde se faz a verificação, não um estado pendente: fica.

## 3. Correção nos documentos do planeador (aplicada; notas datadas, sem apagar o texto da Fase 0)

`docs/PLANO.md`:

- l. 3 (cabeça): nota das correções E-070 e E-072.
- l. 6 (definição da marca): "as marcas deste plano, escritas na Fase 0, estão confirmadas pelos testes da Fase 1, com os testes citados no 1.3, atualizações E-029 e E-067, e no 2.1, "Resultado"; ficam no texto como registo da Fase 0; E-072". Cobre as l. 82, 83, 418 e 419, que não se mexem.
- l. 74 (2.1, "Resultado"): "**Atualização (2026-11-29; E-072):** a T1.8, testes 1 e 6, passou (`test_criterio_99_reportes_recebidos_sem_erros` e `test_teste_4_2_pelo_validador_completo`; 1.3, atualização E-067)".
- l. 550 (T1.8): a seguir à marca, "(confirmado na Fase 1, 2026-11-29: o BA `_ant` real dá erro em `ContaLocal`, T1.8 teste 3, `test_ba_ant_real_tem_erro_em_conta_local`; E-067, E-072)".
- l. 553 (riscos da Fase 1): "os testes 1 e 6 passaram (2026-11-29; 1.3, atualização E-067; E-072)".

`docs/planos/F1_plano.md` (os números de linha mudaram com as notas do E-070 e do E-071: agora l. 507, 508 e 571):

- T1.8, teste 3: "Confirmado em 2026-11-29: `test_ba_ant_real_tem_erro_em_conta_local` passa, com `tests/fixtures_reais/` presente (PLANO 1.3, atualização E-067; E-072)."
- T1.8, teste 4: "Confirmado em 2026-11-29: `test_espaco_a_esquerda_numa_rubrica_e_erro` passa (PLANO 1.3, atualização E-067; E-072)."
- S6: "Não aconteceu: os testes 3 e 4 deram o esperado (2026-11-29; E-067, E-072)".
- Cabeça (l. 5): E-072.

## 4. Passo do criador — `tests/test_validacao_xsd.py`, dois comentários

Aplicar com `Edit`, texto exato (cada linha tem 100 carateres antes e depois). Nada mais muda no ficheiro; o código dos testes não muda.

**l. 235.** Antes:

```
# 3. [exige validador] BA _ant real ----------------------------------------------------------------
```

Depois:

```
# 3. BA _ant real (previsão da Fase 0, confirmada na Fase 1; E-067) --------------------------------
```

**l. 249.** Antes:

```
# 4. [exige validador] espaço à esquerda numa rubrica ------------------------------------------------
```

Depois:

```
# 4. espaço à esquerda numa rubrica (previsão da Fase 0, confirmada na Fase 1; E-067) --------------
```

(A l. 249 original tem 102 carateres; a nova fica com 100, como as outras linhas de secção do ficheiro, por exemplo a l. 259.)

## 5. Verificação (validador)

1. Em `docs/PLANO.md` e `docs/planos/F1_plano.md`, cada linha com `exige validador` contém também `E-067` ou `E-072`, salvo as l. 82, 83, 418 e 419 do `PLANO.md` (registo da Fase 0, cobertas pela definição da l. 6). Comando (só leitura):
   ```
   foreach ($f in 'docs\PLANO.md','docs\planos\F1_plano.md') { $n=0; Get-Content $f -Encoding UTF8 | ForEach-Object { $n++; if ($_ -match 'exige validador' -and $_ -notmatch 'E-067|E-072') { "{0}:{1}" -f (Split-Path $f -Leaf), $n } } }
   ```
   Esperado: só `PLANO.md:82`, `PLANO.md:83`, `PLANO.md:418`, `PLANO.md:419`.
2. Grep `exige validador` em `tests/`: 0, depois do passo do criador. Grep `confirmada na Fase 1; E-067` em `tests/test_validacao_xsd.py`: 2 (l. 235 e 249).
3. As l. 235 e 249 têm 100 carateres (`(Get-Content tests\test_validacao_xsd.py -Encoding UTF8)[234].Length` e `[248].Length`).
4. `& .\.venv\Scripts\python.exe -m pytest tests\test_validacao_xsd.py`: o mesmo resultado de antes (só mudam comentários).
5. Grep `exige validador` em `docs/DUVIDAS.md`: 0 (sem alteração).
