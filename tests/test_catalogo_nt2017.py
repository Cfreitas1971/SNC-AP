"""T2.3-a: catálogo NT2017 (261 registos) e carregador."""
import re
from collections import Counter

import pytest

from app.normas import catalogo as cat
from app.normas.perfis import PERFIS
from casos import LOTE_1 as LOTE_1_, LOTE_2A as LOTE_2A_, LOTE_2B as LOTE_2B_

NT2017 = PERFIS["NT2017"]
CATALOGO = cat.carregar_catalogo(NT2017)

LOTE_1 = list(LOTE_1_)
LOTE_2A = list(LOTE_2A_)
LOTE_2B = list(LOTE_2B_)
VG_ESTRUTURAIS = ["VG-000", "VG-009", "VG-018", "VG-019", "VG-020", "VG-021", "VG-022"]


def test_total_e_por_ficheiro():
    assert len(CATALOGO.regras) == 261
    contagem = Counter(r.ficheiro for r in CATALOGO.regras)
    assert dict(contagem) == {
        "todos": 23, "CPLC": 11, "BA": 25, "DDORC": 12, "DOREC": 24, "DODES": 37, "DTAS": 5, "BLC": 60,
        "DR": 27, "DAPL": 2, "DFC": 4, "EC": 8, "AI": 5, "AFT": 5, "PI": 5, "DPPI": 8,
    }


def test_codigos_unicos_e_sem_saltos():
    codigos = [r.codigo for r in CATALOGO.regras]
    assert len(set(codigos)) == len(codigos)
    por_prefixo: dict[str, list[int]] = {}
    for c in codigos:
        prefixo, numero = c.rsplit("-", 1)
        por_prefixo.setdefault(prefixo, []).append(int(numero))
    for prefixo, numeros in por_prefixo.items():
        inicio = 0 if prefixo == "VG" else 1
        assert numeros == list(range(inicio, inicio + len(numeros))), prefixo


def test_desdobramento_de_ai_aft_pi():
    for tipo in ("AI", "AFT", "PI"):
        for n in range(1, 6):
            regra = CATALOGO.por_codigo[f"{tipo}-00{n}"]
            assert regra.ficheiro == tipo
            assert regra.codigo_original == f"AI/AFT/PI-00{n}"
    assert CATALOGO.por_codigo["DTAS-002"].codigo_original == "DTAS -002"


def test_inativadas_exatamente_as_tres():
    inativadas = sorted(r.codigo for r in CATALOGO.regras if r.estado == "inativada")
    assert inativadas == ["DOREC-017", "DPPI-004", "DPPI-005"]
    assert all(r.estado_literal == "Inativada" for r in CATALOGO.regras if r.estado == "inativada")


def test_niveis():
    contagem = Counter(r.nivel for r in CATALOGO.regras)
    assert dict(contagem) == {
        "D": 88, "X-BA": 130, "X-ficheiro": 9, "P": 8, "EXT": 7, "PROC": 15, "XSD": 4,
    }
    assert CATALOGO.por_codigo["BA-010"].nivel == "D"
    assert CATALOGO.por_codigo["BA-010"].nivel_secundario == "EXT"
    assert CATALOGO.por_codigo["BA-019"].cruza_com == "CPLC"


def test_tipos_de_mensagem_pedidos_pelo_plano():
    r = CATALOGO.por_codigo["DOREC-001"]
    assert cat.tipo_mensagem(r, 2026, "011") == "aviso"
    assert r.tipo_mensagem.origem.startswith("documento 2017")
    for codigo in ("DODES-037", "DDORC-001"):
        r = CATALOGO.por_codigo[codigo]
        assert cat.tipo_mensagem(r, 2026, "011") == "aviso"
        assert r.tipo_mensagem.origem.startswith("documento 2026")
    assert cat.tipo_mensagem(CATALOGO.por_codigo["DTAS-001"], 2026, "011") == "erro"
    assert cat.tipo_mensagem(CATALOGO.por_codigo["BA-008"], 2026, "011") == "erro"
    assert cat.tipo_mensagem(CATALOGO.por_codigo["BA-008"], 2026, "002") == "aviso"
    r = CATALOGO.por_codigo["DOREC-023"]
    assert cat.tipo_mensagem(r, 2026, "011") == "aviso"
    assert cat.tipo_mensagem(r, 2026, "012") == "erro"
    assert cat.tipo_mensagem(r, 2026, "014") == "erro"


def test_dapl_002_e_aviso_por_decisao_da_pessoa():
    r = CATALOGO.por_codigo["DAPL-002"]
    for periodo in ("001", "011", "012", "014"):
        assert cat.tipo_mensagem(r, 2026, periodo) == "aviso", periodo
    assert "P-42" in r.tipo_mensagem.origem and "2026-11-30" in r.tipo_mensagem.origem


def test_vigencia_da_nota_do_documento_de_2026():
    r = CATALOGO.por_codigo["BA-009"]
    assert cat.aplica(r, 2026, "011") == (True, None)
    assert cat.tipo_mensagem(r, 2026, "011") == "aviso"
    aplica, motivo = cat.aplica(r, 2026, "009")
    assert not aplica and "2026/010" in motivo
    assert cat.aplica(r, 2025, "012")[0] is False


def test_aplica_inativada_periodos_e_desativada():
    assert cat.aplica(CATALOGO.por_codigo["DOREC-017"], 2026, "003") == (False, "Regra inativada na norma")
    r = CATALOGO.por_codigo["DOREC-005"]
    assert cat.aplica(r, 2026, "012")[0] is True
    aplica, motivo = cat.aplica(r, 2026, "013")
    assert not aplica and "013" in motivo


def test_nenhuma_regra_nivel_3_sem_tipo_fixavel():
    for r in CATALOGO.regras:
        if r.implementacao == "nivel_3":
            assert r.tipo_mensagem.esquema not in ("por_definir", "em_branco", "NA"), r.codigo


def test_todas_as_nao_tem_motivo():
    for r in CATALOGO.regras:
        if r.implementacao == "nao":
            assert cat.motivo_nao_verificada(r), r.codigo


def test_motivos_explicitos_pedidos_pelo_plano():
    for codigo in ("BA-002", "BA-004", "BA-015", "BA-016", "BA-018"):
        assert CATALOGO.por_codigo[codigo].motivo.startswith("Redação com mais de uma leitura"), codigo
    assert "só o S3CP" in CATALOGO.por_codigo["EC-002"].motivo
    assert CATALOGO.por_codigo["VG-015"].motivo.startswith("Não se verifica no conteúdo")
    assert CATALOGO.por_codigo["VG-016"].motivo.startswith("Processual")


def test_implementacao_por_nivel():
    por_impl = {}
    for r in CATALOGO.regras:
        por_impl.setdefault(r.implementacao, []).append(r.codigo)
    assert sorted(por_impl["nivel_1"]) == ["VG-009", "VG-018", "VG-019", "VG-020"]
    assert sorted(por_impl["nivel_2"]) == ["VG-000", "VG-021", "VG-022"]
    assert len(LOTE_2A) == 39 and not set(LOTE_1) & set(LOTE_2A)
    assert len(LOTE_2B) == 14 and not set(LOTE_2B) & (set(LOTE_1) | set(LOTE_2A))
    assert sorted(por_impl["nivel_3"]) == sorted(LOTE_1 + LOTE_2A + LOTE_2B)


def test_periodos_fixados_pelo_texto():
    pers = {c: CATALOGO.por_codigo[c].periodos for c in ("BA-004", "BA-005", "BA-006", "BA-007", "DOREC-005", "BLC-027")}
    assert pers["BA-004"] == frozenset(f"{n:03d}" for n in range(1, 14))
    assert pers["BA-005"] == frozenset({"014"})
    assert pers["BA-006"] == frozenset({"001", "002", "003", "004"})
    assert pers["BA-007"] == frozenset(f"{n:03d}" for n in range(5, 15))
    assert pers["DOREC-005"] == frozenset(f"{n:03d}" for n in range(1, 13))
    assert pers["BLC-027"] == frozenset({"014"})


def test_descricao_literal_das_261():
    # fim do A-18: todas as regras têm a descrição literal do PDF
    assert len(CATALOGO.regras) == 261
    for r in CATALOGO.regras:
        assert r.descricao_transcrita and r.descricao.strip(), r.codigo
        assert "" not in r.descricao and "  " not in r.descricao, r.codigo  # sem símbolos soltos nem espaços duplos
    assert CATALOGO.por_codigo["VG-018"].descricao.startswith('"O “Ano”')
    assert CATALOGO.por_codigo["BA-001"].descricao.startswith("Deve ser assegurado o equilíbrio dos saldos iniciais")
    assert CATALOGO.por_codigo["DODES-018"].descricao.endswith("validado com o período 13 do ficheiro BA.")  # passa de página
    assert CATALOGO.por_codigo["DPPI-005"].descricao.endswith("[coluna 21].")  # continua numa linha com "Inativada"
    assert "MAm = MAm−1" in CATALOGO.por_codigo["BA-006"].descricao  # fórmula em texto


def test_regras_com_parte_nao_verificada():
    partes = {r.codigo: r.parte_nao_verificada for r in CATALOGO.regras if r.parte_nao_verificada}
    assert sorted(partes) == ["BA-010", "BA-013", "BA-014"]
    assert "S3CP" in partes["BA-010"] and "072" in partes["BA-013"] and "071" in partes["BA-014"]


def test_tabelas_fonte_estao_no_perfil():
    for r in CATALOGO.regras:
        for nome in r.tabela_fonte:
            assert nome in NT2017.tabelas, (r.codigo, nome)
    # as duas tabelas que a fonte dá a cada uma destas regras (L4 Anexo A, l. 521 e 547; E-103)
    assert CATALOGO.por_codigo["CPLC-008"].tabela_fonte == (
        "NT2017n1_TiposContasCPLC.xml", "NT2017n1_PlanoContasCentral_Desde2022.xml",
    )
    assert CATALOGO.por_codigo["VG-009"].tabela_fonte == ("NT2017n1_Periodicidade.xml", "NT2017n1_TiposFicheiros.xml")
    assert {r.codigo for r in CATALOGO.regras if len(r.tabela_fonte) > 1} == {"CPLC-008", "VG-009"}


def test_sha256_do_ficheiro():
    import hashlib

    dados = (NT2017.pasta / NT2017.catalogo).read_bytes()
    assert CATALOGO.sha256 == hashlib.sha256(dados).hexdigest()


# --- o carregador recusa ---------------------------------------------------------------------

_BASE = """regras:
- codigo: DTAS-001
  ficheiro: DTAS
  pagina: 13
  resumo: Regra sintética
  estado: ativa
  tipo_mensagem: {esquema: fixo, valor: erro, origem: 'teste'}
  nivel: D
  implementacao: nivel_3
"""


def _carregar(texto: str):
    return cat.carregar_catalogo_de_bytes(NT2017, texto.encode("utf-8"))


def test_carregador_aceita_o_modelo_minimo():
    c = _carregar(_BASE)
    assert len(c.regras) == 1 and c.regras[0].periodos is None


@pytest.mark.parametrize(
    "antigo, novo, fragmento",
    [
        ("  nivel: D\n", "  nivel: D\n  chave_inventada: 1\n", "chave desconhecida"),
        ("  estado: ativa\n", "  estado: suspensa\n", "estado inválido"),
        ("{esquema: fixo, valor: erro, origem: 'teste'}", "{esquema: fixo, origem: 'teste'}", "sem `valor`"),
        ("{esquema: fixo, valor: erro, origem: 'teste'}", "{esquema: aleatorio, origem: 'teste'}", "esquema"),
        ("  pagina: 13\n", "", "obrigatórias"),
        ("  implementacao: nivel_3\n", "  implementacao: nao\n", "sem `motivo`"),
        ("  nivel: D\n", "  nivel: D\n  tabela_fonte: NT2017n1_NaoExiste.xml\n", "tabela_fonte"),
        (
            "  nivel: D\n",
            "  nivel: D\n  tabela_fonte: [NT2017n1_RubricasDTAS.xml, NT2017n1_NaoExiste.xml]\n",
            "tabela_fonte",
        ),
        (
            "  nivel: D\n",
            "  nivel: D\n  tabela_fonte: [NT2017n1_RubricasDTAS.xml, NT2017n1_RubricasDTAS.xml]\n",
            "tabela_fonte",
        ),
        ("  nivel: D\n", "  nivel: D\n  tabela_fonte: []\n", "tabela_fonte"),
        ("  nivel: D\n", "  nivel: D\n  periodos: [1, 2]\n", "periodos"),
        ("  nivel: D\n", "  nivel: D\n  periodos: ['\u0660\u0661\u0661']\n", "periodos"),  # E-144: dígitos árabe-índicos
    ],
)
def test_carregador_recusa(antigo, novo, fragmento):
    with pytest.raises(ValueError, match="DTAS-001") as exc:
        _carregar(_BASE.replace(antigo, novo, 1))
    assert fragmento in str(exc.value)


def test_data_recusa_periodo_com_digitos_nao_ascii():
    """E-144: `isdigit()` aceita os dígitos árabe-índicos; o período do catálogo tem de ser de 3 dígitos 0-9."""
    assert cat._data("DTAS-001", {"ano": 2026, "periodo": "011"}, "datas.desde") == (2026, "011")
    for periodo in ("\u0660\u0661\u0661", "\uff10\uff11\uff11", "01\u0661"):
        with pytest.raises(ValueError, match="3 dígitos"):
            cat._data("DTAS-001", {"ano": 2026, "periodo": periodo}, "datas.desde")


def test_carregador_recusa_codigo_repetido():
    corpo = _BASE + _BASE.split("regras:\n", 1)[1]
    with pytest.raises(ValueError, match="repetido"):
        _carregar(corpo)


def test_nao_de_nivel_d_aceita_lote_ou_motivo():
    com_lote = _BASE.replace("  implementacao: nivel_3\n", "  implementacao: nao\n  lote: 2\n")
    assert cat.motivo_nao_verificada(_carregar(com_lote).regras[0]).startswith("Ainda não implementada")
    com_motivo = _BASE.replace("  implementacao: nivel_3\n", "  implementacao: nao\n  motivo: Porque sim\n")
    assert cat.motivo_nao_verificada(_carregar(com_motivo).regras[0]) == "Porque sim"


def test_ano_2027_nao_aparece_fora_de_normas():
    # O catálogo não decide normas por ano: o literal do início da NT 2026 só vive em app/normas/perfis.py.
    texto = (NT2017.pasta / NT2017.catalogo).read_text(encoding="utf-8")
    assert not re.search(r"ano:\s*2027", texto)


def test_perfil_nt2026_sem_catalogo():
    assert PERFIS["NT2026"].catalogo is None
    assert cat.carregar_catalogo(PERFIS["NT2026"]) is None
