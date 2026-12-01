# E-061 — Plano de correção: caminho longo no arquivo pára a receção sem dizer a causa

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-1). Gravidade indicada: menor (decidir antes de instalar na partilha).
> Executa: **criador** (`app/rececao/leitura.py`, `tests/test_rececao.py`, `docs/DECISOES.md`, secção "Comandos" do `CLAUDE.md`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`, `docs/PLANO.md`): aplicadas nesta data (secção 6).
> **Há uma escolha** (secção 3): recomenda-se a opção A, que não muda o layout da F1-D3.

## 1. Confirmação

**Confirmado.** `LongPathsEnabled` = 0 neste PC (`HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem`). Ensaio do planeador (`.venv\Scripts\python.exe -B -I`, script e pastas no scratchpad, fora do projeto): `app.rececao.leitura.arquivar` com `5034501892026010MDDORC.xml` e pastas do arquivo de comprimento crescente.

| Comprimento da pasta do arquivo | Resultado | Pastas vazias deixadas |
|---|---|---|
| 145, 146, 147 | arquiva (o destino final fica com 246 a 248 carateres) | 0 |
| 148, 149, 160, 180 | `FileNotFoundError` | 1 (a pasta `<sha256>`) |

Contas (`arquivar`, F1-D3): `<arquivo>\<ano>\<período>\<sha256>\` soma 1 + 4 + 1 + 3 + 1 + 64 + 1 = 75 carateres; o temporário `.<uuid>.tmp` tem 1 + 32 + 4 = 37; total **112** a mais do que a pasta do arquivo, seja qual for o nome do ficheiro (o nome oficial mais longo, `…MDDORC.xml`, tem 26, menos do que o temporário). O limite do Windows sem caminhos longos é `MAX_PATH` = 260 com o carácter nulo final, isto é, 259 carateres: a pasta do arquivo pode ter, no máximo, 259 − 112 = **147**. Bate com o ensaio.

O que acontece hoje (`leitura.py`): `arquivar` faz `destino.parent.mkdir(…)` (que cabe: a pasta `<sha256>` tem pasta + 74 carateres), depois `temporario.write_bytes(…)` falha com `FileNotFoundError`, que não é `ErroArquivo`; `_ler_entrada` apanha-o no `except Exception` e põe `MENSAGEM_REGISTO` ("Erro inesperado ao registar o ficheiro…"), com o detalhe técnico `FileNotFoundError: …` só na auditoria. Como o caminho depende só da pasta do arquivo, **todos** os ficheiros falham em todas as leituras, e cada um deixa uma pasta `<sha256>` vazia.

## 2. Causa

A F1-D3 fixou o layout sem ver o comprimento que ele soma, e `arquivar` cria as pastas antes de saber se o ficheiro cabe. O erro do sistema chega à equipa como "erro inesperado" porque só as exceções `ErroArquivo` levam texto da aplicação (E-050).

**Outros sítios com a mesma causa (caminhos que a aplicação cria ou lê sem ver o comprimento):**

| Onde | Situação | Ação |
|---|---|---|
| `validados` (T5.7, Fase 5: `validados\<nome>` por temporário e `os.replace`) | Ainda não existe código; com um temporário igual, a pasta `validados` poderia ter até 259 − 38 = 221 | `PLANO.md` T5.7: "com a mesma verificação do comprimento do caminho que o arquivo faz (E-061)" (aplicado) |
| Leitura da `entrada` (`Path(entrada.path).read_bytes()`) | Com a `entrada` acima de 232 carateres (259 − 1 − 26) a leitura falharia com `MENSAGEM_LEITURA`, que sugere "aberto noutro programa" | Nenhuma: 232 carateres não é um caso realista e a receção não cria nada na `entrada`; fica registado aqui |
| Base de dados (`%LOCALAPPDATA%\SNC-AP_Report\snc_ap.sqlite3`) | Curto por omissão; configurável | Nenhuma |
| `scripts/gerar_xsd_trabalho.py` | Corre só no PC de desenvolvimento, dentro do projeto | Nenhuma |

## 3. Opções

| Opção | O que é | Muda a F1-D3? | Integridade | Contra |
|---|---|---|---|---|
| **A (recomendada)** | Manter o layout. `arquivar` verifica o comprimento **antes** de olhar para o destino e de criar pastas; se o caminho mais longo (o temporário) passar de 259, levanta `ErroArquivo` com a causa, o limite e o máximo da pasta do arquivo (147), e não cria nada. A frase da `ler_entrada` passa sem ser trocada (já é assim para `ErroArquivo`, E-050) | Não (só acrescenta o limite à descrição) | SHA-256 completo na pasta e na base, como hoje | A pasta do arquivo fica limitada a 147 carateres; a equipa vê o erro na lista "Ficheiros que não foram recebidos", não ao arrancar |
| B | A, e também `carregar_config` recusa (`ConfiguracaoInvalida`) uma pasta do arquivo com mais de 147 carateres | Não | Igual | Repete na configuração um número que depende do layout do arquivo (dois sítios a manter); a aplicação nem arranca, o que, numa partilha em que só um PC tenha o caminho longo, é mais difícil de perceber do que a mensagem na lista |
| C | Encurtar o layout: pasta com os 16 primeiros carateres do SHA-256 e um temporário curto (por exemplo `.<8 hex>.tmp`) | **Sim** | SHA-256 completo na base (`Versao.sha256`) e conferido ao gravar e quando o destino já existe (um prefixo igual com conteúdo diferente cai no "não sobrescreve") | Só afasta o limite (pasta até cerca de 206); continua a precisar da verificação de A; muda uma decisão já registada e as contas de quem ler o arquivo à mão |
| D | Prefixo `\\?\` (caminhos longos do Windows) nas operações do arquivo | Não | Igual | Todo o código que um dia ler o arquivo (T5.7, T6.3) tem de usar o prefixo; o Explorador e outras ferramentas dos PC da equipa podem não abrir esses caminhos; com UNC exige a forma `\\?\UNC\…` |

**Recomendação: A.** É a correção mínima, mantém o layout e a integridade, diz a causa e não deixa pastas vazias. O limite fica fixo em 259, e não lido do PC, porque o arquivo é comum a vários PC (D-55) e um caminho que funciona num PC com caminhos longos ligados falharia noutro. A pessoa fica a saber o máximo de 147 carateres pela secção "Comandos" do `CLAUDE.md`, antes de escolher a pasta na partilha (P-28).

Os passos abaixo são os da opção A.

## 4. Passos (criador)

**Passo 1 — `app/rececao/leitura.py`.**

1. Constante de módulo, junto das mensagens:
   ```python
   # MAX_PATH (260) menos o carácter nulo final: o limite do Windows sem caminhos longos. Fixo, e não o
   # do PC, porque o arquivo é comum a vários PC (D-55; E-061).
   LIMITE_CAMINHO = 259
   ```
2. Função auxiliar `_comprimento(caminho: Path) -> int`: `len(os.path.abspath(caminho).encode("utf-16-le")) // 2` (o Windows conta unidades UTF-16; `abspath` não toca na rede, ao contrário de `resolve` num caminho UNC).
3. `arquivar`, no início, logo depois de calcular `relativo` e `destino`, e **antes** do `if destino.exists()`:
   - calcular já o `temporario = destino.with_name(f".{uuid.uuid4().hex}.tmp")` (sai da posição atual, depois do `mkdir`; o resto não muda);
   - `maior = max(_comprimento(destino), _comprimento(temporario))`; se `maior > LIMITE_CAMINHO`:
     ```python
     pasta = _comprimento(pasta_arquivo)
     raise ErroArquivo(
         f"O caminho no arquivo ficaria com {maior} carateres e o Windows só aceita {LIMITE_CAMINHO}: "
         f"a pasta do arquivo ({pasta_arquivo}) tem {pasta} carateres e pode ter, no máximo, "
         f"{pasta - (maior - LIMITE_CAMINHO)}. Configure SNCAP_PASTA_ARQUIVO com um caminho mais curto. "
         "Nada foi gravado no arquivo."
     )
     ```
   - Docstring de `arquivar`: acrescentar "Se o caminho passar de `LIMITE_CAMINHO` carateres, levanta `ErroArquivo` sem criar nada."
4. Nada mais muda: `_ler_entrada` já passa o texto de `ErroArquivo` para `erros` e para a auditoria `leitura_entrada` sem detalhe técnico (E-050).

**Passo 2 — `tests/test_rececao.py`** (secção 6, a seguir a `test_arquivar_conteudo_igual_nao_regrava`; `import dataclasses`).

1. Auxiliar `_pasta_com_comprimento(base: Path, n: int) -> Path`: `base / ("a" * (n - len(str(base)) - 1))`, com `assert len(str(p)) == n`; se `len(str(base)) > n - 10`, `pytest.skip("a pasta temporária do pytest é longa demais para este teste")`.
2. `test_arquivar_caminho_longo_nao_cria_nada(tmp_path)`: `pasta = _pasta_com_comprimento(tmp_path, 148)`, `pasta.mkdir()`; `ident = identificar(f"{NIF}2026010MDDORC.xml")`; `pytest.raises(leitura.ErroArquivo)` em `arquivar(b"<DDORC/>", sha, ident, pasta)`; a mensagem contém `259`, `147` e `SNCAP_PASTA_ARQUIVO`, e não contém `Errno` nem `FileNotFoundError`; `list(pasta.iterdir()) == []`.
   Antes do passo 1 falha: a exceção é `FileNotFoundError` (não `ErroArquivo`) e fica uma pasta.
3. `test_arquivar_no_limite_arquiva(tmp_path)`: o mesmo com 147 → devolve o relativo e o ficheiro arquivado tem o SHA-256 (guarda contra um limite mal contado; passa antes e depois neste PC).
4. `test_leitura_com_arquivo_longo_diz_a_causa(tmp_path)`: `cfg = dataclasses.replace(config_temporaria(tmp_path), pasta_arquivo=_pasta_com_comprimento(tmp_path, 148))`; `nova_base`; copiar o BA sintético para a `entrada`; `ler_entrada(cfg, fabrica, autor="teste")`. Verificar: `[n for n, _ in r.erros] == [nome do BA]`; a mensagem contém `SNCAP_PASTA_ARQUIVO` e é diferente de `leitura.MENSAGEM_REGISTO`; 0 `Versao`; a pasta do arquivo não existe ou está vazia; o detalhe da `leitura_entrada` (`_detalhe_da_leitura`) tem o nome do BA.
   Antes do passo 1 falha: a mensagem é `MENSAGEM_REGISTO` e fica uma pasta `2026\001\<sha256>`.

**Passo 3 — `docs/DECISOES.md`, linha F1-D3.** A coluna "Decisão" passa a: "Arquivo endereçado pelo conteúdo: `<arquivo>\<ano>\<período>\<sha256>\<nome tal como chegou>`; o caminho guardado na base é relativo à pasta do arquivo. O caminho mais longo que o arquivo cria não pode passar de 259 carateres (limite do Windows sem caminhos longos, fixo porque a pasta é comum a vários PC): a pasta do arquivo tem, no máximo, 147; se não couber, não se cria nada e o erro diz a causa (E-061)."

**Passo 4 — `CLAUDE.md`, secção "Comandos", parágrafo "Configuração"** (depois da frase do E-059): "O caminho da pasta do arquivo tem, no máximo, 147 carateres (limite de 260 do Windows)."

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa; com a pasta plana, 99 novos, 47 ignorados e 0 erros (a pasta temporária do `pytest` tem muito menos de 147 carateres). O validador confirma que os testes 2 e 4 do passo 2 falham com o passo 1 desfeito, e que, depois do passo 1, o ensaio da secção 1 dá `ErroArquivo` com 0 pastas a partir de 148.

## 6. Alterações a documentos (planeador; aplicadas em 2026-11-29)

- `docs/planos/F1_plano.md`: F1-D3 (limite e porquê); T1.6, `arquivar` (verificação antes de tudo) e teste 12; secção 8 (máximo de 147 carateres); cabeça.
- `docs/PLANO.md`: T1.6 (o limite e a mensagem); T5.7 (a mesma verificação para `validados`); cabeça.
- Não se registou dúvida nova: o limite é um facto técnico do Windows, não matéria da norma. A pessoa vê-o na secção "Comandos" ao escolher a pasta na partilha (P-28).
