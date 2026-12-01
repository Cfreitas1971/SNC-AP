# E-059 — Plano de correção: `DECISOES.md` sem a regra do `.env` em UTF-8 nem o intervalo da porta; cabeçalho desatualizado

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos N-4 e código N-7, reverificação final). Gravidade indicada: menor.
> Executa: **criador** (`docs/DECISOES.md`; secção "Comandos" do `CLAUDE.md`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`): aplicadas nesta data (secção 5).
> **Ordem:** aplicar antes do E-065, do E-062 e do E-061, que também acrescentam ao `DECISOES.md` e à mesma frase do `CLAUDE.md`.

## 1. Confirmação

**Confirmado.**

- `docs/DECISOES.md` l. 19 (F1-D1): "… leitor de `.env` próprio (linhas `CHAVE=valor`, `#` comenta, sem aspas nem expansão)." Sem a codificação nem a porta.
- No código (`app/core/config.py`): `ler_ficheiro_env` lê com `utf-8-sig` e transforma o `UnicodeDecodeError` em `ConfiguracaoInvalida`; `carregar_config` chama `_inteiro("SNCAP_PORTA", …, 1, 65535)`.
- No `docs/planos/F1_plano.md`: F1-D1 tem a regra do UTF-8 (E-033); a T1.2 tem a porta "1 a 65535 (E-033)".
- O plano `docs/planos/E-033_correcao.md` tinha passos para `config.py` e `test_config.py` e, na secção 5, alterações ao `F1_plano.md`; nenhum passo para o `DECISOES.md`.
- `docs/DECISOES.md` l. 3: "Atualizado nos lotes A (T1.1 a T1.5) e B (T1.6 a T1.9)"; o ficheiro tem I-18 a I-24 e a I-12 revista, que vêm das correções E-030 a E-049.

## 2. Causa

O plano E-033 mudou uma F1-Dx no `F1_plano.md` sem um passo para o `DECISOES.md`. Os planos E-030, E-031, E-032, E-034, E-045, E-046, E-047 e E-049 tinham esse passo; o E-033 não, porque a alteração ao `F1_plano.md` ficou para o planeador "depois da validação dos documentos" e ninguém a levou ao `DECISOES.md`.

**Outros sítios (procura feita):** os 21 planos E-030 a E-050, pelo cabeçalho "Executa" e pelas alterações ao `F1_plano.md`:

| Plano | Muda uma F1-Dx ou cria uma decisão? | No `DECISOES.md` |
|---|---|---|
| E-030, E-031, E-032, E-034, E-045, E-049 | decisão nova (opção escolhida pelo gestor ou forma da correção) | I-18, I-19, I-20, I-21, I-22, I-24 |
| E-046 | F1-D4 (dois nomes da mesma identidade) | I-23 (a linha F1-D4 do `DECISOES.md` não o repete; a I-23 cita a F1-D4: chega) |
| E-047 | I-12 | I-12 revista |
| **E-033** | **F1-D1 (UTF-8) e T1.2 (porta)** | **falta** |
| E-035 | T1.1 (`pythonpath = .` no `pytest.ini`) | não é decisão que o plano deixou em aberto: está escrita na T1.1; nada a registar |
| E-041 | F1-D4, coluna "Porquê" (pressuposto D-26/P-34) | o `DECISOES.md` só tem a coluna "Decisão"; nada a registar |
| E-048, E-050 | T1.6, T1.7, T1.8 (textos das mensagens; detalhe técnico só na auditoria) | correções ao comportamento descrito no plano, sem escolha nova; I-09 e I-14 continuam certas; nada a registar |
| E-036 a E-040, E-042 a E-044 | documentos do planeador (`PLANO.md`, `DUVIDAS.md`; o E-042 também a T1.5, já na I-17) | nada a registar |

Só a E-033 ficou por levar. A mesma causa toca a secção "Comandos" do `CLAUDE.md` (parágrafo "Configuração"), escrita pelo criador a partir da secção 8 do `F1_plano.md`: não diz que o `.env` tem de estar em UTF-8, que é a armadilha do `>` do PowerShell 5.1, nem o intervalo da porta. Acrescenta-se (passo 3).

Para não se repetir: o `F1_plano.md` 3.2 passa a dizer que um plano de correção que mude uma F1-Dx traz o passo para o `DECISOES.md` (secção 5). Os planos E-061, E-062 e E-065 já o trazem.

## 3. Passos (criador)

**Passo 1 — `docs/DECISOES.md`, linha F1-D1 (l. 19).** A coluna "Decisão" passa a:

"Configuração por variáveis de ambiente `SNCAP_*` e, em segundo lugar, por um `.env` na raiz; as variáveis prevalecem; leitor de `.env` próprio (linhas `CHAVE=valor`, `#` comenta, sem aspas nem expansão); o `.env` está em UTF-8, com ou sem BOM, e outra codificação dá `ConfiguracaoInvalida`; `SNCAP_PORTA` entre 1 e 65535 (E-033, E-059)."

A coluna "Estado" não muda.

**Passo 2 — `docs/DECISOES.md`, cabeçalho (l. 3).** Substituir "Atualizado nos lotes A (T1.1 a T1.5) e B (T1.6 a T1.9)." por:

"Atualizado nos lotes A (T1.1 a T1.5) e B (T1.6 a T1.9) e nas correções de erros que se seguiram; cada linha que vem de uma correção cita o E-xxx (`docs/ERROS.md`)."

**Passo 3 — `CLAUDE.md`, secção "Comandos", parágrafo "Configuração".** A seguir a "a base de dados nunca fica dentro do projeto.", acrescentar:

"O `.env` grava-se em UTF-8 (no PowerShell 5.1, `Out-File -Encoding utf8`; o `>` grava em UTF-16, que a aplicação recusa); `SNCAP_PORTA` vai de 1 a 65535."

Nada mais muda no `CLAUDE.md`.

## 4. Verificação

1. Grep `UTF-8` e `65535` em `docs/DECISOES.md`: ambos na linha F1-D1, que cita o E-033.
2. A linha F1-D1 do `DECISOES.md` diz o mesmo que a coluna "Decisão" da F1-D1 do `F1_plano.md` 3.2 (salvo a parte do E-065, que entra com esse plano).
3. O cabeçalho do `DECISOES.md` já não diz só "lotes A e B"; Grep `E-0` nas linhas I-12 e I-18 a I-24: cada uma cita o seu E-xxx.
4. Grep `UTF-8` e `65535` no `CLAUDE.md`, secção "Comandos": presentes.
5. `git status --porcelain`: só mudam `docs/DECISOES.md` e `CLAUDE.md`.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`: F1-D1 com "`SNCAP_PORTA` entre 1 e 65535 (E-033)" (e a parte do E-065); título da 3.2 com a regra "quando um plano de correção muda uma F1-Dx, o plano traz o passo para o `docs/DECISOES.md` e a linha cita o E-xxx"; secção 8 com a frase do passo 3; cabeça.
