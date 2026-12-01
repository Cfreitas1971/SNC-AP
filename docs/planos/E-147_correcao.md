# Plano de correção — E-147 (remissões para o texto à letra da resposta de 2026-11-30) e E-148 (linhas citadas no plano do E-143 e docstring do teste)

> Planeador, 2026-11-30. Erros em `docs/ERROS.md` (E-147 e E-148: validador, reverificação de E-145 e E-146, observações O-2 e O-3). Gravidade: menor (documental).
> A secção 1 e a 2.1 já foram aplicadas pelo planeador (documentos). A 2.2 é do `criador` (só a docstring de um teste); verifica: `validador`.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**.

## 1. E-147 — "texto à letra na P-33"

### 1.1 Confirmação

Confirmado pela leitura do `docs/DUVIDAS.md`:

- A P-33, "Resposta (2026-11-30), à letra" (l. 1152), cita só a frase "as regras entre ficheiros no caso da NT2017 são importantes e deve ser implementada antes do envio por webservice".
- O texto inteiro da resposta da pessoa na paragem do fim do lote 1 da E6a está na nota **"Estado em 2026-11-30, mais tarde"**, antes da tabela de perguntas (l. 831), e no `docs/PLANO.md` 5.1 (l. 493).
- Remetiam para a P-33 como sítio do texto à letra: P-38, "Resposta" (l. 1190: "texto à letra na P-33 e na nota …"); P-40, "Efeito da resposta" (l. 1215: "texto à letra na P-33").

### 1.2 Causa e outros sítios

Causa: quando a resposta foi registada, o texto inteiro ficou na nota de estado, e cada pergunta ficou só com a parte que lhe diz respeito; as remissões foram escritas como se a P-33 tivesse o texto todo. Procura (`Grep` "à letra", "na P-33", "citada na P-33" em `docs/`):

| Sítio | Antes | Igual ao erro? |
|---|---|---|
| `DUVIDAS.md` l. 1190 (P-38) | "texto à letra na P-33 e na nota "Estado em 2026-11-30, mais tarde"" | sim (o relatado) |
| `DUVIDAS.md` l. 1215 (P-40) | "texto à letra na P-33" | sim (o relatado) |
| `DUVIDAS.md` l. 1206 (P-39, "Resposta da paragem do DTAS") | "texto à letra na P-33" | **sim, não relatado** |
| `DUVIDAS.md` l. 5 (cabeça) | "(resposta citada na P-33)" | **sim, não relatado** |
| `DUVIDAS.md` l. 3 (cabeça, nota de atualização) | "citada à letra na P-33, na P-38 e na D-71" | **sim, não relatado**: as três só citam partes |
| `DUVIDAS.md` l. 800 (D-71) | "Palavras da pessoa (2026-11-30, à letra)" seguidas da frase do DDORC e do DFC | não: diz o que cita, e cita-o à letra |
| `PLANO.md` l. 3, 367, 670, 775 | "à letra na 5.1" | não: a 5.1 (l. 493) tem o texto inteiro |
| `PLANO.md` l. 3, 551, 581, 741 | "P-33" como pergunta, não como sítio do texto | não |
| `docs/planos/F4a_lotes2e3_plano.md` l. 4 e 19 | "secção 1.1, citada à letra" | não: a 1.1 cita as palavras; e o ficheiro não se mexe (indicação do gestor) |
| `docs/DECISOES.md` | nenhuma ocorrência de "P-33" | — |

O `CLAUDE.md` "Estado" tinha o mesmo desvio e foi corrigido pelo gestor (`docs/ERROS.md`, E-147).

### 1.3 Correção (aplicada pelo planeador)

Todas as remissões passam a apontar para a nota que tem o texto inteiro. Os números de linha não mudam (as alterações são dentro das linhas).

| Sítio | Depois |
|---|---|
| `DUVIDAS.md` l. 1190 (P-38) | "Resposta (2026-11-30, em parte; texto à letra na nota "Estado em 2026-11-30, mais tarde", antes da tabela de perguntas):" |
| `DUVIDAS.md` l. 1206 (P-39) | "Resposta da paragem do DTAS (2026-11-30, mais tarde; texto à letra na nota "Estado em 2026-11-30, mais tarde", antes da tabela de perguntas):" |
| `DUVIDAS.md` l. 1215 (P-40) | "Efeito da resposta de 2026-11-30 (texto à letra na nota "Estado em 2026-11-30, mais tarde", antes da tabela de perguntas):" |
| `DUVIDAS.md` l. 5 | "(resposta citada à letra na nota "Estado em 2026-11-30, mais tarde", antes da tabela de perguntas)" |
| `DUVIDAS.md` l. 3 | "(citada à letra, inteira, na nota "Estado em 2026-11-30, mais tarde", antes da tabela de perguntas, e, em parte, na P-33, na P-38 e na D-71; E-147; plano …)"; e, no fim da l. 3, nota de atualização nova: "Atualizado ainda em 2026-11-30, na correção E-147 (…, secção 1): …; nenhuma dúvida, pergunta ou pressuposto muda." |

O `PLANO.md` não muda (as suas remissões apontam para a 5.1, que tem o texto inteiro).

### 1.4 Verificação

1. `Grep` `à letra na P-33|citada na P-33|citada à letra na P-33,` em `docs/DUVIDAS.md` e `docs/PLANO.md`: nenhuma ocorrência fora da frase "e, em parte, na P-33, na P-38 e na D-71" da l. 3 do `DUVIDAS.md` e da nota de atualização E-147 que a descreve.
2. `Grep` `Estado em 2026-11-30, mais tarde` em `docs/DUVIDAS.md`: l. 3 (duas), 5, 831 (o título da nota), 1190, 1206 e 1215.
3. Ler a l. 831: tem o texto inteiro, entre aspas, a começar em "O dtas está validado" e a acabar em "pode ficar para depois." (igual ao da l. 493 do `PLANO.md`).
4. Nenhuma pergunta muda de estado; nenhuma linha muda de número (`Grep` `^### P-33` dá a l. 1145; `^### P-38`, a l. 1184; `^### P-40`, a l. 1208).

## 2. E-148 — linhas de `relatorio.html` no plano do E-143 e docstring do teste

### 2.1 Linhas citadas em `docs/planos/E-143_correcao.md` (aplicado pelo planeador)

**Confirmação** (`Grep` em `app/web/templates/relatorio.html`, 2026-11-30): o cartão das regras (`{% if regras %}`) está hoje na l. 108; a frase "Estrutura válida; …" (`{% if sem_erros and not regras %}`) na l. 181; a frase "N regras não verificadas" continua na l. 39; o botão de revalidar está na l. 50–51 (cartão do topo). A 1.2 do plano do E-143 (l. 23) citava l. 106 e l. 185, de antes da correção. As linhas de `main.py` citadas no mesmo plano (415, 421, 423) e a de `lista.html` (35) continuam certas.

**Causa:** a 1.2 descreve o estado que fica depois da correção, mas foi escrita com as linhas de antes dela; a correção (sair o botão do cartão das regras e entrar no topo) moveu as linhas. A 1.1 descreve o defeito e cita, com razão, as linhas de antes (l. 106–115, l. 47–52), mas não o dizia.

**Correção feita:**

- `E-143_correcao.md` l. 23 (1.2): "o cartão das regras (l. 108)" e "a l. 181 mostra …", com a nota final "(Linhas de `relatorio.html` depois desta correção; antes dela, o cartão das regras estava na l. 106 e a frase "Estrutura válida; …" na l. 185: E-148.)".
- `E-143_correcao.md` l. 15 (1.1): "l. 106–115 (linhas de antes da correção, aqui e nas do outro botão; o botão saiu dali, 1.3)".
- `E-143_correcao.md` l. 3 (cabeça): acrescenta que as linhas da 1.1 e da 1.2 foram corrigidas pelo E-148.
- `E-143_correcao.md` secção 3 (para o gestor): linha nova do E-148.

**Verificação:** `Grep` `l\. (106|108|181|185)\b` em `docs/planos/E-143_correcao.md`: l. 15 (106, marcada "de antes da correção"), l. 23 (108 e 181 como linhas atuais; 106 e 185 só dentro da nota "antes dela"), l. 41 (181), secção 3 (108 e 181, as atuais). Conferir l. 108 e 181 com `Grep` `\{% if regras %\}|sem_erros and not regras` em `relatorio.html`.

### 2.2 Docstring de `tests/test_web.py::test_revalidar_oferece_se_sem_resultados_de_regras` (para o criador)

**Confirmação:** a docstring (l. 620) diz "(sem `ResultadoRegra`, `RECEBIDO`)"; o teste apaga também as `ResultadoValidacao` de nível 3 da versão (l. 631–634), como pede o plano do E-143, 1.4, ponto 1, corrigido pelo E-145. É a mesma omissão do E-145, que ficou na docstring.

**Correção:** substituir a l. 620

```python
    """E-143: uma versão recebida antes do catálogo (sem `ResultadoRegra`, `RECEBIDO`) também oferece a revalidação."""
```

por estas duas linhas (o mesmo estilo das docstrings de duas linhas do ficheiro, por exemplo a da l. 107–108; a primeira linha fica com 110 carateres):

```python
    """E-143: uma versão recebida antes do catálogo (sem `ResultadoRegra` nem `ResultadoValidacao` de nível 3,
    `RECEBIDO`) também oferece a revalidação."""
```

Nada mais muda no teste nem no código.

**Verificação:**

1. `& .\.venv\Scripts\python.exe -m pytest tests\test_web.py::test_revalidar_oferece_se_sem_resultados_de_regras` passa; o `pytest` completo dá o mesmo número de testes e de resultados que antes (só mudou texto de uma docstring).
2. `Grep` `sem .ResultadoRegra., .RECEBIDO.` em `tests/`: nenhuma ocorrência. `Grep` `ResultadoValidacao. de nível 3` em `tests/test_web.py`: a docstring nova.
3. O diff de `tests/test_web.py` tem só as linhas da docstring.

## 3. Para o gestor (`docs/ERROS.md`)

- E-147: `DUVIDAS.md` corrigido pelo planeador (secção 1), com mais três sítios da mesma causa (l. 3, 5 e 1206); `PLANO.md` sem mudanças (remete para a 5.1, que tem o texto inteiro). Estado proposto: corrigido, à espera de verificação.
- E-148: `E-143_correcao.md` corrigido pelo planeador (2.1); docstring de `tests/test_web.py` para o criador (2.2).
- O plano original de nenhum dos dois muda além do que aqui se diz.
