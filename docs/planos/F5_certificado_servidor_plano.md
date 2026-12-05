# Plano — Fase 5, lote 6a: o certificado final do servidor como único de confiança (P-57)

> Planeador, 2026-12-05. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Origem: resposta da pessoa à P-57 (`docs/DUVIDAS.md`), à letra: «b com a possibilidade de se obter novos certificados como se obtiveram estes, avança com o plano». A (b) é: mudar o código para aceitar o certificado final do servidor, entregue em `dados\ppr-ws.s3cp.unileo.gov.pt.crt`, como o único de confiança (fixação); quando a eSPap o renovar, a pessoa obtém o novo da mesma forma e substitui o ficheiro.
> Fontes lidas: `docs/DUVIDAS.md` P-57 (e a prova local da sessão principal, nela descrita); `app/envio/cliente.py` (`_dados_ca`, `contexto_tls`, `_descrever_falha`, `MENSAGEM_CERTIFICADO`, `criar_cliente`); `app/core/config.py` (`_certificado`, l. 143-163; `SNCAP_S3CP_CA` em `carregar_config`, l. 274-288); `docs/DECISOES.md` F5-T3; `docs/planos/F5_plano.md` 4.2 (F5-T3), 8 (testes 17 a 22) e 9.4 (lote 6); `tests/test_envio_cliente.py` (testes 20 e 21, `PROIBIDOS_EM_APP`); `tests/conftest.py` (salvaguarda de rede); `app/web/envio.py` (`registar_rotas`, rota `/envio`); `app/web/templates/envio_fila.html` e `base.html`; `CLAUDE.md` "Comandos" (parágrafo do envio, l. 74).
> Provas minhas (só leitura, no scratchpad, nada no projeto): ver a secção 1. Este ficheiro entra no git: **não contém a senha nem valores dos reais**; a impressão SHA-256 e as datas do certificado do servidor já estão na P-57 e são públicas.

## 0. Regras desta tarefa (para o criador)

1. **Pré-condição:** o lote 7 e a D2 (`docs/planos/F5_D2_corpo_submissao_plano.md`) estão verificados e fechados. Esta tarefa toca `app/envio/cliente.py`, `app/web/envio.py` e `tests/test_envio_cliente.py` (só se for preciso ler), que essas duas também tocam. Reler cada ficheiro imediatamente antes de o editar e localizar tudo pelo nome da função, não pela linha.
2. **Nenhum agente contacta a pré-produção nem a produção.** `pytest` só abre sockets em `127.0.0.1` (salvaguarda do `tests/conftest.py`). O certificado real de `dados\` (só leitura) **não é usado em nenhum teste**.
3. **A verificação nunca se desliga:** nada de `CERT_NONE`, `CERT_OPTIONAL`, `check_hostname = False`, `verify=False`, `_create_unverified_context` (o teste estático `test_nada_em_app_desliga_o_tls_nem_aponta_para_a_producao` continua a passar). Sem dependências novas (`requirements.txt` não muda).
4. Nenhuma mensagem, log ou página leva senha, utilizador, nome do anfitrião nem caminho de ficheiro. A impressão SHA-256 e as datas de um certificado são públicas e podem aparecer.
5. Fins de linha: ficheiros novos em LF; cada ficheiro existente mantém os seus (o `CLAUDE.md` é CRLF: escrever em modo binário ou `newline=""`; E-153). Mutações só numa cópia do projeto no scratchpad (E-156).
6. Só o âmbito deste plano. Não mexer em `app/core/config.py` (a validação do ficheiro já aceita um certificado final: secção 1.3).

## 1. O que se confirmou

### 1.1 O problema

`contexto_tls(ca)` faz `ssl.create_default_context(cadata=...)`: o certificado do ficheiro fica como âncora de confiança, mas o OpenSSL só aceita uma cadeia que acabe numa âncora que seja **autoridade que assinou** o último certificado. Com um certificado final (folha) como única âncora, a cadeia que o servidor envia (a folha) não tem emissor no armazém: `unable to get local issuer certificate` (código 20). Confirmado por mim abaixo (caso 1).

### 1.2 A solução: `VERIFY_X509_PARTIAL_CHAIN`

`contexto.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN` (existe desde o Python 3.10; valor 524288) faz o OpenSSL aceitar a cadeia que acabe em **qualquer** certificado do armazém de confiança, folha incluída. Não desliga nenhuma verificação: continuam a valer a assinatura, a validade (datas), o nome (`check_hostname`) e `CERT_REQUIRED`.

Ambiente da prova: Python 3.12.10 (`.venv`), OpenSSL 3.0.16, `verify_flags` por omissão 32768 (`VERIFY_X509_TRUSTED_FIRST`), sem `PARTIAL_CHAIN`. Servidor TLS em `127.0.0.1` com certificados gerados pelo `openssl.exe` do Git (`C:\Program Files\Git\usr\bin`, versão 4.1.0, não está no `PATH`), cliente = `contexto_tls` da aplicação mais a opção, ligação por `server_hostname="localhost"`. Resultados (corri-os, `verify_code` do `ssl.SSLCertVerificationError`):

| # | Ficheiro de confiança | Servidor apresenta | Opção | Resultado |
|---|---|---|---|---|
| 1 | folha `srv` | `srv` | sem (hoje) | recusado, 20 (`unable to get local issuer certificate`) |
| 2 | folha `srv` | `srv` | com | **aceite** |
| 3 | folha `srv` | `outro` (outra folha da mesma autoridade, SAN `localhost`) | com | recusado, 20 |
| 4 | autoridade | `srv` | com | **aceite** |
| 5 | autoridade | `srv` | sem (hoje) | aceite (comportamento atual) |
| 6 | folha com SAN `outro.invalid` | essa | com | recusado, 62 (`Hostname mismatch`) |
| 7 | folha expirada (2020-01-01 a 2020-01-02) | essa | com | recusado, 10 (`certificate has expired`) |
| 8 | autoridade | folha expirada | com | recusado, 10 |
| 9 | ficheiro com `srv` e `outro` | `srv` | com | aceite |
| 10 | ficheiro com `srv` e `outro` | `outro` | com | aceite |
| 11 | ficheiro com a expirada e `srv` | `srv` | com | aceite |
| 12 | ficheiro com a expirada e `srv` | a expirada | com | recusado, 10 |
| 13 | `srv` em DER | `srv` | com | aceite |
| 14 | folha `srv` | folha expirada (renovação sem trocar o ficheiro) | com | recusado, 20 |

Também confirmei que, com a opção, `verify_mode` continua `CERT_REQUIRED` (2) e `check_hostname` `True`, e que `cert_store_stats()["x509"]` conta as folhas (2 no ficheiro do caso 9) enquanto `get_ca_certs()` não as devolve (0): **os testes de "quantos certificados confia" usam `cert_store_stats()["x509"]`, não `get_ca_certs()`** (o teste 20 existente usa `get_ca_certs()` porque lá os certificados são autoridades).

### 1.3 O certificado real (só leitura, nada gravado no projeto)

`dados\ppr-ws.s3cp.unileo.gov.pt.crt`: um só certificado, PEM; CN `ppr-ws.s3cp.unileo.gov.pt`; emissor `inst-informatica CA`; `CA:FALSE`; SAN `DNS:ppr-ws.s3cp.unileo.gov.pt` e `DNS:ppr-ws.local.s3cp.unileo.gov.pt`; RSA 2048, `sha256WithRSAEncryption`; válido de 2024-05-27 00:00:00 UTC a 2028-06-08 23:59:59 UTC (em Lisboa, horário de verão, o fim é 09/06/2028 às 00:59:59, que é a data que a P-57 escreve); SHA-256 do DER **`04194B2C44814C74533FB1542BEBCB92572AF0B5569D7DEB252374FCD5D34205`**, igual ao da P-57 (conferido por `openssl x509`, `certutil -hashfile` sobre o DER e `hashlib`). Sem a opção, `openssl verify -CAfile <o crt> -purpose sslserver <o crt>` dá o erro 20; com `-partial_chain -verify_hostname <anfitrião da pré-produção>` dá **OK**: fica provado, sem rede, que este certificado serve como âncora fixada com a verificação do nome ligada.

`config.py::_certificado` já aceita este ficheiro (`load_verify_locations(cadata=...)` e `cert_store_stats()["x509"]` > 0): **`app/core/config.py` não muda.** Um certificado expirado no ficheiro também não faz falhar a configuração, e assim se mantém (decisão 2.2).

### 1.4 Onde o certificado é lido

`app/web/envio.py`: `app.state.criar_cliente_envio = lambda: criar_cliente(config)`, chamado a cada envio, a cada verificação manual e a cada ciclo de consulta; `criar_cliente` chama `contexto_tls(config.s3cp_ca)`, que lê o ficheiro. **Substituir o conteúdo do ficheiro vale no pedido seguinte, sem reiniciar o servidor.** Mudar o caminho no `.env` pede reiniciar (a configuração lê-se ao arrancar).

## 2. Decisões (o criador regista-as em `docs/DECISOES.md` como "assumida, à espera de aprovação": a alteração da F5-T3 e uma nova F5-T17, com as alíneas abaixo; o número `I-…` é o próximo livre no momento, relendo o ficheiro)

### 2.1 Como aceitar o certificado final

Em `contexto_tls`, **só no ramo com `ca`**, depois de criar o contexto: `contexto.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN`. `CERT_REQUIRED` e `check_hostname = True` mantêm-se sempre (as duas linhas que lá estão). Sem `ca` o contexto é exatamente o de hoje (armazém do Windows, sem a opção).

- **O certificado de uma autoridade continua a funcionar como antes** (casos 4 e 5): é uma âncora e a cadeia fecha nela, com ou sem a opção. A diferença: com a opção, qualquer certificado do ficheiro (raiz, intermédio ou folha) passa a ser âncora. É o que a P-57 pede; o ficheiro é escolhido pela pessoa, fora do projeto.
- Porque não ligar a opção também sem `ca`: alargaria a confiança do armazém do sistema (qualquer intermédio instalado passaria a ser âncora), o que ninguém pediu. (O Python 3.13 liga-a por omissão; está fora do que se instala hoje, e o teste do contexto sem `ca` compara com `ssl.create_default_context().verify_flags`, não com um valor fixo, para não se partir nessa versão.)
- Alternativa rejeitada: comparar a impressão do certificado depois do aperto de mão, com a verificação desligada. Exigia `CERT_NONE`, que é proibido (regra 3).
- Segurança da fixação: só aceita esse certificado (ou outro cuja cadeia acabe nele). A confiança depende de o ficheiro ter vindo de um canal fidedigno: por isso o guia (secção 7) manda confirmar a impressão SHA-256 com a eSPap, e a aplicação mostra-a (2.4). A origem do ficheiro entregue em 2026-12-05 não está confirmada (P-57).

### 2.2 Mais de um certificado no ficheiro

**Pode.** PEM com vários blocos `-----BEGIN CERTIFICATE-----` (o DER só tem um), que é o `cadata` que `_dados_ca` já passa inteiro ao `ssl`. Serve para a troca sem paragem: o certificado atual e o renovado no mesmo ficheiro; o servidor apresenta um dos dois e é aceite (casos 9 e 10).

- **Certificado expirado no ficheiro:** o OpenSSL carrega-o sem erro e só o recusa se o servidor o apresentar (casos 11 e 12: com o expirado e o válido juntos, o servidor válido é aceite). Por isso: a configuração **não** falha por um certificado expirado (parar a aplicação inteira por causa disto seria desproporcionado), a página `/envio` assinala-o como «expirado» e a pessoa pode retirá-lo do ficheiro quando quiser.
- Se **nenhum** certificado do ficheiro estiver válido, a página diz que o envio vai falhar (2.4) e o registo leva um aviso.

### 2.3 Mensagens

Em `app/envio/cliente.py`: constantes novas e uma função `mensagem_do_certificado(exc)` que escolhe **só por `verify_code`** (`getattr(exc, "verify_code", None)`: uma exceção construída à mão não o tem), com texto fixo. Nunca se junta `verify_message`, nome, caminho nem nada do pedido (regra 4).

| `verify_code` (OpenSSL `X509_V_ERR_…`) | Constante | Texto |
|---|---|---|
| 20, 21, 18, 19, 2 (não há âncora: `UNABLE_TO_GET_ISSUER_CERT_LOCALLY`, `UNABLE_TO_VERIFY_LEAF_SIGNATURE`, `DEPTH_ZERO_SELF_SIGNED_CERT`, `SELF_SIGNED_CERT_IN_CHAIN`, `UNABLE_TO_GET_ISSUER_CERT`) | `MENSAGEM_CERTIFICADO_NAO_CONFERE` | «o certificado do servidor não é o que está em SNCAP_S3CP_CA (ou esse ficheiro não está configurado). Se a eSPap o renovou, obtenha o certificado novo, confirme a impressão SHA-256 com a eSPap e substitua o ficheiro.» |
| 10 (`CERT_HAS_EXPIRED`) | `MENSAGEM_CERTIFICADO_EXPIRADO` | «o certificado do servidor expirou. Se a eSPap já o renovou, obtenha o novo e substitua o ficheiro de SNCAP_S3CP_CA; se não, avise a eSPap.» |
| 9 (`CERT_NOT_YET_VALID`) | `MENSAGEM_CERTIFICADO_AINDA_NAO_VALIDO` | «o certificado do servidor ainda não é válido: confira a data e a hora do PC.» |
| 62, 64 (`HOSTNAME_MISMATCH`, `IP_ADDRESS_MISMATCH`) | `MENSAGEM_CERTIFICADO_NOME` | «o certificado do servidor não é para o anfitrião de SNCAP_S3CP_ENDERECO.» |
| qualquer outro, ou sem código | `MENSAGEM_CERTIFICADO` (a que existe, **inalterada**) | «o certificado do servidor não foi validado: confirme o SNCAP_S3CP_CA» |

`_descrever_falha` passa a procurar entre as causas a primeira `ssl.SSLCertVerificationError` e a devolver `mensagem_do_certificado(essa)`. Os testes existentes que constroem `ssl.SSLCertVerificationError(1, "...")` sem código continuam a receber `MENSAGEM_CERTIFICADO` (comparação por igualdade e por `match`, testes 428-440 e a parametrização 481, 547, 664 de `tests/test_envio_cliente.py`): não se editam.

### 2.4 Mostrar a impressão e a validade

Sim, em dois sítios, os dois só com `modo_envio == "pre_producao"`:

1. **Página `/envio`** (`envio_fila.html`, logo depois do parágrafo do modo): cartão «Certificado do servidor (SNCAP_S3CP_CA)» com, por certificado do ficheiro, a impressão SHA-256 (64 hexadecimais em maiúsculas, sem separadores, como na P-57 e no `certutil`, em classe `mono`), «válido de» e «até» (formato do filtro `data_local` existente, hora local) e o estado: «válido», «expira em N dias» (aviso), «expirado» (erro), «ainda não é válido» (erro). Uma frase fixa: «Confirme esta impressão SHA-256 com a eSPap antes de confiar no ficheiro.» Sem `SNCAP_S3CP_CA`: «SNCAP_S3CP_CA não está configurado: o cliente confia no armazém de certificados do Windows.» Ficheiro ilegível (apagado ou trocado por outro inválido depois de a aplicação arrancar): «Não foi possível ler o ficheiro de SNCAP_S3CP_CA: confira o caminho e o conteúdo.» (a página continua a abrir, estado 200). O ficheiro lê-se a cada abertura da página, por isso reflete uma substituição sem reiniciar.
2. **Registo ao arrancar:** em `registar_rotas` (chamada por `criar_app`; assim não se mexe em `app/web/main.py`, onde o lote 7 trabalha), com `log = logging.getLogger(__name__)` que o módulo já tem: `log.info` com a impressão e a data de fim de cada certificado; `log.warning` se nenhum estiver válido («nenhum certificado de SNCAP_S3CP_CA está válido») ou se o único válido expirar em menos de N dias.

**Aviso de expiração: N = 30 dias** (pressuposto meu, a pessoa pode mudar: constante `DIAS_AVISO_EXPIRACAO` em `app/envio/certificado.py`). Regra: avisa-se quando **todos** os certificados válidos agora expiram em menos de 30 dias (se o certificado renovado já estiver no ficheiro, não há aviso); o limite é «menos de» (exatamente 30 dias não avisa). Para o certificado de 2026-12-05: aviso a partir de 2028-05-09.

### 2.5 Ler a validade sem dependência nova

O `ssl` público não decifra uma folha (`get_ca_certs()` só devolve autoridades) e `ssl._ssl._test_decode_cert` é privado. Escreve-se, em `app/envio/certificado.py`, um leitor mínimo de DER (sequências aninhadas até à `Validity`: `Certificate`, `TBSCertificate`, `[0] version` opcional, saltar serial, assinatura e emissor, ler os dois `UTCTime`/`GeneralizedTime`). A impressão é `hashlib.sha256` do DER. **Verifiquei este leitor** contra o certificado real, contra folhas geradas com datas fixas (uma com `UTCTime` e uma com `GeneralizedTime` em 2120) e contra PEM com dois blocos e DER: datas e impressões batem com `openssl x509`. Referência (o criador pode reescrever, mas os testes da secção 4.C têm de passar):

```python
def _tlv(b, i):                      # (etiqueta, início do conteúdo, fim do conteúdo)
    etiqueta, n = b[i], b[i + 1]
    i += 2
    if n & 0x80:                     # comprimento em forma longa
        k = n & 0x7F
        n = int.from_bytes(b[i:i + k], "big")
        i += k
    return etiqueta, i, i + n


def validade(der: bytes) -> tuple[datetime, datetime]:
    _, i, _ = _tlv(der, 0)               # Certificate
    _, i, _ = _tlv(der, i)               # TBSCertificate
    t, _, fim = _tlv(der, i)
    if t == 0xA0:                        # [0] version
        i = fim
    for _ in range(3):                   # serial, signature, issuer
        _, _, i = _tlv(der, i)
    _, i, _ = _tlv(der, i)               # Validity
    datas = []
    for _ in range(2):
        t, a, b = _tlv(der, i)           # 0x17 UTCTime, 0x18 GeneralizedTime
        fmt = "%y%m%d%H%M%SZ" if t == 0x17 else "%Y%m%d%H%M%SZ"
        datas.append(datetime.strptime(der[a:b].decode("ascii"), fmt).replace(tzinfo=timezone.utc))
        i = b
    return tuple(datas)
```

(O `_tlv` acima e o `validade` são o que corri no scratchpad; o `validade` precisa de `from datetime import datetime, timezone`.) Qualquer erro de leitura (`IndexError`, `ValueError`, `UnicodeDecodeError`) sai como `ValueError("certificado ilegível")`.

## 3. Passos

Cada passo diz o que criar ou alterar e como se verifica. A numeração dos testes é a da secção 4.

**Passo 1: `contexto_tls` (`app/envio/cliente.py`).** No ramo `else` (com `ca`), logo a seguir a `create_default_context(cadata=...)`: `contexto.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN` com um comentário de uma linha («F5-T3, P-57: o certificado fixado pode ser o final do servidor»). Atualizar a docstring: «Sem `ca`, o armazém do sistema; com `ca`, confia só nos certificados desse ficheiro, de autoridade ou do próprio servidor (fixação)». Verificação: A1 a A9.

**Passo 2: mensagens (`app/envio/cliente.py`).** As quatro constantes novas, `mensagem_do_certificado(exc)` e a alteração de `_descrever_falha` (2.3). Verificação: B1 e B2; os testes existentes da mensagem do certificado passam sem edição.

**Passo 3: `app/envio/certificado.py` (novo).** `InfoCertificado` (dataclass congelada: `sha256: str`, `valido_de: datetime`, `valido_ate: datetime`, fusos UTC), `ler_certificados(caminho: Path) -> list[InfoCertificado]` (PEM com um ou mais blocos, ou DER; `OSError` e `ValueError` sobem), `estado(info, agora) -> str` (`"valido"`, `"a_expirar"`, `"expirado"`, `"ainda_nao_valido"`), `resumo(infos, agora) -> str` (`"ok"`, `"a_expirar"`, `"sem_valido"`) e `DIAS_AVISO_EXPIRACAO = 30` (2.4, 2.5). Sem importar nada de `app.web`. Verificação: C1 a C3.

**Passo 4: página e registo (`app/web/envio.py`, `app/web/templates/envio_fila.html`).** Na rota `fila`, um contexto `certificado` calculado a cada pedido: `None` se `config.modo_envio != "pre_producao"`; senão um dicionário com `configurado` (há `config.s3cp_ca`), `linhas` (uma por certificado, com a impressão, as duas datas, o estado e, se `a_expirar`, os dias que faltam), `resumo` e `erro_leitura`. O bloco do template só aparece se `certificado` não for `None`. Em `registar_rotas`, o registo do 2.4(2), feito uma vez, protegido por `try/except (OSError, ValueError)` (um erro de leitura vira `log.warning`, nunca impede a aplicação de arrancar). Sem rota nova, sem `POST` novo (o middleware da F4a-T13 não é tocado). Verificação: D1 a D5.

**Passo 5: testes (`tests/test_envio_certificado.py`, novo).** Todos os da secção 4. O ficheiro tem o seu próprio gerador de certificados (4.0). Não se edita `tests/conftest.py`.

**Passo 6: documentos.** `docs/DECISOES.md` (F5-T3 alterada e F5-T17), `CLAUDE.md` "Comandos" (secção 8). Não se escreve em `docs/planos/`, `docs/DUVIDAS.md` nem `docs/PLANO.md`.

**Passo 7: verificação do criador.** `pytest` completo (nenhum saltado com as pastas reais presentes; nenhum teste anterior editado, salvo o que a secção 4 diga), e `git status --porcelain --untracked-files=all` (só os ficheiros dos passos 1 a 6).

## 4. Testes (sem rede; `tests/test_envio_certificado.py`)

### 4.0 Certificados de teste e servidor

- **Meio:** o executável `openssl` do sistema, por `subprocess.run([...], check=True, timeout=60, cwd=<pasta temporária>)`. Procura-se por esta ordem: `shutil.which("openssl")`; `Path(shutil.which("git")).parents[1] / "usr" / "bin" / "openssl.exe"` (Git for Windows; é o que existe neste PC e **não** está no `PATH`); se nenhum existir, **`pytest.fail` com uma mensagem clara** («instale o Git for Windows ou ponha o openssl no PATH»), **não** `skip`: um salto escondia a prova de um comportamento de segurança, e o resumo do validador conta saltados. Sem dependência nova (`requirements.txt` não muda).
- **Fixture** `pki` com `scope="session"` e `tmp_path_factory.mktemp("pki")`: uma autoridade de teste (`req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=... -days 36500 -addext basicConstraints=critical,CA:TRUE`) e quatro folhas assinadas por ela com `req` (CSR) seguido de **`openssl ca -batch -config ca.cnf ... -startdate ... -enddate ... -extfile ... -extensions ext -notext`**, porque o `x509 -req -days` recusa dias negativos (confirmado) e só o `ca` fixa datas na `openssl` 3.x e 4.x. O `ca.cnf` mínimo (`[ca] default_ca`, `database`, `new_certs_dir`, `serial`, `default_md = sha256`, `policy`, `unique_subject = no`, com **barras normais** nos caminhos) e o `index.txt` **vazio (0 bytes)** são os que usei e funcionam; se o `openssl` do posto não tiver `openssl.cnf` por omissão, passar `-config` também ao `req` com um ficheiro mínimo (o criador confirma no seu posto). As folhas, todas com datas fixas (nunca relativas ao relógio):

| Nome | SAN | Validade |
|---|---|---|
| `srv` | `DNS:localhost` | 2020-01-01 a 2120-01-01 |
| `outro` | `DNS:localhost` | 2020-01-01 a 2120-01-01 |
| `nome_errado` | `DNS:outro.invalid` | 2020-01-01 a 2120-01-01 |
| `expirado` | `DNS:localhost` | 2020-01-01 a 2020-01-02 |

  Mais ficheiros derivados: `srv.der`; `dois.pem` (`srv` e `outro`); `expirado_e_srv.pem`; `ca.crt`. As datas fixas valem como relógio: mesmo daqui a 50 anos `srv` está válido; se o relógio do posto estiver antes de 2020 o teste falha (não se trata).
- **Servidor** `servidor_tls(cert, key)`, gestor de contexto: socket em `127.0.0.1:0` com `settimeout(0.2)` e um fio que aceita ligações até o gestor sair; por ligação, `ssl.SSLContext(PROTOCOL_TLS_SERVER)` com `load_cert_chain`, `wrap_socket(server_side=True)`; se o aperto de mão correr, lê o pedido até `\r\n\r\n` e responde `HTTP/1.1 200 OK` com `Content-Length: 0` e `Connection: close`; qualquer exceção do servidor engole-se (o cliente é que se verifica). Ao sair fecha o socket e junta o fio. Devolve a porta.
- **Ajuda** `tentar(servidor, ficheiro)`: abre `servidor_tls`, `contexto_tls(ficheiro)`, `socket.create_connection(("127.0.0.1", porta), timeout=5)` e `wrap_socket(server_hostname="localhost")`; devolve `("aceite", None)` ou `("recusado", e.verify_code)` para `ssl.SSLCertVerificationError`.
- A salvaguarda de rede só admite a interface local: `127.0.0.1` (e `localhost`, para o `httpx`) passam; nada mais é usado.

### 4.A Contexto (o núcleo do pedido, casos 1 a 5 do pedido da sessão principal e extras)

- **A1 `test_certificado_final_fixado_e_aceite`:** ficheiro `srv.crt` (PEM) e `srv.der`; servidor `srv` → aceite.
- **A2 `test_outro_certificado_final_e_recusado`:** ficheiro `srv.crt`, servidor `outro` (outra folha, mesma autoridade, nome certo) → recusado, `verify_code == 20`. É também o caso da renovação sem trocar o ficheiro.
- **A3 `test_autoridade_continua_aceite`:** ficheiro `ca.crt`, servidor `srv` → aceite.
- **A4 `test_nome_errado_e_recusado`:** ficheiro `nome_errado.crt`, servidor `nome_errado` → recusado, código 62.
- **A5 `test_expirado_e_recusado`:** (i) ficheiro `expirado.crt`, servidor `expirado`; (ii) ficheiro `ca.crt`, servidor `expirado` → recusado, código 10, nos dois.
- **A6 `test_ficheiro_com_dois_certificados`:** `dois.pem` com servidor `srv` e com servidor `outro` → aceite nos dois; `cert_store_stats()["x509"] == 2`.
- **A7 `test_expirado_no_ficheiro_nao_impede_o_valido`:** `expirado_e_srv.pem`: servidor `srv` → aceite; servidor `expirado` → recusado, 10.
- **A8 `test_sem_ca_o_contexto_nao_muda`:** `contexto_tls(None).verify_flags == ssl.create_default_context().verify_flags`; modo `CERT_REQUIRED`, `check_hostname` verdadeiro; e `tentar` com `contexto_tls(None)` contra o servidor `srv` → recusado (a autoridade de teste não está no armazém do Windows; prova que a opção não alarga a confiança do sistema).
- **A9 `test_com_ca_a_verificacao_continua_ligada`:** para `srv.crt` e `ca.crt`: `verify_mode == CERT_REQUIRED`, `check_hostname is True`, `verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN`. Os testes 20 e E-172 existentes passam sem edição.

### 4.B Mensagens

- **B1 `test_mensagem_por_codigo`:** parametrizado, `ssl.SSLCertVerificationError(1, "x")` com `verify_code` atribuído: 20, 21, 18, 19, 2 → `MENSAGEM_CERTIFICADO_NAO_CONFERE`; 10 → `..._EXPIRADO`; 9 → `..._AINDA_NAO_VALIDO`; 62 e 64 → `..._NOME`; 99 e sem atributo → `MENSAGEM_CERTIFICADO`. Mais: as cinco mensagens são distintas e nenhuma contém `localhost`, dígitos hexadecimais de 64 caracteres, `\`, nem `://`.
- **B2 `test_cliente_com_servidor_local_da_a_mensagem_certa`:** `Cliente(httpx.Client(verify=contexto_tls(f)), f"https://localhost:{porta}/x.asmx", lambda: (UTILIZADOR_TESTE, SENHA_SENTINELA), "pre_producao")` e `submeter(*PARAMETROS)`: (i) folha fixada e servidor igual → o aperto de mão passa e o resultado é `FALHA_COMUNICACAO` com mensagem que começa por «resposta ilegível» (corpo vazio; **não** é nenhuma das mensagens do certificado); (ii) outro final → `mensagem == MENSAGEM_CERTIFICADO_NAO_CONFERE`; (iii) expirado → `..._EXPIRADO`; (iv) nome errado → `..._NOME`. Em todos: `SENHA_SENTINELA` e `UTILIZADOR_TESTE` não aparecem em `repr(resultado)`; `consultar` levanta `FalhaComunicacao` com a mesma mensagem. (Os helpers `UTILIZADOR_TESTE`, `SENHA_SENTINELA` e `PARAMETROS` são os de `tests/test_envio_cliente.py`: importar de lá ou reproduzir as constantes.)

### 4.C Ler o certificado

- **C1 `test_ler_certificados`:** para `srv.crt` (PEM), `srv.der` e `dois.pem`: a impressão é igual a `hashlib.sha256(der).hexdigest().upper()` (PEM e DER do mesmo certificado dão a mesma impressão); as datas são exatamente 2020-01-01 e 2120-01-01 UTC (cobre `GeneralizedTime`) e, para `expirado.crt`, 2020-01-01 e 2020-01-02 (cobre `UTCTime`); `dois.pem` devolve 2, pela ordem do ficheiro. Ficheiro vazio ou lixo → `ValueError`; ficheiro inexistente → `OSError`.
- **C2 `test_estado_e_resumo_no_limite_dos_30_dias`:** com `agora` injetado: `valido_ate - 30 dias` → `valido`; `valido_ate - 30 dias + 1 s` → `a_expirar`; `valido_ate + 1 s` → `expirado`; `valido_de - 1 s` → `ainda_nao_valido`. `resumo`: um válido longe do fim mais um a expirar → `ok`; só o a expirar → `a_expirar`; só expirados → `sem_valido`.
- **C3 `test_o_certificado_real_nunca_e_lido_pelos_testes`:** nenhum ficheiro de `tests/` (fora de `fixtures_reais`) contém `dados\` seguido de `.crt` nem o nome `ppr-ws.s3cp` (o teste existente `test_nenhum_ficheiro_de_testes_escreve_o_dominio_do_s3cp` já cobre o domínio: **não repetir**, basta um `assert` sobre a ausência de `dados` + `.crt` neste ficheiro novo).

### 4.D Página, registo e substituição

- **D1 `test_pagina_envio_mostra_a_impressao_e_a_validade`:** configuração `pre_producao` com `s3cp_ca = srv.crt` (cópia em `tmp_path`, fora da pasta do projeto) e `s3cp_endereco` válido (como em `tests/test_web_envio.py::test_senha_sentinela...`), `cliente_web(criar_app(config)).get("/envio")`: 200, a impressão de `srv` (64 hexadecimais), «válido», as datas; nenhuma senha, nenhum caminho do ficheiro.
- **D2 `test_pagina_envio_com_certificado_expirado`:** ficheiro `expirado.crt` → «expirado» e a frase de que o envio vai falhar; a página abre (200) e `carregar_config` com este ficheiro **não** levanta `ConfiguracaoInvalida` (variáveis `SNCAP_MODO_ENVIO=pre_producao`, `SNCAP_S3CP_ENDERECO` e `SNCAP_S3CP_CA` fora do projeto; como o `_pre_producao` de `tests/test_config.py`).
- **D3 `test_pagina_envio_sem_ca_e_no_simulado`:** `pre_producao` sem `s3cp_ca` → a frase do armazém do Windows; modo `simulado` → o texto «Certificado do servidor» não aparece; ficheiro apagado depois de `criar_app` → 200 com «Não foi possível ler o ficheiro».
- **D4 `test_substituir_o_ficheiro_vale_sem_reiniciar`:** espião no `httpx.Client` como em `test_criar_cliente_pre_producao_liga_o_contexto_tls_da_configuracao` (E-172, `monkeypatch.setattr(httpx, "Client", espiao)`); `app.state.criar_cliente_envio()` com `srv.crt` no ficheiro; trocar o conteúdo do ficheiro por `outro.crt` (mesmo caminho); chamar de novo. O espião devolve o contexto de cada chamada; com o servidor `outro` ligado, o primeiro contexto é recusado (código 20) e o segundo é aceite. Falha se o ficheiro for lido só uma vez.
- **D5 `test_registo_ao_arrancar`:** `caplog` ao nível `INFO` em `criar_app` com `srv.crt` → uma linha com a impressão e sem `WARNING`; com `expirado.crt` → um `WARNING` «nenhum certificado de SNCAP_S3CP_CA está válido»; com um ficheiro ilegível injetado depois da validação da configuração → `WARNING` e a aplicação cria-se na mesma.

Teste estático existente: `test_nada_em_app_desliga_o_tls_nem_aponta_para_a_producao` tem de continuar a passar com os ficheiros novos (cuidado com os nomes `location`, `address`, `port`, `service` em constantes de módulo: a regra A do detetor trata-os como leitura do endereço; o módulo novo não os usa).

## 5. O que o validador verifica

1. `pytest` completo, nenhum teste saltado (com as pastas reais presentes), e que os testes A1 a D5 existem e correm de facto (não se saltam por falta de `openssl`).
2. **Relê** os 14 casos da secção 1.2 contra os testes A1 a A9: cada caso do pedido (fixado → aceite; outro final → recusado; autoridade → aceite; nome errado → recusado; expirado → recusado) tem um teste com o `verify_code` esperado.
3. **Sem rede:** nenhum teste novo abre socket fora de `127.0.0.1`/`localhost`; o certificado real de `dados\` não é aberto por nenhum teste nem por código de `app/` (pesquisa).
4. **Verificação manual V1 (só leitura, não é teste):** com o certificado de `dados\`: `openssl verify -partial_chain -CAfile <o crt> -purpose sslserver -verify_hostname <anfitrião da pré-produção> <o crt>` dá OK e, sem `-partial_chain`, o erro 20; `ler_certificados` (importado do módulo novo, num script do scratchpad) devolve a impressão `04194B2C…4205` e as datas 2024-05-27 e 2028-06-08 23:59:59 UTC; `contexto_tls(<o crt>)` tem `cert_store_stats()["x509"] == 1`, `verify_mode == CERT_REQUIRED`, `check_hostname`. Nenhum pedido de rede.
5. `git diff` de `app/`: só `cliente.py` (flag, constantes, função e `_descrever_falha`), `certificado.py` novo, `envio.py` e `envio_fila.html`; **`config.py` e `main.py` sem alterações desta tarefa** (o `main.py` já tem as do lote 7: distinguir pelo plano e pelo `git diff` do lote anterior); nenhuma ocorrência nova de `CERT_NONE`, `verify=False`, `check_hostname = False`.
6. `docs/DECISOES.md` e `CLAUDE.md` com o texto da secção 8 (e o `CLAUDE.md` com os fins de linha CRLF intactos).

### Mutações (cada uma numa cópia no scratchpad; o teste indicado tem de falhar)

| # | Mutação | Falha esperada |
|---|---|---|
| M1 | tirar a linha `verify_flags \|= PARTIAL_CHAIN` | A1, A6, A7 (parte válida), A9, B2(i) |
| M2 | pôr a opção também sem `ca` | A8 |
| M3 | `contexto.check_hostname = False` no ramo com `ca` | A4, B2(iv), A9 e o teste 20 |
| M4 | `verify_mode = ssl.CERT_NONE` | A2, A4, A5, A9 e o teste estático |
| M5 | (sem mutação: número reservado para manter a referência dos restantes) | |
| M6 | no mapa, dar ao código 10 a `MENSAGEM_CERTIFICADO_NAO_CONFERE` | B1, B2(iii) |
| M7 | juntar `verify_message` (ou o nome do anfitrião) à mensagem | B1 (nenhuma contém…), B2 |
| M8 | trocar `valido_de` e `valido_ate` | C1, C2 |
| M9 | impressão calculada sobre o texto PEM em vez do DER | C1 (PEM = DER) |
| M10 | `<=` em vez de `<` no limite dos 30 dias | C2 |
| M11 | `resumo` a avisar mesmo com um válido longe do fim | C2 |
| M12 | `_certificado` (config) a recusar certificados expirados | D2 |
| M13 | ler o ficheiro só uma vez (guardar o contexto em `criar_cliente`) | D4 |
| M14 | `fila` a chamar `ler_certificados` sem `try` | D3 (ficheiro apagado) |
| M15 | a página mostrar o caminho do ficheiro | D1 |

## 6. Condições de paragem

Para e relata, sem contornar:
1. O lote 7 ou a D2 ainda não estão fechados pelo validador.
2. O `pytest` anterior parte (testes 20, 21, E-172, mensagens do certificado) e a causa é este plano: não se editam testes antigos para os fazer passar.
3. O `openssl` de teste não gera as folhas (por exemplo falta o `openssl.cnf`) e a solução implicaria uma dependência nova ou um certificado guardado no repositório: pergunta-se à sessão principal.
4. Qualquer passo exigir abrir o certificado de `dados\` num teste, contactar a pré-produção ou mexer em `config.py` ou `main.py`.
5. Uma mutação M1 a M4 não for apanhada por nenhum teste.
6. O mesmo erro falhar depois de duas correções.

## 7. Texto para o guia do lote 6 (a sessão principal dá-o à pessoa; entra depois em `docs/guia_modo_real.md`, T5.6)

> **Certificado do servidor da pré-produção** (a primeira vez e em cada renovação)
>
> A aplicação confia só no certificado que lhe indicar em `SNCAP_S3CP_CA`: o do próprio servidor da pré-produção (ou o da autoridade, se a informática lho der). Guarde-o **fora do projeto**, por exemplo em `%LOCALAPPDATA%\SNC-AP_Report\ppr-ws.cer`; a aplicação recusa um caminho dentro da pasta do projeto, e a pasta `dados\` é só leitura.
>
> **Obter o certificado**
> 1. No Edge, abra `https://ppr-ws.s3cp.unileo.gov.pt/catalogoEE3A77.asmx`.
> 2. Clique no cadeado, abra os detalhes do certificado e vá ao separador «Detalhes».
> 3. «Copiar para ficheiro…», «Seguinte», escolha «X.509 codificado Base 64 (.CER)» (recomendado) ou «X.509 binário codificado DER (.CER)» e grave em `%LOCALAPPDATA%\SNC-AP_Report\`. O certificado a exportar é o do servidor, o que diz «Emitido para: ppr-ws…», e não o da autoridade «inst-informatica CA» (o da autoridade também serve, como antes).
> 4. No `.env`: `SNCAP_S3CP_CA=C:\Users\<utilizador>\AppData\Local\SNC-AP_Report\ppr-ws.cer` e reinicie o servidor.
>
> **Confirmar a impressão (não salte este passo)**
> Abra a página «Envio» da aplicação: mostra a impressão SHA-256 e a validade do certificado configurado. **Confirme com a eSPap, por um canal que não seja esta rede (telefone ou correio), que a impressão é a do certificado do servidor da pré-produção.** Sem isso, a aplicação só sabe que confia no ficheiro que lhe deram. A impressão do certificado entregue em 2026-12-05 é `04194B2C44814C74533FB1542BEBCB92572AF0B5569D7DEB252374FCD5D34205`, válido até 09/06/2028 (00:59, hora de Lisboa). A «impressão digital» que o Windows mostra por omissão costuma ser SHA-1: use a SHA-256 da aplicação (`certutil -hashfile ficheiro.cer SHA256` dá a mesma só se o ficheiro estiver em DER).
>
> **Renovação**
> A aplicação mostra «expira em N dias» na página «Envio» quando faltarem menos de 30 dias; se o certificado já tiver mudado, o envio falha com «o certificado do servidor não é o que está em SNCAP_S3CP_CA…» ou «… expirou». Nenhum envio é perdido: nada foi enviado.
> 1. Repita «Obter o certificado» e grave o novo com outro nome, por exemplo `ppr-ws-novo.cer`, em Base 64.
> 2. Confirme a impressão do novo com a eSPap.
> 3. Para trocar **sem paragem**, junte o novo ao atual no mesmo ficheiro (só em Base 64, não em DER): `cmd /c copy /b ppr-ws.cer + ppr-ws-novo.cer ppr-ws-ambos.cer` na pasta do certificado, e aponte `SNCAP_S3CP_CA` para `ppr-ws-ambos.cer`. A página «Envio» deve mostrar **dois** certificados. (Se usar o Bloco de Notas, grave em ANSI ou UTF-8 sem BOM: com BOM a aplicação recusa o ficheiro.)
> 4. Se mudou o nome do ficheiro, reinicie o servidor; se só substituiu o conteúdo, vale no envio seguinte, sem reiniciar.
> 5. Quando o antigo expirar, a página mostra-o como «expirado»: pode retirá-lo do ficheiro, não é obrigatório.

## 8. Alterações aos documentos

### 8.1 `CLAUDE.md`, "Comandos", parágrafo do envio (l. 74): trocar o trecho do `SNCAP_S3CP_CA`

De: «`SNCAP_S3CP_CA` (facultativo, só no `pre_producao`: caminho de um certificado `.cer`, `.crt` ou `.pem`, PEM ou DER, fora do projeto, em que o cliente passa a confiar em exclusivo; sem ele, o armazém de certificados do Windows)»

Para: «`SNCAP_S3CP_CA` (facultativo, só no `pre_producao`: caminho de um ficheiro `.cer`, `.crt` ou `.pem`, PEM ou DER, fora do projeto, com um ou mais certificados em que o cliente passa a confiar em exclusivo: o de uma autoridade ou o certificado final do próprio servidor, que fica fixado (P-57; `docs/planos/F5_certificado_servidor_plano.md`); a verificação do certificado e do nome nunca se desliga. Com o certificado do servidor fixado, uma renovação pela eSPap faz o envio falhar com «o certificado do servidor não é o que está em SNCAP_S3CP_CA…» até a pessoa obter o novo e o juntar ou substituir no ficheiro (PEM com os dois certificados: troca sem paragem); substituir o conteúdo do ficheiro vale no envio seguinte, sem reiniciar; a página `/envio` mostra a impressão SHA-256 e a validade de cada certificado e avisa quando faltarem menos de 30 dias; sem `SNCAP_S3CP_CA`, o armazém de certificados do Windows)». Acrescentar no fim do parágrafo, antes de «Nenhum agente põe `pre_producao`…»: «Um certificado expirado no ficheiro não impede a aplicação de arrancar.»

### 8.2 `docs/DECISOES.md` (criador)

- **F5-T3, alterada (P-57, 2026-12-05):** acrescentar «com `SNCAP_S3CP_CA` o contexto liga também `VERIFY_X509_PARTIAL_CHAIN`, para o ficheiro poder ter o certificado final do servidor (fixação) além de autoridades; `CERT_REQUIRED` e `check_hostname` sempre; as mensagens de erro de certificado passam a ser cinco, escolhidas pelo `verify_code`». Estado: "assumida, à espera de aprovação" (a P-57 aprova a fixação, não os pormenores).
- **F5-T17 (nova):** (a) a opção só com `ca`; (b) o ficheiro pode ter mais de um certificado; um expirado não bloqueia a configuração; (c) mensagens por `verify_code`, texto fixo; (d) a impressão e a validade na página `/envio` e no registo ao arrancar, aviso a menos de 30 dias (**pressuposto**), só se todos os válidos estiverem nesse prazo; (e) leitor mínimo de DER, sem dependência; (f) testes com o `openssl` do sistema (`PATH` ou Git for Windows) e falha, não salto, se faltar; (g) substituir o ficheiro vale sem reiniciar (o cliente cria-se a cada operação).

### 8.3 `docs/planos/F5_plano.md` (planeador, depois de esta tarefa ser aceite; não editado agora para não colidir com os outros lotes)

- 4.2, F5-T3: acrescentar «(alterada pela P-57, ver `docs/planos/F5_certificado_servidor_plano.md`)».
- 9.4, pré-requisitos do lote 6: «o certificado obtido por canal fidedigno» passa a «o certificado do servidor, obtido como no guia (secção 7 do plano do certificado), com a impressão SHA-256 confirmada com a eSPap».

## 9. Riscos e fora do âmbito (observado, não tratado)

- **Renovação:** quando a eSPap renovar o certificado sem aviso, o envio na pré-produção falha até a pessoa o substituir. É o preço da fixação que a pessoa escolheu; a aviso dos 30 dias e as mensagens existem para isto.
- **Origem do ficheiro de 2026-12-05 por confirmar** (P-57): sem a confirmação da impressão com a eSPap, a fixação confia no que alguém entregou. Registado, não resolvido por código.
- **Substituição por um ficheiro ilegível depois de a aplicação arrancar:** hoje `criar_cliente` levanta `ssl.SSLError` na rota de envio (página de erro 500). Fora do âmbito deste lote; esta tarefa só faz a página `/envio` e o registo resistirem a isso. Se a pessoa quiser, plano de correção à parte.
- **Produção (lote 8):** o certificado do servidor de produção, quando a P-53 for respondida, segue o mesmo caminho; não se prepara nada agora.
- O `soap:address` do WSDL continua a nunca se ler (F5-T1).
