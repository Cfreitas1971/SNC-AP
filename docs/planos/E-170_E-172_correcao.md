# Plano de correção — E-170 e E-172 (com E-171, correção direta, e I-96, opcional)

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/ERROS.md`, linhas do E-170, E-171 e E-172; `docs/planos/F5_plano.md`, F5-T1, F5-T3 e secção 8 (testes 18, 20 e 21); `docs/DECISOES.md`, I-96, I-98 e I-101; `app/envio/cliente.py` (`criar_cliente`, `contexto_tls`, `Cliente._pedir`); `app/envio/simulador.py` (`WSDL`, `esquema_do_wsdl`); `tests/test_envio_cliente.py` (secções 20 e 21).
> Âmbito: só `tests/test_envio_cliente.py` e o texto da I-101 em `docs/DECISOES.md`. **Nada muda em `app/`.** Localiza-se tudo pelo nome da função, não pela linha.
> Nenhum teste novo faz pedidos, abre sockets para fora do PC ou lê a credencial real: o cliente da pré-produção cria-se sempre com um leitor falso (`LeitorFalso` ou `leitor_que_falha`) e com o `httpx.Client` substituído por um espião que devolve um cliente com `MockTransport`.

## 1. Confirmação

- **E-170.** Confirmado em 2026-12-04 chamando só `_constantes_que_leem_o_endereco` (sonda em leitura, `python -B`): devolve `[]` para `w.xpath("string(//@location)")`, `w.xpath("//*[local-name()='address']")[0].values()[0]`, `re.search(r'location="([^"]+)"', t)`, o mesmo com `rb'…'`, `list(w.find(".//{http://schemas.xmlsoap.org/wsdl/}port")[0].attrib.values())[0]`, `w.find("wsdl:service/wsdl:port", NS)` e `etree.parse("docs/webservice/catalogoEE3A77.wsdl").getroot()[-1][0][0].values()[0]`.
- **E-171.** Na mesma sonda, `re.search(PROIBIDOS_EM_APP[-1], "https://WS.S3CP.EXEMPLO/x")` dá `None`.
- **E-172.** Nenhum teste em `tests/` olha para o `verify` do `httpx.Client` criado por `criar_cliente` (pesquisa por `verify`, `contexto_tls` e `httpx.Client`): o teste 20 só chama `contexto_tls` diretamente e `test_criar_cliente_pre_producao_com_certificado_nao_faz_pedidos` só olha para o endereço.

## 2. Causas

- **E-170.** O detetor procura frases inteiras (`^address$`, `^location$`) ou com um prefixo (`[:}/]address`), só em constantes `str`. Escapam: a palavra dentro de uma expressão maior (`//@location`, `='address'`, `location="`), as constantes `bytes`, a navegação pelos elementos `wsdl:service`/`wsdl:port`, e a leitura posicional sem nomes nenhuns. A I-101 afirma que o detetor "apanha as formas de leitura", o que é mais do que um detetor de texto consegue.
- **E-171.** O padrão do anfitrião distingue maiúsculas; os nomes DNS não. A mesma causa afeta `test_nenhum_ficheiro_de_testes_escreve_o_dominio_do_s3cp` (`rb"s3cp\.unileo\.gov\.pt"`, também sensível a maiúsculas): trata-se junto.
- **E-172.** O teste 20 do `F5_plano.md` (secção 8) pede só as propriedades do contexto, não que `criar_cliente` o ligue ao cliente com o `SNCAP_S3CP_CA` da configuração. A falha está no plano original (secção 6 deste plano).
- **I-96 (opcional).** O teste 18 percorre a cadeia de causas à procura da senha, mas a senha está no objeto do pedido do `httpx`, que o texto da exceção não mostra: um `raise … from exc` passaria.

## 3. Escolhas

### 3.1 E-170: o que o detetor procura (regras A, B e C, em conjunto)

Não se pode proibir em `app/` toda a leitura do WSDL: o simulador lê-o, legitimamente, para tirar o `s:schema` (`app/envio/simulador.py`, constante `WSDL` e função `esquema_do_wsdl`; I-100). Daí três regras, todas sobre o Python de `app/` (`.py`), pela `ast`, com as docstrings excluídas como hoje (as de `app/core/config.py`, `app/envio/contrato.py` e `app/envio/simulador.py` mencionam `soap:address` e `catalogoEE3A77.wsdl` e têm de continuar a passar). Os comentários não entram na `ast`.

| Regra | Onde | O que procura | Exceção |
|---|---|---|---|
| A (endereço) | constantes `str` **e `bytes`** (estas descodificadas em `latin-1`) fora das docstrings, incluindo as partes literais das f-strings | `(?i)\b(?:address\|location\|port\|service)\b\|wsdl/soap` (palavra inteira, em qualquer posição da constante) | nenhuma |
| B (ficheiro WSDL) | as mesmas constantes | `(?i)\.wsdl\b\|^webservice$` | em `app/envio/simulador.py`, só as constantes do valor da atribuição de módulo `WSDL = …` |
| C (nome `WSDL`) | identificadores: `ast.Name` com `id == "WSDL"`, `ast.Attribute` com `attr == "WSDL"`, `ast.alias` com `name` ou `asname` `"WSDL"` | qualquer ocorrência | em `app/envio/simulador.py`: a atribuição de módulo (`Store`) e as leituras (`Load`) dentro da função `esquema_do_wsdl` |

Na tabela, `\|` é só a barra `|` da expressão (escapada por causa do Markdown). Expressões sem escape: A = `(?i)\b(?:address|location|port|service)\b|wsdl/soap`; B = `(?i)\.wsdl\b|^webservice$`.

Verificado na pesquisa de 2026-12-04 que hoje nenhuma constante de `app/` fora das docstrings tem essas palavras: `partes.port` (`app/core/config.py`) e `load_verify_locations` são identificadores, não constantes; `"… não se envia por webservice: …"` (`app/envio/cliente.py`) não é `^webservice$`; `"https://simulador.invalid/catalogoEE3A77.asmx"` não é `.wsdl`; `_NS_WSDL = "http://schemas.xmlsoap.org/wsdl/"` não tem `.wsdl` nem `wsdl/soap`.

**Limite, a escrever na I-101:** o detetor apanha as formas literais da tabela 5.1 e a leitura do ficheiro fora do `esquema_do_wsdl`; não apanha texto montado aos bocados nem uma mudança dentro do próprio `esquema_do_wsdl`. A garantia em execução continua a ser a do `criar_cliente` e da configuração (só `https://` e o anfitrião da pré-produção; `test_pre_producao_recusa_outro_endereco`, F5-T1).

Alternativas recusadas: só a regra A (a leitura posicional, sem nomes, escapa); só proibir o nome do ficheiro sem exceção (o simulador deixa de poder existir); mudar `app/` para centralizar a leitura do WSDL (fora do mínimo: o problema é o teste).

### 3.2 E-172: como inspecionar o cliente sem rede nem atributos privados

O `httpx` não tem API pública para ler o `verify` de um cliente já criado; ler `cliente._http._transport…` é frágil. Escolha: **espião no construtor**. O teste substitui `httpx.Client` (`monkeypatch.setattr(httpx, "Client", espiao)`; o `cliente.py` usa `httpx.Client` pelo módulo) por uma função que regista `args` e `kwargs` e devolve um cliente verdadeiro com `MockTransport` do simulador (o construtor verdadeiro guarda-se numa constante do módulo de teste antes da substituição). Depois faz uma submissão para provar que o cliente registado é o que o `Cliente` usa.

Com um certificado DER de um só certificado (o primeiro do `cacert.pem` do `certifi`, como o teste 20 já faz), `get_ca_certs(binary_form=True)` tem de ser exatamente `[der]`: com `contexto_tls(None)` (M2) seria o armazém do Windows, nunca essa lista.

## 4. Passos (criador)

Todos em `tests/test_envio_cliente.py` (fins de linha que o ficheiro tem), salvo o passo 5.

1. **E-170, detetor.** Na secção 21:
   - uma função `_constantes_fora_das_docstrings(arvore)` com a exclusão de docstrings de hoje, que devolve as constantes `str` e `bytes` (estas como `latin-1`);
   - `_constantes_que_leem_o_endereco(fonte)` passa a usar a regra A da secção 3.1;
   - `_usos_do_wsdl(fonte, e_o_simulador: bool) -> list[str]` aplica as regras B e C (devolve descrições curtas do que encontrou; com `e_o_simulador=True`, aplica as exceções da tabela);
   - `test_nada_em_app_desliga_o_tls_nem_aponta_para_a_producao`: para cada `.py`, `_constantes_que_leem_o_endereco(texto) == []` e `_usos_do_wsdl(texto, caminho == RAIZ / "app" / "envio" / "simulador.py") == []`; acrescentar `assert any(p.name == "simulador.py" …)` ao lado do que já existe para `cliente.py`.
   *Verificação:* `pytest tests\test_envio_cliente.py` passa com o `app/` de hoje.
2. **E-170, teste do detetor.** Trocar `test_o_detetor_de_leitura_do_endereco_funciona` por dois testes parametrizados com os casos da secção 5.1 (`test_o_detetor_apanha_as_leituras_do_endereco` e `test_o_detetor_nao_apanha_o_que_nao_le_o_endereco`).
   *Verificação:* secção 5.1, caso a caso.
3. **E-171 (correção direta).** Padrão do anfitrião em `PROIBIDOS_EM_APP`: `r"(?i)(?<!ppr-)ws\.s3cp"`. Em `test_nenhum_ficheiro_de_testes_escreve_o_dominio_do_s3cp`: `rb"(?i)s3cp\.unileo\.gov\.pt"`. Um teste `test_padroes_do_anfitriao_nao_distinguem_maiusculas`: o padrão de `PROIBIDOS_EM_APP` encontra `"https://WS.S3CP.exemplo/x"` e `"https://Ws.S3cp.exemplo/x"` e não encontra `"https://PPR-WS.S3CP.exemplo/x"` nem `"https://ppr-ws.s3cp.exemplo/x"`. Nenhum teste escreve o domínio completo em nenhuma grafia.
   *Verificação:* o teste novo passa; o teste do domínio continua a passar (pesquisa de 2026-12-04: nenhum ficheiro de `tests/` tem o domínio em nenhuma grafia).
4. **E-172.** Na secção 20, o teste da secção 5.2.
   *Verificação:* secção 5.2.
5. **Opcional (I-96).** O teste da secção 5.3, na secção 18 ou a seguir ao `test_erro_de_certificado_…`. Fazê-lo ou não é decisão da sessão principal; se não for feito, a linha M6 da tabela 6 não se corre.
6. **`docs/DECISOES.md`, I-101:** substituir "um teste prova que o detetor apanha as formas de leitura" pelas regras A, B e C da secção 3.1 e pelo limite da mesma secção, com "(E-170, `docs/planos/E-170_E-172_correcao.md`)"; acrescentar "O padrão do anfitrião e o do domínio não distinguem maiúsculas (E-171)" e "Um teste com um espião no `httpx.Client` prova que o `criar_cliente` do `pre_producao` liga o contexto da F5-T3 com o `SNCAP_S3CP_CA` (E-172)".
   *Verificação:* o validador lê a linha.
7. `pytest` completo: o total anterior mais os novos, 0 falhados, 0 saltados a mais.

## 5. Testes

### 5.1 Detetor (E-170)

Cada caso é o texto de um ficheiro Python inteiro.

| Caso | `e_o_simulador` | Espera |
|---|---|---|
| `e = w.xpath("string(//@location)")` | — | A não vazio |
| `e = w.xpath("//*[local-name()='address']")[0].values()[0]` | — | A não vazio |
| `e = re.search(r'location="([^"]+)"', t).group(1)` | — | A não vazio |
| `e = re.search(rb'location="([^"]+)"', b).group(1)` | — | A não vazio (constante `bytes`) |
| `e = list(w.find(".//{http://schemas.xmlsoap.org/wsdl/}port")[0].attrib.values())[0]` | — | A não vazio |
| `e = w.find("wsdl:service/wsdl:port", NS)[0].values()[0]` | — | A não vazio |
| `w.find("{http://schemas.xmlsoap.org/wsdl/soap/}address")` e `a.get("location")` (os casos de hoje) | — | A não vazio |
| `e = etree.parse("docs/webservice/catalogoEE3A77.wsdl").getroot()[-1][0][0].values()[0]` | `False` | B não vazio |
| `p = Path("docs") / "webservice" / "catalogoEE3A77_ppr.wsdl"` | `False` | B não vazio |
| `from app.envio.simulador import WSDL` + `x = etree.parse(str(WSDL))` | `False` | C não vazio |
| `from app.envio import simulador` + `x = simulador.WSDL.read_bytes()` | `False` | C não vazio |
| o texto real de `app/envio/simulador.py` mais uma função `def _endereco(): return etree.parse(str(WSDL)).getroot()[-1][0][0].values()[0]` | `True` | C não vazio |
| o texto real de `app/envio/simulador.py` | `True` | A e B/C vazios |
| `'"""O `soap:address` do WSDL nunca se lê; ver `catalogoEE3A77.wsdl` e o atributo location."""\nx = 1'` | `False` | A e B/C vazios (docstring) |
| `ENDERECO = "https://simulador.invalid/catalogoEE3A77.asmx"` | `False` | A e B/C vazios |
| `m = f"O período {p} não se envia por webservice: segue pelo eContas."` | `False` | A e B/C vazios |
| `c.load_verify_locations(cadata=d)` e `x = partes.port` e `nome = "porta"` | `False` | A e B/C vazios |

### 5.2 Contexto TLS no cliente (E-172)

`test_criar_cliente_pre_producao_liga_o_contexto_tls_da_configuracao`, parametrizado em `ca`: `None` e um DER com o primeiro certificado do `cacert.pem` do `certifi`, escrito em `tmp_path` (como no teste 20).

1. Espião instalado com `monkeypatch`; `Simulador("aceite")`; `LeitorFalso()`.
2. `cliente = criar_cliente(_config_ppr(tmp_path, ca=…), leitor_credenciais=leitor)`.
3. Espera: o espião foi chamado **uma vez**, com `args == ()`; `"transport"` e `"mounts"` fora dos `kwargs`; `kwargs["verify"]` é `ssl.SSLContext`, com `verify_mode == ssl.CERT_REQUIRED` e `check_hostname is True`; com o DER, `kwargs["verify"].get_ca_certs(binary_form=True) == [der]`.
4. `cliente.submeter(*PARAMETROS)` dá `ENVIADO`, `len(simulador.submissoes) == 1` e `leitor.nomes == ["SNCAP_S3CP_PPR"]` (o cliente registado é o que se usa); `cliente.fechar()`.

Nenhum pedido sai do PC: o único cliente criado tem `MockTransport`; a salvaguarda de rede do `tests/conftest.py` continua ativa.

### 5.3 Opcional: a `FalhaComunicacao` não encadeia a exceção do `httpx` (I-96)

`test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx`, parametrizado com um transporte de teste (`_cliente_com`) que levanta `httpx.ConnectError("x", request=pedido)` e `httpx.ReadTimeout("x", request=pedido)`: `cliente.consultar("x")` levanta `FalhaComunicacao` com `__cause__ is None` e `__context__ is None`.

## 6. Verificação pelo validador

1. `pytest` completo: o total anterior mais os novos, 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156), uma de cada vez, correndo só `tests\test_envio_cliente.py` na cópia. Nenhuma gera tráfego para fora do PC nem lê a credencial: M1 a M1f só acrescentam código que não é chamado (o teste é estático); M2 a M3c passam pelo espião, que nunca cria um cliente sem `MockTransport`; M6 usa o transporte de teste.

| # | Mutação (na cópia) | Tem de falhar |
|---|---|---|
| M0 | nenhuma (controlo) | nada falha |
| M1 | em `app/envio/cliente.py`, função nova `def _endereco_wsdl(): return etree.parse(str(Path(__file__).resolve().parents[2] / "docs" / "webservice" / "catalogoEE3A77.wsdl")).xpath("string(//@location)")` (com `from lxml import etree`) | `test_nada_em_app_…` (regras A e B) |
| M1b | em `app/envio/cliente.py`, `from app.envio.simulador import WSDL` e função nova com `etree.parse(str(WSDL)).xpath("//*[local-name()='address']")[0].values()[0]` | `test_nada_em_app_…` (A e C) |
| M1d | em `app/envio/cliente.py`, função nova com `re.search(rb'location="([^"]+)"', simulador.WSDL.read_bytes())` (com `from app.envio import simulador`) | `test_nada_em_app_…` (A em `bytes`, C) |
| M1e | em `app/envio/cliente.py`, função nova com `list(etree.parse("docs/webservice/catalogoEE3A77.wsdl").find(".//{http://schemas.xmlsoap.org/wsdl/}port")[0].attrib.values())[0]` | `test_nada_em_app_…` (A e B) |
| M1f | em `app/envio/simulador.py`, função nova `def _endereco(): return etree.parse(str(WSDL)).getroot()[-1][0][0].values()[0]` (sem constantes) | `test_nada_em_app_…` (C) |
| M1c | em `app/envio/__init__.py`, constante nova `X = "https://WS.S3CP.UNILEO.GOV.PT/x"` | `test_nada_em_app_…` (E-171) |
| M1g | em `tests/test_envio_simulador.py` da cópia, um comentário com `S3CP.UNILEO.GOV.PT` | `test_nenhum_ficheiro_de_testes_escreve_o_dominio_do_s3cp` (corre em `tests\test_envio_cliente.py` da cópia e lê toda a `tests/` da cópia) |
| M1h | no detetor da cópia, tirar o `(?i)` do padrão do anfitrião | `test_padroes_do_anfitriao_nao_distinguem_maiusculas` |
| M1i | no detetor da cópia, voltar a aceitar só `str` (sem `bytes`) | `test_o_detetor_apanha_as_leituras_do_endereco` (caso `rb'location=…'`) |
| M2 | em `criar_cliente`, `verify=contexto_tls(None)` | `test_criar_cliente_pre_producao_liga_o_contexto_tls_da_configuracao[der]` |
| M3 | em `criar_cliente`, `httpx.Client()` sem argumentos | o mesmo teste, nos dois casos |
| M3b | em `criar_cliente`, `httpx.Client(verify=contexto_tls(config.s3cp_ca), transport=httpx.HTTPTransport())` | o mesmo teste, nos dois casos |
| M3c | em `criar_cliente`, depois da linha certa, `http = httpx.Client()` | o mesmo teste, nos dois casos |
| M6 (opcional) | em `Cliente._pedir`, `raise FalhaComunicacao(_descrever_falha(exc)) from exc` dentro do `except` | `test_falha_de_comunicacao_nao_encadeia_a_excecao_do_httpx` |
| M6b (opcional) | em `Cliente._pedir`, `raise FalhaComunicacao(_descrever_falha(exc))` dentro do `except` (sem `from`) | o mesmo teste (`__context__`) |

3. Leitura: nenhum teste novo chama `criar_cliente` no `pre_producao` sem leitor falso; o espião devolve sempre um cliente com `MockTransport`; nenhum teste escreve o domínio do S3CP em nenhuma grafia; a I-101 diz o limite do detetor.

## 7. Plano original

O teste 20 do `docs/planos/F5_plano.md` (secção 8) devia pedir também que o `criar_cliente` do `pre_producao` ligue ao cliente o contexto da F5-T3 com o `SNCAP_S3CP_CA` da configuração; o teste 21 devia dizer como se procura a leitura do `soap:address` (regras A, B e C) e que os padrões do anfitrião e do domínio não distinguem maiúsculas. Este plano não editou o `F5_plano.md` (âmbito da tarefa): fica por fazer pelo planeador, com indicação da sessão principal.

## 8. Condições de paragem

- O `httpx.Client` deixa de ser chamado pelo módulo (`httpx.Client(...)`) em `criar_cliente`, ou recebe argumentos posicionais: pára e relata (o espião deixa de servir).
- Com o `app/` de hoje, alguma regra da secção 3.1 apanha uma constante que não lê o endereço: pára e relata o ficheiro e a constante, sem afrouxar o padrão nem acrescentar exceções por conta própria.
- `get_ca_certs(binary_form=True)` com o DER não dá `[der]` no PC: pára e relata (não trocar por uma contagem).
