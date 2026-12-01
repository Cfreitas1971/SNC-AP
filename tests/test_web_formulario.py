"""F4a, lote 1b (7.7): a interface do formulário DTAS (rotas, página, recálculo, gravação, ligação no relatório).

Só `TestClient` sobre `criar_app` com configuração temporária; o JavaScript não é executado aqui (o caminho sem
JavaScript é o que se testa; o `formulario.js` só envia e escreve). Valores inventados, escritos à mão.
"""
from __future__ import annotations

import html
import re
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

import construtores as construtor
from app.core.modelos import Alteracao, Auditoria, Ficheiro, Versao
from app.normas.perfis import PERFIS
from app.normas.tabelas import tabela_rubricas
from app.web.main import criar_app
from conftest import RAIZ, config_temporaria, impressoes

NOME = construtor.nome_do_ficheiro("DTAS")
A_111 = "v:DTAS111:A"
JUSTIFICACAO = "Valor corrigido conforme a conciliação com a contabilidade."
COLUNAS_EDITAVEIS = ("A", "B", "1", "2", "3", "4", "D")

# as 29 linhas pela ordem do layout (PLANO 5.2): (tipo da linha, código mostrado)
LINHAS = [
    ("macro", "DTAS1"), ("agregadora", "DTAS11"), ("rubrica", "DTAS111"), ("rubrica", "DTAS112"),
    ("titulo", ""), ("agregadora", "DTAS12"), ("rubrica", "DTAS121"), ("rubrica", "DTAS122"),
    ("agregadora", "DTAS13"), ("rubrica", "DTAS131"), ("rubrica", "DTAS132"), ("rubrica", "DTAS133"),
    ("agregadora_rubrica", "DTAS14 · DTAS141"), ("agregadora_rubrica", "DTAS15 · DTAS151"),
    ("agregadora_rubrica", "DTAS16 · DTAS161"), ("agregadora", "DTAS17"), ("rubrica", "DTAS171"),
    ("rubrica", "DTAS172"), ("agregadora_rubrica", "DTAS18 · DTAS181"), ("agregadora_rubrica", "DTAS19 · DTAS191"),
    ("macro", "DTAS2"), ("agregadora_rubrica", "DTAS21 · DTAS211"), ("agregadora", "DTAS22"),
    ("rubrica", "DTAS221"), ("rubrica", "DTAS222"), ("agregadora_rubrica", "DTAS23 · DTAS231"),
    ("agregadora_rubrica", "DTAS24 · DTAS241"), ("agregadora_rubrica", "DTAS25 · DTAS251"), ("soma", ""),
]
RUBRICAS = [
    "DTAS111", "DTAS112", "DTAS121", "DTAS122", "DTAS131", "DTAS132", "DTAS133", "DTAS141", "DTAS151", "DTAS161",
    "DTAS171", "DTAS172", "DTAS181", "DTAS191", "DTAS211", "DTAS221", "DTAS222", "DTAS231", "DTAS241", "DTAS251",
]


class Ambiente:
    def __init__(self, tmp_path, ficheiros: dict[str, bytes] | None = None):
        self.config = config_temporaria(tmp_path)
        self.config.pasta_entrada.mkdir(parents=True)
        for nome, dados in (ficheiros or {NOME: construtor.dtas()}).items():
            (self.config.pasta_entrada / nome).write_bytes(dados)
        self.app = criar_app(self.config)
        self.cliente = TestClient(self.app, follow_redirects=False)
        assert self.cliente.post("/ler-entrada").status_code == 303

    def id_de(self, tipo: str = "DTAS") -> int:
        with self.app.state.fabrica() as sessao:
            return sessao.scalars(select(Ficheiro).where(Ficheiro.tipo == tipo)).one().id

    @property
    def id(self) -> int:
        return self.id_de()

    def instantaneo(self) -> dict:
        with self.app.state.fabrica() as sessao:
            return {
                "versoes": sessao.scalar(select(func.count()).select_from(Versao)),
                "alteracoes": sessao.scalar(select(func.count()).select_from(Alteracao)),
                "auditoria": sessao.scalar(select(func.count()).select_from(Auditoria)),
                "estado": sessao.scalars(select(Ficheiro)).one().estado,
                "entrada": impressoes(self.config.pasta_entrada),
            }

    def pagina(self, ficheiro_id: int | None = None) -> str:
        r = self.cliente.get(f"/ficheiros/{ficheiro_id or self.id}/formulario")
        assert r.status_code == 200, r.text
        return r.text

    def corpo(self, pagina: str, *, acao: str, alterar: dict | None = None, justificacao: str = "",
              versao_base: int = 1, remover: tuple[str, ...] = ()) -> str:
        """O corpo que o navegador enviaria: todos os campos editáveis da página, com as alterações."""
        campos = dict(_campos(pagina))
        campos.update(alterar or {})
        for nome in remover:
            campos.pop(nome, None)
        itens = [("versao_base", str(versao_base)), ("justificacao", justificacao), *campos.items(), ("acao", acao)]
        return urlencode(itens)

    def enviar(self, corpo: str, ficheiro_id: int | None = None):
        return self.cliente.post(
            f"/ficheiros/{ficheiro_id or self.id}/formulario", content=corpo,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )


def _campos(pagina: str) -> list[tuple[str, str]]:
    return [(n, html.unescape(v)) for n, v in re.findall(r'name="(v:[^"]+)" value="([^"]*)"', pagina)]


def _linhas(pagina: str) -> list[tuple[str, str, str, str]]:
    """(tipo, classificação, código, designação) das linhas da grelha, pela ordem da página."""
    corpo = pagina[pagina.index("<tbody>"):pagina.index("</tbody>")]
    return [
        (t, html.unescape(c).strip(), html.unescape(cod).strip(), html.unescape(d).strip())
        for t, c, cod, d in re.findall(
            r'<tr class="linha-(\w+)">\s*<td class="fixa f1">(.*?)</td>\s*<td class="fixa f2[^"]*">(.*?)</td>\s*'
            r'<td class="fixa f3">(.*?)</td>', corpo, re.S,
        )
    ]


def _celula(pagina: str, chave: str) -> str:
    """O `<td>` da célula, de `data-celula` até ao `</td>`."""
    inicio = pagina.index(f'data-celula="{chave}"')
    return pagina[pagina.rindex("<td", 0, inicio):pagina.index("</td>", inicio)]


@pytest.fixture
def amb(tmp_path):
    return Ambiente(tmp_path)


# 27 ---------------------------------------------------------------------------------------------------------


def test_get_mostra_as_29_linhas_pela_ordem_do_layout_com_as_designacoes_da_tabela(amb):
    pagina = amb.pagina()
    linhas = _linhas(pagina)
    assert [(t, c) for t, _, c, _ in linhas] == LINHAS
    tabela = tabela_rubricas(PERFIS["NT2017"], "NT2017n1_RubricasDTAS.xml")
    for tipo, classificacao, codigo, designacao in linhas:
        if tipo == "macro":
            assert designacao == tabela.macros[codigo].designacao
        elif tipo in ("agregadora", "agregadora_rubrica"):
            assert designacao == tabela.agregadoras[codigo.split(" · ")[0]].designacao
        elif tipo == "rubrica":
            assert designacao == tabela.rubricas[codigo][0]
    titulo = next(l for l in linhas if l[0] == "titulo")
    assert titulo[1] == "0103" and titulo[3] == "Segurança Social das quais:"
    assert linhas[-1][3] == "Soma"
    assert len(linhas) == 29
    # a classificação económica vem do layout
    assert [c for t, c, _, _ in linhas[:4]] == ["", "", "0101", "0102"]


@pytest.mark.p40
def test_get_tem_140_campos_so_nas_celulas_editaveis(amb):
    pagina = amb.pagina()
    nomes = [n for n, _ in _campos(pagina)]
    assert len(nomes) == 140 and len(set(nomes)) == 140
    assert set(nomes) == {f"v:{r}:{c}" for r in RUBRICAS for c in COLUNAS_EDITAVEIS}
    assert not re.search(r'name="v:[^"]*:[EFGH]"', pagina)  # [E], [F], [G], [H] são calculadas
    assert not re.search(r'name="v:DTAS(1|2)\d?"', pagina)  # nem agregadoras nem macros
    assert len(re.findall(r'<input class="valor"', pagina)) == 140
    assert all(v == "0.00" for _, v in _campos(pagina))
    # 11 colunas de valores e as 7 + 4 células por linha de rubrica
    assert pagina.count('data-celula="registos:DTAS111:') == 11


def test_get_tem_o_cabecalho_do_layout_o_modo_simulado_e_o_aviso_fixo(amb):
    pagina = amb.pagina()
    assert "Envio: simulado" in pagina
    # tarefa 0 (F4a-T19): o DTAS está aprovado para 011, por isso o aviso fixo da P-38 não aparece
    assert "Um formulário só se usa numa entrega oficial depois de aprovado pela pessoa (P-38)" not in pagina
    assert "Aprovado pela pessoa em 2026-11-30 para entregas oficiais (011)" in pagina
    assert "Formulário DTAS" in pagina and NOME in pagina
    assert "Layout 5, requisitos NT 1/2017" in pagina
    assert "versão de partida 1 (SAP)" in pagina and "versão SAP de referência 1" in pagina
    for grupo in ("Dívida vincenda", "Intervalos de antiguidade da dívida vencida (em dias) [C]",
                  "Total dívida por natureza da despesa"):
        assert grupo in pagina
    for letra in ("A", "B", "1", "2", "3", "4", "D", "E", "F", "G", "H"):
        assert f"[{letra}] " in pagina
    assert "Justificação (obrigatória)" in pagina and "required" in pagina
    assert "Recalcular" in pagina and "Gravar nova versão" in pagina
    assert "/static/formulario.js" in pagina
    # as regras: as três em tempo real passam; as cruzadas dizem que não são verificadas
    for codigo in ("DTAS-001", "DTAS-002", "DTAS-005"):
        assert f'data-regra="{codigo}"' in pagina
    assert "Não verificada pela aplicação" in pagina and "Sem diferenças face ao SAP." in pagina


def test_get_de_ficheiro_inexistente_e_de_id_fora_do_intervalo(amb):
    assert amb.cliente.get("/ficheiros/999/formulario").status_code == 404
    assert amb.cliente.get("/ficheiros/99999999999/formulario").status_code == 404
    r = amb.cliente.get("/ficheiros/abc/formulario")
    assert r.status_code == 422 and "Envio: simulado" in r.text


# 28 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_calcular_devolve_os_totais_as_diferencas_e_as_regras(amb):
    antes = amb.instantaneo()
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario/calcular", json={"versao_base": 1, "valores": {"DTAS111:A": "10.00"}})
    assert r.status_code == 200
    j = r.json()
    for chave in (
        "registos:DTAS111:A", "registos:DTAS111:F", "registos:DTAS111:H", "agregadoras:DTAS11:A",
        "agregadoras:DTAS11:F", "agregadoras:DTAS11:H", "macros:DTAS1:A", "macros:DTAS1:F", "macros:DTAS1:H",
        "soma:SOMA:A", "soma:SOMA:F", "soma:SOMA:H",
    ):
        assert j["celulas"][chave]["valor"] == "10.00", chave
        assert j["celulas"][chave]["difere"] is True and j["celulas"][chave]["sap"] == "0.00", chave
    assert j["celulas"]["registos:DTAS111:A"]["editavel"] is True
    assert j["celulas"]["registos:DTAS111:F"]["editavel"] is False
    for chave in ("registos:DTAS111:B", "registos:DTAS111:E", "registos:DTAS111:G", "macros:DTAS1:B", "soma:SOMA:B",
                  "registos:DTAS112:A"):
        assert j["celulas"][chave]["valor"] == "0.00" and j["celulas"][chave]["difere"] is False, chave
    assert j["erros"] == {} and j["por_gravar"] == 9 and j["versao_base"] == 1
    regras = {x["codigo"]: x for x in j["regras"]}
    assert list(regras) == ["DTAS-001", "DTAS-002", "DTAS-005", "DTAS-003", "DTAS-004"]
    assert [regras[c]["resultado"] for c in ("DTAS-001", "DTAS-002", "DTAS-005")] == ["passou"] * 3
    for codigo in ("DTAS-003", "DTAS-004"):
        assert regras[codigo]["resultado"] == "nao_verificada" and regras[codigo]["legenda"] == "Não verificada pela aplicação"
        assert regras[codigo]["motivo"]
    assert j["estado_previsto"] == "VALIDO" and j["ocorrencias_estrutura"] == []
    assert "Não verificada pela aplicação" in j["html_regras"] and "DTAS-001" in j["html_regras"]
    assert "10.00" in j["html_diferencas"] and "0.00" in j["html_diferencas"]
    assert amb.instantaneo() == antes  # calcular nunca grava


def test_calcular_com_valor_invalido_da_erro_na_celula_e_nao_corre_as_regras(amb):
    r = amb.cliente.post(
        f"/ficheiros/{amb.id}/formulario/calcular",
        json={"versao_base": 1, "valores": {"DTAS111:A": "1.234", "DTAS111:F": "5.00"}},
    )
    assert r.status_code == 200
    j = r.json()
    assert set(j["erros"]) == {"registos:DTAS111:A", "registos:DTAS111:F"}
    assert j["regras"] is None and j["estado_previsto"] is None
    assert "só correm quando todos os valores são válidos" in j["html_regras"]


@pytest.mark.parametrize(
    "corpo, codigo",
    [
        ({"versao_base": 7, "valores": {}}, 409),  # desatualizado
        ({"valores": {}}, 422),
        ({"versao_base": 1}, 422),
        ({"versao_base": "x", "valores": {}}, 422),
        ({"versao_base": True, "valores": {}}, 422),
        ({"versao_base": 1, "valores": {"DTAS111": "1"}}, 422),
        ({"versao_base": 1, "valores": {"DTAS111:A": 1}}, 422),
        ({"versao_base": 1, "valores": []}, 422),
        ([1, 2], 422),
    ],
)
def test_calcular_recusa_pedidos_invalidos_em_json(amb, corpo, codigo):
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario/calcular", json=corpo)
    assert r.status_code == codigo
    assert r.json()["erro"]


def test_calcular_com_corpo_que_nao_e_json_ou_ficheiro_inexistente(amb):
    r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario/calcular", content="não é json",
                         headers={"Content-Type": "application/json"})
    assert r.status_code == 422 and r.json()["erro"]
    r = amb.cliente.post("/ficheiros/999/formulario/calcular", json={"versao_base": 1, "valores": {}})
    assert r.status_code == 404 and r.json()["erro"]


# 29 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_recalcular_sem_javascript_mostra_os_valores_as_diferencas_e_nao_grava(amb):
    antes = amb.instantaneo()
    pagina = amb.pagina()
    r = amb.enviar(amb.corpo(pagina, acao="recalcular", alterar={A_111: "10,00"}, justificacao="ainda a pensar"))
    assert r.status_code == 200
    novo = r.text
    for chave in ("registos:DTAS111:F", "registos:DTAS111:H", "agregadoras:DTAS11:F", "macros:DTAS1:H", "soma:SOMA:H"):
        td = _celula(novo, chave)
        assert "difere" in td.split(">")[0] and "10.00" in td and "SAP: 0.00" in td, chave
    td_editado = _celula(novo, "registos:DTAS111:A")
    assert "difere" in td_editado.split(">")[0] and 'value="10.00"' in td_editado and 'data-sap="0.00"' in td_editado
    assert "Repor SAP" in td_editado
    td_igual = _celula(novo, "registos:DTAS111:B")
    assert "difere" not in td_igual.split(">")[0]
    assert "Sem diferenças face ao SAP." not in novo
    inicio = novo.index('id="diferencas-sap"')
    tabela = novo[inicio:novo.index("</table>", inicio)]
    assert tabela.count("<tr>") == 1 + 12  # cabeçalho + 12 células (a Soma só se mostra)
    assert "ainda a pensar" in novo  # a justificação não se perde
    assert 'data-sujo="1"' in novo
    assert amb.instantaneo() == antes


def test_recalcular_com_valor_invalido_mostra_o_erro_na_celula_e_o_texto_escrito(amb):
    pagina = amb.pagina()
    r = amb.enviar(amb.corpo(pagina, acao="recalcular", alterar={A_111: "1 000"}))
    assert r.status_code == 200
    td = _celula(r.text, "registos:DTAS111:A")
    assert 'aria-invalid="true"' in td and 'value="1 000"' in td and "não é um valor admitido" in td
    assert "só correm quando todos os valores são válidos" in r.text


# 30 ---------------------------------------------------------------------------------------------------------


@pytest.mark.p40
def test_gravar_redireciona_e_o_relatorio_mostra_a_versao_correcao_e_as_alteracoes(amb):
    pagina = amb.pagina()
    antes = amb.instantaneo()
    r = amb.enviar(amb.corpo(pagina, acao="gravar", alterar={A_111: "10,00"}, justificacao=JUSTIFICACAO))
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{amb.id}"
    relatorio = amb.cliente.get(r.headers["location"])
    assert relatorio.status_code == 200
    texto = relatorio.text
    assert "CORRECAO" in texto and "VALIDO" in texto
    assert "Alterações desta versão" in texto
    cartao = texto[texto.index('id="alteracoes"'):texto.index("</section>", texto.index('id="alteracoes"'))]
    assert cartao.count("<tr>") == 1 + 9
    assert cartao.count(">editado<") == 1 and cartao.count(">calculado<") == 8
    assert cartao.count(JUSTIFICACAO) == 9
    assert "Registos/Registo[Rubrica=DTAS111]/DividaVincendaCurtoPrazo" in cartao
    assert "a partir da versão 1 (SAP)" in cartao
    assert amb.instantaneo()["versoes"] == antes["versoes"] + 1
    assert amb.instantaneo()["entrada"] == antes["entrada"]  # a `entrada` não muda
    # o formulário abre a seguir sobre a versão gravada, com as diferenças face ao SAP e nenhuma por gravar
    nova = amb.pagina()
    assert "versão de partida 2 (CORRECAO)" in nova and 'data-sujo="0"' in nova
    assert 'value="10.00"' in _celula(nova, "registos:DTAS111:A")


def test_gravar_sem_justificacao_da_422_mostra_os_valores_e_nao_grava(amb):
    pagina = amb.pagina()
    antes = amb.instantaneo()
    r = amb.enviar(amb.corpo(pagina, acao="gravar", alterar={A_111: "10,00"}, justificacao="   "))
    assert r.status_code == 422
    assert "justificação" in r.text and "Envio: simulado" in r.text
    assert 'value="10.00"' in _celula(r.text, "registos:DTAS111:A")  # o que a equipa escreveu não se perde
    assert amb.instantaneo() == antes


@pytest.mark.parametrize("alterar, mensagem", [
    ({A_111: "1.234"}, "não é um valor admitido"),
    ({"v:DTAS111:F": "5.00"}, "calculada e não aceita valores"),  # valor para célula calculada
    ({"v:DTAS11:A": "5.00"}, "calculada e não aceita valores"),
    ({}, "Não há diferenças"),
])
def test_gravar_recusado_da_422_e_nada_muda(amb, alterar, mensagem):
    pagina = amb.pagina()
    antes = amb.instantaneo()
    r = amb.enviar(amb.corpo(pagina, acao="gravar", alterar=alterar, justificacao=JUSTIFICACAO))
    assert r.status_code == 422 and mensagem in r.text
    assert amb.instantaneo() == antes


def test_gravar_com_versao_desatualizada_da_409_e_nada_muda(amb):
    pagina = amb.pagina()
    assert amb.enviar(amb.corpo(pagina, acao="gravar", alterar={A_111: "10.00"}, justificacao=JUSTIFICACAO)).status_code == 303
    antes = amb.instantaneo()
    r = amb.enviar(amb.corpo(pagina, acao="gravar", alterar={A_111: "20.00"}, justificacao=JUSTIFICACAO))
    assert r.status_code == 409 and "mudou entretanto" in r.text and "Envio: simulado" in r.text
    assert amb.instantaneo() == antes
    r = amb.enviar(amb.corpo(pagina, acao="recalcular", alterar={A_111: "20.00"}))
    assert r.status_code == 409


@pytest.mark.p40
def test_a_reversao_por_celula_volta_ao_valor_do_sap(amb):
    amb.enviar(amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "10.00"}, justificacao=JUSTIFICACAO))
    pagina = amb.pagina()
    td = _celula(pagina, "registos:DTAS111:A")
    assert 'data-sap="0.00"' in td and "Repor SAP" in td  # o botão repõe o valor deste atributo (JavaScript)
    r = amb.enviar(amb.corpo(pagina, acao="gravar", alterar={A_111: "0.00"}, justificacao="Reposto o valor do SAP.",
                             versao_base=2))
    assert r.status_code == 303
    with amb.app.state.fabrica() as sessao:
        v = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert [x.origem for x in v] == ["SAP", "CORRECAO", "CORRECAO"] and v[2].sha256 == v[0].sha256
        assert sorted(a.tipo for a in sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v[2].id))) == (
            ["calculado"] * 8 + ["revertido"]
        )


@pytest.mark.parametrize("corpo, mensagem", [
    ("acao=gravar", "versao_base"),
    ("versao_base=1", "ação"),
    ("versao_base=1&acao=apagar", "ação"),
    ("versao_base=x&acao=gravar", "versao_base"),
    ("versao_base=1&acao=gravar&v:DTAS111=1", "forma"),
    ("versao_base=1&acao=gravar&v::A=1", "forma"),
    ("versao_base=1&acao=gravar&v:DTAS111:A=1&v:DTAS111:A=2", "repetido"),
    ("versao_base=1&acao=gravar&semigual", "bem formado"),
])
def test_post_do_formulario_mal_formado_da_422(amb, corpo, mensagem):
    antes = amb.instantaneo()
    r = amb.enviar(corpo)
    assert r.status_code == 422 and mensagem in r.text and "Envio: simulado" in r.text
    assert amb.instantaneo() == antes


_FORMULARIO_RECUSADOS = ["%D9%A1", "%EF%BC%91", "1_0", "%201", "+1", "-1"]
_JSON_RECUSADOS = ["١", "１", "1_0", " 1", "1 ", "+1", "-1"]


@pytest.mark.parametrize(
    "caminho, versao, aceite",
    [("formulario", v, False) for v in _FORMULARIO_RECUSADOS]
    + [("json", v, False) for v in _JSON_RECUSADOS]
    + [("formulario", "1", True), ("json", "1", True), ("json", 1, True)],
)
def test_versao_base_so_aceita_digitos_ascii(amb, caminho, versao, aceite):
    """E-146: `versao_base` em texto só com dígitos 0-9 (nada de dígitos Unicode, espaços, `_` ou sinal);
    um número JSON continua aceite."""
    antes = amb.instantaneo()
    if caminho == "formulario":
        r = amb.enviar(f"versao_base={versao}&acao=recalcular")
        texto = r.text
    else:
        r = amb.cliente.post(f"/ficheiros/{amb.id}/formulario/calcular", json={"versao_base": versao, "valores": {}})
        texto = r.json().get("erro", "")
    if aceite:
        assert r.status_code == 200, r.text
    else:
        assert r.status_code == 422 and "versao_base" in texto
    assert amb.instantaneo() == antes


def test_post_demasiado_grande_ou_com_demasiados_campos_da_422(amb):
    assert amb.enviar("versao_base=1&acao=recalcular&justificacao=" + "x" * 1_100_000).status_code == 422
    assert amb.enviar("&".join(f"c{i}=1" for i in range(2100))).status_code == 422


def test_o_formulario_nao_usa_python_multipart(amb):
    """F4a-T11: nenhum `Request.form()`; o corpo lê-se com `parse_qs`."""
    fonte = (RAIZ / "app" / "web" / "correcao.py").read_text(encoding="utf-8")
    assert ".form(" not in fonte and "multipart" not in fonte and "parse_qs" in fonte
    assert (RAIZ / "requirements.txt").read_text(encoding="utf-8").lower().count("multipart") == 0


# 31 ---------------------------------------------------------------------------------------------------------


def test_corrigir_no_formulario_aparece_num_dtas_do_nt2017_valido(amb):
    texto = amb.cliente.get(f"/ficheiros/{amb.id}").text
    assert "Corrigir no formulário" in texto and f'action="/ficheiros/{amb.id}/formulario"' in texto
    assert "VALIDO" in texto


def test_corrigir_no_formulario_nao_aparece_num_ba_num_dtas_de_2027_nem_em_corrigido(tmp_path):
    ba = construtor.nome_do_ficheiro("BA")
    dtas_2027 = construtor.nome_do_ficheiro("DTAS", ano=2027)
    amb = Ambiente(tmp_path, {
        NOME: construtor.dtas(), ba: construtor.ba(), dtas_2027: construtor.dtas(ano=2027),
    })
    with amb.app.state.fabrica() as sessao:
        ficheiros = {(f.tipo, f.ano): f.id for f in sessao.scalars(select(Ficheiro))}
    assert amb.cliente.get(f"/ficheiros/{ficheiros[('DTAS', 2026)]}").text.count("Corrigir no formulário") == 1
    for chave in (("BA", 2026), ("DTAS", 2027)):
        r = amb.cliente.get(f"/ficheiros/{ficheiros[chave]}")
        assert r.status_code == 200 and "Corrigir no formulário" not in r.text, chave
        # e o formulário não abre: o perfil ou o tipo não tem formulário
        f = amb.cliente.get(f"/ficheiros/{ficheiros[chave]}/formulario")
        assert f.status_code == 409 and "não tem formulário de correção" in f.text, chave
    # em CORRIGIDO não aparece e o formulário recusa
    with amb.app.state.fabrica() as sessao:
        sessao.get(Ficheiro, ficheiros[("DTAS", 2026)]).estado = "CORRIGIDO"
        sessao.commit()
    r = amb.cliente.get(f"/ficheiros/{ficheiros[('DTAS', 2026)]}")
    assert "Corrigir no formulário" not in r.text
    assert "Versão gravada; revalidação por fazer" in r.text and "Revalidar com o catálogo atual" in r.text
    assert amb.cliente.get(f"/ficheiros/{ficheiros[('DTAS', 2026)]}/formulario").status_code == 409


def test_corrigir_no_formulario_so_na_ultima_versao(amb):
    amb.enviar(amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "10.00"}, justificacao=JUSTIFICACAO))
    assert "Corrigir no formulário" in amb.cliente.get(f"/ficheiros/{amb.id}").text
    assert "Corrigir no formulário" not in amb.cliente.get(f"/ficheiros/{amb.id}?versao=1").text


def test_revalidacao_por_fazer_mostra_o_texto_e_o_botao_mesmo_sem_resultados_de_regras(amb, monkeypatch):
    """Uma versão CORRECAO em CORRIGIDO (revalidação falhada) não tem `ResultadoRegra`: o botão e o texto aparecem."""
    def avariada(dados, ident):
        raise RuntimeError("avaria na revalidação")

    monkeypatch.setattr("app.rececao.leitura.validar", avariada)
    r = amb.enviar(amb.corpo(amb.pagina(), acao="gravar", alterar={A_111: "10.00"}, justificacao=JUSTIFICACAO))
    assert r.status_code == 303
    monkeypatch.undo()
    texto = amb.cliente.get(f"/ficheiros/{amb.id}").text
    assert "CORRIGIDO" in texto and "Versão gravada; revalidação por fazer" in texto
    assert "Regras de conteúdo (nível 3)" not in texto  # sem resultados de regras
    assert texto.count("Revalidar com o catálogo atual") == 1 and "Alterações desta versão" in texto
    assert amb.cliente.get(f"/ficheiros/{amb.id}/formulario").status_code == 409
    # revalidar a pedido repõe o estado da validação
    assert amb.cliente.post(f"/ficheiros/{amb.id}/revalidar").status_code == 303
    depois = amb.cliente.get(f"/ficheiros/{amb.id}").text
    assert "revalidação por fazer" not in depois and "VALIDO" in depois


# 32 ---------------------------------------------------------------------------------------------------------


def test_sem_ligacoes_externas_nos_ficheiros_do_formulario():
    web = RAIZ / "app" / "web"
    for caminho in (
        web / "templates" / "formulario.html", web / "templates" / "formulario_regras.html",
        web / "templates" / "formulario_diferencas.html", web / "static" / "formulario.js", web / "static" / "style.css",
    ):
        assert not re.search(r"https?://", caminho.read_text(encoding="utf-8")), caminho.name


def test_o_javascript_so_chama_o_calculo_do_servidor_e_nao_calcula():
    js = (RAIZ / "app" / "web" / "static" / "formulario.js").read_text(encoding="utf-8")
    assert js.count("fetch(") == 1 and "data-url-calcular" in js
    assert not re.search(r"parseFloat|parseInt|\.toFixed|eval\(", js)
    assert "innerHTML" in js  # escreve os fragmentos que o servidor devolve


def test_a_pagina_so_usa_os_estilos_e_o_javascript_locais(amb):
    pagina = amb.pagina()
    assert not re.search(r"https?://", pagina)
    assert "/static/style.css" in pagina and "/static/formulario.js" in pagina
    assert amb.cliente.get("/static/formulario.js").status_code == 200
    assert amb.cliente.get("/static/style.css").status_code == 200


# --- lote 2: o formulário DDORC ------------------------------------------------------------------------------------

from test_correcao_definicao import DDORC_PAGAMENTOS, DDORC_RECEBIMENTOS  # noqa: E402  (as linhas do layout 2, à mão)

NOME_DDORC = construtor.nome_do_ficheiro("DDORC")
AVISO_P38 = "Um formulário só se usa numa entrega oficial depois de aprovado pela pessoa (P-38)"
R6_N1 = "v:R6:N1"
CALCULADAS_DE_R6 = ("RA02", "RA04", "RA06", "DA06", "DA07", "DA09", "DA11", "DA13", "DA14")


@pytest.fixture
def amb_ddorc(tmp_path):
    return Ambiente(tmp_path, {NOME_DDORC: construtor.ddorc()})


def _linhas_sem_classificacao(pagina: str) -> list[tuple[str, str, str]]:
    """(tipo, código, designação) das linhas da grelha sem a coluna da classificação económica."""
    corpo = pagina[pagina.index("<tbody>"):pagina.index("</tbody>")]
    return [
        (t, html.unescape(c).strip(), html.unescape(d).strip())
        for t, c, d in re.findall(
            r'<tr class="linha-(\w+)">\s*<td class="fixa f2[^"]*">(.*?)</td>\s*<td class="fixa f3">(.*?)</td>', corpo, re.S
        )
    ]


def _regra(pagina: str, codigo: str) -> str:
    inicio = pagina.index(f'data-regra="{codigo}"')
    return pagina[inicio:pagina.index("</tr>", inicio)]


# 39 (tarefa 0) ---------------------------------------------------------------------------------------------------


def test_o_aviso_da_p38_sai_do_dtas_aprovado_e_fica_no_ddorc_nao_aprovado(tmp_path):
    amb = Ambiente(tmp_path, {NOME: construtor.dtas(), NOME_DDORC: construtor.ddorc()})
    dtas, ddorc = amb.pagina(amb.id_de("DTAS")), amb.pagina(amb.id_de("DDORC"))
    assert AVISO_P38 not in dtas and "Aprovado pela pessoa em 2026-11-30" in dtas
    assert AVISO_P38 in ddorc and "Aprovado pela pessoa" not in ddorc


# 51 --------------------------------------------------------------------------------------------------------------


def test_get_do_ddorc_mostra_as_99_linhas_as_76_celulas_editaveis_e_as_regras(amb_ddorc):
    from app.normas.tabelas import tabela_rubricas

    pagina = amb_ddorc.pagina(amb_ddorc.id_de("DDORC"))
    assert "Envio: simulado" in pagina and "Formulário DDORC" in pagina and NOME_DDORC in pagina
    assert "Layout 2, requisitos NT 1/2017" in pagina
    linhas = _linhas_sem_classificacao(pagina)
    esperados = ["Recebimentos", *DDORC_RECEBIMENTOS, "Pagamentos", *DDORC_PAGAMENTOS]
    assert [c or d for _, c, d in linhas] == esperados and len(linhas) == 99
    tabela = tabela_rubricas(PERFIS["NT2017"], "NT2017n1_RubricasDDORC_2019.xml")
    for tipo, codigo, designacao in linhas:
        if tipo == "rubrica":
            assert designacao == tabela.rubricas[codigo][0]
        elif tipo == "agregadora":
            assert designacao == tabela.agregadoras[codigo].designacao
    assert "Classificação económica" not in pagina and 'class="fixa f1"' not in pagina
    # exatamente 76 campos, um por rubrica, só na coluna n-1; nenhum outro campo
    rubricas = [c for c in DDORC_RECEBIMENTOS + DDORC_PAGAMENTOS if c[:2] not in ("RA", "DA")]
    nomes = [n for n, _ in _campos(pagina)]
    assert sorted(nomes) == sorted(f"v:{r}:N1" for r in rubricas) and len(nomes) == pagina.count('name="v:') == 76
    assert pagina.count('class="num editavel') == 76
    assert pagina.count('class="num calculada') == 21
    assert pagina.count('class="num leitura') == 582
    assert 'data-celula="registos:RI01:RG"' in pagina and 'name="v:RI01:RG"' not in pagina
    # as regras: as de tempo real e as cruzadas, que nunca aparecem como «passou»
    for n in (3, 4, 5, 6, 7, 8, 9, 10, 12):
        assert "Passou" in _regra(pagina, f"DDORC-0{n:02d}")
    for codigo in ("DDORC-001", "DDORC-002", "DDORC-011", "DFC-001", "DFC-002"):
        linha = _regra(pagina, codigo)
        assert "Não verificada pela aplicação" in linha and "Passou" not in linha, codigo
    assert AVISO_P38 in pagina


# 52 --------------------------------------------------------------------------------------------------------------


def test_calcular_do_ddorc_devolve_as_nove_calculadas_e_recusa_o_ano_n(amb_ddorc):
    id_ = amb_ddorc.id_de("DDORC")
    antes = amb_ddorc.instantaneo()
    r = amb_ddorc.cliente.post(f"/ficheiros/{id_}/formulario/calcular", json={"versao_base": 1, "valores": {"R6:N1": "10.00"}})
    assert r.status_code == 200
    j = r.json()
    assert j["erros"] == {} and j["por_gravar"] == 10
    for a in CALCULADAS_DE_R6:
        c = j["celulas"][f"agregadoras:{a}:N1"]
        assert (c["valor"], c["sap"], c["difere"], c["tipo"]) == ("10.00", "0.00", True, "calculada"), a
    assert j["celulas"]["registos:R6:N1"]["tipo"] == "editavel"
    assert not [k for k, c in j["celulas"].items() if c["tipo"] == "leitura" and c["difere"]]
    assert amb_ddorc.instantaneo() == antes
    r = amb_ddorc.cliente.post(f"/ficheiros/{id_}/formulario/calcular", json={"versao_base": 1, "valores": {"RI01:RG": "1.00"}})
    assert r.status_code == 200
    erros = r.json()["erros"]
    assert set(erros) == {"registos:RI01:RG"} and "não é editável" in erros["registos:RI01:RG"]
    assert "vem do ficheiro do SAP" in erros["registos:RI01:RG"]


# 53 --------------------------------------------------------------------------------------------------------------


def test_gravar_no_formulario_do_ddorc_cria_a_versao_correcao_com_dez_alteracoes(amb_ddorc):
    id_ = amb_ddorc.id_de("DDORC")
    corpo = amb_ddorc.corpo(
        amb_ddorc.pagina(amb_ddorc.id_de("DDORC")), acao="gravar", alterar={R6_N1: "10.00"}, justificacao=JUSTIFICACAO
    )
    r = amb_ddorc.enviar(corpo, id_)
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{id_}"
    with amb_ddorc.app.state.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v1.origem, v2.origem) == ("SAP", "CORRECAO")
        assert sessao.scalar(select(func.count()).select_from(Alteracao).where(Alteracao.versao_id == v2.id)) == 10
    texto = amb_ddorc.cliente.get(f"/ficheiros/{id_}").text
    assert "CORRECAO" in texto and "Alterações desta versão" in texto
    # um valor para uma célula só de leitura (o pedido não veio desta página) é recusado e nada muda
    antes = amb_ddorc.instantaneo()
    corpo = amb_ddorc.corpo(
        amb_ddorc.pagina(amb_ddorc.id_de("DDORC")), acao="gravar", alterar={"v:RI01:RG": "1.00"}, justificacao=JUSTIFICACAO, versao_base=2
    )
    assert amb_ddorc.enviar(corpo, id_).status_code == 422
    assert amb_ddorc.instantaneo() == antes


# 54 --------------------------------------------------------------------------------------------------------------


def test_corrigir_no_formulario_aparece_num_ddorc_do_nt2017_valido(amb_ddorc):
    texto = amb_ddorc.cliente.get(f"/ficheiros/{amb_ddorc.id_de('DDORC')}").text
    assert "Corrigir no formulário" in texto and "VALIDO" in texto


# --- lote 3: o formulário DFC --------------------------------------------------------------------------------------

from test_correcao_definicao import DFC_LINHAS  # noqa: E402  (as 61 linhas do layout 9, à mão)

NOME_DFC = construtor.nome_do_ficheiro("DFC")


@pytest.fixture
def amb_dfc(tmp_path):
    return Ambiente(tmp_path, {NOME_DFC: construtor.dfc(conciliacao_em_registos=True)})


# 64 --------------------------------------------------------------------------------------------------------------


def test_get_do_dfc_mostra_as_61_linhas_os_dois_campos_e_as_regras(amb_dfc):
    id_ = amb_dfc.id_de("DFC")
    pagina = amb_dfc.pagina(id_)
    assert "Envio: simulado" in pagina and "Formulário DFC" in pagina and "Layout 9, requisitos NT 1/2017" in pagina
    linhas = _linhas_sem_classificacao(pagina)
    assert len(linhas) == 61
    assert [
        f"T:{d}" if t == "titulo" else f"R:{c}" if t == "rubrica_repetida" else c for t, c, d in linhas
    ] == DFC_LINHAS
    assert [t for t, c, _ in linhas if c in ("DFC31", "DFC34")] == ["rubrica_repetida", "rubrica_repetida", "rubrica", "rubrica"]
    assert "Classificação económica" not in pagina and AVISO_P38 in pagina
    # exatamente 2 campos; as duas posições repetidas e todas as outras células, sem campo
    assert [n for n, _ in _campos(pagina)] == ["v:DFCX08:N1", "v:DFCX09:N1"] and pagina.count('name="v:') == 2
    assert pagina.count('class="num editavel') == 2 and pagina.count('class="num calculada') == 0
    assert pagina.count('class="num leitura') == 108 + 4  # 110 - 2 editáveis, mais 4 células das linhas repetidas
    assert pagina.count('data-celula="registos:DFC31:N"') == 1  # a linha repetida não leva data-celula
    assert "Passou" in _regra(pagina, "DFC-004")
    for codigo in ("DFC-001", "DFC-002", "DFC-003"):
        linha = _regra(pagina, codigo)
        assert "Não verificada pela aplicação" in linha and "Passou" not in linha, codigo
    r = amb_dfc.cliente.post(
        f"/ficheiros/{id_}/formulario/calcular", json={"versao_base": 1, "valores": {"DFCX08:N1": "10.00"}}
    )
    assert r.status_code == 200
    j = r.json()
    assert j["erros"] == {} and j["por_gravar"] == 1
    assert [k for k, c in j["celulas"].items() if c["difere"]] == ["agregadoras:DFCX08:N1"]
    assert j["celulas"]["agregadoras:DFCX08:N1"]["tipo"] == "editavel"
    r = amb_dfc.cliente.post(
        f"/ficheiros/{id_}/formulario/calcular", json={"versao_base": 1, "valores": {"DFCX11:N": "1.00"}}
    )
    assert set(r.json()["erros"]) == {"agregadoras:DFCX11:N"}
    assert "não é editável" in r.json()["erros"]["agregadoras:DFCX11:N"]
    # a coluna N de DFCX08 passou a só de leitura (I-84)
    r = amb_dfc.cliente.post(
        f"/ficheiros/{id_}/formulario/calcular", json={"versao_base": 1, "valores": {"DFCX08:N": "10.00"}}
    )
    assert set(r.json()["erros"]) == {"agregadoras:DFCX08:N"}
    assert "não é editável" in r.json()["erros"]["agregadoras:DFCX08:N"]


def test_gravar_no_formulario_do_dfc_cria_a_versao_correcao(amb_dfc):
    id_ = amb_dfc.id_de("DFC")
    corpo = amb_dfc.corpo(
        amb_dfc.pagina(id_), acao="gravar", alterar={"v:DFCX09:N1": "7,50"}, justificacao=JUSTIFICACAO
    )
    r = amb_dfc.enviar(corpo, id_)
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{id_}"
    with amb_dfc.app.state.fabrica() as sessao:
        alteracoes = sessao.scalars(select(Alteracao)).all()
        assert [(a.campo, a.tipo, a.valor_novo) for a in alteracoes] == [
            ("Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX09]/TotalAnoAnterior", "editado", "7.50")
        ]
    assert "Corrigir no formulário" in amb_dfc.cliente.get(f"/ficheiros/{id_}").text
