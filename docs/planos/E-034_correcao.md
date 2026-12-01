# E-034 — Plano de correção: datas com fuso que se leem sem fuso no SQLite

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E6). Gravidade indicada: menor.
> Executa: **criador** (`app/core/modelos.py`, `app/web/main.py`, `tests/test_modelos.py`, `docs/DECISOES.md`). Verifica: validador.

## 1. Confirmação

**Confirmado, com dois efeitos a mais.** Ensaio do planeador em 2026-11-29: `criar_motor` numa pasta temporária, `SQLAlchemy` 2.1.9 do `.venv`, corrido de fora do projeto com `-B`.

| Caso | Resultado atual |
|---|---|
| `Ficheiro` gravado com `criado_em` por omissão (`agora()`, UTC com fuso), lido na mesma sessão (`expire_on_commit=False`) | com fuso (`tzinfo=timezone.utc`) |
| O mesmo, lido numa sessão nova | **sem fuso** (`tzinfo None`); na base fica o texto `'AAAA-MM-DD hh:mm:ss.ffffff'`, sem fuso |
| `agora() > f.criado_em` | `TypeError: can't compare offset-naive and offset-aware datetimes` |
| `criado_em = 2026-01-01 12:00+01:00` | grava `'2026-01-01 12:00:00.000000'` e lê-se como 12:00 UTC: **instante errado em uma hora, sem aviso** |
| `criado_em = 2026-01-01 12:00` (sem fuso) | aceite sem erro |

Em PostgreSQL, `DateTime(timezone=True)` é `TIMESTAMP WITH TIME ZONE`: guarda o instante e devolve datas com fuso. O mesmo código teria comportamentos diferentes nas duas bases, contra o MEGA_PROMPT §7.1 (l. 158: "modelo compatível com PostgreSQL"). Não há PostgreSQL neste PC: o comportamento em PostgreSQL não foi executado, só a DDL compilada (secção 4, opção 1).

## 2. Causa

- O dialeto SQLite do SQLAlchemy grava um `DateTime` como texto, com a hora de relógio da data recebida, e **deita fora o fuso**. Ao ler, devolve datas sem fuso. O `timezone=True` só tem efeito nas bases que têm o tipo (PostgreSQL).
- **Erro do plano:** a T1.3 (`docs/planos/F1_plano.md` l. 247) manda usar `DateTime(timezone=True)` como "tipo portável" com "datas em UTC". Dá como garantido que o tipo preserva o fuso em todas as bases. O código seguiu o plano (`app/core/modelos.py` l. 55, 74, 102).

Outros sítios com a mesma causa:

| Onde | Situação | Ação |
|---|---|---|
| `app/web/main.py` l. 33–38 (`_data_local`, lote B) | **Contorna o sintoma**: "o SQLite devolve datas sem fuso; guardámo-las em UTC" e acrescenta o fuso UTC se faltar. Depois da correção, o ramo deixa de ser usado e o comentário fica falso | Passo 2 |
| `app/rececao/leitura.py` l. 80 (`ResultadoLeitura.data_hora`) | Datetime com fuso, em memória; não passa pela base | Nenhuma |
| `app/rececao/leitura.py` (consultas) | Não compara datas | Nenhuma |
| `tests/` | Nenhum teste lê datas da base e as compara | Testes novos (passo 3) |

## 3. Opções

| # | O quê | Efeito em SQLite | Efeito em PostgreSQL | Avaliação |
|---|---|---|---|---|
| **1, recomendada** | Tipo `DataHoraUTC` (`TypeDecorator`) sobre `DateTime(timezone=True)`: ao gravar, recusa uma data sem fuso e converte para UTC; ao ler, uma data sem fuso recebe o fuso UTC e uma com fuso passa para UTC | DDL igual (`DATETIME`); lê-se com fuso UTC; um fuso que não seja UTC é convertido antes de gravar | DDL igual (`TIMESTAMP WITH TIME ZONE`); lê-se em UTC, seja qual for o fuso da sessão | O mesmo comportamento nas duas bases; sem migração (F1-D10); as bases de desenvolvimento já criadas continuam válidas (já têm UTC) |
| 2 | `TypeDecorator` sobre `DateTime()` sem fuso, a gravar UTC sem fuso (o padrão da documentação do SQLAlchemy) | Igual à 1 | A coluna passa a `TIMESTAMP WITHOUT TIME ZONE` | Comporta-se como a 1, mas em PostgreSQL perde-se a semântica de instante e muda a DDL que a T1.3 previa |
| 3 | Tudo sem fuso: `agora()` devolve UTC sem fuso | Sem `TypeError` com as datas da base | Igual | Volta o `TypeError` ao comparar com datas com fuso de outros sítios (`ResultadoLeitura.data_hora`); a convenção fica implícita |
| 4 | Manter e corrigir em cada sítio de uso (como `_data_local`) | — | — | Trata o sintoma e espalha-o; cada uso novo pode esquecer |

Recomendo a 1: é a correção mínima que dá o mesmo resultado nas duas bases e não muda a DDL.

## 4. Passos (opção 1)

**Passo 1 — `app/core/modelos.py`.** Importar `TypeDecorator` de `sqlalchemy`. Definir, a seguir a `agora()`:

```python
class DataHoraUTC(TypeDecorator):
    """Data e hora sempre em UTC e sempre com fuso, em SQLite e em PostgreSQL (E-034).

    Ao gravar, recusa uma data sem fuso e converte para UTC (o SQLite guarda a hora de relógio,
    sem o fuso). Ao ler, uma data sem fuso (SQLite) recebe o fuso UTC; uma com fuso
    (PostgreSQL) passa para UTC.
    """

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Data/hora sem fuso horário: não se grava (use agora()).")
        return value.astimezone(timezone.utc)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
```

Nas l. 55, 74 e 102, trocar `DateTime(timezone=True)` por `DataHoraUTC()`. O `default=agora` mantém-se. Atualizar a docstring do módulo (l. 1): "datas em UTC com fuso (`DataHoraUTC`)". Se `DateTime` deixar de ser usado diretamente fora do `impl`, continua importado por causa dele.

Protótipo executado pelo planeador numa pasta temporária, com uma tabela de ensaio e o mesmo `TypeDecorator`. Resultados: a DDL compila como `DATETIME` em SQLite e `TIMESTAMP WITH TIME ZONE` em PostgreSQL; uma data lida numa sessão nova vem com `tzinfo=timezone.utc` e compara com `datetime.now(timezone.utc)`; `12:00+01:00` lê-se `11:00+00:00`; uma data sem fuso dá `StatementError` (`ValueError`) no `commit`; um filtro `WHERE quando < <data com fuso>` funciona.

**Passo 2 — `app/web/main.py`, `_data_local` (l. 33–38).** Retirar as l. 36–37 (o `if valor.tzinfo is None` e o comentário "o SQLite devolve datas sem fuso"). Retirar `timezone` do `import` da l. 11 se deixar de ser usado. A função fica com o `None → ""` e o `astimezone().strftime(...)`. As datas chegam-lhe com fuso: da base (passo 1) ou de `ResultadoLeitura.data_hora`.

**Passo 3 — `tests/test_modelos.py`.** Testes novos (usam a fixture `fabrica` existente):

1. `test_datas_lidas_da_base_tem_fuso_utc`: gravar `Ficheiro`, `Versao` e `Auditoria` (pelo `registar`) com as datas por omissão; numa sessão nova, para `criado_em`, `recebida_em` e `data_hora`: `tzinfo` não é `None`, `utcoffset() == timedelta(0)`, e `agora() >= valor` não levanta exceção e dá `True`.
2. `test_data_noutro_fuso_grava_o_mesmo_instante`: `Ficheiro(criado_em=datetime(2026, 1, 1, 12, 0, tzinfo=timezone(timedelta(hours=1))))`; numa sessão nova, `criado_em == datetime(2026, 1, 1, 11, 0, tzinfo=timezone.utc)`.
3. `test_data_sem_fuso_recusada`: `Ficheiro(criado_em=datetime(2026, 1, 1, 12, 0))`; `pytest.raises(sqlalchemy.exc.StatementError)` no `commit`.
4. `test_colunas_de_data_usam_DataHoraUTC` (guarda como a do `Float`, l. 79–83): nenhuma coluna de `Base.metadata.tables` tem um tipo que seja instância de `sqlalchemy.DateTime`; as colunas `ficheiro.criado_em`, `versao.recebida_em` e `auditoria.data_hora` são `DataHoraUTC`.
5. `test_ddl_portavel`: com `sqlalchemy.schema.CreateTable` e `sqlalchemy.dialects.postgresql.dialect()`, a DDL de cada uma das três tabelas contém `TIMESTAMP WITH TIME ZONE` na coluna de data. Só compila: não precisa de PostgreSQL nem de controlador.

Antes do passo 1, falham os testes 1, 2, 3 e 4; o 5 já passa e fica como guarda da portabilidade da DDL.

`tests/test_web.py`: sem testes novos. Os testes atuais, que mostram datas na lista e no relatório, têm de continuar a passar depois do passo 2.

**Passo 4 — `docs/DECISOES.md`.** Próximo `I-` livre: "As colunas de data usam o tipo `DataHoraUTC` (`TypeDecorator` sobre `DateTime(timezone=True)`): grava sempre em UTC, recusa datas sem fuso e lê sempre com fuso UTC, em SQLite e em PostgreSQL; a DDL não muda. | E-034: o SQLite deitava fora o fuso (lia-se sem fuso e um fuso que não fosse UTC ficava com o instante errado); o MEGA_PROMPT §7.1 pede um modelo compatível com PostgreSQL."

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_modelos.py tests\test_web.py tests\test_rececao.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: todos passam. O validador repete o ensaio da secção 1 (gravar, ler numa sessão nova, comparar com `agora()`) e confirma que não há `TypeError`. Confirma também que `Grep "SQLite devolve datas sem fuso"` em `app/` dá 0.

Fica por verificar: o comportamento numa base PostgreSQL real (não há nenhuma neste PC). O teste 5 cobre só a DDL.

## 6. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`, T1.3:

- l. 247: "só tipos portáveis: `Integer`, `String(n)`, `Text`, `DateTime(timezone=True)`; datas em UTC, `datetime.now(timezone.utc)`" passa a "só tipos portáveis: `Integer`, `String(n)`, `Text` e, para datas, `DataHoraUTC` (`TypeDecorator` sobre `DateTime(timezone=True)` que grava em UTC, recusa datas sem fuso e lê com fuso UTC; o SQLite deita fora o fuso: E-034); datas em UTC, `datetime.now(timezone.utc)`".
- "Testes" (l. 260): acrescentar "as três datas lidas numa sessão nova têm fuso UTC e comparam com `agora()`; uma data com outro fuso grava o mesmo instante; uma data sem fuso é recusada; nenhuma coluna usa `DateTime` diretamente; a DDL em PostgreSQL tem `TIMESTAMP WITH TIME ZONE` (E-034)".

`docs/PLANO.md`, T1.3 (l. 545): a seguir a "com tipos portáveis" acrescentar "(datas sempre em UTC e com fuso também em SQLite, E-034)".
