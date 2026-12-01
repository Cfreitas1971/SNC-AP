# Plano de correção — E-138 (falta o ponto final antes de "Porquê:" em F4a-T1 a F4a-T12)

Erro registado em `docs/ERROS.md` (E-138, validador, reverificação de E-135 a E-137, N1). Gravidade: menor. Aplica o criador; o planeador não edita o `docs/DECISOES.md`.

## 1. Confirmação

Confirmado em 2026-11-30 sobre o `docs/DECISOES.md` atual (171 linhas, contadas com `(Get-Content -Encoding utf8 docs\DECISOES.md).Count`; E-140). A expressão `[^.\s:|(]\s+Porquê:` dá exatamente 12 coincidências, nas linhas 130 a 141 (F4a-T1 a F4a-T12), uma por linha. A linha 142 (F4a-T13) já tem "teste 38. Porquê:" (E-137).

## 2. Causa

No `docs/planos/F4a_plano.md`, secção 4.2 (l. 104 e seguintes), cada decisão F4a-T tem duas colunas, "Decisão" e "Porquê". No `DECISOES.md`, a tabela da Fase 4 tem as colunas "Decisão" e "Estado"; ao copiar, as duas colunas do plano juntaram-se numa só célula com " Porquê: " no meio, sem pôr o ponto final no fim do texto da decisão (no plano a célula acabava sem ponto, o que é normal numa célula sozinha). A mesma operação foi feita nas 13 linhas; o E-137 corrigiu só a F4a-T13 porque a observação do `docs/planos/E-135_correcao.md`, secção 3, olhou só para essa linha e não procurou a causa nas outras (falha do planeador).

O `F4a_plano.md` não tem erro (as colunas estão separadas) e não muda.

## 3. Correção (criador): 12 linhas, só pontuação

Em cada linha, acrescentar um ponto final imediatamente antes do espaço que precede "Porquê:". Nada mais muda: nem o resto do texto, nem o fim da célula (as justificações continuam sem ponto final antes do `|`, como a F4a-T13 depois do E-137), nem a coluna "Estado". Cada troço "antes" ocorre uma só vez no ficheiro.

| Linha | Decisão | Antes | Depois |
|---|---|---|---|
| 130 | F4a-T1 | `ao carregar (secção 5.3) Porquê:` | `ao carregar (secção 5.3). Porquê:` |
| 131 | F4a-T2 | ``(aviso `beforeunload`) Porquê:`` | ``(aviso `beforeunload`). Porquê:`` |
| 132 | F4a-T3 | `filtrado pelas listas do perfil Porquê:` | `filtrado pelas listas do perfil. Porquê:` |
| 133 | F4a-T4 (corrigida pelo E-129) | `e nada se grava Porquê:` | `e nada se grava. Porquê:` |
| 134 | F4a-T5 | `não XML gerado Porquê:` | `não XML gerado. Porquê:` |
| 135 | F4a-T6 | `cabe nos 10 carateres Porquê:` | `cabe nos 10 carateres. Porquê:` |
| 136 | F4a-T7 | `formulário para o tipo Porquê:` | `formulário para o tipo. Porquê:` |
| 137 | F4a-T8 | `com ponto e 2 casas Porquê:` | `com ponto e 2 casas. Porquê:` |
| 138 | F4a-T9 | `e não insere linhas Porquê:` | `e não insere linhas. Porquê:` |
| 139 | F4a-T10 | ``fica com o tipo `revertido` Porquê:`` | ``fica com o tipo `revertido`. Porquê:`` |
| 140 | F4a-T11 | ``Sem `python-multipart` Porquê:`` | ``Sem `python-multipart`. Porquê:`` |
| 141 | F4a-T12 | `(não há elemento no XML) Porquê:` | `(não há elemento no XML). Porquê:` |

Total: 12 linhas mudam, cada uma com um carácter a mais (`.`).

## 4. Procura da mesma falha no resto do `DECISOES.md`

Feita pelo planeador em 2026-11-30, em todas as secções (DT, F1-D, as I- dos lotes A e B da Fase 1, F2-T, I-26 a I-54, F4a-T, I-55 a I-73):

- A expressão `(?i)porqu[eê]` dá 26 coincidências. Fora das linhas 130 a 142, só aparece como título de coluna (`| Porquê |`, l. 32, 47, 83, 98, 114, 146, 160) ou como a palavra "porque" a meio de uma frase (l. 21, 57, 142, 167, 171). Nenhuma outra secção (incluindo F2-T e I-) junta duas colunas numa célula com "Porquê:"; as F2-T e as I- têm o porquê na sua própria coluna.
- Procurou-se também a mesma falha com outros marcadores de texto juntado (`Corrigida`, `Substituída`, `Confirmada`, `Desfeita`, `Resolvida`, `PRESSUPOSTO`, `Assumida` precedidos de algo que não seja ponto): 2 coincidências (l. 103, "ficam por registo, PRESSUPOSTO da P-47"; l. 105, "É o PRESSUPOSTO da P-45"), ambas a meio de uma frase e corretas. Nada a mudar.

Conclusão: as 12 linhas da secção 3 são as únicas com esta falha.

## 5. Verificação (validador)

Sobre o `docs/DECISOES.md` depois da correção:

1. A expressão do E-138, `[^.\s:|(]\s+Porquê:`, dá 0 coincidências. A forma mais estrita, `[^.]\s+Porquê:`, também dá 0 (antes da correção dá as mesmas 12).
2. `\. Porquê:` dá 13 coincidências, uma em cada linha de 130 a 142; `Porquê:` dá 13 no total (nenhuma "Porquê:" desapareceu nem se duplicou).
3. Cada troço da coluna "Antes" da secção 3 dá 0 coincidências (procura literal) e cada troço da coluna "Depois" dá 1.
4. O ficheiro continua com 171 linhas (`(Get-Content -Encoding utf8 docs\DECISOES.md).Count`) e as linhas fora de 130 a 141 não mudaram; nas 12 linhas, a única diferença é o ponto acrescentado (nenhuma outra palavra, nem o "Estado" `assumida, à espera de aprovação`, muda).

Não há testes de código a correr: só muda documentação.

## 6. Plano anterior

A observação da secção 3 do `docs/planos/E-135_correcao.md` (que deu o E-137) passa a remeter para este plano.
