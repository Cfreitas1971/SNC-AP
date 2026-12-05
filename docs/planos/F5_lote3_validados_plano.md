# Plano de tarefa — Fase 5, lote 3: a cópia em `validados` quando o ficheiro deixa de estar `PRONTO` e quando a cópia gravada não confere (P-54)

> Planeador, 2026-12-04. Executa: `criador`. Verifica: `validador`. Coordena: sessão principal.
> Fontes: `docs/DUVIDAS.md`, P-54 (as duas decisões da pessoa de 2026-12-04, à letra) e P-55; `docs/DECISOES.md`, I-108 e I-109 (lidas, não alteradas); `docs/planos/E-174_correcao.md`, secções 3, 4 e 5; `docs/planos/F5_plano.md`, 4.2 (F5-T5, F5-T12) e 9.1; `docs/PLANO.md`, linha T5.7; `app/envio/validados.py` (`_preparar`); `app/rececao/leitura.py` (`_registar_ficheiro`, `_gravar_relatorio`, `_revalidar`, `revalidar_sem_bloqueio`, `ErroArquivo`, `_ler_entrada`); `app/correcao/gravacao.py` (`gravar`, `_carregar`, `_gravar`); `app/core/modelos.py` (`ESTADOS_DE_VALIDACAO`, `ESTADOS_REVALIDAVEIS`, `Preparacao`); `tests/test_envio_validados.py`; `tests/test_correcao_gravacao.py`; `tests/conftest.py` (`impressoes`, `config_temporaria`). Localiza-se tudo pelo nome da função, não pela linha.
> Âmbito: `app/rececao/leitura.py`, `app/envio/validados.py`, `tests/test_envio_validados.py` e o registo de duas decisões técnicas em `docs/DECISOES.md` (passo 6). Nada mais em `app/` nem em `tests/`. Fins de linha: cada ficheiro mantém os seus (os três são LF; E-153).
> Nenhum teste toca a `entrada` real, o OneDrive, a rede ou a base do posto: todos usam o `amb` de `tests/test_envio_validados.py` (`config_temporaria`, pastas e base temporárias).

## 1. As decisões e o que se lê delas

À letra em `docs/DUVIDAS.md`, P-54:

1. **Cópia de um ficheiro que deixa de estar `PRONTO`** (sobre a I-109): «Retirar a cópia (Recomendado)» — «Quando o ficheiro deixa de estar PRONTO, a aplicação apaga a cópia de `validados` e regista-o na auditoria. A pasta só tem o que está mesmo pronto para entregar.»
2. **Cópia gravada que não confere, ao preparar** (sobre o `docs/planos/E-174_correcao.md`, secção 4): «Repor o que lá estava (Recomendado)» — «Volta o ficheiro anterior (ou nada, se não havia nenhum), e a tentativa falhada fica na auditoria. A pasta nunca fica com uma cópia errada.» É a opção (c) da secção 4 desse plano, mais a auditoria da tentativa (que a (c) não tinha).

O que este plano acrescenta às decisões, por indicação da sessão principal (não é escolha do planeador): a cópia só se apaga se tiver o SHA-256 da última `preparacao`; com outro conteúdo não se apaga e regista-se.

O que este plano acrescenta e **é proposta do planeador, à espera de aprovação** (decisões técnicas F5-T15 e F5-T16, secções 3.5 e 4.3): o que acontece quando a retirada ou a reposição falham. Não é matéria contabilística nem leitura da norma; as alternativas estão ao lado de cada uma.

**Leitura com mais de uma opção, não resolvida aqui:** o envio em produção (lote 8) também tira o ficheiro de `PRONTO` (passa a `ENVIADO`). A decisão 1, à letra, apagaria a cópia nesse momento; a pergunta feita à pessoa falava só da revalidação e da versão nova. Fica na P-55 (secção 5). Não afeta este lote: nos modos `simulado` e `pre_producao` o ficheiro fica `PRONTO` depois do envio (F5-T5), e o lote 4 ainda não existe.

## 2. Que caminhos tiram um ficheiro de `PRONTO` (lido no código, 2026-12-04)

Procura de `.estado = ` em `app/`: só quatro sítios escrevem o estado do ficheiro.

| Sítio | Quando | Pode partir de `PRONTO`? | Neste plano |
|---|---|---|---|
| `app/rececao/leitura.py`, `_gravar_relatorio` (`ficheiro.estado = relatorio.estado`), chamado por `_registar_ficheiro` | versão nova do SAP recebida da `entrada` (conteúdo diferente da última versão `SAP`) | **sim** (é o que a T5.7 diz: "Uma versão nova … tira-lhe o `PRONTO`") | retira a cópia (3.2) |
| o mesmo `_gravar_relatorio`, chamado por `_revalidar` (via `revalidar` e `revalidar_sem_bloqueio`) | revalidação a pedido | **sim** (F5-T12: `PRONTO` está em `ESTADOS_REVALIDAVEIS`) | retira a cópia (3.2) |
| `app/correcao/gravacao.py`, `_gravar` (`ficheiro.estado = CORRIGIDO`) e a revalidação que se lhe segue | gravação de uma versão `CORRECAO` | **não**: `gravar` toma o `BLOQUEIO` e `_carregar` recusa (409) os estados fora de `ESTADOS_DE_VALIDACAO`, que não tem `PRONTO` (I-108); `preparar` toma o mesmo `BLOQUEIO`, por isso um ficheiro não passa a `PRONTO` a meio de uma gravação. A revalidação de depois parte de `CORRIGIDO` | nada a retirar; um teste fixa-o (T9) |
| `app/envio/validados.py`, `_preparar` | a própria preparação (para `PRONTO` ou `VALIDADO_PARA_TDC`) | não (só parte de `VALIDO` ou `COM_AVISOS`) | decisão 2 (secção 4) |

Fora de `app/` de hoje: a conversão (Fase 3) cria versões novas e, quando existir, terá de tirar o `PRONTO` pelo mesmo caminho (a função da secção 3.1); o envio em produção (lote 8) muda o estado do ficheiro (P-55). Os testes que põem o estado à mão (`pôr_estado`) não são caminho da aplicação.

`VALIDADO_PARA_TDC` (períodos 013 e 014): a preparação não copia nada (`Preparacao.destino` nulo). Não há cópia a retirar: a revalidação de um `VALIDADO_PARA_TDC` não toca em `validados` nem grava auditoria nova além da `revalidacao` de hoje (T7).

## 3. Decisão 1: retirar a cópia (F5-T15)

### 3.1 Onde fica o código

Uma função nova em `app/rececao/leitura.py`, ao lado de `_gravar_relatorio`:

```python
def _retirar_copia_de_validados(sessao, config, ficheiro, estado_antes, motivo, consequencia, autor) -> None:
```

Porquê aqui e não em `app/envio/validados.py`: `validados.py` importa de `leitura.py` (`BLOQUEIO`, `LIMITE_CAMINHO`, `_comprimento`); o contrário, ao nível do módulo, faria um ciclo de importação (o `from app.rececao.leitura import BLOQUEIO` correria com o `leitura` a meio de carregar). Alternativas recusadas: importar dentro da função (esconde a dependência); um módulo novo só para isto (abstração que o requisito não pede).

### 3.2 Onde se chama, e em que ordem

Em cada um dos dois caminhos, **como último passo antes do `commit`**, depois de o estado novo estar escrito no objeto e de a auditoria da operação estar registada na sessão:

- `_registar_ficheiro`: guardar `estado_antes = ficheiro.estado` antes de `_gravar_relatorio` (num ficheiro novo, `RECEBIDO`); depois de `_gravar_relatorio`, chamar a função com `motivo = f"versão {numero} recebida da entrada"` e `consequencia = "Nenhuma versão foi criada; tenta-se de novo na próxima leitura."`. O `commit` é o de `_ler_entrada`, logo a seguir ao `return`.
- `_revalidar`: depois de `registar(sessao, "revalidacao", …)` e antes de `sessao.commit()`, chamar a função com `estado_antes` (já existe), `motivo = "revalidação"` e `consequencia = "Não se revalida e nada foi alterado."`, dentro de `try/except ErroArquivo as erro: raise ErroRevalidacao(str(erro)) from None` (409, que a rota `POST /ficheiros/{id}/revalidar` já mostra como "Não foi possível revalidar").

Porquê no fim e antes do `commit`: se a retirada falhar, a exceção sai antes do `commit` e a sessão desfaz tudo (versão nova, resultados, estado, auditoria). Se fosse antes de validar ou de arquivar, uma falha posterior deixaria a cópia apagada e o ficheiro ainda `PRONTO`, sem registo. Se fosse depois do `commit`, uma falha deixaria o ficheiro fora de `PRONTO` com a cópia na pasta (o que a decisão quer evitar), e o aviso não teria por onde chegar à equipa na leitura periódica.

### 3.3 O que a função faz

1. Se `estado_antes != PRONTO`: não faz nada (nem auditoria). Cobre `VALIDADO_PARA_TDC` e todos os outros estados.
2. A última `preparacao` do ficheiro (`select(Preparacao).where(Preparacao.ficheiro_id == ficheiro.id).order_by(Preparacao.id.desc())`, a primeira; F5-T6: "A versão pronta de um ficheiro `PRONTO` é a da última linha"). Se não houver, ou se o `destino` for nulo (só com o estado posto à mão), não faz nada.
3. `destino = config.pasta_validados / preparacao.destino` (o nome com que a versão preparada foi copiada; **não** o nome da versão nova, que no CPLC pode ser a outra forma do nome, A-19). `versao = sessao.get(Versao, preparacao.versao_id)`.
4. Dentro de `try … except OSError`:
   - `destino` não existe → resultado "já não estava em validados: nada retirado";
   - existe e `_sha256(destino.read_bytes()) != preparacao.sha256` → **não se apaga**; resultado `f"não retirada: o ficheiro tem o SHA-256 {lido}, que não é o da preparação (outro PC ou outro programa: D-55); fica como está"`;
   - existe e o SHA-256 é o da preparação → `os.remove(destino)` (o `os` do módulo, **nunca** `Path.unlink`: o teste troca o `os` do módulo, como no E-174); resultado "retirada".
5. `except OSError` (ler ou apagar falhou: ficheiro aberto noutro programa ou noutro PC, D-55; permissões; rede) → `raise ErroArquivo(f"Não foi possível retirar de validados a cópia preparada para envio ({destino}): verifique se o ficheiro está aberto noutro programa ou noutro PC e se há permissão para o ler e apagar na pasta validados. {consequencia}") from None`.
6. Sem falha: `registar(sessao, "retirada_validados", f"validados/{preparacao.destino}: cópia da versão {versao.numero}, SHA-256 {preparacao.sha256}: {resultado}; motivo: {motivo}; estado anterior {PRONTO}, agora {ficheiro.estado}", autor=autor, ficheiro=ficheiro, versao=versao)`. A auditoria fica ligada à versão que tinha sido preparada (não à nova).

A `entrada` e o arquivo não se tocam nesta função. Só se apaga o nome oficial em `validados` e só com o SHA-256 da preparação.

### 3.4 Auditoria gravada

| Caso | Ação | Onde se vê |
|---|---|---|
| retirada, ausente ou com outro conteúdo | uma linha `retirada_validados` (detalhe da 3.3, passo 6), na mesma transação da `rececao` ou da `revalidacao` | auditoria do ficheiro |
| a retirada falhou na receção | nenhuma linha do ficheiro (nada mudou); a mensagem fica em `ResultadoLeitura.erros` e, por isso, na auditoria `leitura_entrada` dessa leitura, como os outros erros da leitura | página da lista ("erros") e auditoria `leitura_entrada` |
| a retirada falhou na revalidação | nenhuma (nada mudou; como as outras recusas da revalidação) | página de erro 409 |

### 3.5 Se a apagação falhar (F5-T15, proposta)

**Proposta:** a operação que tiraria o `PRONTO` não se faz. Na receção, a versão nova não é criada nessa leitura e tenta-se de novo na seguinte (a leitura periódica repete sozinha; o padrão é o de `MENSAGEM_LEITURA` e do `ErroArquivo`); na revalidação, 409 e nada se altera. Assim a pasta nunca fica com uma cópia de um ficheiro que já não está `PRONTO` por causa de uma falha (a decisão: "A pasta só tem o que está mesmo pronto para entregar"), e não é preciso nenhum canal novo de avisos.

Efeitos a conhecer: (a) enquanto a cópia estiver aberta noutro PC, a versão nova do SAP não entra (a lista mostra porquê a cada leitura); (b) o `arquivar` da receção corre antes da falha, por isso o original da versão nova fica no arquivo sem versão na base até à leitura seguinte, que o reutiliza (endereçado pelo SHA-256; é o que já acontece com qualquer falha da receção depois de arquivar).

**Alternativa (não proposta):** a operação faz-se sempre (o estado muda), a cópia fica e a falha regista-se na auditoria `retirada_validados`. Pede um canal novo para avisar (a receção só tem `erros`, que dizem "Nenhuma versão foi criada"; a revalidação redireciona sem mensagem) e deixa a pasta com uma cópia que já não está pronta, que é o que a decisão quis evitar. Se a pessoa a preferir, muda o passo 5 da 3.3 e os testes T5 e T6.

Risco que fica (nas duas): o `BLOQUEIO` vale só num processo (D-55); entre a leitura do SHA-256 e o `os.remove`, outro PC pode gravar outra cópia com o mesmo nome, que seria apagada. Janela de milissegundos; não se trata.

## 4. Decisão 2: repor o que lá estava (F5-T16)

### 4.1 Mudanças em `_preparar` (`app/envio/validados.py`)

1. **Guardar o conteúdo anterior, em memória.** No bloco `if destino.exists():`, ler os bytes uma vez: `anteriores = destino.read_bytes()` e `existente = _sha256(anteriores)` (hoje só se guarda o SHA-256). Sem ficheiro antes, `anteriores = None`. Só interessa quando se escreve, e então o ficheiro que lá estava é sempre um cuja substituição foi confirmada (`substituido`). Memória e não temporário: o BA, o maior, tem cerca de 4 MB; um temporário em `validados` seria mais um ficheiro na pasta dos prontos, e fora dela poria dados reais noutra pasta. Fica a janela de uma paragem da aplicação entre a escrita e a reposição (o anterior perde-se); não se trata.
2. **Separar a escrita da conferência.** O `try … except OSError` de hoje cobre a escrita e a leitura de volta juntas. Passa a: (a) escrita (`mkdir`, temporário, `os.replace`, `finally` que apaga o temporário) com o `except OSError` e a mensagem "Não foi possível gravar …" de hoje, sem mudança: o `os.replace` é atómico e, se falha, `validados` fica como estava (E-174, passo 2); (b) depois, a leitura de volta: `escrito_sha = _sha256(destino.read_bytes())`, com `except OSError: escrito_sha = None` (uma cópia que não se consegue ler depois de gravada não está conferida: trata-se como a que não confere; hoje dá "Não foi possível gravar" e deixa a cópia por conferir no lugar do anterior).
3. **Se `escrito_sha != ultima.sha256`**, por esta ordem: repor (4.2); registar a tentativa (4.4) e fazer `sessao.commit()` (só com essa auditoria: nada de `preparacao`, o estado não muda); levantar `ErroPreparacao` (409) com a mensagem da 4.4.

### 4.2 A reposição

Uma função pequena no mesmo módulo, `_repor(destino: Path, anteriores: bytes | None) -> bool` (devolve se `validados` ficou como antes da tentativa):

- `anteriores is None` (não havia ficheiro): `os.remove(destino)`; `FileNotFoundError` conta como reposto (a cópia já não está); outro `OSError` → `False`.
- havia ficheiro: escrevê-lo como se escreve a cópia, por um temporário novo (`.<hex>.tmp`) e `os.replace`, com o `finally` que apaga o temporário; depois conferir `_sha256(destino.read_bytes()) == _sha256(anteriores)`; diferente, ou qualquer `OSError` → `False`.

Sempre pelo `os` do módulo (`os.replace`, `os.remove`), como a escrita: é por aí que os testes provocam as falhas.

### 4.3 Se a própria reposição falhar (F5-T16, proposta)

Não se tenta mais nada (nem apagar a cópia errada, nem repetir): a mensagem e a auditoria dizem que a reposição falhou, com o caminho e os SHA-256, e mandam conferir o ficheiro antes de o usar. O estado continua o de antes e não há `preparacao`, por isso o envio da aplicação nunca usa esse ficheiro (a guarda da T5.4 confere os bytes de `validados` com a última `preparacao`). Alternativa recusada: apagar a cópia errada quando a reposição do anterior falha. O anterior já se perdeu nesse ponto, e a cópia "errada" pode ser a de outro PC (D-55); apagá-la seria uma segunda escrita às cegas.

### 4.4 Mensagem e auditoria

Mensagem do `ErroPreparacao` (409), por partes, todas na mesma frase longa:

- sempre: `f"O ficheiro gravado em validados não confere com o SHA-256 da versão: {destino}."` (a de hoje, que o teste do E-174 procura);
- reposto, com anterior: `f" Foi reposto o ficheiro que lá estava (SHA-256 {existente})."`;
- reposto, sem anterior: `" Foi retirado: antes não havia ficheiro com este nome em validados."`;
- reposição falhada: `f" Não foi possível repor o que lá estava ({o que lá estava}): o ficheiro em validados pode não ser o da versão; confira-o ou retire-o antes de o usar."`, com `{o que lá estava}` = `f"o ficheiro com o SHA-256 {existente}"` ou `"nenhum ficheiro"`;
- sempre, no fim: `" O estado do ficheiro não mudou."`.

Auditoria: uma linha, ação `preparacao_falhada`, `autor`, `ficheiro` e `versao=ultima`, detalhe `f"{ultima.nome}: versão {ultima.numero} ({ultima.origem}), SHA-256 {ultima.sha256}; destino validados/{relativo}: a cópia gravada não confere (SHA-256 lido {escrito_sha or 'ilegível'}); {reposicao}; estado {estado_antes}, não mudou"`, com `{reposicao}` = `f"reposto o ficheiro que lá estava (SHA-256 {existente}), cuja substituição tinha sido confirmada"`, `"retirada a cópia: antes não havia ficheiro"` ou `"a reposição falhou: em validados pode ter ficado um ficheiro que não confere"`. (`relativo` passa a calcular-se antes da escrita.)

A falha de escrita (4.1, passo 2(a)) continua sem auditoria: nada mudou em lado nenhum, e o teste do E-174, passo 2, afirma o `instantaneo` inteiro igual.

## 5. Leituras com mais de uma opção

**P-55 (registada em `docs/DUVIDAS.md`; bloqueia só o lote 8).** No modo de produção o ficheiro passa de `PRONTO` a `ENVIADO` (`docs/planos/F5_plano.md`, 9.6, ponto 3). A decisão 1, à letra ("Quando o ficheiro deixa de estar PRONTO"), apaga a cópia nesse momento; a pergunta à pessoa só falava da revalidação e da versão nova. Opções: (a) a cópia fica depois do envio (é o que foi entregue; a pasta passa a ter os prontos e os entregues); (b) retira-se quando o envio é feito (`ENVIADO`), à letra; (c) retira-se só quando o S3CP aceita (`ACEITE` ou `ACEITE_COM_AVISOS`) e fica num `REJEITADO`. Pressuposto até resposta: (b), a letra da decisão. Nada a fazer neste lote.

As F5-T15 e F5-T16 (3.5 e 4.3) são propostas técnicas com alternativa escrita, não leituras da decisão; vão para o `docs/DECISOES.md` como "assumida, à espera de aprovação" (passo 6).

## 6. Passos (criador)

1. **`app/rececao/leitura.py`.** `Preparacao` no import de `app.core.modelos`; a função da 3.1 e 3.3; as duas chamadas da 3.2. Docstrings: a do módulo acrescenta que a leitura e a revalidação podem retirar de `validados` a cópia de um ficheiro que deixa de estar `PRONTO` (P-54); a de `_gravar_relatorio` deixa de dizer só "o que tira o `PRONTO` (T5.7)" e remete para a função nova.
2. **`app/envio/validados.py`.** As mudanças da 4.1 a 4.4. Docstring do módulo: a reposição (P-54).
3. **`tests/test_envio_validados.py`**, a classe de apoio (substitui `_OsQueEstraga`; `_OsQueFalha` fica):

   ```python
   class _OsGuiado:
       """O `os` de um módulo da aplicação com um guião para `replace` e `remove`; o resto é o verdadeiro. Cada chamada
       segue o passo seguinte do seu guião; sem passo, faz a operação verdadeira. replace: "certo", "estraga" (troca
       verdadeira e depois escreve ESTRAGADO no destino), "some" (troca verdadeira e depois apaga o destino) ou "falha"
       (PermissionError, nada feito); remove: "certo" ou "falha"."""

       def __init__(self, replace=(), remove=()):
           self.guiao = {"replace": list(replace), "remove": list(remove)}
           self.chamadas: dict[str, list[Path]] = {"replace": [], "remove": []}

       def __getattr__(self, nome):
           return getattr(os, nome)

       def _passo(self, operacao, caminho):
           self.chamadas[operacao].append(Path(caminho))
           return self.guiao[operacao].pop(0) if self.guiao[operacao] else "certo"

       def replace(self, origem, destino):
           passo = self._passo("replace", destino)
           if passo == "falha":
               raise PermissionError(13, "ficheiro aberto noutro programa (teste)")
           os.replace(origem, destino)
           if passo == "estraga":
               Path(destino).write_bytes(ESTRAGADO)
           elif passo == "some":
               os.remove(destino)

       def remove(self, caminho):
           if self._passo("remove", caminho) == "falha":
               raise PermissionError(13, "ficheiro aberto noutro programa (teste)")
           os.remove(caminho)
   ```

   `import app.rececao.leitura as modulo_leitura` no topo (para `monkeypatch.setattr(modulo_leitura, "os", …)`; o `leitura` usa o `os` também em `_listar`, `_comprimento` e `arquivar`, e o falso delega nele). No `Amb`, um método `retiradas()` = `self.auditoria("retirada_validados")`.

4. **Testes novos da decisão 1**, numa secção `# P-54, decisão 1: a cópia sai de validados quando o ficheiro deixa de estar PRONTO (F5-T15)`. Em todos: `entrada` e arquivo com as mesmas impressões antes e depois (salvo o T6, ver lá).
   - **T1** `test_revalidar_um_pronto_retira_a_copia_e_regista`: preparar; revalidar → `VALIDO`; `not (validados / NOME).exists()` e `amb.validados() == {}`; uma `retirada_validados`, autor "ana", `versao_id` da versão preparada, detalhe com `f"validados/{NOME}"`, o SHA-256 da versão, "retirada", "motivo: revalidação" e "estado anterior PRONTO, agora VALIDO".
   - **T2** (o teste existente `test_uma_versao_nova_depois_de_pronto_tira_o_pronto`, parametrizado com `com_erros` `False`/`True`; a versão nova com erros troca `<Rubrica>DTAS111</Rubrica>` por `DTAS999`, como `test_com_erros_e_recusado`): preparar; versão nova na `entrada`; `amb.ler()` → 2 versões, estado `VALIDO` ou `COM_ERROS`; cópia retirada; uma `retirada_validados` com "versão 2 recebida da entrada" e `versao_id` da versão 1. No caso sem erros, continuar: preparar a versão 2 (cópia com o SHA-256 dela), revalidar → a cópia da versão 2 sai (a função usa a **última** `preparacao`).
   - **T3** `test_uma_copia_com_outro_conteudo_nao_se_retira`, parametrizado com `caminho` `"revalidar"`/`"versao_nova"`: preparar; escrever `OUTRO` em `validados\NOME` (outro PC); revalidar ou receber versão nova → o estado muda, `(validados / NOME).read_bytes() == OUTRO`; uma `retirada_validados` com "não retirada" e `_sha(OUTRO)`.
   - **T4** `test_uma_copia_que_ja_nao_esta_em_validados_regista_e_revalida`: preparar; apagar a cópia no teste; revalidar → `VALIDO`; uma `retirada_validados` com "já não estava em validados".
   - **T5** `test_falha_ao_retirar_a_copia_recusa_a_revalidacao_e_nada_muda`: preparar; `falso = _OsGuiado(remove=("falha",))` em `modulo_leitura`; `antes = amb.instantaneo()`; revalidar → `ErroRevalidacao` 409, mensagem com "Não foi possível retirar de validados", `str(destino)` e "Não se revalida e nada foi alterado"; `amb.instantaneo() == antes` (estado `PRONTO`, auditoria, `validados` e o resto); `falso.chamadas["remove"] == [destino]`.
   - **T6** `test_falha_ao_retirar_a_copia_nao_recebe_a_versao_nova_e_tenta_de_novo`: preparar; versão nova na `entrada`; o mesmo falso; `r = ler_entrada(...)` → `r.erros == [(NOME, m)]` com "Não foi possível retirar de validados", `str(destino)` e "Nenhuma versão foi criada"; 1 versão, estado `PRONTO`, `validados` igual, nenhuma `retirada_validados` nem `rececao` nova, e a última `leitura_entrada` com a mensagem. O arquivo **ganha** o original da versão nova (3.5, efeito (b)): afirmar só que as entradas que já lá estavam não mudaram. Depois `monkeypatch.undo()` e `amb.ler()` → 2 versões, cópia retirada, uma `retirada_validados`, e o arquivo com o mesmo número de ficheiros que antes do `undo` (reutilizado).
   - **T7** `test_revalidar_um_validado_para_tdc_nao_toca_em_validados`: ficheiro do período 014, preparado (`VALIDADO_PARA_TDC`); escrever um ficheiro com o nome dele em `validados`; revalidar → `VALIDO`; o ficheiro com as mesmas impressões; nenhuma `retirada_validados`.
   - **T8** `test_um_ficheiro_que_ja_nao_esta_pronto_nao_toca_em_validados`: preparar; revalidar (a cópia sai); escrever em `validados\NOME` os mesmos bytes da versão (outro PC que preparou a mesma versão); revalidar de novo (`VALIDO` → `VALIDO`) → o ficheiro fica, com as mesmas impressões; continua uma só `retirada_validados`.
   - **T9** `test_um_pronto_nao_se_corrige_e_a_copia_fica`: preparar; `gravacao.gravar(amb.config, amb.fabrica, amb.id, 1, {}, "x", autor="ana")` (`from app.correcao import gravacao`) → `recusa.codigo_http == 409` e "estado PRONTO" no motivo; `amb.instantaneo()` igual ao de antes.
5. **Testes da decisão 2**, na secção do E-174 (título passa a `# T5.7: cópia em validados que não confere ou que não se grava (E-174; P-54, decisão 2)`).
   - **D2a** (o `test_copia_que_nao_confere_em_validados_e_recusada`, reescrito e parametrizado também com `passo` `"estraga"`/`"some"`: 4 casos): `falso = _OsGuiado(replace=(passo,))` em `modulo_validados`; `ErroPreparacao` 409 com as partes "não confere com o SHA-256 da versão", `str(destino)` e "O estado do ficheiro não mudou" (as de hoje), mais "Foi reposto o ficheiro que lá estava" e `_sha(OUTRO)` com `presente`, ou "Foi retirado" sem ele; `falso.chamadas["replace"] == [destino, destino]` com `presente` (a reposição passa pelo `os.replace`) ou `[destino]` sem ele; `falso.chamadas["remove"] == []` com `presente` ou `[destino]` sem ele; estado `VALIDO`; `amb.preparacoes() == []`; `amb.auditoria("preparacao") == []`; uma `preparacao_falhada`, autor "ana", `ficheiro_id`, `versao_id`, detalhe com o SHA-256 da versão, `f"validados/{NOME}"`, `_sha(ESTRAGADO)` (ou "ilegível" com `"some"`) e `_sha(OUTRO)` (ou "antes não havia ficheiro"); o `instantaneo()` igual em todas as chaves menos `validados` e `auditoria`, e `auditoria` com mais 1; **e o conteúdo de `validados`, que o E-174 deixou por afirmar**: com `presente`, `list(amb.validados()) == [NOME]` e `(validados / NOME).read_bytes() == OUTRO`; sem ele, `amb.validados() == {}`. Sai o comentário "O conteúdo de validados\<nome> não se afirma …".
   - **D2b** `test_reposicao_que_falha_e_dita_na_mensagem_e_na_auditoria`, 3 casos: (`presente`, `replace=("estraga", "falha")`), (`presente`, `replace=("estraga", "estraga")`), (sem anterior, `replace=("estraga",)`, `remove=("falha",)`): `ErroPreparacao` 409 com "não confere com o SHA-256 da versão", "Não foi possível repor o que lá estava", `str(destino)` e "O estado do ficheiro não mudou"; estado `VALIDO`; nenhuma `preparacao`; uma `preparacao_falhada` com "a reposição falhou"; `list(amb.validados()) == [NOME]` (sem temporários) e `(validados / NOME).read_bytes() == ESTRAGADO` (o que fica, e que a mensagem manda conferir).
   - `test_falha_ao_gravar_em_validados_e_recusada_e_nada_muda` (E-174, passo 2) não muda.
6. **`docs/DECISOES.md`**: duas linhas novas, "assumida, à espera de aprovação", **sem mexer nas I-108 e I-109**: F5-T15 (3.3 a 3.5: onde e quando se retira a cópia, a auditoria `retirada_validados`, e a operação recusada se a retirada falhar; alternativa na 3.5) e F5-T16 (4.1 a 4.4: anterior em memória, auditoria `preparacao_falhada`, nada mais se tenta se a reposição falhar; alternativa na 4.3). Só depois de a sessão principal dizer que a verificação das I-108 e I-109 acabou. Marcar a I-109 como substituída pela P-54 é da sessão principal.
7. `pytest` completo.

*Verificação de cada passo:* `pytest tests\test_envio_validados.py` passa (os 28 de hoje, com os da secção 7 reescritos, mais 15: T1 1, T2 +1, T3 2, T4 1, T5 1, T6 1, T7 1, T8 1, T9 1, D2a +2, D2b 3; 43 no total); o `pytest` completo dá o total anterior mais 15, 0 falhados, 0 saltados a mais.

## 7. Testes existentes que mudam (só estes)

| Teste (`tests/test_envio_validados.py`) | Hoje | Passa a |
|---|---|---|
| `test_repetir_com_o_mesmo_conteudo_nao_escreve` | prepara, revalida, prepara de novo e espera "nada escrito" e a mesma data de modificação | `test_revalidar_e_preparar_de_novo_volta_a_copiar`: depois da revalidação a cópia já não está (P-54); a segunda preparação escreve (`resultado.escrito`), "copiado" na última auditoria `preparacao`, 2 `preparacao`, a cópia com o SHA-256 da versão. O "mesmo conteúdo não escreve" da T5.7 fica coberto por `test_um_ficheiro_igual_ja_presente_nao_se_reescreve` (cópia posta por outro PC), que não muda |
| `test_uma_versao_nova_depois_de_pronto_tira_o_pronto` | só o estado | T2 (passo 4) |
| `test_copia_que_nao_confere_em_validados_e_recusada` (E-174, passo 1) | afirma o total da auditoria igual e não afirma `validados\<nome>` | D2a (passo 5): uma `preparacao_falhada` a mais e o conteúdo de `validados` afirmado (é o passo 3 do `docs/planos/E-174_correcao.md`, com a opção (c) mais a auditoria) |
| a classe `_OsQueEstraga` | estraga todas as chamadas | substituída por `_OsGuiado` (a reposição também passa pelo `os.replace` e não pode ser estragada por omissão) |

Nenhum teste de `tests/test_web*.py` nem de `tests/test_correcao_gravacao.py` muda: nenhum prepara e depois revalida ou recebe versão nova; os que põem `PRONTO` à mão não têm `preparacao` (a função não faz nada) ou são recusados antes (formulário).

## 8. Verificação pelo validador

1. `pytest` completo: o total anterior mais 15, 0 falhados.
2. Mutações **numa cópia do projeto no scratchpad** (E-156; `docs/PLANO.md` §6), uma de cada vez, LF; correr `tests\test_envio_validados.py` na cópia:

| # | Ficheiro (na cópia) | Mutação | Tem de falhar |
|---|---|---|---|
| M0 | — | nenhuma (controlo) | nada |
| N1a | `leitura.py` | tirar a chamada em `_revalidar` | T1 |
| N1b | `leitura.py` | tirar a chamada em `_registar_ficheiro` | T2 (os dois) |
| N1c | `leitura.py` | na função, `if lido != preparacao.sha256:` → `if False:` | T3 (os dois) |
| N1d | `leitura.py` | o `except OSError:` da função passa a `return` (engole a falha) | T5, T6 |
| N1e | `leitura.py` | em `_revalidar`, a chamada passa para depois de `sessao.commit()`, seguida de outro `sessao.commit()` | T5 |
| N1f | `leitura.py` | tirar `if estado_antes != PRONTO: return` | T8 |
| N1g | `leitura.py` | tirar o `registar(… "retirada_validados" …)` | T1, T2, T3, T4 |
| N1h | `leitura.py` | `os.remove(destino)` → `pass` | T1, T2 |
| N1i | `leitura.py` | `order_by(Preparacao.id.desc())` → `order_by(Preparacao.id)` | T2 (sem erros) |
| N2a | `validados.py` | não chamar `_repor` (considerar reposto) | D2a (os quatro) |
| N2b | `validados.py` | `anteriores = None` sempre | D2a com `presente` |
| N2c | `validados.py` | tirar o `registar(… "preparacao_falhada" …)` | D2a, D2b |
| N2d | `validados.py` | tirar o `sessao.commit()` antes do `raise` | D2a, D2b |
| N2e | `validados.py` | `_repor` devolve sempre `True` | D2b |
| N2f | `validados.py` | um `OSError` na leitura de volta volta a dar "Não foi possível gravar" sem repor | D2a com `"some"` |
| M3c, M3d, M3e, M3h, M4a, M4b | `validados.py` | as do `docs/planos/E-174_correcao.md`, secção 6, adaptadas ao código novo (a M3d calcula o SHA-256 sobre `dados`; a M3e põe `escrito_sha = ultima.sha256`) | as desse plano (D2a no lugar do teste do passo 1) |

3. Leitura: a função da 3.3 só apaga o nome da `preparacao` em `validados` e só com o SHA-256 dela; usa `os.remove` do módulo; nenhum código novo escreve na `entrada` nem no arquivo; a reposição passa por temporário e `os.replace`; os testes só trocam o `os` dos módulos `app.envio.validados` e `app.rececao.leitura` (nunca o `os` global nem o `pathlib`).

## 9. Restrições (`CLAUDE.md`)

- **A `entrada` e o arquivo nunca se tocam** neste código: a retirada e a reposição só escrevem em `validados`. O arquivo só muda pelo `arquivar` da receção, que já existe (T6 afirma-o).
- **Nada em silêncio** (restrição 5): cada retirada, ausência ou cópia alheia deixada tem uma linha `retirada_validados`; cada tentativa de preparação falhada tem uma `preparacao_falhada`; a falha da retirada aparece na lista (receção) ou na página de erro (revalidação) e, na receção, na auditoria da leitura.
- **O original do SAP é intocável** (restrição 4): a reposição repõe bytes que estavam em `validados`, nunca escreve uma versão.
- Os testes usam só o `amb` (pastas e base temporárias). Mutações só na cópia do scratchpad.

## 10. Plano original e documentos

- `docs/PLANO.md`, T5.7: o texto da secção 7 do `docs/planos/E-174_correcao.md` e as duas decisões ficaram aplicados pelo planeador em 2026-12-04 (correção direta, pedida pela sessão principal), com "repetir a ação com o mesmo conteúdo não escreve" reescrito como na secção 7 deste plano.
- `docs/planos/F5_plano.md`, 9.1: remete para este plano.
- `docs/ERROS.md`, E-174: o passo 3 do plano do E-174 passa para este plano.
- A fazer pela sessão principal, depois da verificação: a I-109 do `docs/DECISOES.md` marcada como substituída pela P-54; o `CLAUDE.md`, "Estado".

## 11. Condições de paragem

- Algum teste existente fora dos da secção 7 falha com o código novo: pára e relata (este plano diz que nenhum devia).
- Para a função da 3.3 funcionar seria preciso importar `app.envio` em `app/rececao/leitura.py`: pára e relata (3.1).
- O `falso.chamadas` de um teste não tem as chamadas previstas (o código escreve ou apaga por outro meio que não o `os` do módulo): pára e relata.
- A pessoa, ou a sessão principal, escolhe a alternativa da 3.5 ou da 4.3: pára; muda o plano (planeador) antes de mudar o código.
