# E-030 — Plano de correção: valores vazios na configuração

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E2). Gravidade indicada: corrigir antes de fechar.
> Executa: **criador** (`app/core/config.py`, `tests/test_config.py`, `docs/DECISOES.md`). Verifica: validador.
> Relacionado: E-031 (pastas dentro do projeto), E-033 (o mesmo leitor de `.env`). As três correções tocam no mesmo ficheiro; aplicam-se pela ordem E-030, E-033, E-031.

## 1. Confirmação

**Confirmado.** Ensaio do planeador em 2026-11-29: `carregar_config` chamado de fora do projeto, com `raiz` numa pasta temporária e `LOCALAPPDATA` injetado (`.venv\Scripts\python.exe -B`, nada escrito no projeto).

| Entrada | Resultado atual |
|---|---|
| `SNCAP_ANFITRIAO=""` (ambiente ou `.env` com `SNCAP_ANFITRIAO=`) | `anfitriao == ''` |
| `SNCAP_ANFITRIAO="  "` | `anfitriao == '  '` |
| `SNCAP_PASTA_ENTRADA=""`, `SNCAP_PASTA_VALIDADOS=""` ou `SNCAP_PASTA_ARQUIVO=""` (ambiente ou `.env`) | a pasta é a própria `raiz` |
| `SNCAP_PASTA_ENTRADA=" "` | a pasta é a própria `raiz` |
| `SNCAP_BASE_DADOS=""` | omissão (`<LOCALAPPDATA>\SNC-AP_Report\snc_ap.sqlite3`) |
| `SNCAP_BASE_DADOS=" "` | **a base é a própria `raiz`** (uma pasta), caso não relatado pelo validador |
| `SNCAP_PORTA=""`, `SNCAP_INTERVALO_LEITURA_S=""` | `ConfiguracaoInvalida` ("tem de ser um número inteiro") |

Efeito do anfitrião vazio, confirmado nas fontes: `arrancar.py` l. 16 passa `config.anfitriao` ao `uvicorn.run`; o `uvicorn` passa-o a `loop.create_server(host=config.host, …)` (`.venv\Lib\site-packages\uvicorn\server.py` l. 182–184); o `asyncio` troca `''` por "todas as interfaces" (`Lib\asyncio\base_events.py` do Python 3.12, l. 1527–1528: `if host == '': hosts = [None]`). Viola a restrição 10.

## 2. Causa

- `obter` (`app/core/config.py` l. 93–98) considera definida qualquer variável **presente**, mesmo vazia. `pasta()` (l. 100–101) passa `""` a `Path`, que dá `.`, e `raiz / "."` resolve para a `raiz`.
- O criador já tratou o vazio só para a base (`if texto_base:`, l. 104), e não os espaços. O comportamento ficou diferente de variável para variável.
- **Erro do plano:** a T1.2 (`docs/planos/F1_plano.md` l. 213–227) não diz o que fazer com um valor vazio. O código seguiu o plano.

Outros sítios com a mesma causa:

| Onde | Efeito | Ação |
|---|---|---|
| `config.py` l. 103–107 (`SNCAP_BASE_DADOS=" "`) | base = a pasta `raiz` | Coberto pelo passo 1 |
| `config.py` l. 125–128 (porta e intervalo vazios) | `ConfiguracaoInvalida`, ao contrário das outras variáveis | Coberto pelo passo 1 (passam a dar a omissão) |
| `arrancar.py`, `app/web/main.py`, `app/rececao/leitura.py` (lote B) | Usam o `Config` já construído; não leem variáveis | Nenhuma |
| `tests/conftest.py` `config_temporaria` | Constrói o `Config` à mão, sem `carregar_config` | Nenhuma |

Observação, fora deste erro: `tests/test_web.py` l. 109–123 (teste 5 da T1.9) chama `carregar_config()` com a raiz real, por isso lê o `.env` da raiz do projeto, se o programador tiver um. Hoje não há `.env`; não se corrige aqui.

## 3. Interpretações possíveis (decisão técnica, não contabilística)

| | Valor vazio ou só com espaços | Prós | Contras |
|---|---|---|---|
| **(a) recomendada** | Conta como **não definido nessa fonte**: consulta-se a fonte seguinte (ambiente → `.env` → omissão) | Igual ao que o código já faz para `SNCAP_BASE_DADOS`; todas as omissões são as seguras (`127.0.0.1`, pastas no `.gitignore`, base em `%LOCALAPPDATA%`); `CHAVE=` no `.env` desliga uma linha sem a apagar | Um vazio escrito por engano passa sem aviso (mas cai sempre no valor seguro) |
| (b) | `ConfiguracaoInvalida` em português | Nada fica implícito | Muda o comportamento atual de `SNCAP_BASE_DADOS=""`; a aplicação não arranca por uma linha vazia |

Recomendo a (a). Se o gestor preferir a (b), os passos mudam só no ramo do `if` (levantar `ConfiguracaoInvalida` em vez de passar à fonte seguinte) e nos resultados esperados dos testes.

## 4. Passos (interpretação a)

**Passo 1 — `app/core/config.py`, função `obter` (l. 93–98).** Cada fonte só conta se o valor, sem espaços nas pontas, não for vazio; o valor devolvido é o valor sem espaços nas pontas:

```python
def obter(nome: str, omissao: str | None = None) -> str | None:
    for fonte in (ambiente, env):
        valor = fonte.get(nome)
        if valor is not None and valor.strip():
            return valor.strip()
    return omissao
```

Não mexer em mais nada da função `carregar_config`: o `if texto_base:` (l. 104) continua certo e passa a ver `None` em vez de `""`.

**Passo 2 — `tests/test_config.py`.** Testes novos (todos com `_cfg(tmp_path, …)`, como os existentes):

1. `test_anfitriao_vazio_usa_omissao`: `SNCAP_ANFITRIAO=""` e `SNCAP_ANFITRIAO="   "` → `anfitriao == "127.0.0.1"`.
2. `test_pastas_vazias_usam_omissao`: para cada uma de `SNCAP_PASTA_ENTRADA`, `SNCAP_PASTA_VALIDADOS`, `SNCAP_PASTA_ARQUIVO`, com `""` e com `" "` → a pasta é a mesma de `test_pastas_por_omissao` e **nunca** `tmp_path.resolve()`.
3. `test_base_vazia_usa_omissao`: `SNCAP_BASE_DADOS=" "` → base igual à de `test_base_por_omissao`.
4. `test_porta_e_intervalo_vazios_usam_omissao`: `SNCAP_PORTA=""` → 8000; `SNCAP_INTERVALO_LEITURA_S=""` → 300.
5. `test_vazio_no_ambiente_passa_ao_env`: `.env` em `tmp_path` com `SNCAP_PORTA=9000`; ambiente com `SNCAP_PORTA=""` → 9000.
6. `test_env_com_valores_vazios`: `.env` com as linhas `SNCAP_ANFITRIAO=` e `SNCAP_PASTA_ARQUIVO=` → `anfitriao == "127.0.0.1"` e `pasta_arquivo == (tmp_path / "arquivo").resolve()`.

Antes da correção, os testes 1, 2, 3, 4 e 6 falham; o 5 falha também (hoje o `""` do ambiente ganha e dá `ConfiguracaoInvalida`).

**Passo 3 — `docs/DECISOES.md`.** Acrescentar, na secção do lote A, a decisão com o próximo número `I-` livre: "Na configuração, um valor vazio ou só com espaços conta como não definido nessa fonte (ambiente → `.env` → omissão), para todas as variáveis `SNCAP_*`; os valores leem-se sem espaços nas pontas. | E-030: o plano não previa valores vazios; um anfitrião vazio punha o servidor em todas as interfaces (restrição 10) e uma pasta vazia dava a raiz do projeto (restrição 9)."

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_config.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: todos passam (os 10 testes atuais e os 6 novos); a suite completa sem falhas e sem saltados no PC com `tests/fixtures_reais/`.

Verificação do validador, além dos testes: repetir os casos da tabela da secção 1 e confirmar que nenhum dá `anfitriao` vazio, nem uma pasta ou base igual à `raiz`.

## 6. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`, T1.2:

- Depois do item "Ordem: `ambiente` > `.env` em `<raiz>\.env` > omissão." (l. 224), acrescentar: "- Um valor vazio ou só com espaços conta como não definido nessa fonte e passa-se à seguinte (E-030). Os valores usam-se sem espaços nas pontas."
- Na lista de testes (l. 229–239), acrescentar: "11. valores vazios ou só com espaços em `SNCAP_ANFITRIAO`, `SNCAP_PASTA_*`, `SNCAP_BASE_DADOS`, `SNCAP_PORTA` e `SNCAP_INTERVALO_LEITURA_S`, no ambiente e no `.env`, dão a omissão; um vazio no ambiente deixa valer o `.env` (E-030)."

`docs/PLANO.md`, T1.2, coluna "O que criar e onde" (l. 544): a seguir a "lidos de variáveis de ambiente ou `.env`;" acrescentar "um valor vazio conta como não definido (E-030);".
