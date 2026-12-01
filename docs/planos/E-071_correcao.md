# E-071 — Plano de correção: `F1_plano.md` §4 sem o `erro.html`

> Planeador, 2026-11-29. Erro registado em `docs/ERROS.md` pelo validador (reverificação final, N-4). Gravidade indicada: menor.
> Executa: **planeador** (`docs/planos/F1_plano.md`; aplicado nesta data). Verifica: validador (secção 5).
> Nenhum código muda.

## 1. Confirmação

**Confirmado.** `docs/planos/F1_plano.md` §4, l. 99: `templates\ (base, lista, relatorio)`. No disco, `app\web\templates\` tem `base.html`, `erro.html`, `lista.html` e `relatorio.html`; o `erro.html` foi criado pelo E-049 (`docs/planos/E-049_correcao.md`, passo 1; `docs/DECISOES.md` I-24).

## 2. Causa

O plano E-049 trazia o passo para a T1.9 do `F1_plano.md` (as respostas de erro em português, l. 513) e não para a §4 nem para a lista "Templates" da T1.9: a nova página entrou na descrição da rota e não nos dois sítios que enumeram os ficheiros.

**Outro sítio com a mesma causa:** `F1_plano.md` T1.9, parágrafo "Templates" (l. 521): `base.html`, `lista.html`, `relatorio.html`, sem o `erro.html`. Corrigido também. No `docs/PLANO.md` a T1.9 não enumera os templates: nada a mudar.

## 3. Conferência da §4 inteira contra o disco (Get-ChildItem, só leitura, 2026-11-29)

| Linha da §4 | No disco | Resultado |
|---|---|---|
| Raiz: `.gitignore`, `.gitattributes`, `requirements.txt`, `pytest.ini`, `arrancar.py` | Os cinco | Confere |
| `app\__init__.py`; `core\` (4 ficheiros) | Iguais | Confere |
| `normas\` `__init__.py`, `perfis.py`, `CORRECOES.md` | Iguais | Confere |
| `nt2017\` e `nt2026\`: `xsd_trabalho\` (17), `tabelas\` (22) | 17, 22, 17, 22 | Confere |
| `rececao\` (3), `validacao\` (5) | Iguais | Confere |
| `web\` `__init__.py`, `main.py`, `templates\ (base, lista, relatorio)`, `static\ (style.css, fonts\, img\)` | Templates: 4, com `erro.html`; `fonts\` com `fontes.css` e 4 `woff2`; `img\edia.jpg` | **Corrige-se** o templates; o resto confere |
| `scripts\` (2) | Iguais | Confere |
| `tests\` `conftest.py`, `test_*.py`, `fixtures\sinteticos\*.xml` | `conftest.py`, 9 `test_*.py`, 3 sintéticos | Confere |
| `tests\fixtures_reais\` (fora do git): `2026_plana\` e `2026_plana_manifesto.tsv` | Iguais | Confere |
| `docs\DECISOES.md (novo)` | Existe | Confere |
| `entrada\`, `validados\`, `arquivo\` "criadas quando a aplicação as usar" | Não existem na raiz | Confere |
| Não listado | `.venv\` (criado na T1.1; fora do git) | **Acrescenta-se** à árvore |
| Não listado | `CLAUDE.md`, `MEGA_PROMPT.md`, `.claude\`, `dados\` e o resto de `docs\`, que já existiam | **Nota** a seguir à árvore (com A-21 e A-22) |
| Não listado | `__pycache__\` (também na raiz) e `.pytest_cache\` | **Nota**: gerados, no `.gitignore` |

## 4. Correção (aplicada pelo planeador)

`docs/planos/F1_plano.md`:

- §4, l. 99 (l. 100 depois da linha do A-22 no 3.1, E-070): `templates\ (base, lista, relatorio, erro)`.
- §4: linha nova `├─ .venv\  (T1.1; fora do git)` antes da das pastas de trabalho; a seguir à árvore, "Nota (2026-11-29; E-071)" com o que já existia antes da fase e os ficheiros gerados.
- T1.9, "Templates" (l. 521, agora l. 525): "`base.html`, `lista.html`, `relatorio.html` e, desde o E-049, `erro.html`, a página das respostas de erro".
- Cabeça (l. 5): E-071.

## 5. Verificação (validador)

1. Grep `templates\\ \(base, lista, relatorio, erro\)` em `docs/planos/F1_plano.md`: 1. Grep `\(base, lista, relatorio\)`: 0.
2. Grep `erro\.html` em `docs/planos/F1_plano.md`: 2 linhas, a cabeça (l. 5, nota das correções) e a T1.9, "Templates".
3. `Get-ChildItem app\web\templates` dá os mesmos quatro nomes que a §4.
4. Repetir a tabela da secção 3: cada linha da §4 confere com o disco, e o que não está na árvore está na nota do E-071.
