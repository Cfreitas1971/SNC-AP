# Plano de correção — E-178 (a conferência do SHA-256 do original arquivado não tem teste)

> Planeador, 2026-12-04 (passo 3 acrescentado no mesmo dia, depois da resposta da pessoa à P-56). Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-178; `docs/planos/E-174_correcao.md` (modelo: o mesmo problema em `app/envio/validados.py`); `docs/PLANO.md`, linha T1.6; `docs/planos/F1_plano.md`, T1.6 (descrição de `arquivar`, as mensagens de `erros` e a lista de testes 1 a 12); `docs/DECISOES.md`, F1-D3; `app/rececao/leitura.py` (`arquivar`, `ErroArquivo`, `MENSAGEM_REGISTO`, `_ler_entrada`, `_registar_ficheiro`); `app/correcao/gravacao.py` (`gravar`: `except ErroArquivo` e `except OSError` à volta de `arquivar`); `docs/planos/F5_lote3_validados_plano.md` (`_retirar_copia_de_validados`, que usa o `os.remove` do mesmo módulo); `tests/test_rececao.py` (secção "6. o arquivo não sobrescreve": `_mudar_data`, `_detalhe_da_leitura`, `test_arquivo_nao_sobrescreve`); `tests/conftest.py` (`config_temporaria`, `nova_base`, `copiar_sintetico`, `impressoes`).
> Âmbito: passos 1 e 2, só `tests/test_rececao.py` (fins de linha LF na árvore de trabalho, `git ls-files --eol` dá `w/lf`; escrever com `newline=""` ou em modo binário; E-153); **nada muda em `app/`** nesses dois passos. Passo 3 (decisão P-56, opção (b); acrescentado em 2026-12-04): `app/rececao/leitura.py` e `app/correcao/gravacao.py` (os dois `w/crlf`: manter CRLF), `tests/test_rececao.py` e `tests/test_correcao_gravacao.py` (os dois `w/lf`). Localiza-se tudo pelo nome da função, não pela linha: o lote 3 da Fase 5 mexeu em `app/rececao/leitura.py` e o validador está a verificá-lo; o passo 3 só começa depois de essa verificação fechar.
> Nenhum teste novo toca a `entrada` real, o OneDrive, a rede ou a base do posto: todos usam `tmp_path` e `config_temporaria`.

## 1. Confirmação

O validador confirmou na árvore real (2026-12-04): a suite completa passa com `if False:`, com `_sha256(dados) != sha256` e com o bloco da conferência retirado.

O planeador repetiu-o numa cópia de `app/`, `tests/` (sem `fixtures_reais`), `docs/webservice/` e `pytest.ini` no scratchpad (2026-12-04; a cópia já tinha a `_retirar_copia_de_validados` do `criador` a meio, com `arquivar` sem alterações; mutações aplicadas e repostas só na cópia):

- Com `tests/test_rececao.py` de hoje, as mutações M1 a M6 da secção 6 sobrevivem (70 passados e 4 saltados, os da pasta plana, com e sem cada uma).
- Uma sonda com o `os` do módulo `app.rececao.leitura` substituído por um falso cujo `replace` faz a troca verdadeira e depois escreve outros bytes no destino (secção 3) mostra o comportamento de hoje:
  - `arquivar` levanta `ErroArquivo` (a própria classe), mensagem `O ficheiro arquivado não confere com o SHA-256 lido: <destino>`;
  - pela `ler_entrada`: `erros == [(<nome>, <essa mensagem>)]` (não a `MENSAGEM_REGISTO`); `novos`, `versoes_novas` e `sem_alteracao` vazios; 0 `Ficheiro`, 0 `Versao`, 0 `ResultadoValidacao`, nenhuma auditoria `rececao`; uma auditoria `leitura_entrada` com `erros (1): <nome> (<mensagem>)`, sem detalhe técnico; a `entrada` com as mesmas impressões;
  - no arquivo fica **só o destino, com os bytes que não conferem** (nenhum temporário);
  - na leitura seguinte, já sem o falso: `erros == [(<nome>, "O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: <destino>")]`, nenhuma versão, e assim em todas as leituras seguintes, até alguém retirar o ficheiro à mão.
- Os testes do passo 1 da secção 5, escritos na cópia, matam M1 a M5 (os três casos falham em cada uma); o do passo 2, com o `replace` a levantar `PermissionError`, mata M6.

## 2. Causa

A T1.6 do `docs/planos/F1_plano.md` descreve a conferência ("relê e confere o SHA-256"), mas a sua lista de testes (1 a 12) não tem nenhum caso em que o arquivado não confere; a linha T1.6 do `docs/PLANO.md` ("Testes: …") também não. A conferência ficou escrita e sem teste. A falha está no plano original (secção 7).

**A mesma causa afeta:**

1. **O `finally` de `arquivar` que apaga o temporário quando a escrita ou o `os.replace` falham.** Nenhum teste faz falhar a escrita dentro de `arquivar` (o `test_erro_inesperado_mensagem_em_portugues_e_auditoria_com_nome` troca o `arquivar` inteiro). A mutação M6 sobrevive. Entra neste plano (passo 2): mesmo ficheiro de teste, mesmo meio, comportamento definido.
2. **`gravar` em `app/correcao/gravacao.py`**, o outro chamador de `arquivar`: os ramos `except ErroArquivo as erro:` (`f"{erro} Nada foi gravado."`) e `except OSError:` ("Não foi possível gravar no arquivo. Nada foi gravado.") não têm teste. Na cópia, trocar cada um por `except ValueError` não muda os resultados de `tests/test_correcao*.py` e `tests/test_web*.py` (mesmos 2 falhados de base, por o ambiente da cópia não ser o do projeto; 364 passados). **Fora do âmbito deste plano** (outro módulo, outro ficheiro de teste, `tests/test_correcao_gravacao.py`): registado como E-180, por confirmar. O mesmo meio serve (`monkeypatch.setattr(leitura, "os", …)`, porque `gravar` chama o `arquivar` de `app.rececao.leitura`). O passo 3 acrescenta a `gravar` um ramo novo, só para o arquivado que não confere, com o seu teste; os dois ramos do E-180 continuam sem teste (as mutações do E-180 sobrevivem na mesma).
3. `app/envio/validados.py`: é o E-174. A `_retirar_copia_de_validados` (lote 3 da Fase 5) tem os seus testes no plano dela (T5, T6).

## 3. Escolha: como provocar uma escrita que não confere

Como no E-174 (secção 3.1 desse plano), pelas mesmas razões: substituir o `os` **do módulo** `app.rececao.leitura` por um falso que delega no `os` verdadeiro e só muda o `replace`. O disco fica mesmo diferente do que se leu da `entrada`, que é a condição que a conferência existe para apanhar; o teste não depende de como se calcula o SHA-256; o `os` do resto do processo (pytest, SQLite, outros módulos) não muda.

O falso tem de delegar em tudo o resto (`__getattr__`), porque o módulo usa o `os` também em `_comprimento` (`os.path.abspath`), em `_listar` (`os.scandir`) e, com o lote 3, em `_retirar_copia_de_validados` (`os.remove`). Nos casos destes testes a `_retirar_copia_de_validados` não chega a apagar nada (nenhum ficheiro está `PRONTO`, e a falha de `arquivar` vem antes). Depois do passo 3, o único `os.remove` chamado é o de `arquivar` sobre a cópia errada; o falso regista-o em `apagados` (o `_OsQueEstraga` apaga de facto; o `_OsQueEstragaENaoApaga` falha).

Se o código deixar de usar `os.replace` (por exemplo, `shutil.copy`), o falso não é chamado e o teste falha às claras (`falso.destinos == [destino]`).

Alternativas recusadas (as do E-174, secção 3.2): trocar `_sha256` por uma função que mente (presa à ordem das chamadas, o disco fica certo); trocar `Path.write_bytes` ou `Path.read_bytes` na classe (muda o `pathlib` de todo o processo; o `read_bytes` lê também a `entrada`); `monkeypatch.setattr(os, "replace", …)` (muda o `os` de todo o processo).

## 4. Comportamento depois da falha: o que está definido e o que não está

**Decisão (pessoa, 2026-12-04; P-56 em `docs/DUVIDAS.md`): opção (b).** Resposta à letra: «Apagar e tentar de novo (Recomendado)», com a descrição «A aplicação apaga a cópia errada e regista-o. A leitura seguinte da `entrada` volta a tentar sozinha. É o mesmo critério que escolheste para `validados`. No arquivo, uma cópia que não confere nunca é legítima.» O passo 3 aplica-a. O resto desta secção fica como estava quando se perguntou, como registo.

**Definido.** O teste do passo 1 afirma:

- `arquivar` levanta `ErroArquivo` e a mensagem contém "O ficheiro arquivado não confere com o SHA-256" e o caminho do destino. Fonte: `F1_plano.md`, T1.6: "relê e confere o SHA-256"; "As exceções de `arquivar` são `ErroArquivo(OSError)`, com texto da aplicação". É também o que `gravar` apanha pelo nome (`except ErroArquivo`).
- Pela `ler_entrada`, o nome vai para `erros` com essa mensagem, e não com a `MENSAGEM_REGISTO`. Fonte: T1.6, "[as exceções de `arquivar`] passam como estão"; E-050.
- Nenhuma versão: nem `Ficheiro` novo, nem `Versao`, nem `ResultadoValidacao`, nem auditoria `rececao`; num ficheiro que já existia, o estado fica o de antes. Fontes: T1.6, os testes 6 e 12 (um `ErroArquivo` dá 0 versões); restrição 4 (o original guarda-se "com hash SHA-256": uma `Versao` não pode apontar para um arquivado que não confere).
- A auditoria `leitura_entrada` dessa leitura tem o nome e a mensagem. Fonte: T1.6, "nomes com erro com a mensagem".
- A `entrada` fica igual (SHA-256 e data de modificação de cada ficheiro). Fonte: T1.6, "nunca escreve, move nem apaga nada na `entrada`"; restrição 3.
- No arquivo, nada muda **fora do caminho de destino**: nenhum temporário `.<hex>.tmp` e nenhum outro ficheiro novo. Fonte: F1-D3 (o arquivo tem só `<ano>\<período>\<sha256>\<nome>`); o `test_arquivar_conteudo_igual_nao_regrava` já afirma "sem `*.tmp`".

**Não definido: o que fica no destino do arquivo** (`<arquivo>\<ano>\<período>\<sha256>\<nome>`), e com isso o que acontece nas leituras seguintes desse conteúdo. Nem a T1.6 do `docs/PLANO.md` e do `F1_plano.md`, nem a F1-D3, nem o MEGA_PROMPT (restrição 4; §7) o dizem. A docstring de `arquivar` diz só que o destino "nunca se sobrescreve". **O planeador não escolhe.** Não é matéria contabilística nem leitura da norma, mas é o que a aplicação deixa (ou apaga) no arquivo, que a restrição 4 protege e que é comum a vários PC (D-55): a sessão principal decide se pergunta à pessoa (seria a P-56).

Factos comuns às opções:

- O arquivo é endereçado pelo conteúdo (F1-D3): um ficheiro legítimo nesse caminho tem sempre os bytes com esse SHA-256. Por isso, ao contrário de `validados` (E-174, secção 4), um conteúdo que não confere nunca é a cópia legítima de outro PC: é uma falha do disco, da rede ou de outro programa.
- Antes da escrita, o destino não existia: se existisse com o mesmo SHA-256, `arquivar` devolvia sem escrever; com outro, levantava "não é sobrescrito" sem escrever. "Repor o que lá estava", a escolha da pessoa para `validados` (P-54, decisão 2), daria aqui sempre "não deixar nada"; mas essa decisão foi tomada para `validados`, não para o arquivo.
- Em nenhuma opção se cria versão nem se toca na `entrada`.

| Opção | O que fica no destino | Leituras seguintes | Muda `app/`? | Prós | Contras | Asserção a acrescentar no passo 3 |
|---|---|---|---|---|---|---|
| (a) como hoje | o ficheiro que não confere | "O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: …", em todas, até alguém o retirar à mão | não | a aplicação nunca apaga no arquivo; nada a mudar; a primeira mensagem diz o caminho | o reporte fica bloqueado até uma intervenção manual, e a mensagem das leituras seguintes não diz porquê nem o que fazer; fica no arquivo um ficheiro com o nome de um original que não é o original; em `gravar`, "Nada foi gravado" deixa de ser exato | `destino.read_bytes() == ESTRAGADO`; e uma segunda `ler_entrada` sem o falso dá "não é sobrescrito" e nenhuma versão |
| (a') como (a), com a mensagem a dizer o que fazer | igual a (a) | iguais a (a) | sim (só o texto de `ErroArquivo` em `arquivar`, e talvez o de "não é sobrescrito") | a equipa sabe que tem de retirar o ficheiro à mão | intervenção manual na mesma | a de (a), mais o texto novo na mensagem |
| (b) apagar o ficheiro que não confere | nada | a leitura seguinte tenta de novo e, se o disco já estiver bem, recebe | sim: `os.remove(destino)` antes do `raise`, e a mensagem diz que foi retirado; se o apagar falhar, mensagem própria (fica como (a)) | não fica no arquivo nenhum ficheiro que não confere; não precisa de intervenção; é o análogo da escolha P-54, decisão 2 | a aplicação passa a apagar no arquivo (só nesse caso e só o que acabou de escrever); se outro PC registou entretanto uma versão com o mesmo SHA-256 (base local, arquivo comum, D-55), o caminho dessa versão fica sem ficheiro em vez de ficar com um que não confere | `not destino.exists()`; e uma segunda `ler_entrada` sem o falso recebe o ficheiro (1 versão, arquivado com o SHA-256 certo) |
| (c) pôr de parte o ficheiro que não confere | nada (o ficheiro passa para outro nome, fora do caminho endereçado, por exemplo `.<hex>.nao_confere` na mesma pasta) | como (b) | sim: um `os.replace` para o nome novo e uma estrutura nova no arquivo | não bloqueia e guarda a prova do que se passou | mais código; uma forma nova de ficheiro no arquivo, que a F1-D3 não tem e que se acumula sem limpeza | `not destino.exists()` e um ficheiro `.nao_confere` com `ESTRAGADO` |

Com qualquer opção, as mutações M1 a M6 morrem pelo que está definido (passos 1 e 2). Escrito antes da decisão: "só a opção (a) cabe no passo 3; as outras pedem plano próprio". Com a opção (b) escolhida, a sessão principal pediu que o passo 3 a aplique neste mesmo plano (2026-12-04): é o que o passo 3 faz, em `arquivar` e em `gravar`. O E-178 fecha com os passos 1 a 3.

## 5. Passos (criador)

Todos em `tests/test_rececao.py`, numa secção nova no fim da secção 6 (a seguir a `test_leitura_com_arquivo_longo_diz_a_causa`, antes de `# 7. auditoria`), com o título `# 6.1 arquivado que não confere depois de gravado, e falha ao gravar no arquivo (E-178) ---`. Imports novos no topo: `import os`; `ResultadoValidacao` no import de `app.core.modelos`. O módulo já está importado como `leitura` (`from app.rececao import leitura`); usar `pathlib.Path`, que já está importado como `pathlib`.

Apoio comum:

```python
ESTRAGADO = b"<estragado/>"


class _OsQueEstraga:
    """O `os` de app.rececao.leitura com um `replace` que faz a troca verdadeira e depois escreve outros bytes no
    destino: simula um arquivado que, depois de gravado, já não tem os bytes lidos da entrada (falha do disco, da rede
    ou de outro programa). O resto é o `os` verdadeiro (o módulo usa-o também em `_listar`, `_comprimento` e
    `_retirar_copia_de_validados`). O `remove` é o verdadeiro, mas fica registado em `apagados` (passo 3)."""

    def __init__(self, conteudo: bytes):
        self.conteudo = conteudo
        self.destinos: list[pathlib.Path] = []
        self.apagados: list[pathlib.Path] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        os.replace(origem, destino)
        self.destinos.append(pathlib.Path(destino))
        pathlib.Path(destino).write_bytes(self.conteudo)

    def remove(self, caminho):
        self.apagados.append(pathlib.Path(caminho))
        os.remove(caminho)


class _OsQueFalha:
    """O `os` de app.rececao.leitura com um `replace` que falha sem fazer nada; o resto é o verdadeiro."""

    def __init__(self):
        self.chamadas = 0

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        self.chamadas += 1
        raise PermissionError(13, "ficheiro aberto noutro programa (teste)")


def _ficheiros_do_arquivo(pasta: pathlib.Path) -> dict[str, str]:
    """Caminho relativo (com `/`) -> SHA-256 de cada ficheiro do arquivo, em todas as subpastas."""
    if not pasta.exists():
        return {}
    return {
        p.relative_to(pasta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in pasta.rglob("*")
        if p.is_file()
    }


def _base(fabrica) -> dict:
    """O que a receção grava na base, para comparar antes e depois."""
    with fabrica() as sessao:
        return {
            "ficheiros": [(f.tipo, f.estado) for f in sessao.scalars(select(Ficheiro).order_by(Ficheiro.id))],
            "versoes": [(v.numero, v.sha256, v.caminho_arquivo) for v in sessao.scalars(select(Versao).order_by(Versao.id))],
            "resultados": sessao.scalar(select(func.count()).select_from(ResultadoValidacao)),
            "rececao": sessao.scalar(select(func.count()).select_from(Auditoria).where(Auditoria.acao == "rececao")),
        }
```

1. **Arquivado que não confere.**
   - `test_arquivar_que_nao_confere_depois_de_gravar_levanta_erro_arquivo(tmp_path, monkeypatch)`: `ident = identificar(f"{NIF}2026001MBA.xml")`, `dados = b"<BA/>"`, `sha` dos dados, `destino = tmp_path / "2026" / "001" / sha / ident.nome`; `falso = _OsQueEstraga(ESTRAGADO)`; `monkeypatch.setattr(leitura, "os", falso)`; `with pytest.raises(leitura.ErroArquivo) as erro: arquivar(dados, sha, ident, tmp_path)`; afirmar `falso.destinos == [destino]`; a mensagem (`str(erro.value)`) contém "O ficheiro arquivado não confere com o SHA-256" e `str(destino)`; `set(_ficheiros_do_arquivo(tmp_path)) <= {f"2026/001/{sha}/{ident.nome}"}` (nenhum temporário nem outro ficheiro).
   - `test_arquivo_que_nao_confere_na_leitura_nao_cria_versao(tmp_path, monkeypatch, caso)`, parametrizado com `caso` `"primeira"` (o reporte ainda não existe) e `"versao_nova"` (já há a versão 1, recebida sem o falso; depois `_mudar_data(origem)`):
     - `cfg = config_temporaria(tmp_path)`; `fabrica = nova_base(cfg)`; `origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)`; com `"versao_nova"`, `ler_entrada(cfg, fabrica, autor="teste").novos == [origem.name]` e `_mudar_data(origem)`;
     - `sha` dos bytes de `origem`; `relativo = f"2026/001/{sha}/{origem.name}"`; `destino = cfg.pasta_arquivo / "2026" / "001" / sha / origem.name`; `assert not destino.exists()`;
     - `entrada_antes = impressoes(cfg.pasta_entrada)`; `arquivo_antes = _ficheiros_do_arquivo(cfg.pasta_arquivo)`; `base_antes = _base(fabrica)`;
     - `falso = _OsQueEstraga(ESTRAGADO)`; `monkeypatch.setattr(leitura, "os", falso)`; `r = ler_entrada(cfg, fabrica, autor="teste")`;
     - afirmar tudo o que a secção 4 dá como definido: `falso.destinos == [destino]`; `[n for n, _ in r.erros] == [origem.name]`; a mensagem contém "O ficheiro arquivado não confere com o SHA-256" e `str(destino)`, e é diferente de `leitura.MENSAGEM_REGISTO`; `r.novos == r.versoes_novas == r.sem_alteracao == []`; `_base(fabrica) == base_antes` (com `"versao_nova"`, o estado da versão 1 incluído); `_detalhe_da_leitura(sessao)` contém `origem.name`, "erros (1)" e "não confere com o SHA-256"; `impressoes(cfg.pasta_entrada) == entrada_antes`; `{k: v for k, v in _ficheiros_do_arquivo(cfg.pasta_arquivo).items() if k != relativo} == arquivo_antes`;
     - um comentário a dizer que o conteúdo do destino no arquivo não se afirma até à decisão da secção 4 deste plano (E-178).

   *Verificação:* `pytest tests\test_rececao.py` passa com o `app/` de hoje (mais 3 casos); M1 a M5 falham (secção 6).
2. **Falha ao gravar no arquivo (mesma causa, o `finally`).** `test_falha_ao_gravar_no_arquivo_nao_cria_versao_nem_deixa_temporario(tmp_path, monkeypatch)`: o mesmo começo do caso `"primeira"`; `falso = _OsQueFalha()` no `leitura.os`; `r = ler_entrada(...)`. Aqui está tudo definido (T1.6: "qualquer outra exceção no registo dá `MENSAGEM_REGISTO`", com o detalhe técnico na auditoria da leitura; F1-D3; o `test_arquivar_conteudo_igual_nao_regrava`): `falso.chamadas == 1`; `r.erros == [(origem.name, leitura.MENSAGEM_REGISTO)]` e `r.novos == []`; `_base(fabrica) == {"ficheiros": [], "versoes": [], "resultados": 0, "rececao": 0}`; a última `leitura_entrada` contém `origem.name` e "PermissionError"; `_ficheiros_do_arquivo(cfg.pasta_arquivo) == {}` (nem temporário nem destino; as pastas vazias que o `mkdir` criou não se afirmam); a `entrada` igual.

   *Verificação:* passa com o `app/` de hoje; M6 falha (secção 6).
3. **Opção (b): apagar a cópia errada, registá-lo e deixar a tentativa seguinte gravar de novo (P-56).** Só depois de os passos 1 e 2 passarem com o `app/` de hoje e de fechar a verificação do lote 3 da Fase 5 pelo validador.

   **3.1 `app/rececao/leitura.py`** (CRLF).

   - Classe nova, a seguir a `ErroArquivo`:

     ```python
     class ErroArquivoNaoConfere(ErroArquivo):
         """A cópia gravada no arquivo não confere com o SHA-256 lido (P-56; E-178). `detalhe` é o texto da linha de
         auditoria `arquivo_nao_confere`, que quem chama `arquivar` regista."""

         def __init__(self, mensagem: str, detalhe: str):
             super().__init__(mensagem)
             self.detalhe = detalhe
     ```

     (Verificado pelo planeador no Python 3.12 do `.venv`: com o `__init__` próprio, `str(erro)` é a mensagem, `erro.args == (mensagem,)` e `isinstance(erro, OSError)`.)
   - Em `arquivar`, substituir as duas linhas finais da conferência (`if _sha256(destino.read_bytes()) != sha256:` e o `raise ErroArquivo(...)`) por:

     ```python
         lido = _sha256(destino.read_bytes())
         if lido != sha256:
             # P-56 (E-178): apaga-se este destino e só ele. Esta chamada acabou de o gravar: antes não existia (os ramos
             # de cima devolvem ou levantam sem escrever) e o `os.replace` desta chamada correu sem erro.
             inicio = f"O ficheiro arquivado não confere com o SHA-256 lido: {destino}."
             registo = (
                 f"{ident.nome}: a cópia gravada no arquivo ({relativo.as_posix()}) não confere com o SHA-256 {sha256} "
                 f"(lido {lido})"
             )
             try:
                 os.remove(destino)
             except OSError as exc:
                 raise ErroArquivoNaoConfere(
                     f"{inicio} Não foi possível apagar a cópia errada: enquanto estiver no arquivo, este conteúdo não se "
                     "pode arquivar. Apague-a à mão; a tentativa seguinte volta a gravar o ficheiro.",
                     f"{registo}; não foi possível apagá-la ({_detalhe_tecnico(exc)}): ficou no arquivo",
                 ) from None
             raise ErroArquivoNaoConfere(
                 f"{inicio} A cópia errada foi apagada do arquivo; a tentativa seguinte volta a gravar o ficheiro.",
                 f"{registo}; apagada do arquivo",
             )
         return relativo
     ```

     A mensagem continua a começar por "O ficheiro arquivado não confere com o SHA-256 lido: <destino>", que os testes do passo 1 procuram. O texto técnico da falha ao apagar vai só para o `detalhe` (auditoria), nunca para a mensagem (E-050).
   - Docstring de `arquivar`: acrescentar "Se a cópia gravada não conferir, apaga-a (só ela, e só a que esta chamada gravou) e levanta `ErroArquivoNaoConfere`; se não a conseguir apagar, levanta-o também, com a mensagem que manda apagá-la à mão (P-56)."
   - Em `_ler_entrada`: ao lado de `tecnicos`, `nao_conferem: list[str] = []  # auditoria `arquivo_nao_confere` (P-56)`; no `except ErroArquivo as exc:`, depois do `resultado.erros.append(...)`, `if isinstance(exc, ErroArquivoNaoConfere): nao_conferem.append(exc.detalhe)`; no bloco final, na mesma sessão e antes do `registar(sessao, "leitura_entrada", ...)`, `for detalhe in nao_conferem: registar(sessao, "arquivo_nao_confere", detalhe, autor=autor)`. A mensagem em `erros` (e por isso na `leitura_entrada`) é a de `arquivar`, sem nada acrescentado. A linha `arquivo_nao_confere` não leva `ficheiro` (num reporte novo o `Ficheiro` não chega a existir).

   **O registo.** É a linha de auditoria `arquivo_nao_confere` (autor e data da `Auditoria`), uma por cópia que não conferiu, com o nome, o caminho relativo no arquivo, o SHA-256 esperado e o lido, e o desfecho ("apagada do arquivo" ou "não foi possível apagá-la (<classe>: <texto>): ficou no arquivo"). Na receção, a `leitura_entrada` da mesma leitura tem também o nome e a mensagem, como hoje.

   **Se a própria remoção falhar** (`os.remove` levanta `OSError`, por exemplo o ficheiro aberto por outro programa ou outro PC): nada se cria na base, a cópia errada fica no arquivo (é o comportamento da opção (a)), a mensagem diz que não foi possível apagá-la e que se apague à mão, e a auditoria `arquivo_nao_confere` diz que ficou, com o detalhe técnico. As leituras seguintes dão "O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: …" (texto de hoje, que não muda: a opção (a') não foi a escolhida) até alguém a apagar; depois disso a leitura seguinte recebe o ficheiro. Não se tenta apagar de novo nas leituras seguintes: aí o ficheiro já não é "o que esta chamada acabou de gravar".

   **Garantia de que só se apaga o destino que esta chamada gravou e que não confere.**
   - O `os.remove` só está no ramo que segue o `os.replace` desta chamada: o ramo do caminho longo levanta antes de tudo; o "mesmo SHA-256" devolve sem escrever; o "conteúdo diferente" levanta sem escrever nem apagar (é o que já existia: fica); se a escrita do temporário ou o `os.replace` falharem, a exceção sai pelo `finally` antes da conferência (só o temporário se apaga, como hoje).
   - Só se apaga `destino`, o caminho calculado nesta chamada, com `os.remove` (um ficheiro): nem pastas (as que o `mkdir` criou ficam, vazias, e a tentativa seguinte reutiliza-as), nem `rmtree`, nem outros nomes.
   - A condição é a leitura desta chamada (`lido != sha256`), a mesma que escolhe a mensagem.
   - Limite conhecido, já nos contras da opção (b) (secção 4): o arquivo é comum a vários PC (D-55) e não há bloqueio entre PC. Se outro PC gravar o mesmo conteúdo no mesmo caminho entre a leitura desta chamada e o `os.remove`, apaga-se a cópia certa do outro PC, e a versão que ele registar fica a apontar para um caminho sem ficheiro (quem a ler recebe um erro de leitura do original arquivado, nunca um ficheiro errado). Fechar esta janela pedia um bloqueio entre PC, que nenhuma fonte pede: não se faz.
   - Fica como hoje, sem remoção (pressuposto deste plano, E178-T1): se a releitura do destino depois do `os.replace` levantar `OSError`, a exceção sai como hoje (`MENSAGEM_REGISTO` na receção; "Não foi possível gravar no arquivo" em `gravar`) e o destino fica. A P-56 é sobre uma cópia "que não confere"; uma que não se lê não chegou a ser comparada. Em `validados` a F5-T16 tratou a cópia ilegível como não conferida; se a sessão principal quiser o mesmo critério aqui, é um passo a acrescentar (`try`/`except OSError` à volta da leitura, `lido = None`, com um teste e uma mutação).

   **3.2 `app/correcao/gravacao.py`** (CRLF), `gravar` (função `_gravar`). É o outro chamador de `arquivar`.
   - Import: `ErroArquivoNaoConfere` no `from app.rececao.leitura import …`.
   - Antes do `except ErroArquivo as erro:` (que a inclui, por ser subclasse), um ramo novo:

     ```python
             except ErroArquivoNaoConfere as erro:  # antes de `ErroArquivo`, que a inclui (P-56; E-178)
                 registar(sessao, "arquivo_nao_confere", erro.detalhe, autor=autor, ficheiro=ficheiro)
                 sessao.commit()
                 return Resultado(recusa=Recusa(f"{erro} Nenhuma versão foi gravada."))
     ```

     Nessa sessão, antes de `arquivar`, só se leu (`sessao.get`, `ficheiro.versoes`): o `commit` grava só a linha de auditoria. O texto final é "Nenhuma versão foi gravada." e não "Nada foi gravado.", porque, quando a remoção falha, a cópia errada fica no arquivo. Um erro no `registar` ou no `commit` sai de `gravar` como hoje sai o do `registar(sessao, "correcao", …)`: sem tratamento próprio.
   - Nada mais muda em `gravar`: os ramos `except ErroArquivo` e `except OSError` ficam como estão (E-180, fora deste plano). A recusa continua 409 (o valor por omissão de `Recusa`), e a pessoa grava de novo pelo formulário (a "tentativa seguinte" da mensagem).

   **3.3 `tests/test_rececao.py`** (secção 6.1; LF).
   - `test_arquivar_que_nao_confere_depois_de_gravar_levanta_erro_arquivo`: `pytest.raises(leitura.ErroArquivoNaoConfere)`; mais `isinstance(erro.value, leitura.ErroArquivo)`; `falso.apagados == [destino]`; `not destino.exists()`; `_ficheiros_do_arquivo(tmp_path) == {}` (em vez do `<=`); a mensagem contém "A cópia errada foi apagada do arquivo"; `erro.value.detalhe` contém `ident.nome`, `f"2026/001/{sha}/{ident.nome}"`, `sha`, `hashlib.sha256(ESTRAGADO).hexdigest()` e "apagada do arquivo".
   - `test_arquivo_que_nao_confere_na_leitura_nao_cria_versao` (os dois casos): tirar o comentário do passo 1; acrescentar `falso.apagados == [destino]`, `not destino.exists()`, `_ficheiros_do_arquivo(cfg.pasta_arquivo) == arquivo_antes` (em vez da comparação sem o `relativo`), a mensagem contém "A cópia errada foi apagada do arquivo"; e na base uma só `Auditoria` com `acao == "arquivo_nao_confere"`, com `autor == "teste"`, `ficheiro_id is None` e o `detalhe` com `origem.name`, `relativo`, `sha`, o SHA-256 de `ESTRAGADO` e "apagada do arquivo". Depois, **a leitura seguinte recebe o ficheiro**: `monkeypatch.setattr(leitura, "os", os)`; `r2 = ler_entrada(cfg, fabrica, autor="teste")`; `r2.erros == []`; com `"primeira"`, `r2.novos == [origem.name]`, com `"versao_nova"`, `r2.versoes_novas == [origem.name]`; `hashlib.sha256(destino.read_bytes()).hexdigest() == sha`; a última `Versao` tem `sha256 == sha` e `caminho_arquivo == relativo`; continua a haver uma só auditoria `arquivo_nao_confere`.
   - Teste novo `test_arquivado_que_nao_confere_e_nao_se_apaga_fica_e_a_mensagem_manda_apagar_a_mao(tmp_path, monkeypatch)`, com a classe de apoio

     ```python
     class _OsQueEstragaENaoApaga(_OsQueEstraga):
         """Como `_OsQueEstraga`, mas o `remove` regista o caminho e falha sem apagar."""

         def remove(self, caminho):
             self.apagados.append(pathlib.Path(caminho))
             raise PermissionError(13, "ficheiro aberto noutro programa (teste)")
     ```

     O começo do caso `"primeira"` do teste anterior; `falso = _OsQueEstragaENaoApaga(ESTRAGADO)` no `leitura.os`; `r = ler_entrada(...)`. Afirmar: `falso.apagados == [destino]`; `[n for n, _ in r.erros] == [origem.name]`; a mensagem contém "O ficheiro arquivado não confere com o SHA-256 lido", `str(destino)`, "Não foi possível apagar a cópia errada" e "Apague-a à mão", e não contém "PermissionError", "Errno" nem "(teste)"; `r.novos == []`; `_base(fabrica) == base_antes`; `destino.read_bytes() == ESTRAGADO`; a `entrada` igual; uma auditoria `arquivo_nao_confere` com `origem.name`, "não foi possível apagá-la", "PermissionError" e "ficou no arquivo". Depois, sem o falso (`monkeypatch.setattr(leitura, "os", os)`), uma segunda leitura: `r2.erros == [(origem.name, f"O destino do arquivo já existe com conteúdo diferente e não é sobrescrito: {destino}")]`, nenhuma versão, `destino.read_bytes() == ESTRAGADO`.

   **3.4 `tests/test_correcao_gravacao.py`** (LF). Imports novos: `import os`, `import pathlib`; `from app.rececao import leitura`. Uma classe de apoio local igual ao `_OsQueEstraga` de `tests/test_rececao.py` (com `destinos`, `apagados` e o `remove` registado), com a sua constante `ESTRAGADO = b"<estragado/>"` (os ficheiros de teste do projeto não importam uns dos outros; o `tests/test_envio_validados.py` tem também as suas). Teste novo, numa secção a seguir a `# 19a (E-128)`, com o título `# 19b (E-178, P-56) arquivado que não confere`:

   - `test_correcao_cujo_arquivado_nao_confere_e_recusada_apagada_e_registada(amb, monkeypatch)`: `antes = amb.instantaneo()`; `falso = _OsQueEstraga(ESTRAGADO)`; `monkeypatch.setattr(leitura, "os", falso)`; `r = _recusada(amb.gravar({A_111: "10.00"}), 409)`. Afirmar: `len(falso.destinos) == 1` e `falso.apagados == falso.destinos`; `not falso.destinos[0].exists()`; `r.motivo` contém "O ficheiro arquivado não confere com o SHA-256 lido", `str(falso.destinos[0])` e "A cópia errada foi apagada do arquivo", e acaba em "Nenhuma versão foi gravada."; `amb.instantaneo() == {**antes, "auditoria": antes["auditoria"] + ["arquivo_nao_confere"]}` (versões, alterações, estado, arquivo e `entrada` iguais); essa auditoria tem `ficheiro_id == amb.id`, `autor == "ana"` e o `detalhe` com `NOME` e "apagada do arquivo". Depois, sem o falso (`monkeypatch.setattr(leitura, "os", os)`), `amb.gravar({A_111: "10.00"}).gravado` (a tentativa seguinte grava), e o arquivo passa a ter o ficheiro da versão 2 com o SHA-256 dela.

   *Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_rececao.py tests\test_correcao_gravacao.py` passa (mais 1 caso em cada ficheiro face ao fim do passo 2); as mutações M1 a M14 da secção 6 falham como a tabela diz.
4. `pytest` completo: o total anterior mais 6 (4 dos passos 1 e 2, 2 do passo 3), 0 falhados, 0 saltados a mais.

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais 6 (mais 4 se só os passos 1 e 2 estiverem feitos), 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, em `app/rececao/leitura.py` da cópia (a árvore de trabalho tem-no em CRLF, `w/crlf`: aplicar a mutação mantendo os fins de linha), correndo `tests\test_rececao.py` na cópia. A tabela seguinte é a dos passos 1 e 2, sobre o `arquivar` de antes do passo 3; depois do passo 3 vale a tabela 2-bis.

| # | Mutação em `arquivar` (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M1 | `if _sha256(destino.read_bytes()) != sha256:` → `if False:` | `test_arquivar_que_nao_confere_…` e `test_arquivo_que_nao_confere_na_leitura_…` (os dois casos) |
| M2 | `_sha256(destino.read_bytes())` → `_sha256(dados)` (na conferência depois do `os.replace`) | os mesmos três |
| M3 | tirar o bloco `if _sha256(destino.read_bytes()) != sha256: raise ErroArquivo(…)` | os mesmos três |
| M4 | nesse bloco, `raise ErroArquivo(` → `raise OSError(` | os mesmos três (sai `OSError` em vez de `ErroArquivo`; na leitura, `MENSAGEM_REGISTO`) |
| M5 | tirar o bloco depois do `os.replace` e conferir antes dele o temporário (`if _sha256(temporario.read_bytes()) != sha256: raise ErroArquivo(…)` entre `temporario.write_bytes(dados)` e `os.replace(…)`) | os mesmos três |
| M6 | no `finally`, `if temporario.exists(): temporario.unlink()` → `pass` | `test_falha_ao_gravar_no_arquivo_…` (fica o temporário) |

As sete foram experimentadas pelo planeador na cópia do scratchpad (secção 1), com testes iguais aos dos passos 1 e 2: M0 passa; M1 a M5 fazem falhar os três casos do passo 1; M6 faz falhar o do passo 2; com o `tests/test_rececao.py` de hoje, todas sobrevivem.

2-bis. **Depois do passo 3.** Mutações na cópia, uma de cada vez, em `app/rececao/leitura.py` ou `app/correcao/gravacao.py` da cópia (os dois CRLF), correndo `tests\test_rececao.py tests\test_correcao_gravacao.py` na cópia. "Passo 1" quer dizer os três casos do passo 1 (o unitário e os dois da leitura); "3.3c" o teste da remoção que falha; "3.4" o teste de `gravar`.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M1 | `arquivar`: `if lido != sha256:` → `if False:` | passo 1, 3.3c, 3.4 |
| M2 | `arquivar`: `lido = _sha256(destino.read_bytes())` → `lido = _sha256(dados)` | passo 1, 3.3c, 3.4 |
| M3 | `arquivar`: tirar o bloco `if lido != sha256:` inteiro (o `try`/`os.remove` e os dois `raise`) | passo 1, 3.3c, 3.4 |
| M4 | `class ErroArquivoNaoConfere(ErroArquivo):` → `class ErroArquivoNaoConfere(OSError):` | o unitário do passo 1 (`isinstance`), os dois da leitura e 3.3c (saem com `MENSAGEM_REGISTO`) |
| M5 | `arquivar`: tirar o bloco depois do `os.replace` e conferir antes dele o temporário (`if _sha256(temporario.read_bytes()) != sha256: raise ErroArquivo("não confere")` entre `temporario.write_bytes(dados)` e `os.replace(…)`) | passo 1, 3.3c, 3.4 |
| M6 | `arquivar`, no `finally`: `if temporario.exists(): temporario.unlink()` → `pass` | passo 2 |
| M7 | `arquivar`: `os.remove(destino)` → `pass` (fica a cópia errada e sai a mensagem de "apagada") | passo 1 (`apagados`, `destino` existe, a segunda leitura dá "não é sobrescrito"), 3.4 |
| M8 | `arquivar`: `os.remove(destino)` → `shutil.rmtree(destino.parent.parent)`, com `import shutil` no topo (apaga a pasta do período) | passo 1 (`falso.apagados == [destino]`; no caso `"versao_nova"` desaparece também o arquivado da versão 1), 3.4 |
| M9 | `arquivar`, no ramo "já existe com conteúdo diferente": `os.remove(destino)` antes do `raise` (apagar o que esta chamada não gravou) | `test_arquivo_nao_sobrescreve` (o ficheiro pré-existente tem de ficar), a segunda leitura de 3.3c |
| M10 | `arquivar`: `os.remove(destino)` também quando confere (uma linha `os.remove(destino)` imediatamente antes do `return relativo` final) | os testes de receção que leem o arquivado (por exemplo `test_arquivar_conteudo_igual_nao_regrava`, o teste 3 da versão nova), a segunda leitura do passo 1, a segunda gravação de 3.4 |
| M11 | `arquivar`, no `except OSError as exc:` da remoção: o `raise ErroArquivoNaoConfere(…) from None` → `pass` (cai na mensagem de "apagada") | 3.3c |
| M12 | `_ler_entrada`: tirar `nao_conferem.append(exc.detalhe)` | os dois casos da leitura do passo 1, 3.3c (falta a auditoria `arquivo_nao_confere`) |
| M13 | `gravar`: tirar o ramo `except ErroArquivoNaoConfere` inteiro (o erro cai no `except ErroArquivo`) | 3.4 (sem auditoria; a mensagem acaba em "Nada foi gravado.") |
| M14 | `gravar`, nesse ramo: tirar o `sessao.commit()` | 3.4 (a auditoria perde-se) |

M7 a M14 **não foram experimentadas pelo planeador** (o passo 3 não existe ainda em lado nenhum); a coluna da direita é o que os testes do passo 3 afirmam. Se alguma sobreviver, é para relatar, não para adaptar o teste.

3. Leitura: os testes novos só trocam o `os` do módulo `app.rececao.leitura` (nunca o `os` global nem o `pathlib`); até ao passo 3, o teste do passo 1 não afirma o conteúdo do destino no arquivo e diz isso num comentário, que o passo 3 tira; nenhum teste novo usa `tests/fixtures_reais/`; o `os.remove` novo de `arquivar` está só no ramo depois do `os.replace` e só sobre `destino`; nenhuma mensagem de `erros` nem de `Recusa` leva o texto técnico da falha ao apagar.

## 7. Plano original

A T1.6 do `docs/planos/F1_plano.md` (lista de testes) e a linha T1.6 do `docs/PLANO.md` ("Testes: …") ficam com o caso em falta, aplicado pelo planeador em 2026-12-04 com este plano: "um arquivado que, depois de gravado, não confere com o SHA-256 lido dá `ErroArquivo`, que vai para `erros` com a mensagem da aplicação, sem versão, com a `entrada` igual e sem temporários no arquivo; uma falha ao gravar no arquivo dá `MENSAGEM_REGISTO` e não deixa ficheiro no arquivo (E-178)". O que fica no destino entrou na T1.6 com a decisão da secção 4 (P-56, opção (b)), aplicado pelo planeador em 2026-12-04: na linha T1.6 do `docs/PLANO.md` (a cópia que não confere é apagada e fica na auditoria `arquivo_nao_confere`; se não se apagar, fica e a mensagem diz que se apague à mão; a leitura seguinte recebe o ficheiro) e no `docs/planos/F1_plano.md`, T1.6 (a descrição de `arquivar` e o teste 13).

## 8. Condições de paragem

- Com o `app/` de hoje, algum dos testes novos falha: pára e relata (a sonda da secção 1 diz que não devia).
- O `falso.destinos` não tem exatamente uma chamada, no destino esperado, ou o `falso.chamadas` não é 1: pára e relata o que tem (o código mudou a forma de escrever no arquivo, por exemplo o lote 3 a chamar o `os.replace` do módulo na receção).
- O lote 3 da Fase 5 muda `arquivar`, `_registar_ficheiro` ou `_ler_entrada` de forma que o comportamento da secção 4 ("definido") deixe de ser o de hoje: pára e relata, sem adaptar as asserções.
- Para o passo 1 passar, seria preciso afirmar o conteúdo do destino no arquivo: não o afirmes; relata (é a decisão da secção 4).
- Passo 3: a verificação do lote 3 da Fase 5 ainda não fechou: não comeces. Para os testes do passo 3 passarem seria preciso apagar no arquivo noutro ramo que não o da secção 3.1, apagar outra coisa que não `destino`, ou mudar os ramos `except ErroArquivo` e `except OSError` de `gravar` (E-180): pára e relata.
