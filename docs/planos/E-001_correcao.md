# E-001 — Plano de correção: EC, DPPI e relatórios na pasta real

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` (Fase 0, detetado na leitura L6).

## 1. Confirmação

**Confirmado.**

- MEGA_PROMPT §4.7: "A pasta de 2026 não tem ficheiros EC nem DPPI"; §4.3: EC e DPPI "Sem amostra real".
- L6 2.1.1 (inventário, verificado com SHA-256): `08 agosto\5034501892026008MEC.xml` (modificado 2026-11-28 20:28), `08 agosto\5034501892026008MDPPI.xml` (20:29), e os de `09 setembro` e `10 outubro` (20:27 a 20:29). L6 2.3, linha 4.7-h: "Tem 3 EC e 3 DPPI (008, 009, 010) […] e 3 relatórios de EC". L6 2.7.2: 43 relatórios em `Report\`, modificados em 2026-11-28 entre as 20:18 e as 20:21.
- Síntese (só leitura): `Glob '**/*M{EC,DPPI}.xml'` na pasta do OneDrive devolve 6 ficheiros (EC e DPPI de 008, 009 e 010); `Glob 'Report/*'` devolve 43 ficheiros.

## 2. Causa

O §4.7 e o §4.3 descrevem a pasta tal como estava antes de a equipa lá copiar os EC, os DPPI e os relatórios (cópias de 2026-11-28 ao fim da tarde; o MEGA_PROMPT é a "Versão de 28/11/2026"). O facto era verdadeiro quando foi escrito e ficou desatualizado no mesmo dia. A causa de fundo é registar factos sobre uma pasta que muda (a do OneDrive) sem a data da observação nem as contagens que permitiriam reconferir.

## 3. Outros sítios afetados pela mesma causa

| Onde | Texto | Efeito |
|---|---|---|
| MEGA_PROMPT §4.3 | EC e DPPI: "Sem amostra real" | Falso: há amostra; o EC já tem a estrutura de 2026, com valores negativos; o DPPI tem os quatro `Nivel…` |
| MEGA_PROMPT §8.6 | Simulador "a partir dos relatórios reais que a equipa fornecer" | Os 43 relatórios já foram fornecidos |
| MEGA_PROMPT §11, perguntas 6 e 11 | "onde estão os ficheiros reais?"; "quando estarão na pasta?" | Respondidas em parte |
| MEGA_PROMPT §9, Fase 1 | "todos os XML reais de 2026 passam no perfil NT2017" | O conjunto passou a incluir EC e DPPI, que o §4.1 nunca validou |
| CLAUDE.md, "Armadilhas" | Lista o que há na pasta real sem EC, DPPI nem relatórios | Desatualizado |
| PLANO e DUVIDAS | — | Já escritos com o facto corrigido |

## 4. Correção

**No `PLANO.md` (feito pelo planeador):**

- 2.3, linhas EC e DPPI: "Há amostra", com as características (CORRIGE, E-001).
- 2.7: linha "A pasta não tem EC nem DPPI" marcada CORRIGE.
- 3.1: texto atual, facto corrigido, evidência e proposta para o MEGA_PROMPT.
- Fase 1: leitura do critério inclui os 3 EC e 3 DPPI; T1.6 e T1.8 contam 99 reportes e 47 ignorados numa cópia plana (a cópia em `tests/fixtures_reais/` fixa o conjunto, independentemente de a pasta mudar).
- Fase 5, T5.3: o simulador usa os 37 relatórios distintos.
- `DUVIDAS.md`: D-35, D-36, D-37; P-12 e P-21 substituem as perguntas 6 e 11 do §11.

**No `CLAUDE.md` (criador):** aplicar `docs/planos/F0_revisao_CLAUDE.md`, passos 2 (relatórios na subpasta `Report\`), 5 (exceções do EC e do DPPI no XSD de 2026) e 8 (o que mais está na pasta real).

**No MEGA_PROMPT (proposta à pessoa; nenhum agente o altera):** os textos de `docs/PLANO.md`, secção 3.1, para o §4.7, as linhas EC e DPPI do §4.3, e as perguntas 6 e 11 do §11 (substituídas por P-12 e P-21).

## 5. Verificação (validador)

1. Na pasta do OneDrive, só leitura: `Glob '**/*M{EC,DPPI}.xml'` devolve 6 ficheiros; `Glob 'Report/*'` devolve 43.
2. `docs/PLANO.md`: a secção 3.1 contém "3 EC e 3 DPPI" e "43 relatórios"; na tabela 2.3, as linhas EC e DPPI estão marcadas "CORRIGE "Sem amostra real" (E-001)"; a linha 4.7 correspondente em 2.7 está marcada CORRIGE.
3. `docs/DUVIDAS.md`: existem P-12 e P-21, e o "Mapa das 11 perguntas" marca a 6 como "muda" e a 11 como "cai na forma original".
4. Depois de o criador aplicar os passos 2, 5 e 8 do F0: `Select-String -Path C:\Dev\EDIA\SNC-AP_Report\CLAUDE.md -SimpleMatch -Pattern 'A pasta tem 3 EC e 3 DPPI'` devolve 1 linha; `… -Pattern '(e, na subpasta'` devolve 1 linha; `… -Pattern 'Exceções (Fase 0): o DPPI real'` devolve 1 linha.
5. O `MEGA_PROMPT.md` não foi alterado por nenhum agente (a alteração é da pessoa).
