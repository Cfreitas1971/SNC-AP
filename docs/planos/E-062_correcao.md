# E-062 — Plano de correção: pastas de trabalho iguais ou encaixadas aceites pela configuração

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-2). Gravidade indicada: menor (exige configuração errada).
> Executa: **criador** (`app/core/config.py`, `tests/test_config.py`, `docs/DECISOES.md`, secção "Comandos" do `CLAUDE.md`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`, `docs/PLANO.md`): aplicadas nesta data (secção 5).
> **Ordem:** depois do E-064 e do E-065 (mesmos ficheiros) e do E-059 (`DECISOES.md`, `CLAUDE.md`).

## 1. Confirmação

**Confirmado.** Ensaio do planeador (`.venv\Scripts\python.exe -B -I`, raiz e pastas no scratchpad, fora do projeto), `carregar_config` com `raiz` temporária:

| Configuração | Resultado |
|---|---|
| `SNCAP_PASTA_ARQUIVO=entrada` | aceite (arquivo = `entrada`) |
| `SNCAP_PASTA_ARQUIVO=entrada\arq` | aceite |
| `SNCAP_PASTA_ENTRADA=arquivo` | aceite (`entrada` = arquivo) |
| `SNCAP_PASTA_VALIDADOS=entrada` | aceite |
| `SNCAP_PASTA_ENTRADA=arquivo\e` | aceite |
| `entrada` e arquivo fora da raiz, o arquivo dentro da `entrada` | aceite |
| `SNCAP_BASE_DADOS` dentro da `entrada`, fora da raiz | aceite |

Com o arquivo = `entrada`, uma `ler_entrada` do BA sintético recebe-o e cria na `entrada` as pastas `2026\001\<sha256>\` com a cópia; a leitura seguinte lista `2026` como subpasta ignorada. O original não muda.

`carregar_config` (`app/core/config.py`) só verifica, para cada pasta, se fica dentro da `raiz` e fora das três omissões (E-031), e a base contra a `raiz`; não compara as pastas entre si. A T1.2 do `F1_plano.md` não o pedia.

## 2. Causa

Erro do plano (T1.2), da mesma família do E-031: as regras da configuração olharam para cada caminho sozinho (restrições 9 e 10) e não para a relação entre eles, que a DT-07 ("nunca altera a `entrada`") e a docstring de `leitura.py` pressupõem.

**Outros sítios:**

| Onde | Situação | Ação |
|---|---|---|
| Base de dados dentro de uma pasta de trabalho (fora da raiz) | Aceite (ensaio). Na `entrada`, `criar_motor` cria a pasta e o SQLite escreve a base e os ficheiros `-journal` na `entrada`, contra a DT-07; no arquivo ou em `validados`, que são da partilha (D-55), a base ficaria numa pasta partilhada, contra a F1-D2 (a recusa de UNC não apanha uma letra de unidade mapeada) | Corrige-se aqui (mesma verificação) |
| `tests/conftest.py`, `config_temporaria` | Constrói `Config` diretamente, com três pastas separadas e a base em `bd\`: não passa por `carregar_config` | Nenhuma |
| `tests/test_web.py` (`monkeypatch.setenv` de `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_ARQUIVO`, `SNCAP_BASE_DADOS` em pastas separadas de `tmp_path`) | Continua aceite | Nenhuma |
| `tests/test_config.py`, `test_pasta_dentro_de_uma_omissao_aceite` (arquivo = `arquivo\2027`) | Continua aceite: não se sobrepõe a `entrada` nem a `validados` | Nenhuma |

## 3. Passos (criador)

**Passo 1 — `app/core/config.py`, `carregar_config`.** Depois de calcular as três pastas (hoje dentro da chamada a `Config(...)`): guardá-las em variáveis locais (`entrada`, `validados`, `arquivo`, com os mesmos `pasta_de_trabalho(...)`), e antes do `return`:

```python
# As pastas de trabalho são separadas, e a base não fica em nenhuma delas: a receção nunca
# escreve na entrada (DT-07) e a base fica no disco local (F1-D2) (E-062).
pastas = [
    ("SNCAP_PASTA_ENTRADA", entrada),
    ("SNCAP_PASTA_VALIDADOS", validados),
    ("SNCAP_PASTA_ARQUIVO", arquivo),
]
for i, (nome_a, a) in enumerate(pastas):
    for nome_b, b in pastas[i + 1:]:
        if dentro(a, b) or dentro(b, a):
            raise ConfiguracaoInvalida(
                f"{nome_a} ({a}) e {nome_b} ({b}) são a mesma pasta ou uma está dentro da outra. "
                "As pastas de entrada, validados e arquivo têm de ser separadas."
            )
    if dentro(base, a):
        raise ConfiguracaoInvalida(
            f"A base de dados ({base}) não pode ficar dentro de {nome_a} ({a}). "
            "Use o disco local do PC (por omissão, %LOCALAPPDATA%\\SNC-AP_Report)."
        )
```

`dentro` é a função local que já existe (`alvo == pasta_mae or pasta_mae in alvo.parents`); os caminhos já vêm resolvidos. Nada mais muda.

**Passo 2 — `tests/test_config.py`**, secção nova "E-062: pastas de trabalho separadas".

1. `test_pastas_iguais_ou_encaixadas_recusadas`, parametrizado (`variaveis` → as duas variáveis esperadas na mensagem):
   - `{"SNCAP_PASTA_ARQUIVO": "entrada"}` → `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_ARQUIVO`;
   - `{"SNCAP_PASTA_ARQUIVO": r"entrada\arq"}` → as mesmas;
   - `{"SNCAP_PASTA_ENTRADA": "arquivo"}` → as mesmas;
   - `{"SNCAP_PASTA_VALIDADOS": "entrada"}` → `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_VALIDADOS`;
   - `{"SNCAP_PASTA_ENTRADA": r"arquivo\e"}` → `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_ARQUIVO`;
   - fora da raiz: `SNCAP_PASTA_ENTRADA = <tmp_path.parent>\fora_e` e `SNCAP_PASTA_ARQUIVO = <tmp_path.parent>\fora_e\a` → `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_ARQUIVO` (construir no corpo do teste, a partir de `tmp_path`).
   Cada caso: `pytest.raises(ConfiguracaoInvalida)` e as duas variáveis na mensagem. Antes do passo 1 falha (aceite).
2. `test_base_dentro_de_uma_pasta_de_trabalho_recusada`: `SNCAP_PASTA_ENTRADA = <tmp_path.parent>\fora_e2`, `SNCAP_BASE_DADOS = <…>\fora_e2\b.sqlite3` → `ConfiguracaoInvalida` com `SNCAP_PASTA_ENTRADA` na mensagem. Antes do passo 1 falha.
3. `test_pastas_separadas_fora_da_raiz_aceites`: três pastas irmãs em `tmp_path.parent` → aceite, cada uma com o caminho dado (guarda; passa antes e depois).

**Passo 3 — `docs/DECISOES.md`**, secção do lote A, a seguir à I-21, com o próximo número `I-` livre (hoje I-25): "A configuração recusa duas pastas de trabalho iguais ou uma dentro de outra, e a base de dados dentro de uma pasta de trabalho. | E-062: com o arquivo dentro da `entrada`, a receção escrevia na `entrada` (DT-07); a base numa pasta de trabalho escreveria na `entrada` ou numa pasta da partilha (F1-D2). Assumida, à espera de aprovação."

**Passo 4 — `CLAUDE.md`, secção "Comandos", parágrafo "Configuração"** (a seguir a "a base de dados nunca fica dentro do projeto."): "As três pastas são separadas (nenhuma igual a outra nem dentro de outra) e a base não fica dentro de nenhuma delas."

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_config.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa. O validador confirma que os testes 1 e 2 do passo 2 falham com o passo 1 desfeito, e repete o ensaio da secção 1: todos os casos recusados, com mensagem em português que nomeia as duas variáveis.

## 5. Alterações a documentos (planeador; aplicadas em 2026-11-29)

- `docs/planos/F1_plano.md`: T1.2, regra nova na lista e teste 14; secção 8 (frase do passo 4); cabeça.
- `docs/PLANO.md`: T1.2 (recusa de pastas iguais ou encaixadas e da base numa pasta de trabalho); cabeça.
