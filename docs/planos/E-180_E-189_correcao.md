# Plano de correção — E-180 e E-189 (as falhas do arquivo que não são «não confere» não têm teste)

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linhas do E-180 e do E-189; `docs/DECISOES.md`, secção "Correção E-178", E178-T1 (assumida, à espera de aprovação); `docs/planos/E-178_correcao.md` (modelo: o `os` do módulo `app.rececao.leitura` trocado por um falso; secções 3 e 5, passo 3); `app/rececao/leitura.py` (`arquivar`, `ErroArquivo`, `ErroArquivoNaoConfere`, `MENSAGEM_REGISTO`, `_ler_entrada`); `app/correcao/gravacao.py` (`_gravar`: os três ramos `except` à volta de `arquivar`; `Recusa`, `codigo_http` 409 por omissão); `tests/test_correcao_gravacao.py` (`Ambiente`, `instantaneo`, `_recusada`, secção `# 19b`); `tests/test_rececao.py` (secção 6.1: `_OsQueEstraga`, `_OsQueFalha`, `_ficheiros_do_arquivo`, `_base`, `_detalhe_da_leitura`); `docs/planos/F4a_plano.md` (5.6 e testes 19 e 19a); `docs/planos/F1_plano.md` (T1.6, testes 10 a 13).
> Âmbito do `criador`: só `tests/test_correcao_gravacao.py` e `tests/test_rececao.py` (os dois `w/lf`: manter LF; escrever com `newline=""` ou em modo binário, E-153). **Nada muda em `app/`.** Localiza-se tudo pelo nome da função ou do título da secção, não pela linha.
> Nenhum teste novo toca a `entrada` real, o OneDrive, a rede ou a base do posto: todos usam `tmp_path`, `config_temporaria` e o `Ambiente` de `tests/test_correcao_gravacao.py`.

## 1. Confirmação

**E-180.** Lido em `app/correcao/gravacao.py`, `_gravar`, à volta de `arquivar(dados, sha, ctx.ident, config.pasta_arquivo)`:

- `except ErroArquivoNaoConfere as erro:` (E-178, com teste: `test_correcao_cujo_arquivado_nao_confere_e_recusada_apagada_e_registada`);
- `except ErroArquivo as erro:` → `Recusa(f"{erro} Nada foi gravado.")`;
- `except OSError:` → `Recusa("Não foi possível gravar no arquivo. Nada foi gravado.")`.

Nenhum ficheiro de `tests/` contém "Não foi possível gravar no arquivo" nem "Nada foi gravado." (procura do planeador, 2026-12-05); o único teste que provoca uma falha de `arquivar` em `gravar` é o do `ErroArquivoNaoConfere`. O validador confirmou em 2026-12-05 que a suite completa passa com cada um dos dois ramos trocado por `except ValueError` (linha do E-180).

**E-189.** Lido em `app/rececao/leitura.py`, `arquivar`: depois do `os.replace`, `lido = _sha256(destino.read_bytes())` fora de qualquer `try`. Uma releitura que levanta `OSError` sai de `arquivar` sem chegar ao `os.remove`: é a E178-T1. Os testes da secção 6.1 de `tests/test_rececao.py` e da secção `# 19b` de `tests/test_correcao_gravacao.py` só provocam uma cópia que se lê e não confere (`_OsQueEstraga`) ou um `replace` que falha (`_OsQueFalha`); nenhum faz falhar a releitura. A mutação que engole o `OSError` e apaga a cópia sobrevive (validador, reverificação de E-178 a E-183, N1).

**Sonda do planeador** (2026-12-05, Python 3.12 do `.venv`, só no scratchpad, sem mudar nada no projeto): com o `os` de `app.rececao.leitura` trocado por um falso cujo `replace` faz a troca verdadeira e depois tranca o destino com `msvcrt.locking` num descritor aberto à parte, `arquivar(b"<BA/>", …)`:

- levanta `PermissionError` (`[Errno 13] Permission denied`), que não é `ErroArquivoNaoConfere`;
- o `remove` do falso não é chamado;
- depois de soltar o bloqueio, o destino existe, com o SHA-256 certo, e é o único ficheiro do arquivo (nenhum temporário);
- uma segunda chamada a `arquivar`, sem o falso, devolve o caminho relativo sem escrever (ramo "mesmo SHA-256").

Na mesma sonda, com o ficheiro trancado, `os.remove` levanta `PermissionError` (`winerror` 32). Uma pasta no lugar do destino também faz falhar a releitura (secção 3.2).

## 2. Causa

A mesma nos dois erros: **o plano original não pedia teste para as falhas do arquivo que não são «não confere»**.

- `docs/planos/F4a_plano.md`, 5.6, passo (3), diz "e só então `arquivar`", sem dizer o que `gravar` faz quando `arquivar` falha. A lista de testes (17 a 26) tem o 19a (E-128) e não tem nenhum caso de `arquivar` a falhar. O 19b (E-178) foi escrito no ficheiro de teste, mas não entrou na lista do `F4a_plano.md` (observação, secção 7).
- A E178-T1 foi decidida pelo `criador` ao executar o passo 3 do `docs/planos/E-178_correcao.md`. O plano dizia, na secção 3.1, que esse caso ficava "como hoje" e que mudá-lo pedia "um teste e uma mutação", mas não pediu o teste para o caso que ficava. A falha está no plano do E-178, que é deste planeador.

**A mesma causa afeta outros sítios?**

- `app/envio/validados.py` (E-174, F5-T16): a cópia ilegível em `validados` é tratada como não conferida, e os testes desse plano (T5, T6) cobrem-na. Não é o caso aqui.
- `_ler_entrada` não precisa de teste novo: o `except Exception` → `MENSAGEM_REGISTO` já tem `test_erro_inesperado_mensagem_em_portugues_e_auditoria_com_nome` e `test_falha_ao_gravar_no_arquivo_nao_cria_versao_nem_deixa_temporario`. O teste novo da receção (passo 2) serve para fixar a E178-T1 em `arquivar`, não o ramo da leitura.

## 3. Escolhas

### 3.1 Como provocar cada falha

Como no E-178, troca-se o `os` **do módulo** `app.rececao.leitura` por um falso que delega no verdadeiro (`__getattr__`) e só muda o `replace` e, quando é preciso, o `remove`. `gravar` chama o `arquivar` de `app.rececao.leitura`, que usa esse `os`. Não se troca o `os` global, o `pathlib` nem a função `arquivar`.

| Ramo | Como se provoca | Fonte do comportamento esperado |
|---|---|---|
| `except OSError` em `gravar` (E-180) | `replace` que levanta `PermissionError` sem fazer nada (como o `_OsQueFalha` da receção) | o próprio ramo; F4a-T5 e F4a-T7 ("recusado, não grava nada", docstring de `gravar`) |
| `except ErroArquivo` em `gravar` (E-180) | o destino já existe com outro conteúdo. O caminho tem o SHA-256 dos bytes gerados, que o teste não sabe calcular. Por isso, uma primeira tentativa com o `replace` que falha regista o destino que `arquivar` pediu, o teste escreve lá outros bytes e repõe o `os` verdadeiro | `arquivar`, ramo "já existe com conteúdo diferente e não é sobrescrito" (F1-D3; `test_arquivo_nao_sobrescreve`) |
| releitura que levanta `OSError` (E-189), na receção e em `gravar` | `replace` que faz a troca verdadeira e depois tranca o destino (`msvcrt.locking`) até o teste o soltar | E178-T1 |

### 3.2 Releitura que falha: porquê o bloqueio e não outra forma

- **Escolhido: trancar o destino** (`msvcrt.locking` num descritor aberto pelo falso, depois do `os.replace` verdadeiro). Imita o caso real (outro programa, por exemplo o antivírus, com o ficheiro aberto). O destino fica um ficheiro com os bytes certos, e o teste pode afirmar o que a E178-T1 diz: "o destino fica". Só Windows, como o projeto (`CLAUDE.md`: PowerShell 5.1, Gestor de Credenciais do Windows): `import msvcrt` faz-se dentro do método do falso, para o módulo de teste continuar a importar-se noutro sistema.
- Recusado: pôr uma pasta no lugar do destino. Falha a releitura em qualquer sistema, mas o "destino" que fica é uma pasta, não o arquivado. Assim não se afirma que a cópia gravada ficou nem que a leitura seguinte a aproveita.
- Recusado: trocar `leitura._sha256` por uma função que levanta `OSError`. Fica presa à ordem das chamadas (o módulo usa `_sha256` também nos dados da `entrada`), e a releitura do disco não chega a falhar (é a alternativa que o E-174 e o E-178 recusaram).
- Recusado: trocar `pathlib.Path.read_bytes`. Muda o `pathlib` de todo o processo, e o `read_bytes` lê também a `entrada` e a base de testes.

O falso tem de soltar o bloqueio e fechar o descritor antes de o teste ler o arquivo e antes da limpeza do `tmp_path`: o teste chama `falso.soltar()` num `finally`.

### 3.3 A E178-T1 está assumida, não aprovada

O teste do E-189 fixa o comportamento de hoje e diz no docstring que segue a E178-T1, "assumida, à espera de aprovação". Se a pessoa decidir o contrário (a cópia ilegível tratada como não conferida, como em `validados`), mudam `arquivar` e estes dois testes, com plano próprio. Não há escolha nova neste plano: nada vai para `docs/DUVIDAS.md`.

## 4. Passos (criador)

### Passo 1 — `tests/test_correcao_gravacao.py` (E-180 e E-189)

Secção nova a seguir a `test_correcao_cujo_arquivado_nao_confere_e_recusada_apagada_e_registada` (fim da `# 19b`) e antes de `# 20`, com o título `# 19c (E-180, E-189) falhas do arquivo que não são «não confere»`. Os imports `os`, `pathlib`, `hashlib` e `leitura` já existem. Classes de apoio locais (os ficheiros de teste do projeto não importam uns dos outros):

```python
class _OsQueFalha:
    """O `os` de app.rececao.leitura com um `replace` que regista o destino e falha sem fazer nada; o resto é o
    verdadeiro."""

    def __init__(self):
        self.destinos: list[pathlib.Path] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        self.destinos.append(pathlib.Path(destino))
        raise PermissionError(13, "ficheiro aberto noutro programa (teste)")


class _OsQueTranca:
    """O `os` de app.rececao.leitura com um `replace` que faz a troca verdadeira e depois tranca o destino (como outro
    programa com o ficheiro aberto): a releitura em `arquivar` levanta `OSError`. O `remove` é o verdadeiro, registado
    em `apagados`. `soltar()` tira o bloqueio; chama-se sempre num `finally`. Só Windows, como o projeto."""

    def __init__(self):
        self.destinos: list[pathlib.Path] = []
        self.apagados: list[pathlib.Path] = []
        self._fd = None
        self._tamanho = 0

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        import msvcrt

        os.replace(origem, destino)
        self.destinos.append(pathlib.Path(destino))
        self._fd = os.open(destino, os.O_RDWR | os.O_BINARY)
        self._tamanho = max(1, os.fstat(self._fd).st_size)
        msvcrt.locking(self._fd, msvcrt.LK_NBLCK, self._tamanho)

    def remove(self, caminho):
        self.apagados.append(pathlib.Path(caminho))
        os.remove(caminho)

    def soltar(self):
        import msvcrt

        if self._fd is not None:
            os.lseek(self._fd, 0, os.SEEK_SET)
            msvcrt.locking(self._fd, msvcrt.LK_UNLCK, self._tamanho)
            os.close(self._fd)
            self._fd = None
```

Constante: `OUTRO = b"<outro/>"`.

**1a. `test_falha_ao_gravar_no_arquivo_e_recusada_e_nada_muda(amb, monkeypatch)`** (ramo `except OSError`):

- `antes = amb.instantaneo()`; `falso = _OsQueFalha()`; `monkeypatch.setattr(leitura, "os", falso)`;
- `r = _recusada(amb.gravar({A_111: "10.00"}), 409)`;
- afirmar: `len(falso.destinos) == 1`; `r.motivo == "Não foi possível gravar no arquivo. Nada foi gravado."`; `amb.instantaneo() == antes` (versões, alterações, auditoria, estado, arquivo e `entrada` iguais; o `instantaneo` só conta ficheiros, e as pastas vazias que o `mkdir` de `arquivar` criou não contam).

**1b. `test_destino_do_arquivo_com_outro_conteudo_e_recusado_e_nao_se_sobrescreve(amb, monkeypatch)`** (ramo `except ErroArquivo`):

- `falso = _OsQueFalha()`; `monkeypatch.setattr(leitura, "os", falso)`; `_recusada(amb.gravar({A_111: "10.00"}), 409)`; `destino = falso.destinos[0]` (uma só chamada);
- `monkeypatch.setattr(leitura, "os", os)`; `destino.write_bytes(OUTRO)` (a pasta já existe: o `mkdir` de `arquivar` corre antes do `replace`);
- `antes = amb.instantaneo()`; `r = _recusada(amb.gravar({A_111: "10.00"}), 409)`;
- afirmar: `r.motivo == f"O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: {destino} Nada foi gravado."`; `destino.read_bytes() == OUTRO`; `amb.instantaneo() == antes`.

**1c. `test_arquivado_que_nao_se_rele_e_recusado_sem_remocao_e_fica_no_arquivo(amb, monkeypatch)`** (E-189 em `gravar`; E178-T1). Docstring: "E178-T1 (assumida, à espera de aprovação): a releitura que levanta `OSError` sai pelo `except OSError` de `gravar`, sem remoção; o destino fica no arquivo. Se a pessoa decidir o contrário, este teste muda."

- `antes = amb.instantaneo()`; `falso = _OsQueTranca()`; `monkeypatch.setattr(leitura, "os", falso)`;
- `try: r = _recusada(amb.gravar({A_111: "10.00"}), 409)` / `finally: falso.soltar()`;
- afirmar: `len(falso.destinos) == 1`; `destino = falso.destinos[0]`; `falso.apagados == []`; `r.motivo == "Não foi possível gravar no arquivo. Nada foi gravado."`; `destino.exists()` e `hashlib.sha256(destino.read_bytes()).hexdigest() == destino.parent.name` (a cópia que ficou tem os bytes que se quiseram gravar: a pasta tem o nome do SHA-256, F1-D3);
- `relativo = destino.relative_to(amb.config.pasta_arquivo).as_posix()`; `amb.instantaneo() == {**antes, "arquivo": sorted(antes["arquivo"] + [(relativo, destino.parent.name)])}`. Só o arquivo ganha esse ficheiro; versões, alterações, auditoria (nenhuma `arquivo_nao_confere`), estado e `entrada` ficam iguais.

*Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_correcao_gravacao.py` passa com o `app/` de hoje (3 testes a mais).

### Passo 2 — `tests/test_rececao.py` (E-189 na receção)

Na secção 6.1, a seguir a `test_falha_ao_gravar_no_arquivo_nao_cria_versao_nem_deixa_temporario` e antes de `# 7. auditoria`: uma classe `_OsQueTranca` igual à do passo 1 e o teste

**2a. `test_arquivado_que_nao_se_rele_sai_sem_remocao_e_o_destino_fica(tmp_path, monkeypatch)`**, com o mesmo docstring da E178-T1 do 1c:

- `cfg = config_temporaria(tmp_path)`; `fabrica = nova_base(cfg)`; `origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)`; `sha` dos bytes de `origem`; `relativo = f"2026/001/{sha}/{origem.name}"`; `destino = cfg.pasta_arquivo / "2026" / "001" / sha / origem.name`; `entrada_antes = impressoes(cfg.pasta_entrada)`; `base_antes = _base(fabrica)`;
- `falso = _OsQueTranca()`; `monkeypatch.setattr(leitura, "os", falso)`; `try: r = ler_entrada(cfg, fabrica, autor="teste")` / `finally: falso.soltar()`;
- afirmar:
  - `falso.destinos == [destino]` e `falso.apagados == []`;
  - `r.erros == [(origem.name, leitura.MENSAGEM_REGISTO)]` e `r.novos == r.versoes_novas == r.sem_alteracao == []`;
  - `_base(fabrica) == base_antes`;
  - na base, 0 auditorias `arquivo_nao_confere`; `_detalhe_da_leitura(sessao)` contém `origem.name` e "PermissionError";
  - `_ficheiros_do_arquivo(cfg.pasta_arquivo) == {relativo: sha}`: o destino fica, com os bytes certos, sem temporário;
  - `impressoes(cfg.pasta_entrada) == entrada_antes`;
- depois, sem o falso (`monkeypatch.setattr(leitura, "os", os)`), `r2 = ler_entrada(cfg, fabrica, autor="teste")`. Afirmar:
  - `r2.erros == []` e `r2.novos == [origem.name]`;
  - a única `Versao` tem `(sha256, caminho_arquivo) == (sha, relativo)`;
  - `_ficheiros_do_arquivo(cfg.pasta_arquivo) == {relativo: sha}`.

  É o ramo "mesmo SHA-256 → não grava" de `arquivar`, já existente: o destino que ficou não bloqueia a leitura seguinte.

*Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py` passa com o `app/` de hoje (1 teste a mais).

### Passo 3 — suite completa

`& .\.venv\Scripts\python.exe -m pytest`: o total anterior mais 4, 0 falhados, nenhum saltado a mais. `git status --porcelain app/` igual ao de antes (nada muda em `app/`).

## 5. Verificação pelo validador

1. A suite completa, como no passo 3.
2. **Mutações numa cópia do projeto no scratchpad** (E-156), uma de cada vez. `app/correcao/gravacao.py` e `app/rececao/leitura.py` estão em CRLF na árvore de trabalho (`w/crlf`, `docs/planos/E-178_correcao.md`): manter os fins de linha. Corre-se na cópia `tests\test_correcao_gravacao.py tests\test_rececao.py`.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M1 (E-180) | `gravar`: `except ErroArquivo as erro:` → `except ValueError as erro:` (o `ErroArquivo` cai no `except OSError`) | 1b (a mensagem passa a "Não foi possível gravar no arquivo. Nada foi gravado.") |
| M2 (E-180) | `gravar`: `except OSError:` → `except ValueError:` | 1a e 1c (o `PermissionError` sai de `gravar`); também 1b, na primeira tentativa |
| M3 (E-189) | `arquivar`: `lido = _sha256(destino.read_bytes())` → `try:` / `    lido = _sha256(destino.read_bytes())` / `except OSError:` / `    lido = None` (engole o `OSError`; com `lido != sha256`, segue para o `os.remove` e o `ErroArquivoNaoConfere`) | 1c (`falso.apagados`; a mensagem e a auditoria `arquivo_nao_confere`) e 2a (`falso.apagados`; a mensagem não é a `MENSAGEM_REGISTO`; a auditoria). Com o ficheiro trancado, o `os.remove` verdadeiro falha (`winerror` 32, sonda da secção 1), e o erro sai com a mensagem "Não foi possível apagar a cópia errada"; os testes falham na mesma, pelo `apagados` |
| M4 (E-189, controlo do mesmo critério) | como M3, mas no `except OSError:` `return relativo` (engole o `OSError` e aceita a cópia sem a conferir) | 1c (grava-se uma versão) e 2a (é recebido, `r.novos == [origem.name]`) |

M1 e M2 são as do E-180, as que a linha do erro diz que sobrevivem. M3 é a do E-189. M4 não foi pedida: a E178-T1 também a exclui ("a exceção sai como antes"). **Nenhuma foi experimentada pelo planeador** (a sonda da secção 1 só verificou o comportamento de hoje); se alguma sobreviver, é para relatar, não para adaptar o teste.

3. Leitura dos testes:
   - os testes novos só trocam o `os` do módulo `app.rececao.leitura`, nunca o `os` global, o `pathlib` nem `arquivar`;
   - o bloqueio solta-se sempre num `finally`;
   - 1c e 2a dizem no docstring que fixam a E178-T1, assumida;
   - nenhum teste novo usa `tests/fixtures_reais/`;
   - nada mudou em `app/`.

## 6. Condições de paragem

- Com o `app/` de hoje, algum teste novo falha: pára e relata (a sonda da secção 1 diz que não devia).
- `falso.destinos` não tem exatamente uma chamada: pára e relata (o código mudou a forma de escrever no arquivo).
- O `msvcrt.locking` não faz falhar o `read_bytes` no PC do `criador` (o teste 1c ou 2a não chega ao `except OSError`): pára e relata; não se troca de meio sem plano.
- Para um teste passar seria preciso mudar `app/`: pára e relata.

## 7. Plano original

Aplicado pelo planeador com este plano (2026-12-05):

- `docs/planos/F4a_plano.md`, lista de testes: acrescentado o 19c a seguir ao 19a. Texto: "(E-180, E-189) Falhas do arquivo que não são «não confere» → 409 com a mensagem de cada ramo de `gravar`. Um `replace` que falha dá «Não foi possível gravar no arquivo. Nada foi gravado.» e nada muda. Um destino que já existe com outro conteúdo dá «… não é sobrescrito: <destino> Nada foi gravado.» e não se sobrescreve. Uma releitura que levanta `OSError` dá a mesma mensagem do `replace` que falha, sem remoção, e o destino fica no arquivo (E178-T1, assumida)."
- `docs/planos/F1_plano.md`, T1.6: na descrição de `arquivar`, a frase sobre a releitura que levanta `OSError` (E178-T1, assumida) e o teste 14.
- `docs/PLANO.md`, linha T1.6 ("Testes: …"): o mesmo caso.

Observação, fora do âmbito deste plano: a lista de testes do `F4a_plano.md` também não tem o 19b (E-178), que está no ficheiro de teste. A sessão principal decide se se acrescenta (correção direta de documento).
