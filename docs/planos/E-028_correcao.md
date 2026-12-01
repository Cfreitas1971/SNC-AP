# E-028 — Plano de correção: fins de linha dos XSD na L5 2.1

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo criador (lote A, T1.4). Gravidade indicada: menor.
> Executa: ninguém na L5 (ver secção 1); a correção do `docs/DECISOES.md` é do **criador**, quando o gestor a encaminhar. Verifica: validador.

## 1. Confirmação

**Não confirmado.** A L5 2.1 (`docs/leituras/L5_xsd_tabelas_fonte.md`, l. 50: "todos declaram `encoding="utf-8"`, fins de linha CRLF") está certa. Os dois `TiposDadosS3CP` originais têm CRLF em todas as linhas.

Verificação do planeador em 2026-11-29, só de leitura (PowerShell, `[System.IO.File]::ReadAllBytes` sobre os originais em `dados\`; contagem dos bytes `0A` e dos pares `0D 0A`):

| Ficheiro | Bytes | `LF` | `CRLF` | Primeiros 16 hex do SHA-256 | L5 2.1 |
|---|---|---|---|---|---|
| `dados\NT2017\NT2017n1_01_TiposDadosS3CP.xsd` | 10 339 | 305 | 305 | `a731bd071613035d` | igual |
| `dados\NT2026\NT2026n1_01_TiposDadosS3CP.XSD` | 10 365 | 303 | 303 | `095dcc9ef97cbf1b` | igual |

- Os 34 XSD originais têm o mesmo número de `LF` e de `CRLF`: nenhum `LF` solto. Os 32 com BOM e os 2 sem BOM (os dois EC) coincidem com a L5 2.1.
- O início dos dois ficheiros, em hexadecimal, é `EF BB BF 3C 3F 78 6D 6C … 3F 3E 0D 0A 3C 78 73 3A 73 63 68 65 6D 61`: BOM, declaração XML, `CRLF`, `<xs:schema`.
- O SHA-256 dos dois coincide com a impressão digital da L5 2.1: os ficheiros não mudaram desde a leitura da Fase 0.
- As cópias de trabalho geradas no lote A (`app\normas\nt2017\xsd_trabalho\NT2017n1_01_TiposDadosS3CP.xsd`, 306 `LF` e 306 `CRLF`; `app\normas\nt2026\xsd_trabalho\NT2026n1_01_TiposDadosS3CP.XSD`, 312 e 312) também estão em CRLF. O gerador encontrou `\r\n` nestes dois ficheiros e usou-o no comentário de origem e no bloco da P5 (`scripts/gerar_xsd_trabalho.py`, l. 161 e 253).

## 2. Causa

O erro não está na L5. Está na descrição do E-028 e na decisão I-02 do `docs/DECISOES.md` (l. 35), escrita pelo criador: "os dois `TiposDadosS3CP` têm só `\n` [...] (verificado nos originais)". Os bytes dos originais e das cópias mostram o contrário.

O planeador não sabe como o criador fez essa verificação. Uma hipótese, que não foi confirmada: o ficheiro foi lido em modo de texto, que converte `\r\n` em `\n`, ou com uma ferramenta que normaliza os fins de linha ao mostrar o ficheiro.

Efeito no código: **nenhum.** O gerador deteta o fim de linha de cada ficheiro e o teste `test_i_copias_de_trabalho_mantem_bom_e_fim_de_linha` (`tests/test_xsd_trabalho.py`, l. 189–197) compara cada cópia com o seu original, sem lista de exceções. Nem o código nem o teste dependem da afirmação errada.

Outros sítios com a mesma causa (Grep `CRLF|fins de linha|fim de linha` em `docs/`):

| Onde | Texto | Ação |
|---|---|---|
| `docs/leituras/L5_xsd_tabelas_fonte.md` l. 50 | "fins de linha CRLF" | Nenhuma: está certo |
| `docs/planos/F1_plano.md` l. 318 (T1.4, passo 3) | "manter os fins de linha do original (CRLF, L5 2.1)" | Nenhuma: está certo |
| `docs/DECISOES.md` l. 35 (I-02) | "os dois `TiposDadosS3CP` têm só `\n`, os outros XSD têm `\r\n`"; "mas os dois `TiposDadosS3CP` são LF (verificado nos originais)" | Passo 1 (criador) |
| `docs/ERROS.md` l. 40 (E-028) | "os dois `TiposDadosS3CP` (2017 e 2026) têm LF" | Passo 2 (gestor) |

## 3. Passos

**Passo 1 (criador, `docs/DECISOES.md`, I-02).** O texto atual tem de aparecer exatamente uma vez; se não aparecer, o criador para. Substituir a linha da I-02:

- atual: `| I-02 | O gerador deteta o fim de linha de cada original pela presença de `\r\n`: os dois `TiposDadosS3CP` têm só `\n`, os outros XSD têm `\r\n`. O comentário de origem e o bloco P5 usam o fim de linha do próprio ficheiro. | O plano diz "manter os fins de linha do original"; a L5 2.1 dá CRLF para todos, mas os dois `TiposDadosS3CP` são LF (verificado nos originais). |`
- novo: `| I-02 | O gerador deteta o fim de linha de cada original pela presença de `\r\n`; o comentário de origem e o bloco P5 usam o fim de linha do próprio ficheiro. Os 34 originais têm CRLF, como diz a L5 2.1 (reverificado pelo planeador em 2026-11-29, E-028), e todas as cópias ficam em CRLF. A deteção fica, para o gerador não depender desse facto. | O plano diz "manter os fins de linha do original" (T1.4, passo 3). |`

**Passo 2 (gestor, `docs/ERROS.md`).** O gestor decide o estado do E-028. Os estados do cabeçalho do `ERROS.md` não têm "não confirmado"; o precedente é o E-014 ("fechado — …").

**Na L5 não há nada a mudar.**

## 4. Verificação (validador)

1. Repetir a contagem nos 34 originais de `dados\NT2017` e `dados\NT2026`, só de leitura. Esperado: em cada ficheiro, o número de `LF` é igual ao de `CRLF`.
2. Nas 34 cópias de `app\normas\*\xsd_trabalho\`, o mesmo resultado. Depois do passo 1, o `docs/DECISOES.md` (I-02) já não diz que algum XSD tem só `\n`.
3. `Grep 'só `\\n`|são LF'` em `docs/DECISOES.md`: 0 ocorrências.
4. `docs/leituras/L5_xsd_tabelas_fonte.md` não foi alterado.
