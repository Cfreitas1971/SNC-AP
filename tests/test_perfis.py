"""T1.5: perfis de norma."""
from conftest import RAIZ
from app.normas.perfis import PERFIS, TIPOS, perfil_para_ano

NT17 = PERFIS["NT2017"]
NT26 = PERFIS["NT2026"]


def test_perfil_por_ano():
    assert perfil_para_ano(2025).codigo == "NT2017"
    assert perfil_para_ano(2026).codigo == "NT2017"
    assert perfil_para_ano(2027).codigo == "NT2026"
    assert perfil_para_ano(2030).codigo == "NT2026"


def test_quinze_tipos():
    assert len(TIPOS) == 15 and len(set(TIPOS)) == 15


def test_dfc_por_perfil():
    assert "NT2017n1_RubricasDFC_2019.xml" in NT17.tabelas
    assert not any("aPartirDe2027" in t for t in NT17.tabelas)
    assert "NT2026n1_RubricasDFC_aPartirDe2027.xml" in NT26.tabelas


def test_tabelas_existem_na_origem():
    for perfil in (NT17, NT26):
        assert len(perfil.tabelas) == 22
        assert len(set(perfil.tabelas)) == 22
        for nome in perfil.tabelas:
            assert (RAIZ / perfil.pasta_origem / nome).is_file(), nome
        assert not any("FontesFinanciamento" in n and "Grupos" not in n for n in perfil.tabelas)
        assert perfil.tabela_periodo in perfil.tabelas


def test_xsd_existem_na_origem_com_nome_exato():
    for perfil in (NT17, NT26):
        assert set(perfil.xsd_por_tipo) == set(TIPOS)
        nomes = list(perfil.xsd_por_tipo.values()) + list(perfil.xsd_tipos_dados)
        assert len(nomes) == 17
        presentes = {p.name for p in (RAIZ / perfil.pasta_origem).iterdir()}
        for nome in nomes:
            assert nome in presentes, nome


def test_periodicidades():
    for perfil in (NT17, NT26):
        p = perfil.periodicidade_por_tipo
        assert {t for t in TIPOS if p[t] == "T"} == {"AI", "AFT", "PI"}
        assert p["CPLC"] == "A"
        assert {t for t in TIPOS if p[t] == "M"} == set(TIPOS) - {"AI", "AFT", "PI", "CPLC"}
        assert set(p.values()) <= {"M", "T", "A"}


def _estado(perfil, tipo, periodo):
    if periodo in perfil.periodos_obrigatorios[tipo]:
        return "obrigatorio"
    if periodo in perfil.periodos_facultativos[tipo]:
        return "facultativo"
    return None


def test_periodos():
    assert _estado(NT26, "BLC", "001") == "facultativo"
    assert _estado(NT26, "BLC", "003") == "obrigatorio"
    assert _estado(NT26, "BLC", "013") is None
    assert _estado(NT17, "BLC", "001") == "obrigatorio"
    assert _estado(NT17, "DDORC", "013") is None
    assert _estado(NT17, "DDORC", "014") == "obrigatorio"
    for perfil in (NT17, NT26):
        assert _estado(perfil, "BA", "013") == "obrigatorio"
        assert _estado(perfil, "AI", "014") == "obrigatorio"
        assert _estado(perfil, "AI", "013") is None
        assert _estado(perfil, "AI", "005") is None
        assert _estado(perfil, "CPLC", "000") == "obrigatorio"
        assert _estado(perfil, "CPLC", "001") is None
    for tipo in ("DDORC", "DOREC", "DODES", "DTAS", "EC", "DPPI"):
        assert _estado(NT26, tipo, "005") == "obrigatorio"
    assert NT17.dia_prazo == 20 and NT26.dia_prazo == 15


def test_literal_2027_so_em_normas():
    pasta_app = RAIZ / "app"
    pasta_normas = pasta_app / "normas"
    for caminho in pasta_app.rglob("*"):
        if not caminho.is_file() or caminho.suffix not in (".py", ".html", ".css"):
            continue
        if pasta_normas in caminho.parents:
            continue
        assert "2027" not in caminho.read_text(encoding="utf-8"), caminho
