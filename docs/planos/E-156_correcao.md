# Plano de correção — E-156 (mutações na árvore real) e E-157 (o E-154 dizia mal do teste 66), e decisão sobre os fins de linha

> Planeador, 2026-12-01. Erros em `docs/ERROS.md`: E-156 e E-157 (validador, reverificação de E-149 a E-155: os sete corrigidos; `pytest` 1165 passados em 9 corridas; as mutações G5, G12 e M12 são apanhadas por testes sintéticos).
> Executa: ninguém muda código. As correções são de documentos e já estão feitas pelo planeador. As regras novas valem para o criador e para o validador a partir de agora. Verifica: `validador`.
> Este ficheiro entra no git: **não contém valores dos ficheiros reais**.

## 1. E-156 — o criador fez as mutações na árvore real

### 1.1 Confirmação (leitura, só)

- O script `mutacoes.py` do scratchpad desta sessão (gravado às 01:38:37):
  - l. 4: `PY = r".\.venv\Scripts\python.exe"`;
  - l. 8, 12, 16: caminhos relativos `app/correcao/gravacao.py` e `app/correcao/grelha.py`;
  - l. 22–23: lê os bytes originais;
  - l. 29: escreve a mutação no próprio ficheiro;
  - l. 30: corre o `pytest` no diretório corrente, que é a raiz do projeto;
  - l. 32–33: repõe os bytes num `finally`.
- Ficheiros de `app/`, `tests/` e `scripts/` (fora de `__pycache__` e `tests/fixtures_reais/`) com data de escrita depois das 01:10 de 2026-12-01:
  - os quatro ficheiros de teste do plano E-149, às 01:36;
  - `app/correcao/gravacao.py` (19070 bytes, 01:38:48) e `app/correcao/grelha.py` (16038 bytes, 01:38:52).
  - Nenhum outro ficheiro de `app/` foi tocado.
- Conclusão: confirmado. Os planos pediam as mutações "numa cópia":
  - `docs/planos/E-149_correcao.md` §1.4, §2.4, §3.4, atribuídas ao validador;
  - `docs/planos/F4a_lotes2e3_plano.md` 12.5: "numa cópia fora do repositório".

### 1.2 Causa

- A regra "numa cópia" estava escrita só nos pontos de verificação do validador, plano a plano. Não havia uma regra geral para quem quer que corra uma mutação, nem dizia como se faz a cópia. O criador correu as mutações por iniciativa própria, para se assegurar antes de entregar, e escreveu o script com caminhos relativos ao diretório corrente, que era o projeto.
- Nas etapas anteriores as mutações fizeram-se em cópias: o scratchpad tem as pastas `mut`, `mut_e131`, `var_base`, `var_semE`, `var_semH` e `var_semEH`, com cópias de `app/`. A prática existia, mas não estava escrita como regra.
- A mesma causa afeta qualquer plano futuro que peça mutações. Por isso a regra vai para o plano geral, e não só para este erro.

### 1.3 Correção (feita pelo planeador)

- `docs/PLANO.md` §6, parágrafo novo "Regras de trabalho para todos os planos", ponto 1:
  - mutações sempre numa cópia do projeto no scratchpad, seja quem for que as corra;
  - caminhos absolutos para a cópia;
  - o script recusa escrever dentro da raiz do projeto;
  - o `pytest` corre com a cópia como diretório corrente;
  - antes de usar a cópia, confirma-se que `import app` carrega o `app` da cópia;
  - nada de "escrever e repor num `finally`" na árvore real.
- `docs/planos/F4a_plano.md`, secção 0, regra 14 nova: remete para o PLANO §6 e vale também para o `F4a_lotes2e3_plano.md` e para os planos de correção da E6a.
- `docs/planos/E-149_correcao.md`, cabeça: nota com a mesma regra.
- Proposta ao gestor: uma linha na secção "Forma de trabalhar" do `CLAUDE.md` ("Mutações só numa cópia fora do projeto, com caminhos absolutos; nunca na árvore real"), para estar presente em todas as sessões. O `CLAUDE.md` é do gestor.

### 1.4 Integridade de `app/correcao/gravacao.py` e `app/correcao/grelha.py` (verificações feitas pelo planeador)

Não há cópia byte a byte dos dois ficheiros tirada entre o fim dos lotes 2 e 3 e as 01:38. Procurei no scratchpad desta sessão e na pasta temporária do projeto: só há cópias de 30/11, de antes dos lotes, com 18195 e 11751 ou 11757 bytes. A comparação byte a byte é, por isso, impossível. O que dá confiança:

1. **O script só escreve duas coisas.** Ou escreve o texto mutado, que contém a marca da mutação, ou os bytes `original`, lidos imediatamente antes (l. 23 e 33). Hoje não há nenhuma das três marcas:
   - `if True else gerar(`;
   - a l. 154 de `grelha.py` trocada por `pass`;
   - `Decimal('0') if not tabela.agregadoras`.

   Os três textos originais estão presentes, cada um no seu sítio: `gravacao.py` l. 373; `grelha.py` l. 154 e l. 250–251. Logo, a última escrita do script em cada ficheiro foi `original`. A única forma de os ficheiros diferirem de antes seria outra escrita, que nada indica (ponto 3).
2. **Leitura anterior às 01:38, independente.** Ao escrever o `E-149_correcao.md`, antes de o criador começar, o planeador leu `gravacao.py` l. 300–409 e `grelha.py` l. 100–342. Voltou a ler agora `gravacao.py` l. 346–409 e `grelha.py` l. 138–341. O texto é o mesmo, com a mesma numeração de linhas. Estas zonas contêm os três sítios mutados e o código de que dependem (`_gravar`, `_problemas_do_espelho`, `recalcular`, `resolver_entradas`). A numeração igual mostra que não entrou nem saiu nenhuma linha antes delas.
3. **Datas de escrita:** depois das 01:10 só mudaram os quatro ficheiros de teste do plano E-149 e estes dois (1.1). Nenhum outro ficheiro de `app/` foi escrito.
4. **Comportamento (validador):** 1165 passados em 9 corridas na árvore real; G5, G12 e M12 apanhadas pelos testes sintéticos.

**Verificação adicional proposta ao validador** (só a que acrescenta alguma coisa):

- (a) Numa cópia nova do projeto no scratchpad, feita a partir dos ficheiros atuais e com caminhos absolutos (regra do PLANO §6), aplicar as três mutações do `E-149_correcao.md` (§1.4, §2.4, §3.4). Cada uma faz falhar o teste respetivo, e a cópia sem mutações dá os mesmos resultados que a árvore real. O validador já o fez quanto às mutações. Se o fez numa cópia, chega; se não, repete-o assim.
- (b) A partir de agora, no início de cada verificação, o validador guarda no seu scratchpad o SHA-256 de cada ficheiro de `app/`, `tests/` e `scripts/`, e no fim compara-os com o que o criador declarou ter mudado. Assim, uma escrita fora do plano passa a ver-se byte a byte. Esta referência fica a valer para as verificações seguintes.

O que fica por provar: que as linhas de `gravacao.py` 1–299 e `grelha.py` 1–99 são as de antes byte a byte. Pelo ponto 1, só seriam diferentes por uma escrita que não foi do script, e nada a indica.

**O "1 failed" que o criador viu uma vez:** uma explicação possível, não confirmada, é ter corrido um `pytest` na árvore real enquanto uma mutação estava escrita. Pelas datas, cada mutação esteve escrita uns segundos. As 9 corridas do validador não repetem a falha. Não há nada a corrigir no código por causa dela; se voltar a aparecer, regista-se com a saída completa.

### 1.5 Verificação

- O `docs/PLANO.md` §6 e a regra 14 do `docs/planos/F4a_plano.md` dizem o que está no 1.3.
- O validador faz a verificação (a) do 1.4, se ainda não a fez numa cópia, e passa a guardar a referência de SHA-256 da alínea (b).
- No próximo plano com mutações, o validador confirma que o script do criador, se o houver, usa caminhos absolutos para uma cópia, e que os ficheiros de `app/` não mudaram de data de escrita durante as mutações.

## 2. E-157 — o E-154 e o plano E-149 diziam que o teste 66 não conferia o ficheiro real

### 2.1 Confirmação

`tests/test_correcao_reais.py`, teste 66 (`test_ponta_a_ponta_com_um_dfc_real_de_2026`), hoje l. 510–511:

- l. 510: `assert _sha(copia) == sha_real and copia.stat().st_size == tamanho_real`;
- l. 511: `assert _sha(real) == sha_real and real.stat().st_size == tamanho_real`.

A l. 511 já existia antes da correção do E-149 (então l. 507).

### 2.2 Causa

Erro de leitura do planeador. Ao planear o E-149, o planeador leu o ficheiro de teste até à l. 506 (limite da leitura) e concluiu pela falta sem ler o fim da função. A regra que daqui se tira, e que o planeador passa a seguir: antes de afirmar que um teste não faz uma coisa, lê-se a função até ao fim.

### 2.3 Correção (feita pelo planeador)

- `docs/ERROS.md`, linha do E-154: "com a mesma falta no teste 63; …; o teste 66 já conferia o ficheiro real, ao contrário do que esta linha e o plano diziam: E-157".
- `docs/planos/E-149_correcao.md`:
  - cabeça: nota de correção;
  - §6.1: o teste 66 confere o arquivo, a cópia e o ficheiro real; conclusão "com o mesmo desvio no teste 63";
  - §6.2: causa sem o teste 66;
  - §6.3: "Teste 66: não muda";
  - §6.4: verificação;
  - §9: a tabela dos testes que mudam já não inclui o 66.
- `docs/planos/F4a_lotes2e3_plano.md`, teste 66 (secção 9): a frase diz que o teste já o fazia e que o texto só o põe por extenso.

### 2.4 Verificação

- As três passagens dizem que o teste 66 já conferia o ficheiro real.
- O `tests/test_correcao_reais.py` tem uma só asserção `_sha(real)` no teste 66 (l. 511); o criador não a duplicou.

## 3. Fins de linha: decisão

**Factos** (contagem do validador, 2026-12-01): nenhum `.py` está misturado. São 19 só com CRLF:

- 11 em `app/`, entre eles `correcao/gravacao.py` e `correcao/grelha.py`;
- 8 em `tests/`.

Os outros 38 `.py` e o `arrancar.py` estão só com LF. Segundo o criador, a causa da mistura do E-153 foi escrever com Python em modo texto no Windows.

**Decisão do planeador: aceitar a proposta do coordenador.**

1. **Não se uniformiza agora.** Cada ficheiro é uniforme e o Python lê os dois da mesma forma. Converter os 19 tocaria em 11 ficheiros de `app/` sem nenhum efeito no comportamento, e logo a seguir a uma dúvida de integridade (E-156) que a conversão tornaria mais difícil de seguir.
2. **Regra a partir de agora** (`docs/PLANO.md` §6, regra 2; `docs/planos/F4a_plano.md`, regra 14):
   - cada ficheiro mantém os fins de linha que tem;
   - ao escrever com Python, abre-se em modo binário ou com `newline=""`;
   - ficheiros novos em LF;
   - em cada ponto de entrega, nenhum ficheiro tocado fica misturado.
3. **Opção para o primeiro commit** (o primeiro commit espera pelas A-21 e A-22): uma regra de fim de linha no `.gitattributes` e `git add --renormalize .`.
   - A regra pode ser `*.py text eol=lf`, ou `* text=auto` com as linhas `-text` atuais depois dela: `dados/**`, `app/normas/**`, `tests/fixtures/**`. As exceções têm de ficar, porque os XSD e as tabelas copiam-se byte a byte.
   - O git do PC tem `core.autocrlf=true`, que já guarda LF ao fazer commit dos ficheiros de texto.
   - Decidem o gestor e a pessoa nesse momento; até lá, o `.gitattributes` não muda.

Não é matéria contabilística nem de leitura da norma, por isso não vai para o `DUVIDAS.md`.

## 4. Para o gestor

- E-156 e E-157 em `docs/ERROS.md`, "em correção". Os E-149 a E-155 ficam com o estado que o gestor lhes der, depois da reverificação (o validador deu-os por corrigidos).
- Proposta: uma linha sobre mutações na secção "Forma de trabalhar" do `CLAUDE.md` (1.3), e, nas "Armadilhas" ou na "Forma de trabalhar", a regra dos fins de linha (3, ponto 2).
- Nenhum ficheiro de `app/`, `tests/` ou `scripts/` muda por este plano.
