# Plano de correção — E-174 (a conferência do SHA-256 da cópia em `validados` não tem teste)

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-174; `docs/PLANO.md`, linha T5.7 (tabela da Fase 5); `docs/planos/F5_plano.md`, secção 9.1; `app/envio/validados.py` (`_preparar`, bloco `if escrever:`; `ErroPreparacao`); `app/rececao/leitura.py` (`arquivar`, `BLOQUEIO`); `tests/test_envio_validados.py` (`Amb`, `amb`, `_recusa`, `test_arquivo_que_nao_confere_com_o_sha256_e_recusado`); `tests/conftest.py` (`impressoes`).
> Âmbito: só `tests/test_envio_validados.py` (fins de linha LF, como o ficheiro tem; E-153). **Nada muda em `app/`** nos passos 1 e 2; o passo 3 depende da decisão da secção 4. Localiza-se tudo pelo nome da função, não pela linha.
> Nenhum teste novo toca a `entrada` real, o OneDrive, a rede ou a base do posto: todos usam o `amb` (`config_temporaria`, pastas e base temporárias).

## 1. Confirmação

Confirmado em 2026-12-04 numa cópia de `app/`, `tests/` (sem `fixtures_reais`), `docs/webservice/` e `pytest.ini` no scratchpad (`python -B -m pytest -p no:cacheprovider`; as mutações aplicadas e repostas na cópia, nunca na árvore real):

- Nenhum teste de `tests/` provoca uma cópia que não confere: a única asserção com "não confere com o SHA-256" (`test_arquivo_que_nao_confere_com_o_sha256_e_recusado`) é a do original arquivado (`lido != ultima.sha256`), que recusa antes de escrever.
- Com `tests/test_envio_validados.py` (24 casos), sobrevivem: M3c (`if escrito_sha != ultima.sha256:` → `if False:`), M3d (`escrito_sha = _sha256(dados)`), M3e (`escrito_sha = ultima.sha256`) e M3h (a conferência passa para depois do `sessao.commit()`).
- Uma sonda com o `os` do módulo substituído (secção 3) mata as quatro e mostra o comportamento de hoje depois da falha: `ErroPreparacao`, `codigo_http` 409, mensagem "O ficheiro gravado em validados não confere com o SHA-256 da versão: <destino>. O estado do ficheiro não mudou."; estado, linhas de `preparacao`, `envio`, `auditoria` e `versao`, `entrada` e arquivo iguais aos de antes; em `validados`, só o nome oficial, **com o conteúdo que não confere** (com e sem ficheiro anterior; no caso da substituição confirmada, o ficheiro anterior deixou de existir).

## 2. Causa

A T5.7 (`docs/PLANO.md`) pede que a cópia "confere o SHA-256", mas a sua lista de testes ("Testes: …") não tem nenhum caso em que a cópia não confere, e o `F5_plano.md` 9.1 remete para essa lista. A conferência ficou escrita e sem teste. A falha está no plano original (secção 7).

**A mesma causa afeta:**

1. **O caminho do `OSError` no mesmo bloco** (`except OSError:` → "Não foi possível gravar …", e o `finally` que apaga o temporário). Sem teste: as mutações M4a (o `finally` deixa de apagar o temporário) e M4b (`except OSError:` → `except ValueError:`) sobrevivem aos 24 casos; a sonda do passo 2 mata as duas. Entra neste plano (passo 2): mesmo ficheiro de teste, mesmo meio de provocação, comportamento definido.
2. **`arquivar` em `app/rececao/leitura.py`** (`if _sha256(destino.read_bytes()) != sha256: raise ErroArquivo(...)`, a conferência que a T5.7 manda imitar). Sem teste: a mutação `if False:` não muda o resultado dos testes da cópia (os mesmos 26 falhados por falta de `dados\` e `scripts\` na cópia, 1338 passados, com e sem a mutação; nenhum teste procura "O ficheiro arquivado não confere"). **Fora do âmbito deste plano** (outro módulo, outro ficheiro de teste): a sessão principal decide se o regista como erro novo. O mesmo meio serve (`monkeypatch.setattr(leitura, "os", _OsQueEstraga(...))`; o `leitura` usa `os` também no `_listar`, e por isso o falso tem de delegar no `os` real).

## 3. Escolha: como provocar uma escrita que não confere

### 3.1 Escolhido: substituir o `os` do módulo por um falso cujo `replace` estraga o destino

No teste, uma classe de apoio:

```python
class _OsQueEstraga:
    """Faz o os.replace verdadeiro e depois escreve outros bytes no destino: simula um ficheiro em validados que,
    depois de gravado, já não tem os bytes da versão (outro PC ou outro programa a escrever no mesmo nome na
    partilha, D-55; falha do disco ou da rede). O resto do os é o verdadeiro."""

    def __init__(self, conteudo: bytes):
        self.conteudo = conteudo
        self.destinos: list[Path] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        os.replace(origem, destino)
        self.destinos.append(Path(destino))
        Path(destino).write_bytes(self.conteudo)
```

e `monkeypatch.setattr(modulo_validados, "os", _OsQueEstraga(ESTRAGADO))`, com `import app.envio.validados as modulo_validados` (o nome `validados` já é um método do `Amb`) e `ESTRAGADO = b"<estragado/>"`.

Porquê:

- O disco fica mesmo diferente da versão, que é a condição que a conferência existe para apanhar. O teste não depende de como nem de quantas vezes se calcula o SHA-256: mata M3c, M3d (calcular sobre `dados`, que estão certos), M3e (não ler o destino) e M3h (conferir depois de gravar a base).
- A troca é só no módulo `app.envio.validados` (atributo `os` do módulo); o `os` do resto do processo (pytest, SQLite, `leitura`) não muda.
- Se o código deixar de usar `os.replace` (por exemplo, `shutil.copy`), o falso não é chamado e o teste falha às claras (asserção `falso.destinos == [destino]`), em vez de passar sem ver nada.

### 3.2 Alternativas recusadas

- **Substituir `_sha256` por uma função que mente na chamada depois da escrita:** presa à ordem e ao número de chamadas (uma ou duas antes da escrita, consoante já exista ficheiro em `validados`); o disco fica certo, por isso o teste nada pode afirmar sobre o que ficou em `validados`; não simula a falha real.
- **Substituir `Path.write_bytes` (ou `Path.read_bytes`) na classe `Path`:** muda o `pathlib` de todo o processo durante a chamada (o `read_bytes` é usado também para ler o arquivo, o que estragaria a conferência do original antes de chegar à escrita).
- **`monkeypatch.setattr(os, "replace", …)`:** muda o `os.replace` de todo o processo.
- **Escrever de facto noutro processo ou noutra thread durante a preparação:** não determinístico.

## 4. Comportamento depois da falha: o que está definido e o que não está

**Definido** (T5.7: "confere o SHA-256"; "regista na base a versão que ficou pronta e uma linha de auditoria …; estado `PRONTO`" só depois de a cópia conferir; a mensagem do código "O estado do ficheiro não mudou"; a escrita "por um ficheiro temporário e `os.replace`"; o `ErroPreparacao`, cuja docstring dá 409 aos "ficheiros que não o permitem"). O teste do passo 1 afirma:

- `ErroPreparacao` com `codigo_http == 409`, e a mensagem contém "O ficheiro gravado em validados não confere com o SHA-256 da versão", o caminho do destino (`str(amb.config.pasta_validados / NOME)`) e "O estado do ficheiro não mudou";
- o estado continua o de antes (`VALIDO`);
- nenhuma linha de `preparacao`, nenhuma auditoria `preparacao` (nem nenhuma outra: o total da auditoria não muda), nenhum `envio`, as versões iguais;
- a `entrada` e o arquivo iguais (SHA-256 e data de modificação);
- em `validados`, nenhum ficheiro além do nome oficial (sem temporários `.<hex>.tmp`).

**Não definido: o que fica em `validados\<nome oficial>`.** A T5.7, o `F5_plano.md` e o MEGA_PROMPT (§7.4, §8.6) não dizem. Hoje (secção 1) fica a cópia que não confere, e, se era uma substituição confirmada, o ficheiro anterior já não existe e nada na base o regista. Isto toca a T5.7 ("só o substitui com confirmação explícita, que mostra os dois SHA-256 e **fica na auditoria**": a substituição aconteceu e não ficou na auditoria) e a pasta `validados` como pasta dos "ficheiros prontos para entrega" (MEGA_PROMPT §5, ponto 4; §8.6: "só se envia a partir de `validados`"). Não é matéria contabilística nem leitura da norma; a sessão principal decide se pergunta à pessoa. **O planeador não escolhe.**

Factos comuns às opções: em nenhuma o ficheiro segue pelo envio da aplicação (o estado não é `PRONTO`; a guarda da T5.4 confere os bytes de `validados` com a última `preparacao`, `F5_plano.md` 9.2). O `BLOQUEIO` é um `threading.Lock` (`app/rececao/leitura.py`): vale só dentro de um processo, e outro PC pode escrever o mesmo nome em `validados` ao mesmo tempo (D-55); nesse caso, o conteúdo "que não confere" é a cópia legítima do outro PC.

| Opção | O que fica em `validados` | Muda `app/`? | Prós | Contras | Asserção a acrescentar no passo 3 |
|---|---|---|---|---|---|
| (a) como hoje | a cópia que não confere, com o nome oficial | não | nada a mudar; a mensagem diz o caminho; a preparação seguinte pede confirmação e mostra o SHA-256 estranho; não apaga a cópia de outro PC | fica um ficheiro errado com o nome oficial na pasta dos prontos (risco para quem o use fora da aplicação, por exemplo no portal); numa substituição confirmada, o anterior desaparece sem auditoria | `(pasta / NOME).read_bytes() == ESTRAGADO`; e, com ficheiro anterior, a preparação seguinte sem o falso devolve `ConfirmacaoNecessaria` com `sha256_existente == _sha(ESTRAGADO)` |
| (a') como (a), mais auditoria da tentativa | igual a (a) | sim: uma ação de auditoria nova (por exemplo `preparacao_falhada`) com destino, SHA-256 esperado, SHA-256 lido e, se houve substituição confirmada, o SHA-256 substituído; `commit` sem `preparacao` e sem mudar o estado | a substituição fica na auditoria (T5.7); nada se apaga | código novo num caminho de falha; a asserção "o total da auditoria não muda" do passo 1 passa a "mais uma linha, dessa ação" | a de (a), mais uma auditoria da ação nova com os SHA-256 no detalhe |
| (b) apagar a cópia que não confere | nada com esse nome | sim | não fica ficheiro errado na pasta dos prontos | numa substituição confirmada, o anterior perde-se na mesma; se o conteúdo veio de outro PC, apaga a cópia legítima dele; o apagar também pode falhar (mensagem própria) | `not (pasta / NOME).exists()` |
| (c) repor o que lá estava | o ficheiro anterior (se havia) ou nada | sim: guardar os bytes do existente (já lidos para comparar) e, se não confere, repô-los por temporário e `os.replace` (ou apagar, se não havia) | `validados` fica como antes da tentativa; nenhuma perda | mais código; se veio de outro PC, sobrescreve a cópia dele; a reposição também pode falhar | sem ficheiro anterior, `not (pasta / NOME).exists()`; com ele, `read_bytes() == OUTRO` |

Com qualquer opção, o E-174 fecha com os passos 1 e 2: a M3c morre pelo que está definido. A decisão sobre `validados` não bloqueia este plano; o passo 3 só corre depois dela.

## 5. Passos (criador)

Todos em `tests/test_envio_validados.py`, numa secção nova a seguir a "conferências do arquivo e do caminho", com o título `# T5.7: cópia em validados que não confere ou que não se grava (E-174)`. Imports novos no topo: `os`, `from pathlib import Path`, `import app.envio.validados as modulo_validados`.

1. **Cópia que não confere.** A classe `_OsQueEstraga` da secção 3.1, a constante `ESTRAGADO = b"<estragado/>"` e `test_copia_que_nao_confere_em_validados_e_recusada(amb, monkeypatch, presente)`, parametrizado com `presente` `False` (nada em `validados`) e `True` (em `validados` já está `OUTRO = construtor.dtas(registos={"DTAS111": {"Excecoes": "9.00"}})` e o pedido leva `substituir_sha256=_sha(OUTRO)`, a substituição confirmada). Passos do teste:
   - preparar o caso (com `presente`, criar a pasta e escrever `OUTRO`); `antes = amb.instantaneo()`;
   - `falso = _OsQueEstraga(ESTRAGADO)`; `monkeypatch.setattr(modulo_validados, "os", falso)`;
   - `with pytest.raises(ErroPreparacao) as erro: amb.preparar(**kw)`;
   - afirmar tudo o que a secção 4 dá como definido: `codigo_http == 409`; as três partes da mensagem; `falso.destinos == [amb.config.pasta_validados / NOME]`; `amb.estado() == "VALIDO"`; `amb.preparacoes() == []`; `amb.auditoria("preparacao") == []`; o `instantaneo()` de depois igual ao de antes em todas as chaves menos `validados`; `[n for n in amb.validados() if n != NOME] == []`;
   - um comentário a dizer que o conteúdo de `validados\<nome>` não se afirma até à decisão da secção 4 deste plano (E-174).

   *Verificação:* `pytest tests\test_envio_validados.py` passa com o `app/` de hoje (os 24 casos de hoje, mais 2 deste passo e 2 do passo 2: 28); M3c, M3d, M3e e M3h falham (secção 6).
2. **Falha ao gravar (mesma causa, caminho do `OSError`).** Uma classe `_OsQueFalha` (delega no `os` como a anterior; `replace` conta as chamadas e levanta `PermissionError(13, "ficheiro aberto noutro programa (teste)")`) e `test_falha_ao_gravar_em_validados_e_recusada_e_nada_muda(amb, monkeypatch, presente)`, com a mesma parametrização. Aqui o comportamento está todo definido (a escrita por temporário e `os.replace` deixa o destino intacto se a troca falhar; o `finally` apaga o temporário): `erro = _recusa(amb, **kw)` (409 e o `instantaneo()` inteiro igual, `validados` incluído: sem temporário e, com `presente`, ainda com `OUTRO`); `falso.chamadas == 1`; a mensagem contém "Não foi possível gravar" e o caminho do destino.

   *Verificação:* passa com o `app/` de hoje; M4a e M4b falham (secção 6).
3. **Só depois da decisão da secção 4** (a sessão principal indica a opção): acrescentar ao teste do passo 1 a asserção da coluna da opção escolhida. Se a opção mudar `app/` ((a'), (b) ou (c)), não é este passo: pede plano próprio (muda o que a aplicação grava).
4. `pytest` completo: o total anterior mais 4, 0 falhados, 0 saltados a mais.

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais 4, 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, em `app/envio/validados.py` da cópia (LF), correndo `tests\test_envio_validados.py` na cópia:

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M3c | `if escrito_sha != ultima.sha256:` → `if False:` | `test_copia_que_nao_confere_…` (os dois casos) |
| M3d | `escrito_sha = _sha256(destino.read_bytes())` → `escrito_sha = _sha256(dados)` | o mesmo |
| M3e | `escrito_sha = _sha256(destino.read_bytes())` → `escrito_sha = ultima.sha256` | o mesmo |
| M3h | tirar o bloco `if escrito_sha != ultima.sha256: raise …` do sítio e pô-lo logo a seguir ao último `sessao.commit()`, guardado por `if escrever and …` | o mesmo (estado `PRONTO` e uma linha de `preparacao`) |
| M4a | no `finally` da escrita, `if temporario.exists(): temporario.unlink()` → `pass` | `test_falha_ao_gravar_…` (os dois casos: fica o temporário) |
| M4b | `except OSError:` (o da escrita) → `except ValueError:` | `test_falha_ao_gravar_…` (os dois casos: sai `PermissionError` em vez de `ErroPreparacao`) |

3. Leitura: os testes novos só trocam o `os` do módulo `app.envio.validados` (nunca o `os` global nem o `pathlib`); o teste do passo 1 não afirma o conteúdo de `validados\<nome>` (até à decisão) e diz isso num comentário.

As sete foram experimentadas pelo planeador na cópia do scratchpad (secção 1), com sondas equivalentes aos passos 1 e 2: M0 passa; M3c, M3d, M3e, M3h, M4a e M4b falham; com os 24 casos de hoje, todas sobrevivem.

## 7. Plano original

A linha T5.7 do `docs/PLANO.md`, "Testes: …", devia acrescentar: "uma cópia em `validados` que, depois de gravada, não tem o SHA-256 da versão, e uma cópia que não se consegue gravar, são recusadas: o estado não muda e não fica linha de `preparacao` nem auditoria `preparacao` (E-174; `docs/planos/E-174_correcao.md`)". Este plano não editou o `docs/PLANO.md` (âmbito pedido pela sessão principal: este plano e a linha do erro); fica para o planeador, com indicação da sessão principal. O que fica em `validados` depois da falha entra na T5.7 com a decisão da secção 4.

## 8. Condições de paragem

- Com o `app/` de hoje, algum dos testes novos falha: pára e relata (a sonda da secção 1 diz que não devia).
- O `falso.destinos` (ou `falso.chamadas`) não tem exatamente uma chamada, no destino esperado: pára e relata o que tem (o código mudou a forma de escrever).
- Para o passo 1 passar, seria preciso afirmar o conteúdo de `validados\<nome>`: não o afirmes; relata (é a decisão da secção 4).
