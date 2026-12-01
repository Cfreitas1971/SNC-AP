# E-050 — Plano de correção: `erros` da leitura com texto técnico em inglês e auditoria sem os nomes

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (observação do planeador nos planos E-046 e E-048). Gravidade indicada: menor.
> Executa: **criador** (`app/rececao/leitura.py`, `tests/test_rececao.py`). Verifica: validador.
> **Ordem:** aplica-se **depois** da correção do E-046 (opção C), que reorganiza `_ler_entrada` no mesmo ficheiro. Este plano refere funções e ramos, não linhas: vale para o código antes e depois do E-046.

## 1. Confirmação

**Confirmado**, pela leitura do código e por um ensaio.

Código (`app/rececao/leitura.py`, função `_ler_entrada`):

- Ramo da leitura dos bytes (`except OSError`): a mensagem é `f"Não foi possível ler o ficheiro: {exc}"`, isto é, um começo em português seguido do texto da exceção.
- Ramo do registo (`except Exception` à volta de `_registar_ficheiro` e do `commit`): a mensagem é `str(exc)`, sem mais nada.
- Auditoria `leitura_entrada`, no fim de `_ler_entrada`: o detalhe tem `erros: <número>`; os nomes dos ignorados estão lá, os dos erros não.
- O `ResultadoLeitura` só vive na memória (`app.state.ultima_leitura` em `app/web/main.py`, funções `_ciclo_leitura` e `ler_agora`): depois de um reinício, ou da leitura seguinte, os nomes com erro perdem-se. Na base fica só o número.

Ensaio do planeador (2026-11-29, `.venv\Scripts\python.exe -B -I`, script no scratchpad, fora do projeto): o texto destas exceções, tal como `str(exc)` o devolve.

| Origem provável em `_ler_entrada` | `str(exc)` |
|---|---|
| `read_bytes` sem permissão (ou de um caminho que não é ficheiro) | `[Errno 13] Permission denied: '<caminho>'` |
| `read_bytes` de um ficheiro apagado entre a listagem e a leitura | `[Errno 2] No such file or directory: '<caminho>'` |
| `mkdir` dentro de `arquivar`, com o caminho ocupado | `[WinError 183] <texto do Windows, na língua do sistema>: '<caminho>'` |
| Erro da base (SQLAlchemy sobre `sqlite3`), por exemplo base bloqueada ou tabela em falta | `(sqlite3.OperationalError) no such table: …` (seguido do SQL e de uma ligação `https://sqlalche.me/…`) |
| Exceção genérica do Python (por exemplo `KeyError` na validação) | `'x'` (só a chave, sem sentido para a equipa) |

As únicas exceções com texto da aplicação, em português, são as duas de `arquivar` ("O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: …" e "O ficheiro arquivado não confere com o SHA-256 lido: …"). O teste 6 da T1.6 (`test_arquivo_nao_sobrescreve`) passa por uma delas e só verifica o nome.

## 2. Causa

- **Código e plano.** `_ler_entrada` usa o texto da exceção como mensagem para a equipa, sem distinguir as exceções que a aplicação levanta (com texto em português) das do Python, do sistema ou da base. O `F1_plano.md` T1.6 dizia "vai para `erros`" sem dizer que texto; e definia a auditoria `leitura_entrada` como "contagens e nomes ignorados com o motivo", sem os erros. O código seguiu o plano nos dois pontos.
- **Porque importa.** O `CLAUDE.md` pede mensagens em português; a página `/` mostra estas mensagens em "Ficheiros que não foram recebidos". E um ficheiro da `entrada` que não foi recebido não deixa rasto na base com o nome: não há versão nem auditoria `rececao`, e a `leitura_entrada` só o conta.

Outros sítios com a mesma causa (texto técnico de uma exceção mostrado à equipa, ou falha sem rasto com o nome):

| Onde | Situação | Ação |
|---|---|---|
| `app/validacao/niveis.py`, `validar` (`erro_leitura = str(exc)`) | Vai para o `detalhe_tecnico` da ocorrência; a mensagem do N1 é corrigida no E-048 | Nenhuma neste erro (E-048) |
| `app/validacao/xsd.py`, `traduzir`, tipos não traduzidos ("Erro de estrutura: <texto do libxml2>") | Previsto na T1.8; os casos conhecidos estão todos traduzidos | Nenhuma (E-048, secção 2) |
| `app/web/main.py`, `ler_agora` (`POST /ler-entrada`), quando `ler_entrada` inteira falha (por exemplo, `entrada` inacessível ou base bloqueada na auditoria final) | Resposta 500 do FastAPI, em inglês | Corrigida pelo E-049 (tratador de `Exception`, página `erro.html` em português, com `log.exception`) |
| `app/web/main.py`, `_ciclo_leitura`, a mesma falha na leitura periódica | Só `log.exception` (consola); a página `/` continua a mostrar a leitura anterior, sem aviso | **Fora deste erro (observação para o gestor):** não é texto em inglês mostrado à equipa, mas a falha não fica visível na interface nem na base. Não há requisito que peça mais nesta fase; não se corrige aqui |
| `app/core/config.py` (`ConfiguracaoInvalida`) | Mensagens escritas pela aplicação, em português; o `UnicodeDecodeError` fica só como causa (`from exc`) | Nenhuma |

## 3. Passos

**Passo 1 — `app/rececao/leitura.py`.**

1. Exceção própria da receção, ao nível do módulo: `class ErroArquivo(OSError)`, com a docstring "Erro do arquivo com mensagem da aplicação, em português." É subclasse de `OSError` para a docstring de `arquivar` ("levanta `OSError`") continuar certa.
2. `arquivar`: as duas exceções que hoje são `OSError(...)` passam a `ErroArquivo(...)`, com os mesmos textos. Nada mais muda em `arquivar`.
3. Duas constantes de módulo com as mensagens para a equipa:
   - `MENSAGEM_LEITURA = "Não foi possível ler o ficheiro da pasta de entrada. Nenhuma versão foi criada; tenta-se de novo na próxima leitura. Verifique se o ficheiro está aberto noutro programa e se há permissão para o ler."`
   - `MENSAGEM_REGISTO = "Erro inesperado ao registar o ficheiro. Nenhuma versão foi criada; tenta-se de novo na próxima leitura. O detalhe técnico ficou na auditoria da leitura."`
4. Função auxiliar `_detalhe_tecnico(exc: BaseException) -> str`: `f"{type(exc).__name__}: {primeira}"`, em que `primeira` é a primeira linha não vazia de `str(exc)`; se não houver nenhuma, só `type(exc).__name__`. (A primeira linha chega para os casos da secção 1; o SQL e a ligação da SQLAlchemy ficam de fora.)
5. `_ler_entrada`: um dicionário local `tecnicos: dict[str, str]` (nome → detalhe técnico).
   - Ramo da leitura dos bytes (`except OSError as exc`): `resultado.erros.append((nome, MENSAGEM_LEITURA))` e `tecnicos[nome] = _detalhe_tecnico(exc)`.
   - Ramo do registo: antes do `except Exception`, um `except ErroArquivo as exc` que põe `(nome, str(exc))` em `erros`, sem detalhe técnico (o texto já é da aplicação). No `except Exception as exc`: `(nome, MENSAGEM_REGISTO)` em `erros` e `tecnicos[nome] = _detalhe_tecnico(exc)`.
   - Os erros do E-046 (dois nomes da mesma identidade) já têm mensagem em português e não têm detalhe técnico: não mudam.
6. Auditoria `leitura_entrada` (mesma função, no fim): o pedaço `erros: <n>` passa a `erros (<n>): <lista>`, em que `<lista>` é, para cada `(nome, mensagem)` de `resultado.erros`, `"<nome> (<mensagem>)"`, ou `"<nome> (<mensagem>; detalhe técnico: <tecnicos[nome]>)"` quando houver detalhe técnico, separados por `"; "`; sem erros, `nenhum` (o mesmo formato dos ignorados). O resto do detalhe (`novos: …; versões novas: …; sem alteração: …;` e os ignorados) mantém-se.

`ResultadoLeitura` (`erros` continua `list[tuple[str, str]]`), `_registar_ficheiro`, `arquivar` (salvo o tipo da exceção) e o template `lista.html` não mudam. A leitura dos bytes continua a fazer-se com `Path.read_bytes` (o teste 2 abaixo depende disso).

**Passo 2 — `tests/test_rececao.py`** (secção 6 ou 7; `monkeypatch` do `pytest`; `from app.rececao import leitura`).

1. `test_erro_inesperado_mensagem_em_portugues_e_auditoria_com_nome(tmp_path, monkeypatch)`: `config_temporaria`, `nova_base`, copiar o BA sintético para a `entrada`. Substituir `leitura.arquivar` por uma função que levanta `PermissionError(13, "Permission denied")`. Ler (`autor="teste"`). Verificar:
   - `[n for n, _ in r.erros] == [nome do BA]` e `r.novos == []`;
   - a mensagem é `leitura.MENSAGEM_REGISTO` e não contém `Permission denied` nem `Errno`;
   - 0 `Versao`;
   - a `Auditoria` `leitura_entrada` tem no `detalhe` o nome do BA, `erros (1)` e `Permission denied` (o detalhe técnico fica guardado).
   Antes do passo 1 falha: a mensagem é `[Errno 13] Permission denied` e o detalhe da auditoria só tem `erros: 1`.
2. `test_ficheiro_ilegivel_mensagem_em_portugues(tmp_path, monkeypatch)`: igual até à cópia. Substituir `pathlib.Path.read_bytes` por uma função que, quando `self.parent == cfg.pasta_entrada`, levanta `PermissionError(13, "Permission denied", str(self))` e, nos outros casos, chama o original. Ler. Verificar: um erro com o nome do BA e a mensagem `leitura.MENSAGEM_LEITURA`, sem `Permission denied` nem `Errno`; a auditoria `leitura_entrada` tem o nome e `Permission denied`. Antes do passo 1 falha (a mensagem acaba em `[Errno 13] Permission denied: '<caminho>'`).
3. `test_arquivo_nao_sobrescreve` (já existe): acrescentar que a mensagem do erro contém `não é sobrescrito` (o texto da aplicação passa sem ser trocado) e que a auditoria `leitura_entrada` tem o nome do ficheiro. Esta guarda passa nas duas versões do código quanto à mensagem; a da auditoria falha antes do passo 1.
4. `test_dois_nomes_do_mesmo_reporte_nao_criam_versoes` (E-046, já existe): acrescentar que o detalhe de cada `leitura_entrada` contém os dois nomes.

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa; os testes com a pasta plana mantêm 99 novos, 47 ignorados e 0 erros (o detalhe da `leitura_entrada` passa a dizer `erros (0): nenhum`).

O validador confirma que os testes 1 e 2 do passo 2 falham com o passo 1 desfeito (`str(exc)` e `f"Não foi possível ler o ficheiro: {exc}"` repostos).

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

`docs/planos/F1_plano.md`, T1.6: mensagens de `erros` em português, com o texto técnico só na auditoria; a auditoria `leitura_entrada` com os nomes dos erros; testes 10 e 11 novos (os 8 e 9 são os do E-046) e os testes 6 e 8 alargados.
