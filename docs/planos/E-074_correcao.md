# E-074 — Plano de correção: o teste T1.4 (i) compara mais do que o gerador escreve

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo criador (Fase 2, lote 1, condição S2).
> Executa: `criador` (testes). As alterações de documento já foram aplicadas pelo planeador: `docs/planos/F2_plano.md` (cabeçalho, 5.1, 5.9, 6.3, 6.8, 12) e uma nota em `docs/planos/F1_plano.md` T1.4 (i). Verifica: `validador`.

## 1. Confirmação

**Confirmado.** Executado pelo planeador em 2026-11-29 (`pytest -p no:cacheprovider`, só leitura do projeto):

```
tests\test_xsd_trabalho.py:199: AssertionError
  Omitting 79 identical items
  Right contains 1 more item:
  {'nt2017\\regras.yaml': '57bb3a4c…'}
1 failed
```

Os 79 ficheiros idênticos são os 34 XSD de trabalho, as 44 tabelas e o `CORRECOES.md`. O único ficheiro a mais é o catálogo.

## 2. Causa

1. **O filtro do teste é mais largo do que o contrato do gerador.** `tests/test_xsd_trabalho.py` l. 195–198 compara com a saída do gerador todos os ficheiros de `app/normas/` cujo caminho começa por `nt2017` ou `nt2026`, mais o `CORRECOES.md`. Ou seja, trata a pasta inteira de cada perfil como saída do gerador. Mas o gerador só escreve `<perfil>/xsd_trabalho/`, `<perfil>/tabelas/` e `CORRECOES.md`:
   - `docs/planos/F1_plano.md` T1.4, "Interface": "só no fim substitui `xsd_trabalho/` e `tabelas/` de cada perfil; não toca em mais nada de `app/normas/`";
   - `scripts/gerar_xsd_trabalho.py`, l. 6 (docstring) e l. 369–378, onde o `rmtree` e o `os.replace` são feitos só nessas duas subpastas e no `CORRECOES.md`.

   Na Fase 1 a pasta do perfil não tinha mais nada, por isso a diferença não se via.
2. **O catálogo está, por especificação, na pasta do perfil:** PLANO T2.2 (`app/normas/nt2026/regras.yaml`) e T2.3 (`app/normas/nt2017/regras.yaml`); MEGA_PROMPT §7.2 ("`normas/` perfis NT2017 e NT2026: XSD de trabalho, tabelas fonte, catálogo de regras") e §7.3; `F2_plano.md` 5.1, 5.2 e 5.9. O código segue o mesmo: `app/normas/perfis.py` l. 53 (`catalogo`: nome do catálogo em `pasta`) e `app/normas/catalogo.py` l. 245 (`perfil.pasta / perfil.catalogo`).
3. **Erro do plano.** O `F2_plano.md` 6.8, que lista os testes da Fase 1 que mudam, não listava este. O planeador não viu que o filtro da T1.4 (i) abrangia a pasta inteira do perfil. A redação da T1.4 (i) no `F1_plano.md` ("iguais às que estão em `app/normas/`") também era ambígua.

**A mesma causa noutros sítios.** O E4 ia dar com a mesma falha ao criar `app/normas/nt2026/regras.yaml`. Procurei em `tests/` outros testes que percorrem `app/normas/`. O `tests/test_perfis.py` l. 84–85 exclui a pasta `normas`. O teste (c) de `tests/test_xsd_trabalho.py` lista só `perfil.pasta_xsd`. Mais nenhum é afetado.

## 3. Escolha: (a), limitar a comparação ao que o gerador escreve e aceitar fora disso só o catálogo do perfil

**O que o teste da T1.4 (i) protege** (`F1_plano.md` T1.4 (i): "as cópias guardadas são as que o script gera"; CLAUDE.md: "Nunca editar os originais nem as cópias à mão"):

1. A geração é determinística.
2. Nenhuma cópia de trabalho (XSD ou tabela) nem o `CORRECOES.md` foi alterado à mão.
3. Não falta nenhuma cópia.
4. Não há cópias a mais nas pastas geradas, por exemplo um XSD corrigido à mão deixado em `xsd_trabalho/`.
5. Como efeito do filtro largo: não há nenhum ficheiro inesperado na pasta do perfil.

**A opção (a) com a lista do que se aceita mantém as cinco proteções:**

- 1 a 4 continuam a ser verificadas, porque a comparação cobre exatamente as pastas que o gerador escreve.
- O teste passa também a provar que o gerador não escreve fora delas (`_gerados(a) == a`).
- A proteção 5 mantém-se com uma afirmação explícita: fora das pastas geradas, a pasta de cada perfil só pode ter `perfil.catalogo`.

Dois testes novos provam que os filtros apanham o que o teste antigo apanhava (alteração, ficheiro a mais dentro e fora das pastas geradas) e que o gerador não apaga o catálogo. Este último é um risco novo, porque o catálogo é mantido à mão e revisto pela pessoa.

**Porque não a (b), tirar o catálogo de `nt2017/`:**

- Contradiz o PLANO T2.2 e T2.3 e o MEGA_PROMPT §7.2 e §7.3, em que o perfil junta XSD, tabelas e catálogo. Obrigaria a uma correção ao PLANO e a um segundo conceito de pasta no `Perfil`.
- Não corrige a causa: o filtro continuaria mais largo do que o contrato do gerador e voltaria a falhar com qualquer outro dado do perfil.
- A única vantagem é não tocar num teste da Fase 1, e consegue-a mudando os dados de sítio para caberem num filtro que está errado.

**Efeito na E4.** Com a (a), o E4 cria `nt2026/regras.yaml`, preenche `perfil.catalogo = "regras.yaml"` no NT2026, e o teste passa sem alterações. Se o ficheiro for criado sem preencher o campo, o teste falha, e é esse o comportamento pretendido. Com a (b), o E4 teria de repetir a exceção.

## 4. Alterações

### 4.1 Documentos (aplicadas pelo planeador)

- `docs/planos/F2_plano.md`:
  - cabeçalho: referência a este plano;
  - 5.1: `tests\test_xsd_trabalho.py` na lista de ficheiros, mais o parágrafo "O catálogo na pasta do perfil";
  - 5.9: nota sobre o E4;
  - 6.3: `tests\test_xsd_trabalho.py` na verificação;
  - 6.8: três linhas novas na tabela (o teste (i), os dois testes novos e, por causa do E-075, o `test_nomenclatura.py`) e o pormenor do código dos testes;
  - 12: ponto 5b.
- `docs/planos/F1_plano.md` T1.4 (i): nota que fixa o sentido de "as que estão em `app/normas/`".
- Sem alterações ao `docs/PLANO.md`: a T1.4 (i) do PLANO diz só "duas execuções dão ficheiros iguais byte a byte", o que continua certo. Sem alterações ao `docs/DUVIDAS.md`: não há dúvida de interpretação.

### 4.2 Testes (criador)

Em `tests/test_xsd_trabalho.py`, exatamente como no `F2_plano.md` 6.8, "Pormenor do E-074":

1. Acrescentar os auxiliares `_PASTAS_GERADAS`, `_gerados(normas)` e `_fora_dos_gerados(normas, perfil)`.
2. Reescrever `test_i_geracao_deterministica_e_igual_ao_guardado` com quatro afirmações:
   - `a == b`;
   - `_gerados(<tmp>/a/normas) == a`;
   - `_gerados(NORMAS) == a`;
   - por perfil, `_fora_dos_gerados(NORMAS, perfil) == ({perfil.catalogo} if perfil.catalogo else set())`.
3. Acrescentar `test_i_comparacao_deteta_alteracoes_e_ficheiros_a_mais(tmp_path)` e `test_i_gerar_nao_toca_no_catalogo(tmp_path)`. Os bytes do catálogo de ensaio são sintéticos (`b"regras: []\n"`), sem valores reais.

Nenhum outro teste muda. Os testes novos escrevem só em `tmp_path`.

### 4.3 Código

**Nenhum.** O `scripts/gerar_xsd_trabalho.py` não muda. SHA-256 em 2026-11-29: `09a6d5b6e0c53f83e6e670cc146cb73791cf7f7db7bc620c54f0e9d92f540946`. O `app/normas/nt2017/regras.yaml` fica onde está.

## 5. Verificação (validador)

Na raiz do projeto:

```powershell
& .\.venv\Scripts\python.exe -m pytest tests\test_xsd_trabalho.py -v     # todos passam, incluindo os 2 novos
& .\.venv\Scripts\python.exe -m pytest                                   # suite completa: 0 falhas
(Get-FileHash scripts\gerar_xsd_trabalho.py -Algorithm SHA256).Hash.ToLower()   # = 09a6d5b6…540946 (secção 4.3)
```

Leitura do código do teste:

1. `_gerados` filtra exatamente `<perfil>/xsd_trabalho/**`, `<perfil>/tabelas/**` e `CORRECOES.md`. Os perfis vêm de `PERFIS` e não estão escritos à mão.
2. O teste (i) tem as quatro afirmações da 4.2 e continua a comparar hashes SHA-256 byte a byte.
3. A afirmação sobre o que fica fora das pastas geradas usa `perfil.catalogo`: no NT2017 aceita só `regras.yaml`; no NT2026 não aceita nenhum ficheiro.
4. O teste negativo faz os três passos (a), (b) e (c) e falharia se `_gerados` ignorasse uma alteração ou um ficheiro a mais. Prova opcional: trocar temporariamente, numa cópia do teste fora do projeto, `_PASTAS_GERADAS` por `("xsd_trabalho",)` e ver o passo (a) falhar.
