# Plano de correção — E-190 (o gerador dos XSD de trabalho apaga o alvo antes de o substituir)

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linha do E-190; `scripts/gerar_xsd_trabalho.py` (`gerar`, `main`, `ErroGeracao`); `tests/test_xsd_trabalho.py` (`_carregar_script`, `SCRIPT`, `_hashes_pasta`, `test_h_originais_intocados_e_impressoes_l5`, `_gerados`, `test_i_geracao_deterministica_e_igual_ao_guardado`, `test_i_comparacao_deteta_alteracoes_e_ficheiros_a_mais`, `test_i_gerar_nao_toca_no_catalogo`, `test_j_falha_se_o_original_mudou`); `docs/planos/F1_plano.md`, T1.4 (interface: "não deixa ficheiros a meio"; testes (a) a (m)); `docs/PLANO.md`, linha T1.4; `docs/planos/E-178_correcao.md` (modelo do falso no `os` do módulo).
> Âmbito do `criador`: `scripts/gerar_xsd_trabalho.py` (`w/lf`: manter LF) e `tests/test_xsd_trabalho.py` (`w/crlf`: manter CRLF). Escrever com `newline=""` ou em modo binário (E-153). **Não se corre o script sobre `app/normas` nesta correção**: os testes geram em `tmp_path`, e o `test_i_geracao_deterministica_e_igual_ao_guardado` prova que o resultado continua igual ao guardado.
> Restrições: o script só lê `dados\` (restrição 3); os XSD de trabalho nunca se editam à mão; o que o script gera (`<perfil>/xsd_trabalho/`, `<perfil>/tabelas/`, `CORRECOES.md`) continua igual byte a byte. A correção só muda **como** se põem no lugar as pastas já geradas, nunca o conteúdo.

## 1. Confirmação

Lido em `scripts/gerar_xsd_trabalho.py`, `gerar`. Gera tudo em `temporaria` (`<destino>.gerar_tmp`, ao lado do destino) e no fim, para cada perfil e para `xsd_trabalho` e `tabelas`, faz `if alvo.exists(): shutil.rmtree(alvo)` e depois `os.replace(temporaria / perfil / sub, alvo)`. O `finally` faz `shutil.rmtree(temporaria, ignore_errors=True)`.

Se o `os.replace` falhar, o alvo antigo já foi apagado e a cópia nova é apagada pelo `finally`. O perfil fica sem essa pasta, e o `main` só apanha `ErroGeracao`: o `PermissionError` sai com o traceback.

**Sonda do planeador** (2026-12-05; Python 3.12 do `.venv`, `-I`; o script carregado como nos testes; leu só `dados\`; escreveu só no scratchpad):

- `gerar(dados, <scratchpad>\normas)` deu `nt2017\tabelas` com 22 ficheiros;
- uma segunda `gerar` para o mesmo destino, com o `os` do script trocado por um falso cujo `replace` levanta `PermissionError` quando o destino é `nt2017\tabelas`, levantou `PermissionError`;
- no fim, `nt2017\tabelas` já não existia (o `xsd_trabalho` do mesmo perfil sim), e ao lado de `normas` não ficou nada (a cópia nova foi apagada com a temporária).

O erro confirma-se. A causa da falha real do `os.replace` (`[WinError 5]`) não se verificou: é provável que outro processo, como o antivírus ou a indexação, tenha aberto os ficheiros acabados de escrever. No Windows, mudar o nome de uma pasta falha enquanto houver ficheiros abertos dentro dela. Foi visto no `test_h_…`, em que o alvo nem existia antes. Logo o que falhou foi mudar o nome da pasta **nova**, e não o apagar do alvo.

## 2. Causa

Dois problemas, os dois em `gerar`:

1. **A troca não é segura.** O alvo apaga-se antes de a pasta nova estar no lugar, e não há caminho de volta. A T1.4 do `docs/planos/F1_plano.md` pede "não deixa ficheiros a meio (gera numa pasta temporária ao lado e só no fim substitui…)". Não diz como se substitui, e os testes (a) a (m) não têm nenhum caso em que a substituição falhe. A falha está também no plano original (secção 7).
2. **Uma recusa passageira do Windows trata-se como definitiva.** Um único `PermissionError` acaba a execução. É o que torna a falha intermitente nos testes `test_h_…` e `test_i_…`, que geram para `tmp_path`.

**A mesma causa afeta outros sítios?** O padrão "apagar e depois `os.replace`" só existe aqui (procura em `app/`, `scripts/` e `arrancar.py`). Os outros `os.replace` (`app/rececao/leitura.py`, `arquivar`; `app/envio/validados.py`) trocam um ficheiro, que no Windows é atómico (fica o antigo ou o novo), e as falhas já têm tratamento e teste (E-174, E-178, E-180). O `os.replace(temporaria / "CORRECOES.md", …)` deste mesmo script também é de um ficheiro: não perde nada, mas falha pela mesma recusa passageira. Entra no passo 1, só com as novas tentativas.

## 3. Escolha

**As duas coisas: a pasta antiga vai primeiro para uma reserva e volta ao lugar se a troca falhar; e cada `os.replace` tenta de novo, durante pouco tempo, quando o Windows o recusa (`PermissionError`).**

| Opção | Resolve "o perfil fica sem a pasta" | Resolve a falha intermitente | Contras |
|---|---|---|---|
| (a) só reserva e reposição | sim (salvo se também a reposição falhar: a reserva fica e a mensagem diz onde) | não: o script e os testes continuam a falhar de vez em quando, já sem perder nada | — |
| (b) só novas tentativas | não: se todas falharem, o alvo já foi apagado | em grande parte | não garante nada |
| (c) as duas (escolhida) | sim | em grande parte | mais um auxiliar (`_mover`) e duas constantes |

- **Porquê (c) e não só (a).** A linha do E-190 tem dois sintomas: o risco numa corrida real e a falha intermitente dos testes. Só (a) deixava o segundo como está.
- **Porquê não (b) sozinha.** É a recusa que acontece quando o antivírus demora mais. Nesse caso perdia-se o alvo na mesma.
- **Uma alternativa recusada.** Não substituir quando a pasta nova é igual à antiga evitaria quase todas as trocas, porque a geração é determinística (teste (i)). Mas acrescenta uma comparação de árvores e não resolve o caso em que há diferenças.

Pormenores:

- **Onde fica a reserva:** em `<destino>.gerar_antigo\<perfil>\<sub>`, ao lado de `temporaria`. Assim fica no mesmo disco (o `os.replace` não copia) e fora de `temporaria`, que o `finally` apaga. Se a reposição falhar, a pasta antiga sobrevive e a mensagem diz onde está. Uma pasta `app\normas.gerar_antigo` que fique por isso aparece no `git status` (não está no `.gitignore`), o que é bom: fica à vista.
- **No início de cada execução**, `<destino>.gerar_antigo` apaga-se como hoje se apaga a `temporaria`. O que lá está é sempre uma geração anterior, que o script volta a produzir a partir de `dados\` (teste (i)). Por isso não se pede intervenção manual.
- **Novas tentativas:** só para `PermissionError` (a recusa do Windows, `WinError` 5 ou 32). Qualquer outro `OSError` sai à primeira. São `TENTATIVAS = 10`, com `PAUSA_S = 0.2` entre elas, o que dá menos de 2 s por troca e só quando há recusa. O script corre-se à mão e estes valores não são dados de negócio. Ficam constantes do módulo, sem configuração, para os testes poderem pôr `PAUSA_S` a 0.
- **Mensagens:** as falhas da troca passam a `ErroGeracao`, em português, com o caminho e a exceção. O `main` já as escreve ("Erro: …") e sai com 1, sem traceback. A docstring de `ErroGeracao` ("não se deixa nada gerado") fica como está. Os perfis trocados antes da falha ficam com a geração nova, como hoje. Cada pasta fica completa, e com os mesmos `dados\` é igual à antiga.
- **Limite conhecido, que já existia:** se a troca falhar a meio, um perfil pode ficar com `xsd_trabalho` novo e `tabelas` antigas, ou um perfil novo e outro antigo. Com os mesmos `dados\` os bytes são iguais. A mensagem manda voltar a correr o script.

## 4. Como se testa sem depender do antivírus

Troca-se o `os` **do módulo do script** (`monkeypatch.setattr(SCRIPT, "os", falso)`; o `SCRIPT` é o módulo que `tests/test_xsd_trabalho.py` já carrega) por um falso que delega no verdadeiro e só muda o `replace`. O `shutil` continua com o `os` verdadeiro (importa o seu), e o resto do processo também. A recusa é a do Windows (`PermissionError`) e decide-se por origem e destino, sem depender de tempos.

```python
class _OsQueRecusa:
    """O `os` do script com um `replace` que levanta `PermissionError` (a recusa do Windows quando outro programa,
    como o antivírus, tem a pasta aberta) nas primeiras `vezes` chamadas que `recusar(origem, destino)` escolhe; as
    outras, e o resto do `os`, são as verdadeiras."""

    def __init__(self, recusar, vezes=None):
        self.recusar = recusar
        self.vezes = vezes  # None: recusa sempre
        self.recusadas: list[tuple[Path, Path]] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        origem, destino = Path(origem), Path(destino)
        if self.recusar(origem, destino) and (self.vezes is None or len(self.recusadas) < self.vezes):
            self.recusadas.append((origem, destino))
            raise PermissionError(13, "Acesso negado (teste)")
        os.replace(origem, destino)
```

Os nomes `<destino>.gerar_tmp` e `<destino>.gerar_antigo` usam-se nos testes para dizer qual troca falha. O primeiro já existe no script. O segundo é deste plano.

## 5. Passos (criador)

### Passo 1 — `scripts/gerar_xsd_trabalho.py`

- `import time` no topo, junto dos outros.
- Constantes a seguir a `NOME_SCRIPT`, com comentário "E-190: novas tentativas quando o Windows recusa mudar o nome (antivírus, indexação)": `TENTATIVAS = 10` e `PAUSA_S = 0.2`.
- Duas funções novas, na secção "Geração", antes de `gerar`:

```python
def _mover(origem: Path, destino: Path) -> None:
    """`os.replace` com novas tentativas, durante pouco tempo, quando o Windows o recusa por outro processo ter o
    ficheiro ou a pasta aberta (antivírus, indexação): E-190. Outro erro sai à primeira."""
    for tentativa in range(1, TENTATIVAS + 1):
        try:
            os.replace(origem, destino)
            return
        except PermissionError:
            if tentativa == TENTATIVAS:
                raise
            time.sleep(PAUSA_S)


def _trocar_pasta(nova: Path, alvo: Path, reserva: Path) -> None:
    """Põe `nova` no lugar de `alvo` sem nunca deixar `alvo` em falta (E-190): o antigo passa primeiro a `reserva` e
    volta ao lugar se a troca falhar. Só depois da troca feita se apaga a reserva."""
    if alvo.exists():
        reserva.parent.mkdir(parents=True, exist_ok=True)
        try:
            _mover(alvo, reserva)
        except OSError as exc:
            raise ErroGeracao(f"Não foi possível substituir {alvo} ({exc}): ficou como estava. Volte a correr o script.") from exc
    try:
        _mover(nova, alvo)
    except OSError as exc:
        if not reserva.exists():
            raise ErroGeracao(f"Não foi possível criar {alvo} ({exc}). Volte a correr o script.") from exc
        try:
            _mover(reserva, alvo)
        except OSError:
            raise ErroGeracao(
                f"Não foi possível substituir {alvo} ({exc}) nem repor a pasta antiga, que ficou em {reserva}. "
                "Volte a correr o script, que gera tudo de novo a partir de dados\\."
            ) from exc
        raise ErroGeracao(
            f"Não foi possível substituir {alvo} ({exc}): a pasta antiga foi reposta. Volte a correr o script."
        ) from exc
    shutil.rmtree(reserva, ignore_errors=True)
```

- Em `gerar`:
  - a seguir a `temporaria = …`: `antiga = destino.parent / (destino.name + ".gerar_antigo")  # reservas da troca (E-190)`;
  - o `if temporaria.exists(): shutil.rmtree(temporaria)` passa a valer para as duas: `for pasta in (temporaria, antiga):` / `if pasta.exists(): shutil.rmtree(pasta)`;
  - no ciclo final, as duas linhas `if alvo.exists(): shutil.rmtree(alvo)` e `os.replace(temporaria / perfil.pasta.name / sub, alvo)` passam a `_trocar_pasta(temporaria / perfil.pasta.name / sub, alvo, antiga / perfil.pasta.name / sub)`;
  - `os.replace(temporaria / "CORRECOES.md", destino / "CORRECOES.md")` passa a `_mover(…)` com os mesmos argumentos;
  - no `finally`, depois do `shutil.rmtree(temporaria, ignore_errors=True)`: `if antiga.exists() and not any(p.is_file() for p in antiga.rglob("*")):` / `shutil.rmtree(antiga, ignore_errors=True)`. A reserva só fica quando guarda a única cópia antiga de uma pasta, isto é, quando a reposição falhou.
  - o comentário "Só no fim se substitui o que estava (…)" ganha "; cada pasta antiga passa a uma reserva e volta se a troca falhar (E-190)".
- O que **não** muda: a geração em `temporaria`, as verificações, os nomes e o conteúdo do que se escreve, o `main`, e o "não toca em mais nada de `app/normas/`" (a reserva fica ao lado do destino, como a `temporaria`, nunca dentro).

*Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py` passa sem testes novos (os (h), (i) e (j) existentes cobrem a geração normal, com e sem alvo antigo).

### Passo 2 — `tests/test_xsd_trabalho.py` (CRLF)

Imports novos: `import os`. Secção nova a seguir a `test_j_falha_se_o_original_mudou`, antes de `# (k) e (l)`, com o título `# (n) troca das pastas geradas que o Windows recusa (E-190)`, com a classe `_OsQueRecusa` da secção 4 e um auxiliar:

```python
def _gerar_com_marca(normas: Path, perfil: str, sub: str) -> Path:
    """Gera em `normas` e põe na pasta `<perfil>/<sub>` um ficheiro que só a pasta antiga tem."""
    SCRIPT.gerar(DADOS, normas)
    marca = normas / PERFIS[perfil].pasta.name / sub / "marca_antiga.txt"
    marca.write_bytes(b"antiga")
    return marca
```

Em todos os testes: `monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)` antes de trocar o `os`; `normas = tmp_path / "normas"`; `nova = tmp_path / "normas.gerar_tmp" / <pasta do perfil> / sub`; `alvo = normas / <pasta do perfil> / sub`; `reserva = tmp_path / "normas.gerar_antigo" / <pasta do perfil> / sub`; `_sem_restos = lambda: sorted(p.name for p in tmp_path.iterdir()) == ["normas"]`.

1. **`test_n_troca_recusada_repoe_a_pasta_antiga(tmp_path, monkeypatch, perfil, sub)`**, parametrizado com `("NT2017", "xsd_trabalho")` (a primeira troca) e `("NT2026", "tabelas")` (a última).
   - `marca = _gerar_com_marca(normas, perfil, sub)`; `antes = _hashes_pasta(normas)`;
   - `falso = _OsQueRecusa(lambda o, d: (o, d) == (nova, alvo))`; trocar o `os`; `with pytest.raises(SCRIPT.ErroGeracao) as erro: SCRIPT.gerar(DADOS, normas)`;
   - afirmar:
     - `falso.recusadas == [(nova, alvo)] * SCRIPT.TENTATIVAS`;
     - `str(alvo)` e "a pasta antiga foi reposta" na mensagem;
     - `_hashes_pasta(normas) == antes`: a marca continua lá, e os perfis trocados antes ficaram com bytes iguais;
     - `_sem_restos()`.
   - Depois, com o `os` verdadeiro (`monkeypatch.setattr(SCRIPT, "os", os)`), `SCRIPT.gerar(DADOS, normas)` corre sem erro, e afirma-se:
     - `not marca.exists()`;
     - `_gerados(normas) == _gerados(NORMAS)`;
     - `_sem_restos()`.
2. **`test_n_troca_e_reposicao_recusadas_deixam_a_reserva_e_dizem_onde(tmp_path, monkeypatch)`**, com `("NT2017", "tabelas")`.
   - `marca = _gerar_com_marca(…)`; `antigos = _hashes_pasta(alvo)`;
   - `falso = _OsQueRecusa(lambda o, d: d == alvo)`: recusa a troca e a reposição;
   - `pytest.raises(SCRIPT.ErroGeracao)`, e afirmar:
     - `len(falso.recusadas) == 2 * SCRIPT.TENTATIVAS`;
     - `str(reserva)` na mensagem;
     - `not alvo.exists()`;
     - `_hashes_pasta(reserva) == antigos`: a cópia antiga não se perdeu, e a marca está nela.
   - Depois, com o `os` verdadeiro, `SCRIPT.gerar(DADOS, normas)` corre sem erro, e afirma-se:
     - `_gerados(normas) == _gerados(NORMAS)`;
     - `_sem_restos()`: a reserva da execução anterior foi apagada no início, e a pasta voltou a ser gerada.
3. **`test_n_troca_recusada_sem_pasta_antiga_nao_deixa_restos(tmp_path, monkeypatch)`**: o caso visto no `test_h_…`, com o destino ainda vazio. Sem `_gerar_com_marca`. Com `("NT2017", "xsd_trabalho")`:
   - `falso = _OsQueRecusa(lambda o, d: (o, d) == (nova, alvo))`;
   - `pytest.raises(SCRIPT.ErroGeracao)` com `str(alvo)` e "Não foi possível criar" na mensagem;
   - `len(falso.recusadas) == SCRIPT.TENTATIVAS`;
   - `not alvo.exists()` e `_sem_restos()`.
4. **`test_n_recusa_passageira_tenta_de_novo_e_gera(tmp_path, monkeypatch, caso)`**, parametrizado. Em todos os casos é a segunda geração para o mesmo `normas`, com `("NT2017", "xsd_trabalho")` e `marca = _gerar_com_marca(…)`. Os casos:

   | `caso` | O que o falso recusa |
   |---|---|
   | `"troca"` | `(o, d) == (nova, alvo)` |
   | `"reserva"` | `(o, d) == (alvo, reserva)` |
   | `"correcoes"` | `d == normas / "CORRECOES.md"` |

   - `falso = _OsQueRecusa(<recusar do caso>, vezes=3)`;
   - `SCRIPT.gerar(DADOS, normas)` corre sem erro;
   - afirmar:
     - `len(falso.recusadas) == 3`;
     - `not marca.exists()`;
     - `_gerados(normas) == _gerados(NORMAS)`;
     - `_sem_restos()`.
5. **`test_n_reserva_de_execucao_anterior_apaga_se_no_inicio(tmp_path, monkeypatch)`**, sem falso. Simula o que fica quando o `shutil.rmtree(reserva, ignore_errors=True)` de uma execução anterior não apagou tudo.
   - `SCRIPT.gerar(DADOS, normas)`;
   - escrever `b"resto"` em `reserva / "resto.txt"`, com `("NT2017", "tabelas")` e as pastas criadas (`parents=True`);
   - `SCRIPT.gerar(DADOS, normas)` corre sem erro;
   - afirmar `_gerados(normas) == _gerados(NORMAS)` e `_sem_restos()`.

   No Windows, um `os.replace` de uma pasta para um nome que já existe (mesmo vazio) é recusado com `PermissionError` (`WinError` 5; sonda do planeador, 2026-12-05). Sem a limpeza do início, a troca de `nt2017\tabelas` falharia.

*Verificação:* `& .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py` passa (mais 8 casos: 2 + 1 + 1 + 3 + 1). Os (h), (i) e (j) existentes passam sem mudança.

### Passo 3 — suite completa

`& .\.venv\Scripts\python.exe -m pytest`: o total anterior mais 8, 0 falhados, nenhum saltado a mais. `git status --porcelain app/normas` igual ao de antes, e não aparece `app/normas.gerar_tmp` nem `app/normas.gerar_antigo`.

## 6. Verificação pelo validador

1. A suite completa, como no passo 3, e os `dados\` intocados (o `test_h_…` já o afirma).
2. **Resultado igual byte a byte:** o `test_i_geracao_deterministica_e_igual_ao_guardado` passa. Além disso, numa cópia do projeto no scratchpad (E-156), corre-se lá `python scripts\gerar_xsd_trabalho.py`: o script da cópia escreve no `app\normas` da cópia e lê `dados\` da cópia, ou o do projeto, só para leitura. Depois, os SHA-256 de `<cópia>\app\normas\{nt2017,nt2026}\{xsd_trabalho,tabelas}\**` e de `CORRECOES.md` têm de ser iguais aos da árvore real.
3. **Mutações na cópia** do scratchpad, uma de cada vez, em `scripts/gerar_xsd_trabalho.py` da cópia (LF). Corre-se `tests\test_xsd_trabalho.py -k "test_n_ or test_h_ or test_i_"` na cópia.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| X0 | nenhuma (controlo) | nada falha |
| X1 | voltar ao código de antes no ciclo final: `if alvo.exists(): shutil.rmtree(alvo)` e `os.replace(temporaria / perfil.pasta.name / sub, alvo)` em vez de `_trocar_pasta(…)` | n1, n2, n3 (sai `PermissionError` e não `ErroGeracao`; o alvo desaparece), n4 `"troca"` e `"reserva"` |
| X2 | `_trocar_pasta`: tirar a reposição (o `try: _mover(reserva, alvo)` / `except` e o `raise` final passam a um só `raise ErroGeracao(…) from exc`) | n1 (o alvo fica em falta), n2 (o número de recusas) |
| X3 | `_mover`: sem novas tentativas (`if tentativa == TENTATIVAS:` → `if True:`) | n1, n2 e n3 (o número de recusas), n4 (os três casos) |
| X4 | `_mover`: `except PermissionError:` → `except FileNotFoundError:` | n1, n2, n3 (sai `PermissionError`), n4 |
| X5 | `gerar`, `finally`: apagar sempre a reserva (`shutil.rmtree(antiga, ignore_errors=True)` sem a condição) | n2 (a cópia antiga perde-se) |
| X6 | reserva dentro da temporária: `antiga / perfil.pasta.name / sub` → `temporaria / perfil.pasta.name / (sub + ".antigo")` | n2 (o `finally` apaga a cópia antiga com a temporária) |
| X7 | `_trocar_pasta`: tirar o `shutil.rmtree(reserva, ignore_errors=True)` final | n1 (segunda geração), n4 (`_sem_restos`: fica `normas.gerar_antigo` com ficheiros) |
| X8 | `CORRECOES.md` com `os.replace(…)` em vez de `_mover(…)` | n4 `"correcoes"` |
| X9 | `gerar`: o `antiga` deixa de se apagar no início (só `temporaria` no ciclo) | n5 (o `_mover(alvo, reserva)` é recusado porque a reserva já existe: `ErroGeracao`) |

**Nenhuma foi experimentada pelo planeador** (a sonda da secção 1 só confirmou o erro com o código de hoje). Se alguma sobreviver, é para relatar, não para adaptar o teste.

4. Leitura do código e dos testes:
   - o script continua a só ler `dados\`, e não escreve fora de `<destino>`, `<destino>.gerar_tmp` e `<destino>.gerar_antigo`;
   - não há `shutil.rmtree(alvo)` antes da troca;
   - os testes novos só trocam o `os` do módulo do script (nunca o `os` global nem o `shutil`) e põem `PAUSA_S` a 0;
   - nenhum teste novo escreve em `app/normas`.

## 7. Plano original

Aplicado pelo planeador com este plano (2026-12-05):

- `docs/planos/F1_plano.md`, T1.4. Na interface, a seguir a "não toca em mais nada de `app/normas/`": "A substituição nunca deixa um perfil sem `xsd_trabalho/` ou `tabelas/`. Cada pasta antiga passa primeiro a uma reserva ao lado (`<destino>.gerar_antigo`) e volta ao lugar se a troca falhar. Cada `os.replace` tenta de novo durante pouco tempo se o Windows o recusar (E-190; `docs/planos/E-190_correcao.md`)." Na lista de testes, o (n).
- `docs/PLANO.md`, linha T1.4, coluna dos testes: o (n).

## 8. Condições de paragem

- Algum teste (h), (i) ou (j) existente deixa de passar: pára e relata. A correção não pode mudar o que se gera.
- Para os testes novos passarem seria preciso mudar o conteúdo gerado, escrever em `app/normas` ou ler fora de `dados\`: pára e relata.
- O `n5` falha com o código do passo 1: pára e relata. A limpeza do início não está a apagar a reserva.
- A falha intermitente volta a aparecer, com `ErroGeracao` e sem perder pastas: não é paragem, mas relata-se. Quer dizer que a retenção durou mais do que as novas tentativas; aumentar `TENTATIVAS` ou `PAUSA_S` pede indicação da sessão principal.
