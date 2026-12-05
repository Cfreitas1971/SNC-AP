"""T1.4: XSD de trabalho e tabelas fonte (script `scripts/gerar_xsd_trabalho.py`)."""
from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import os
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest
from lxml import etree

from app.normas.perfis import PERFIS, TIPOS
from app.rececao.nomes import identificar
from app.validacao import xsd
from app.validacao.niveis import validar
from conftest import RAIZ

XS = "{http://www.w3.org/2001/XMLSchema}"
NORMAS = RAIZ / "app" / "normas"
DADOS = RAIZ / "dados"


def _carregar_script():
    spec = importlib.util.spec_from_file_location("gerar_xsd_trabalho", RAIZ / "scripts" / "gerar_xsd_trabalho.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = modulo  # os dataclasses precisam do módulo registado
    spec.loader.exec_module(modulo)
    return modulo


SCRIPT = _carregar_script()


def _sha(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def _xsd_de_mapa(perfil):
    return [perfil.pasta_xsd / perfil.xsd_por_tipo[t] for t in TIPOS]


def _todos_xsd(perfil):
    return _xsd_de_mapa(perfil) + [perfil.pasta_xsd / n for n in perfil.xsd_tipos_dados]


def _arvore(caminho: Path) -> etree._ElementTree:
    return etree.parse(str(caminho))


def _hashes_pasta(pasta: Path) -> dict[str, str]:
    return {str(p.relative_to(pasta)): _sha(p) for p in sorted(pasta.rglob("*")) if p.is_file()}


# (a) ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("codigo", ["NT2017", "NT2026"])
def test_a_os_34_xsd_carregam_pelo_esquema_da_aplicacao(codigo):
    """Os 34 carregam pelo `xsd.esquema()`, com o parser e o resolver da aplicação (E-032, E-066)."""
    perfil = PERFIS[codigo]
    for tipo in TIPOS:
        xsd._ESQUEMAS.pop((codigo, tipo), None)  # o carregamento faz-se neste teste
        assert isinstance(xsd.esquema(perfil, tipo), etree.XMLSchema), tipo
        assert (codigo, tipo) in xsd._ESQUEMAS
    for nome in perfil.xsd_tipos_dados:
        ensaio = dataclasses.replace(perfil, codigo=f"TESTE_A_{codigo}", xsd_por_tipo={"TIPOS_DADOS": nome})
        try:
            assert isinstance(xsd.esquema(ensaio, "TIPOS_DADOS"), etree.XMLSchema), nome
        finally:
            xsd._ESQUEMAS.pop((ensaio.codigo, "TIPOS_DADOS"), None)


def test_a_ha_34_xsd():
    assert sum(len(_todos_xsd(p)) for p in PERFIS.values()) == 34
    assert all(c.is_file() for p in PERFIS.values() for c in _todos_xsd(p))


# (b) ---------------------------------------------------------------------------------------

def test_b_nt2017_sem_https():
    for caminho in _todos_xsd(PERFIS["NT2017"]):
        assert "https://www.w3.org" not in caminho.read_text(encoding="utf-8"), caminho.name


# (c) ---------------------------------------------------------------------------------------

def test_c_schema_location_aponta_para_ficheiro_existente():
    total = 0
    for perfil in PERFIS.values():
        presentes = {p.name for p in perfil.pasta_xsd.iterdir()}
        for caminho in _xsd_de_mapa(perfil):
            locais = [i.get("schemaLocation") for i in _arvore(caminho).getroot().iter(XS + "include")]
            assert len(locais) == 2, caminho.name
            for local in locais:
                assert local in presentes, (caminho.name, local)  # nome exato, na mesma pasta
                total += 1
    assert total == 60


# (d) ---------------------------------------------------------------------------------------

def test_d_padroes_sem_ancoras_nem_lookahead():
    for perfil in PERFIS.values():
        for caminho in _todos_xsd(perfil):
            for p in _arvore(caminho).getroot().iter(XS + "pattern"):
                valor = p.get("value")
                assert not valor.startswith("^"), (caminho.name, valor)
                assert not valor.endswith("$"), (caminho.name, valor)
                assert "(?!" not in valor, (caminho.name, valor)


# (e) ---------------------------------------------------------------------------------------

def test_e_string_alfanum9_em_2026():
    arvore = _arvore(PERFIS["NT2026"].pasta_xsd / PERFIS["NT2026"].xsd_tipos_dados[0])
    tipos = {t.get("name"): t for t in arvore.getroot().iter(XS + "simpleType")}
    assert "StringAlfaNum9" in tipos
    padroes = [p.get("value") for p in tipos["StringAlfaNum9"].iter(XS + "pattern")]
    assert padroes == ["([A-Z0-9]{9})?"]


# (f) ---------------------------------------------------------------------------------------

def test_f_enumeracoes_so_com_value():
    for perfil in PERFIS.values():
        for caminho in _todos_xsd(perfil):
            for e in _arvore(caminho).getroot().iter(XS + "enumeration"):
                assert set(e.attrib) == {"value"}, (caminho.name, dict(e.attrib))


# (g) ---------------------------------------------------------------------------------------

def _tipo_do_elemento(arvore, nome):
    return [e.get("type") for e in arvore.getroot().iter(XS + "element") if e.get("name") == nome]


def test_g_p7_em_nt2017():
    perfil = PERFIS["NT2017"]
    esperados = {"BA": 2, "DODES": 2, "DOREC": 3}
    for tipo, retirados in esperados.items():
        copia = perfil.pasta_xsd / perfil.xsd_por_tipo[tipo]
        original = DADOS / "NT2017" / perfil.xsd_por_tipo[tipo]
        arvore = _arvore(copia)
        for elemento in ("Medida", "FonteFinanciamento"):
            assert _tipo_do_elemento(arvore, elemento) == ["StringAlfaNum3"], (tipo, elemento)
        assert _tipo_do_elemento(arvore, "Programa") == ["StringAlfaNum3"], tipo
        n_copia = copia.read_text(encoding="utf-8").count('type="StringNum3"')
        n_original = original.read_text(encoding="utf-8").count('type="StringNum3"')
        assert n_copia == n_original - retirados, tipo

    tipos = _arvore(perfil.pasta_xsd / perfil.xsd_tipos_dados[0])
    digitos = {}
    for t in tipos.getroot().iter(XS + "simpleType"):
        d = [x.get("value") for x in t.iter(XS + "totalDigits")]
        digitos[t.get("name")] = d
    assert digitos["DecimalS3CP"] == ["18"]
    assert digitos["DecimalS3CPPositivo"] == ["18"]
    assert digitos["InteiroMaiorQueZero"] == ["14"]


def test_g_nt2026_sem_p1_p2_p7():
    texto = (NORMAS / "CORRECOES.md").read_text(encoding="utf-8")
    parte = texto.split("## Perfil NT2026", 1)[1]
    for codigo in ("P1", "P2", "P7"):
        assert not re.search(rf"\b{codigo} ×", parte), codigo


# (h) ---------------------------------------------------------------------------------------

def test_h_originais_intocados_e_impressoes_l5(tmp_path):
    antes = _hashes_pasta(DADOS)
    SCRIPT.gerar(DADOS, tmp_path / "normas")
    assert _hashes_pasta(DADOS) == antes
    for perfil in PERFIS.values():
        indice = 0 if perfil.codigo == "NT2017" else 1
        nomes = {t: perfil.xsd_por_tipo[t] for t in TIPOS}
        nomes["TiposDadosS3CP"] = perfil.xsd_tipos_dados[0]
        nomes["TiposDadosRubricas"] = perfil.xsd_tipos_dados[1]
        for chave, nome in nomes.items():
            assert _sha(DADOS / perfil.codigo / nome).startswith(SCRIPT.IMPRESSOES_L5[chave][indice]), nome
    assert sum(len(v) for v in [SCRIPT.IMPRESSOES_L5]) * 2 == 34


# (i) ---------------------------------------------------------------------------------------

_PASTAS_GERADAS = ("xsd_trabalho", "tabelas")


def _gerados(normas: Path) -> dict[str, str]:
    """Hashes do que o gerador escreve: <perfil>/xsd_trabalho/**, <perfil>/tabelas/** e CORRECOES.md."""
    perfis = {p.pasta.name for p in PERFIS.values()}
    return {
        k: v
        for k, v in _hashes_pasta(normas).items()
        if k == "CORRECOES.md"
        or (len(Path(k).parts) > 2 and Path(k).parts[0] in perfis and Path(k).parts[1] in _PASTAS_GERADAS)
    }


def _fora_dos_gerados(normas: Path, perfil) -> set[str]:
    """Ficheiros da pasta do perfil fora de xsd_trabalho/ e tabelas/ (caminho relativo à pasta do perfil)."""
    pasta = normas / perfil.pasta.name
    return {
        str(p.relative_to(pasta))
        for p in pasta.rglob("*")
        if p.is_file() and p.relative_to(pasta).parts[0] not in _PASTAS_GERADAS
    }


def test_i_geracao_deterministica_e_igual_ao_guardado(tmp_path):
    SCRIPT.gerar(DADOS, tmp_path / "a" / "normas")
    SCRIPT.gerar(DADOS, tmp_path / "b" / "normas")
    a = _hashes_pasta(tmp_path / "a" / "normas")
    b = _hashes_pasta(tmp_path / "b" / "normas")
    assert a == b
    # O gerador não escreve nada fora do que lhe pertence
    assert _gerados(tmp_path / "a" / "normas") == a
    # As cópias guardadas são as geradas: nenhuma alterada à mão, em falta ou a mais
    assert _gerados(NORMAS) == a
    # Na pasta de cada perfil, fora das pastas geradas, só podem existir o catálogo e os formulários do perfil
    for perfil in PERFIS.values():
        esperado = {n for n in (perfil.catalogo, perfil.formularios) if n}
        assert _fora_dos_gerados(NORMAS, perfil) == esperado, perfil.codigo


def test_i_comparacao_deteta_alteracoes_e_ficheiros_a_mais(tmp_path):
    normas = tmp_path / "normas"
    SCRIPT.gerar(DADOS, normas)
    gerado = _gerados(normas)
    p17 = PERFIS["NT2017"]
    # (a) uma tabela copiada alterada à mão
    tabela = normas / p17.pasta.name / "tabelas" / p17.tabelas[0]
    tabela.write_bytes(tabela.read_bytes() + b" ")
    assert _gerados(normas) != gerado
    # (b) um ficheiro a mais numa pasta gerada
    SCRIPT.gerar(DADOS, normas)
    assert _gerados(normas) == gerado
    (normas / p17.pasta.name / "xsd_trabalho" / "a_mais.xsd").write_bytes(b"<x/>")
    assert _gerados(normas) != gerado
    # (c) um ficheiro a mais fora das pastas geradas: não conta como gerado, mas o teste (i) apanha-o
    SCRIPT.gerar(DADOS, normas)
    assert _gerados(normas) == gerado
    (normas / p17.pasta.name / "a_mais.xsd").write_bytes(b"<x/>")
    assert _gerados(normas) == gerado
    assert _fora_dos_gerados(normas, p17) == {"a_mais.xsd"}
    assert _fora_dos_gerados(normas, p17) != {p17.catalogo, p17.formularios}


def test_i_gerar_nao_toca_no_catalogo(tmp_path):
    normas = tmp_path / "normas"
    conteudo = b"regras: []\n"
    caminhos = [normas / p.pasta.name / nome for p in PERFIS.values() for nome in ("regras.yaml", "formularios.yaml")]
    for caminho in caminhos:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_bytes(conteudo)
    SCRIPT.gerar(DADOS, normas)
    SCRIPT.gerar(DADOS, normas)
    for caminho in caminhos:
        assert caminho.read_bytes() == conteudo, caminho


def test_i_copias_de_trabalho_mantem_bom_e_fim_de_linha():
    for perfil in PERFIS.values():
        for caminho in _todos_xsd(perfil):
            original = (DADOS / perfil.codigo / caminho.name).read_bytes()
            copia = caminho.read_bytes()
            assert original.startswith(b"\xef\xbb\xbf") == copia.startswith(b"\xef\xbb\xbf"), caminho.name
            assert (b"\r\n" in original) == (b"\r\n" in copia), caminho.name
            if b"\r\n" in copia:
                assert b"\n" not in copia.replace(b"\r\n", b""), caminho.name  # sem LF solto


def test_i_tabelas_copiadas_byte_a_byte():
    for perfil in PERFIS.values():
        for nome in perfil.tabelas:
            assert (perfil.pasta_tabelas / nome).read_bytes() == (DADOS / perfil.codigo / nome).read_bytes()


# (j) ---------------------------------------------------------------------------------------

def test_j_correcoes_md():
    texto = (NORMAS / "CORRECOES.md").read_text(encoding="utf-8")
    for codigo in ("P1", "P2", "P3", "P4", "P5", "P6", "P7"):
        assert f"| {codigo} |" in texto
    linhas = {}
    for linha in texto.splitlines():
        m = re.match(r"\| `([^`]+)` \| `([0-9a-f]{64})` \| `([0-9a-f]{64})` \| (.+) \|$", linha)
        if m:
            linhas[m.group(1)] = m.group(4)
    assert len(linhas) == 34
    p17, p26 = PERFIS["NT2017"], PERFIS["NT2026"]
    for tipo in TIPOS:
        esperado = "P1 ×2, P2 ×2"
        if tipo in ("BA", "DODES"):
            esperado += ", P7 ×2"
        if tipo == "DOREC":
            esperado += ", P7 ×3"
        assert linhas[p17.xsd_por_tipo[tipo]] == esperado, tipo
        assert linhas[p26.xsd_por_tipo[tipo]] == "nenhuma", tipo
    assert linhas[p17.xsd_tipos_dados[0]] == "P1 ×2, P3 ×1, P4 ×4, P7 ×2"
    assert linhas[p17.xsd_tipos_dados[1]] == "P1 ×2"
    assert linhas[p26.xsd_tipos_dados[0]] == "P3 ×1, P4 ×4, P5 ×1"
    assert linhas[p26.xsd_tipos_dados[1]] == "P6 ×2"
    linhas_tabelas = re.findall(r"^\| `[^`]+\.xml` \| `[0-9a-f]{64}` \|$", texto, flags=re.M)
    assert len(linhas_tabelas) == 44
    assert "SHA-256" in texto and not re.search(r"20\d\d-\d\d-\d\d", texto)  # sem data


def test_j_falha_se_o_original_mudou(tmp_path):
    copia = tmp_path / "dados"
    for pasta in ("NT2017", "NT2026"):
        (copia / pasta).mkdir(parents=True)
        for ficheiro in (DADOS / pasta).iterdir():
            if ficheiro.suffix.lower() in (".xsd", ".xml"):
                (copia / pasta / ficheiro.name).write_bytes(ficheiro.read_bytes())
    alvo = copia / "NT2017" / PERFIS["NT2017"].xsd_por_tipo["BA"]
    alvo.write_bytes(alvo.read_bytes() + b" ")
    destino = tmp_path / "normas"
    with pytest.raises(SCRIPT.ErroGeracao):
        SCRIPT.gerar(copia, destino)
    assert not (destino / "nt2017").exists()  # não deixa ficheiros a meio


# (n) troca das pastas geradas que o Windows recusa (E-190) ---------------------------------

class _OsQueRecusa:
    """O `os` do script com um `replace` que levanta `PermissionError` (a recusa do Windows quando outro programa,
    como o antivírus, tem a pasta aberta) nas primeiras `vezes` chamadas que `recusar(origem, destino)` escolhe; as
    outras, e o resto do `os`, são as verdadeiras."""

    def __init__(self, recusar, vezes=None):
        self.recusar = recusar
        self.vezes = vezes  # None: recusa sempre
        self.recusadas: list[tuple[Path, Path]] = []

    def __getattr__(self, nome):
        return getattr(os, nome)

    def replace(self, origem, destino):
        origem, destino = Path(origem), Path(destino)
        if self.recusar(origem, destino) and (self.vezes is None or len(self.recusadas) < self.vezes):
            self.recusadas.append((origem, destino))
            raise PermissionError(13, "Acesso negado (teste)")
        os.replace(origem, destino)


def _gerar_com_marca(normas: Path, perfil: str, sub: str) -> Path:
    """Gera em `normas` e põe na pasta `<perfil>/<sub>` um ficheiro que só a pasta antiga tem."""
    SCRIPT.gerar(DADOS, normas)
    marca = normas / PERFIS[perfil].pasta.name / sub / "marca_antiga.txt"
    marca.write_bytes(b"antiga")
    return marca


def _caminhos(tmp_path: Path, perfil: str, sub: str) -> tuple[Path, Path, Path, Path]:
    """(normas, nova, alvo, reserva) da troca de `<perfil>/<sub>`."""
    pasta = PERFIS[perfil].pasta.name
    normas = tmp_path / "normas"
    return (
        normas,
        tmp_path / "normas.gerar_tmp" / pasta / sub,
        normas / pasta / sub,
        tmp_path / "normas.gerar_antigo" / pasta / sub,
    )


def _sem_restos(tmp_path: Path) -> bool:
    return sorted(p.name for p in tmp_path.iterdir()) == ["normas"]


@pytest.mark.parametrize("perfil, sub", [("NT2017", "xsd_trabalho"), ("NT2026", "tabelas")])
def test_n_troca_recusada_repoe_a_pasta_antiga(tmp_path, monkeypatch, perfil, sub):
    monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)
    normas, nova, alvo, reserva = _caminhos(tmp_path, perfil, sub)
    marca = _gerar_com_marca(normas, perfil, sub)
    antes = _hashes_pasta(normas)
    falso = _OsQueRecusa(lambda o, d: (o, d) == (nova, alvo))
    monkeypatch.setattr(SCRIPT, "os", falso)
    with pytest.raises(SCRIPT.ErroGeracao) as erro:
        SCRIPT.gerar(DADOS, normas)
    assert falso.recusadas == [(nova, alvo)] * SCRIPT.TENTATIVAS
    mensagem = str(erro.value)
    assert str(alvo) in mensagem and "a pasta antiga foi reposta" in mensagem
    assert _hashes_pasta(normas) == antes  # a marca continua lá; os perfis trocados antes têm os mesmos bytes
    assert _sem_restos(tmp_path)

    monkeypatch.setattr(SCRIPT, "os", os)
    SCRIPT.gerar(DADOS, normas)
    assert not marca.exists()
    assert _gerados(normas) == _gerados(NORMAS)
    assert _sem_restos(tmp_path)


def test_n_troca_e_reposicao_recusadas_deixam_a_reserva_e_dizem_onde(tmp_path, monkeypatch):
    monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)
    normas, nova, alvo, reserva = _caminhos(tmp_path, "NT2017", "tabelas")
    _gerar_com_marca(normas, "NT2017", "tabelas")
    antigos = _hashes_pasta(alvo)
    falso = _OsQueRecusa(lambda o, d: d == alvo)  # recusa a troca e a reposição
    monkeypatch.setattr(SCRIPT, "os", falso)
    with pytest.raises(SCRIPT.ErroGeracao) as erro:
        SCRIPT.gerar(DADOS, normas)
    assert len(falso.recusadas) == 2 * SCRIPT.TENTATIVAS
    assert str(reserva) in str(erro.value)
    assert not alvo.exists()
    assert _hashes_pasta(reserva) == antigos  # a cópia antiga não se perdeu, e a marca está nela

    monkeypatch.setattr(SCRIPT, "os", os)
    SCRIPT.gerar(DADOS, normas)
    assert _gerados(normas) == _gerados(NORMAS)
    assert _sem_restos(tmp_path)  # a reserva da execução anterior foi apagada no início


def test_n_troca_recusada_sem_pasta_antiga_nao_deixa_restos(tmp_path, monkeypatch):
    monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)
    normas, nova, alvo, reserva = _caminhos(tmp_path, "NT2017", "xsd_trabalho")
    falso = _OsQueRecusa(lambda o, d: (o, d) == (nova, alvo))
    monkeypatch.setattr(SCRIPT, "os", falso)
    with pytest.raises(SCRIPT.ErroGeracao) as erro:
        SCRIPT.gerar(DADOS, normas)
    mensagem = str(erro.value)
    assert str(alvo) in mensagem and "Não foi possível criar" in mensagem
    assert len(falso.recusadas) == SCRIPT.TENTATIVAS
    assert not alvo.exists()
    assert _sem_restos(tmp_path)


@pytest.mark.parametrize("caso", ["troca", "reserva", "correcoes"])
def test_n_recusa_passageira_tenta_de_novo_e_gera(tmp_path, monkeypatch, caso):
    monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)
    normas, nova, alvo, reserva = _caminhos(tmp_path, "NT2017", "xsd_trabalho")
    marca = _gerar_com_marca(normas, "NT2017", "xsd_trabalho")
    recusar = {
        "troca": lambda o, d: (o, d) == (nova, alvo),
        "reserva": lambda o, d: (o, d) == (alvo, reserva),
        "correcoes": lambda o, d: d == normas / "CORRECOES.md",
    }[caso]
    falso = _OsQueRecusa(recusar, vezes=3)
    monkeypatch.setattr(SCRIPT, "os", falso)
    SCRIPT.gerar(DADOS, normas)
    assert len(falso.recusadas) == 3
    assert not marca.exists()
    assert _gerados(normas) == _gerados(NORMAS)
    assert _sem_restos(tmp_path)


def test_n_reserva_de_execucao_anterior_apaga_se_no_inicio(tmp_path, monkeypatch):
    monkeypatch.setattr(SCRIPT, "PAUSA_S", 0)
    normas, nova, alvo, reserva = _caminhos(tmp_path, "NT2017", "tabelas")
    SCRIPT.gerar(DADOS, normas)
    reserva.mkdir(parents=True)
    (reserva / "resto.txt").write_bytes(b"resto")
    SCRIPT.gerar(DADOS, normas)
    assert _gerados(normas) == _gerados(NORMAS)
    assert _sem_restos(tmp_path)


# (k) e (l)---------------------------------------------------------------------------------

_PADRAO_REPORTE = re.compile(r"\d{9}\d{4}\d{3}[A-Z](" + "|".join(TIPOS) + r")\.(xml|XML)")
def _esquema(codigo: str, tipo: str) -> etree.XMLSchema:
    return xsd.esquema(PERFIS[codigo], tipo)


def _reportes(pasta_plana: Path) -> list[Path]:
    return [f for f in sorted(pasta_plana.iterdir()) if _PADRAO_REPORTE.fullmatch(f.name)]


def test_k_99_reportes_validam_no_nt2017(pasta_plana):
    reportes = _reportes(pasta_plana)
    assert len(reportes) == 99
    falhas = []
    for ficheiro in reportes:
        arvore = _arvore(ficheiro)
        esquema = _esquema("NT2017", arvore.getroot().tag)
        if not esquema.validate(arvore):
            falhas.append((ficheiro.name, str(esquema.error_log.last_error)[:200]))
    assert not falhas, falhas


def _elementos_decimal_positivo(codigo: str, tipo: str) -> set[str]:
    perfil = PERFIS[codigo]
    arvore = _arvore(perfil.pasta_xsd / perfil.xsd_por_tipo[tipo])
    return {e.get("name") for e in arvore.getroot().iter(XS + "element") if e.get("type") == "DecimalS3CPPositivo"}


def test_l_teste_4_2_so_xsd(pasta_plana):
    """MEGA_PROMPT 4.2 só com XSD: com Ano 2027 passam todos, exceto 3 DPPI e 3 EC (causas previstas)."""
    reportes = _reportes(pasta_plana)
    assert len(reportes) == 99
    positivos_ec = _elementos_decimal_positivo("NT2026", "EC")
    assert positivos_ec
    falharam: dict[str, list[str]] = {"DPPI": [], "EC": []}
    imprevistos = []
    for ficheiro in reportes:
        arvore = _arvore(ficheiro)
        raiz = arvore.getroot()
        raiz.find("Cabecalho/Ano").text = "2027"
        esquema = _esquema("NT2026", raiz.tag)
        if esquema.validate(arvore):
            continue
        erros = list(esquema.error_log)
        if raiz.tag == "DPPI" and all(e.message.startswith("Element 'Nivel") for e in erros):
            falharam["DPPI"].append(ficheiro.name)
        elif raiz.tag == "EC" and all(
            e.type_name in ("SCHEMAV_CVC_MININCLUSIVE_VALID", "SCHEMAV_CVC_PATTERN_VALID")
            and re.match(r"Element '([^']+)'", e.message).group(1) in positivos_ec
            for e in erros
        ):
            falharam["EC"].append(ficheiro.name)
        else:
            imprevistos.append((ficheiro.name, [e.message[:160] for e in erros[:3]]))
    assert not imprevistos, imprevistos
    assert len(falharam["DPPI"]) == 3 and len(falharam["EC"]) == 3, falharam


# (m) ---------------------------------------------------------------------------------------

XSD_REMOTO = (
    '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
    '<xs:element name="b" type="xs:string"/></xs:schema>'
)


@pytest.fixture
def servidor_local():
    """Servidor HTTP em 127.0.0.1 (nunca a Internet) que conta os pedidos que recebe."""
    pedidos: list[str] = []

    class Manipulador(BaseHTTPRequestHandler):
        def do_GET(self):
            pedidos.append(self.path)
            corpo = (XSD_REMOTO if self.path.endswith("/remoto.xsd") else "503450189").encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def log_message(self, *args):
            pass

    servidor = HTTPServer(("127.0.0.1", 0), Manipulador)
    fio = threading.Thread(target=servidor.serve_forever, daemon=True)
    fio.start()
    try:
        yield servidor.server_address[1], pedidos
    finally:
        servidor.shutdown()
        servidor.server_close()


def test_m_esquema_nao_vai_a_rede(tmp_path, servidor_local):
    porta, pedidos = servidor_local
    pasta = tmp_path / "xsd_trabalho"
    pasta.mkdir()
    rede = pasta / "rede.xsd"
    rede.write_text(
        '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
        f'<xs:include schemaLocation="http://127.0.0.1:{porta}/remoto.xsd"/>'
        '<xs:element name="a" type="xs:string"/></xs:schema>',
        encoding="utf-8",
    )
    # Controlo: o lxml por omissão vai mesmo à rede buscar o include (se deixar de ir, rever o teste).
    etree.XMLSchema(etree.parse(str(rede)))
    assert len(pedidos) == 1
    pedidos.clear()

    perfil = dataclasses.replace(
        PERFIS["NT2017"], codigo="TESTE_REDE", pasta=tmp_path,
        xsd_por_tipo={**PERFIS["NT2017"].xsd_por_tipo, "BA": "rede.xsd"},
    )
    try:
        with pytest.raises(etree.XMLSchemaParseError):
            xsd.esquema(perfil, "BA")
    finally:
        xsd._ESQUEMAS.pop(("TESTE_REDE", "BA"), None)
    assert pedidos == []


def test_m_esquema_aceita_include_local(tmp_path):
    pasta = tmp_path / "xsd_trabalho"
    pasta.mkdir()
    (pasta / "local.xsd").write_text(XSD_REMOTO, encoding="utf-8")
    (pasta / "principal.xsd").write_text(
        '<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema">'
        '<xs:include schemaLocation="local.xsd"/>'
        '<xs:element name="a" type="xs:string"/></xs:schema>',
        encoding="utf-8",
    )
    perfil = dataclasses.replace(
        PERFIS["NT2017"], codigo="TESTE_LOCAL", pasta=tmp_path,
        xsd_por_tipo={**PERFIS["NT2017"].xsd_por_tipo, "BA": "principal.xsd"},
    )
    try:
        assert xsd.esquema(perfil, "BA") is not None
    finally:
        xsd._ESQUEMAS.pop(("TESTE_LOCAL", "BA"), None)


def test_m_validar_nao_resolve_entidades_externas(tmp_path, servidor_local):
    porta, pedidos = servidor_local
    nome = "5034501892026001MBA.xml"
    texto = (RAIZ / "tests" / "fixtures" / "sinteticos" / nome).read_text(encoding="utf-8")
    assert texto.count("<Entidade>503450189</Entidade>") == 1
    texto = texto.replace("<Entidade>503450189</Entidade>", "<Entidade>&x;</Entidade>")
    fim_declaracao = texto.index("?>") + 2
    segredo = tmp_path / "segredo.txt"
    segredo.write_text("503450189", encoding="utf-8")

    for alvo in (segredo.as_uri(), f"http://127.0.0.1:{porta}/ent"):
        xml = (
            texto[:fim_declaracao] + f'<!DOCTYPE BA [<!ENTITY x SYSTEM "{alvo}">]>' + texto[fim_declaracao:]
        ).encode("utf-8")
        r = validar(xml, identificar(nome))
        assert r.estado == "COM_ERROS" and r.nivel_parado == 1, alvo
        assert any(o.codigo == "VG-000" and "Entidade" in o.mensagem for o in r.ocorrencias), alvo
        assert pedidos == [], alvo
        if alvo == segredo.as_uri():
            # Controlo: com resolve_entities=True a entidade lê-se, e o nível 1 não daria erro.
            raiz = etree.fromstring(xml, etree.XMLParser(resolve_entities=True))
            assert raiz.find("Cabecalho/Entidade").text == "503450189"
