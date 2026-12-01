# E-066 — Plano de correção: o teste (a) não carrega os XSD pelo `esquema()` da aplicação; docstring de `autor_atual` cita a P-01

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (código, reverificação final, N-8), com a observação sobre `app/core/auditoria.py`. Gravidade indicada: menor.
> Executa: **criador** (`tests/test_xsd_trabalho.py`, `app/core/auditoria.py`). Verifica: validador.
> Alterações a documentos do planeador (`docs/planos/F1_plano.md`, `docs/PLANO.md`): aplicadas nesta data (secção 5).

## 1. Confirmação

**Confirmado**, pela leitura do código:

- `tests/test_xsd_trabalho.py`, `test_a_os_34_xsd_carregam`: `etree.XMLSchema(_arvore(caminho))`, com `_arvore` = `etree.parse(str(caminho))`, o parser por omissão do `lxml`. A aplicação carrega por `app.validacao.xsd.esquema()`, com `_parser_xsd()` (`no_network=True` e o resolver `_SoFicheirosLocais`, E-032). O teste (a) não passa pelo código da aplicação.
- O mesmo nos testes (k) e (l): `_esquema` do próprio teste, com o parser por omissão e uma cache própria (`_ESQUEMAS` do teste).
- Onde o `esquema()` é exercido sem `tests/fixtures_reais`: `tests/test_validacao_xsd.py` l. 44–48 (`validar_xsd` dos três sintéticos BA, DTAS e CPLC nos dois perfis: 6 dos 30 pares) e os testes de rede (m), com perfis de ensaio. Os outros 24 pares só passam pelo `esquema()` nos testes com a pasta plana (T1.8, testes 1 e 6, por `validar`).
- `app/core/auditoria.py`, `autor_atual`: docstring "O autor é a conta Windows da sessão (P-01)." Desde o E-052 o pressuposto é o A-20 (a resposta à P-01 não fala da identificação); o `F1_plano.md` T1.3 já diz "A-20". Procura (Grep `\b[PAD]-\d\d\b` em `app/`, `tests/`, `scripts/`): as outras citações (D-03 e A-02 em `nomes.py`; D-06, P-07, D-07, A-04, D-08 em `gerar_xsd_trabalho.py` e no `CORRECOES.md`; P-03 num comentário de `test_rececao.py`) estão de acordo com o `DUVIDAS.md`.

## 2. Causa

O teste (a) foi escrito pela T1.4 antes de existir o `esquema()` (T1.8) e o E-032 mudou o carregamento da aplicação sem rever os testes que carregam XSD por conta própria. A docstring é resíduo do E-052, que mudou os documentos e não procurou as citações da P-01 no código.

**Outros sítios (procura feita):** Grep `XMLSchema(` em `app/`, `scripts/`, `tests/`: na aplicação, só `esquema()`; nos testes, o (a), o `_esquema` de (k) e (l) e o controlo do teste (m) (que tem de usar o `lxml` por omissão, para mostrar que esse iria à rede: fica). Os `etree.parse` dos testes que leem um XSD como árvore (por exemplo `_elementos_decimal_positivo`, `test_validacao_xsd.py` l. 275) não carregam esquemas: ficam.

## 3. Escolha para o teste (a)

O gestor deu duas formas: os 34 por `esquema()`, ou os 30 de mapa por `esquema()` e os 4 `TiposDados` sozinhos. Escolhe-se a primeira, sem mudar a aplicação: os 4 `TiposDados` carregam-se por `esquema()` com um perfil de ensaio (`dataclasses.replace`, a mesma técnica do teste (m)), em que o "tipo" aponta para o ficheiro `TiposDados`. Assim os 34 passam pelo mesmo parser e resolver, e o `esquema()` não ganha uma função nova só para o teste.

## 4. Passos (criador)

**Passo 1 — `tests/test_xsd_trabalho.py`, teste (a).** Substituir `test_a_os_34_xsd_carregam` por:

```python
@pytest.mark.parametrize("codigo", ["NT2017", "NT2026"])
def test_a_os_34_xsd_carregam_pelo_esquema_da_aplicacao(codigo):
    """Os 34 carregam pelo `xsd.esquema()`, com o parser e o resolver da aplicação (E-032, E-066)."""
    perfil = PERFIS[codigo]
    for tipo in TIPOS:
        xsd._ESQUEMAS.pop((codigo, tipo), None)  # o carregamento faz-se neste teste
        assert isinstance(xsd.esquema(perfil, tipo), etree.XMLSchema), tipo
        assert (codigo, tipo) in xsd._ESQUEMAS
    for nome in perfil.xsd_tipos_dados:
        ensaio = dataclasses.replace(perfil, codigo=f"TESTE_A_{codigo}", xsd_por_tipo={"TIPOS_DADOS": nome})
        try:
            assert isinstance(xsd.esquema(ensaio, "TIPOS_DADOS"), etree.XMLSchema), nome
        finally:
            xsd._ESQUEMAS.pop((ensaio.codigo, "TIPOS_DADOS"), None)
```

`test_a_ha_34_xsd` fica. Nenhum dos dois usa `pasta_plana`.

**Passo 2 — `tests/test_xsd_trabalho.py`, testes (k) e (l).** `_esquema(codigo, tipo)` passa a `return xsd.esquema(PERFIS[codigo], tipo)`; retirar o dicionário `_ESQUEMAS` do teste. Os testes (k) e (l) não mudam de outra forma.

**Passo 3 — `app/core/auditoria.py`, `autor_atual`.** Docstring: `"""O autor é a conta Windows da sessão (pressuposto A-20; a resposta à P-01 não fala da identificação)."""`. O código não muda.

## 5. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa; (k) e (l) com o mesmo resultado (99 no NT2017; só os 3 DPPI e os 3 EC falham no NT2026).

Provas de que o teste novo exercita o `esquema()` (o validador faz-as numa cópia do projeto fora da pasta, ou com o passo desfeito, e repõe):

1. **Mutação do resolver:** em `app/validacao/xsd.py`, `_SoFicheirosLocais.resolve` passa a levantar `OSError` para qualquer URL. O teste (a) novo falha (o resolver é chamado logo para o próprio XSD; num ensaio do planeador fora do projeto, com esta mutação, os 30 de mapa falharam pelo `esquema()`), e o teste (a) antigo passa (ensaio: os 30 carregam pelo `lxml` por omissão). É a prova de "falha antes, passa depois" para a cobertura. O mesmo ensaio, sem mutação, carregou os 34 pelo código do passo 1.
2. **Sem ficheiros reais:** com `tests/fixtures_reais` renomeada, `pytest tests\test_xsd_trabalho.py -k test_a` passa e não é saltado.
3. Grep `P-01` em `app/core/auditoria.py`: 0; Grep `A-20`: 1.

> **Nota (2026-11-29; E-069).** A verificação 3, tal como está acima, não pode passar: o texto que o passo 3 manda escrever contém "P-01" ("a resposta à P-01 não fala da identificação"). O erro é deste plano, não do código. A verificação 3 passa a ser: Grep `sessão \(P-01\)` em `app/core/auditoria.py`: 0 (a forma antiga, que citava a P-01 como origem do autor); Grep `pressuposto A-20` no mesmo ficheiro: 1; e a docstring de `autor_atual` é exatamente a do passo 3. O texto original da verificação 3 fica acima como registo.

## 6. Alterações a documentos (planeador; aplicadas em 2026-11-29)

- `docs/planos/F1_plano.md`: T1.4, testes (a), (k) e (l) (por `xsd.esquema`); cabeça.
- `docs/PLANO.md`: T1.4, teste (a) (pelo `esquema()`, sem depender dos ficheiros reais); cabeça.
