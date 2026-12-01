# E-032 — Plano de correção: o teste (m) "leitura sem rede" não distingue nada, e o carregamento dos XSD vai à rede

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (lote A, E4). Gravidade indicada: menor.
> Executa: **criador** (`app/validacao/xsd.py`, `tests/test_xsd_trabalho.py`, `docs/DECISOES.md`). Verifica: validador.

## 1. Confirmação

**Confirmado, e o problema é maior do que o relatado.** O teste (m) (`tests/test_xsd_trabalho.py` l. 319–339) não distingue rede bloqueada de rede permitida. Pior: a propriedade que diz testar é falsa. O `no_network=True` do `lxml` **não impede** que o `XMLSchema` vá buscar um `xs:include` por HTTP.

Ensaio do planeador em 2026-11-29, com `lxml` 6.2.0 e `libxml2` 2.11.9 do `.venv`, corrido de fora do projeto com `-B` (nada escrito no projeto). Um servidor HTTP local em `127.0.0.1`, numa porta efémera, conta os pedidos e serve um XSD válido. O XSD de ensaio tem `<xs:include schemaLocation="http://127.0.0.1:<porta>/remoto.xsd"/>`:

| Carregamento | Resultado | Pedidos ao servidor |
|---|---|---|
| `etree.XMLSchema(etree.parse(caminho))` (parser por omissão) | carrega | 1 |
| idem com `etree.XMLParser(no_network=False)` | carrega | 1 |
| `etree.XMLSchema(file=caminho)` | carrega | 1 |
| **`app.validacao.xsd.esquema(perfil, "BA")`**, com um `Perfil` de ensaio (`dataclasses.replace(PERFIS["NT2017"], codigo="TESTE_REDE", pasta=<tmp>, xsd_por_tipo={"BA": "rede.xsd"})`) | **carrega** | **1** |
| idem, com um `etree.Resolver` no parser que recusa URL com `://` fora de `file:` | `XMLSchemaParseError` ("Failed to parse the XML resource 'http://…'") | 0 |
| include local relativo (`schemaLocation="local.xsd"`) com o mesmo `Resolver` | carrega | 0 |

O teste atual passa porque aponta para `http://127.0.0.1:9/…`. Nessa porta não há nada a escutar e a ligação é recusada, haja ou não bloqueio. A segunda metade do teste usa um parser construído no próprio teste, não o código do projeto.

Entidades externas: o código do projeto está certo. `validar()` (`app/validacao/niveis.py` l. 29–38, `resolve_entities=False, no_network=True`) aplicado ao BA sintético, com `<Entidade>&x;</Entidade>` e `x` declarada `SYSTEM` para um ficheiro local que contém `503450189` (e, noutro ensaio, para `http://127.0.0.1:<porta>/ent`), dá `COM_ERROS` no nível 1, com `VG-000` "O Cabecalho não tem, ou tem vazio, o elemento: Entidade.", e 0 pedidos. Controlo: com `etree.XMLParser(resolve_entities=True)` a mesma `Entidade` lê-se `503450189`.

**Exposição real hoje: nenhuma.** Os 34 XSD de trabalho só têm `schemaLocation` com nomes de ficheiros da mesma pasta (teste (c), `tests/test_xsd_trabalho.py` l. 77–87), e o `esquema()` só carrega XSD de `perfil.pasta_xsd`. Mas a garantia de que não se vai à rede vem dos dados, não do código.

## 2. Causa

- **Erro do plano.** A T1.4 (m) (`docs/planos/F1_plano.md` l. 350) diz: "o carregamento dos XSD usa o `parser` por omissão do `lxml` (`no_network=True`)". Dá como garantido que o `no_network` cobre os `xs:include` do `XMLSchema`, e não cobre. O criador escreveu o teste sobre esse pressuposto, com um endereço que nunca responde.
- **Lacuna no código (lote B).** `app/validacao/xsd.py` l. 27: `etree.XMLSchema(etree.parse(str(caminho)))`, sem nenhuma barreira à rede nos includes.

Outros sítios:

| Onde | Situação | Ação |
|---|---|---|
| `app/validacao/niveis.py` l. 29–38 (XML recebidos) | Certo (ensaio acima) | Nenhuma; passa a ser testado pela API pública |
| `app/validacao/nomenclatura.py` l. 27 (`etree.parse` da tabela `Periodo`) | Ficheiro local copiado de `dados\`, sem DOCTYPE; parser por omissão do `lxml` 6 (não resolve entidades externas: no ensaio, `etree.fromstring` com entidade externa dá "Entity 'x' not defined") | Nenhuma |
| `tests/test_xsd_trabalho.py` (a), (k), (l) e `tests/test_validacao_xsd.py` | Carregam XSD de trabalho com o parser por omissão, mas só no teste e só sobre as cópias com includes locais | Nenhuma |
| `scripts/gerar_xsd_trabalho.py` | Não carrega esquemas (substituição de texto) | Nenhuma |

**DT-11 (salvaguarda de rede nos testes).** O `tests/conftest.py` do lote B **não tem** nenhuma fixture `autouse` de rede. É o que o plano manda: `F1_plano.md` §0, regra 8, "sem salvaguarda de rede nos testes (DT-11 é da Fase 5)". O teste (m) **não deve** testar a DT-11, por duas razões:

1. A DT-11 protege os testes de pedidos HTTP para fora de `127.0.0.1` (`docs/PLANO.md` l. 442). O (m) verifica um comportamento da aplicação, que tem de valer também fora dos testes.
2. Uma salvaguarda ao nível do socket faria passar sem efeito qualquer teste de "sem rede" que apontasse para um endereço externo. Por isso o teste novo usa um servidor em `127.0.0.1`, que a DT-11 deixa passar por definição: quando a DT-11 chegar (Fase 5), o (m) continua a medir o que mede.

## 3. Passos

**Passo 1 — `app/validacao/xsd.py`.** Carregar o XSD com um parser que recusa qualquer recurso externo que não seja um ficheiro:

```python
class _SoFicheirosLocais(etree.Resolver):
    """Recusa recursos com esquema de URL que não seja `file:` (http, https, ftp…): a aplicação não usa a rede."""

    def resolve(self, url, pubid, context):
        if "://" in url and not url.lower().startswith("file:"):
            raise OSError(f"Recurso externo recusado (a aplicação não usa a rede): {url}")
        return None


def _parser_xsd() -> etree.XMLParser:
    parser = etree.XMLParser(no_network=True)
    parser.resolvers.add(_SoFicheirosLocais())
    return parser
```

Em `esquema()`, l. 27: `etree.XMLSchema(etree.parse(str(caminho), _parser_xsd()))`. Um parser por chamada: o `esquema()` está em cache e a receção serializa o uso (F1-D6). Caminhos Windows, UNC e `file:` passam ao carregador normal (o resolver devolve `None`): o carregamento a partir da partilha (D-54) não muda.

**Passo 2 — `tests/test_xsd_trabalho.py`, secção (m).** Substituir `test_m_leitura_sem_rede` por dois testes que usam o código do projeto, com um servidor local que conta pedidos. O servidor fica numa fixture neste ficheiro, não no `conftest.py`:

- Fixture `servidor_local`: `http.server.HTTPServer(("127.0.0.1", 0), …)` numa `threading.Thread(daemon=True)`. Responde 200 a qualquer `GET`: a `…/remoto.xsd` com um XSD válido (`<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema"><xs:element name="b" type="xs:string"/></xs:schema>`), a qualquer outro caminho com o texto `503450189`. Guarda os caminhos pedidos numa lista; `log_message` silenciado. Devolve `(porta, pedidos)`; no fim, `shutdown()` e `server_close()`.

- `test_m_esquema_nao_vai_a_rede(tmp_path, servidor_local)`:
  1. Escreve `tmp_path / "xsd_trabalho" / "rede.xsd"` com `<xs:include schemaLocation="http://127.0.0.1:<porta>/remoto.xsd"/>` e um elemento `a`.
  2. **Controlo (prova que o teste distingue):** `etree.XMLSchema(etree.parse(str(rede.xsd)))` carrega e `len(pedidos) == 1`. Se o `lxml` mudar e deixar de ir à rede por omissão, o controlo falha e o teste tem de ser revisto: é o comportamento que se quer ver.
  3. Limpa a lista; `perfil = dataclasses.replace(PERFIS["NT2017"], codigo="TESTE_REDE", pasta=tmp_path, xsd_por_tipo={**PERFIS["NT2017"].xsd_por_tipo, "BA": "rede.xsd"})`; `pytest.raises(etree.XMLSchemaParseError)` em `app.validacao.xsd.esquema(perfil, "BA")`; `pedidos == []`.
  4. No fim, `xsd._ESQUEMAS.pop(("TESTE_REDE", "BA"), None)`, para não deixar nada na cache.

- `test_m_validar_nao_resolve_entidades_externas(tmp_path, servidor_local)`:
  1. Lê `tests/fixtures/sinteticos/5034501892026001MBA.xml` como texto; insere a seguir à declaração XML `<!DOCTYPE BA [<!ENTITY x SYSTEM "<alvo>">]>` e troca `<Entidade>503450189</Entidade>` por `<Entidade>&x;</Entidade>` (uma vez; o teste afirma que a troca aconteceu).
  2. Para `alvo` = o URI de um ficheiro em `tmp_path` com o texto `503450189`, e para `alvo` = `http://127.0.0.1:<porta>/ent`: `r = validar(bytes, identificar("5034501892026001MBA.xml"))` dá `r.estado == "COM_ERROS"`, `r.nivel_parado == 1`, uma ocorrência `VG-000` cuja mensagem contém `Entidade`, e `pedidos == []`.
  3. **Controlo:** com o alvo ficheiro, `etree.fromstring(bytes, etree.XMLParser(resolve_entities=True)).find("Cabecalho/Entidade").text == "503450189"`: se o parser do projeto resolvesse a entidade, o nível 1 não daria erro.

Antes do passo 1, o primeiro teste falha no ponto 3 (o esquema carrega e há 1 pedido); o segundo já passa. Depois do passo 1, passam os dois.

**Passo 3 — `docs/DECISOES.md`.** Próximo `I-` livre: "Os XSD de trabalho carregam-se com um parser com um `etree.Resolver` que recusa qualquer URL que não seja `file:`. | E-032: o `no_network=True` do `lxml` não impede o `XMLSchema` de ir buscar um `xs:include` por HTTP (verificado com `lxml` 6.2.0 e `libxml2` 2.11.9)."

## 4. Verificação

```
& .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py tests\test_validacao_xsd.py
& .\.venv\Scripts\python.exe -m pytest
```

Esperado: tudo passa, incluindo (a), (k) e (l) (os includes locais continuam a carregar) e os dois testes (m) novos.

O validador confirma também que o teste distingue: com o passo 1 desfeito temporariamente numa cópia de trabalho, ou com o `_parser_xsd()` trocado por `etree.XMLParser()`, o `test_m_esquema_nao_vai_a_rede` falha.

## 5. Alterações a documentos (a aplicar pelo planeador depois da validação dos documentos)

`docs/planos/F1_plano.md`:

- T1.4, item (m) (l. 350), passa a: "(m) leitura sem rede, pelo código do projeto e com um servidor HTTP local em `127.0.0.1` que conta pedidos: `app.validacao.xsd.esquema` recusa um XSD com `xs:include` por HTTP sem fazer nenhum pedido (o `no_network=True` do `lxml` não cobre os includes do `XMLSchema`: E-032), com um controlo que mostra que o `lxml` por omissão faria o pedido; `app.validacao.niveis.validar` não resolve entidades externas (ficheiro e HTTP), com controlo. Não depende da DT-11 (Fase 5)."
- T1.8, interface (l. 461): o comentário de `esquema` passa a "# em cache por (perfil.codigo, tipo); parser com resolver que recusa URL fora de `file:` (E-032)".
