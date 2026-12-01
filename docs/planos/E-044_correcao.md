# E-044 — Plano de correção: P-18 na Fase 1, P-20/P-28 em janeiro e nome em `validados`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (documentos, V-9). Gravidade indicada: menor.
> Executa: **planeador** (`docs/PLANO.md`, `docs/DUVIDAS.md`; aplicado nesta data). Verifica: validador.

## 1. Confirmação

**Confirmado**, nos três pontos:

- (a) `PLANO.md`, Fase 1, "Respostas da pessoa": P-01, P-02, P-03, P-27, sem a P-18, que a T1.5 cita (`dia_prazo` 20 no NT2017).
- (b) `DUVIDAS.md`, nota da P-18: só a P-20 para janeiro; o `PLANO.md` 5.1 dizia P-20 e P-28.
- (c) `PLANO.md` T5.7: "Copia para `validados\<nome da versão>`" pode ler-se como um nome com a versão, contra o `CLAUDE.md` ("O nome do ficheiro é sempre o oficial: as versões distinguem-se na base de dados e no arquivo, nunca por sufixos") e a D-55.

## 2. Causa

(a) e (b): a resposta à P-18 foi propagada às Fases 5 e 6 e à 5.1, mas não à linha da Fase 1 nem à nota do `DUVIDAS.md` com a mesma precisão (mesma classe do E-042). (c): redação ambígua; a intenção era o nome com que a versão foi recebida (`Versao.nome`, T1.3), que é o oficial.

Outros sítios para (c): Grep `nome da versão` e `<nome` em `docs/PLANO.md`: o arquivo usa `<nome tal como chegou>` (F1-D3, sem ambiguidade); nenhum outro.

## 3. Correção (aplicada)

- (a) `PLANO.md`, Fase 1, "Respostas da pessoa": acrescenta "P-18 (D-09: `dia_prazo` 20 no perfil NT2017, T1.5; E-044)".
- (b) `DUVIDAS.md`, nota da P-18: alinhada com o `PLANO.md` 5.1 depois do E-043 (P-04 em dezembro; P-28 antes de E3; P-20 em janeiro, só com (b)).
- (c) `PLANO.md` T5.7: "`validados\<nome oficial>` (o nome com que a versão foi recebida, `Versao.nome`, sem sufixo nem marca de versão …)".

## 4. Verificação

1. A linha "Respostas da pessoa" da Fase 1 tem a P-18.
2. A nota da P-18 e o ponto 2 da 5.1 dizem o mesmo sobre P-20 e P-28.
3. Grep `nome da versão` em `docs/PLANO.md`: 0.
