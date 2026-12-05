"""T1.2: configuração; F5, lote 0: modos de envio, certificado e simulador."""
import re
import ssl
from dataclasses import replace
from pathlib import Path

import certifi
import pytest
from fastapi.testclient import TestClient

from app.core import config as cfg
from app.core.config import ConfiguracaoInvalida, carregar_config, ler_ficheiro_env
from app.envio import ANFITRIAO_PRE_PRODUCAO, CENARIOS_SIMULADOR
from app.web.main import criar_app
from conftest import config_temporaria

LOCAL = {"LOCALAPPDATA": r"C:\Users\teste\AppData\Local"}


def _cfg(tmp_path, **extra):
    return carregar_config({**LOCAL, **extra}, raiz=tmp_path)


def test_omissoes(tmp_path):
    c = _cfg(tmp_path)
    assert c.anfitriao == "127.0.0.1"
    assert c.porta == 8000
    assert c.intervalo_leitura_s == 300


def test_modo_envio_simulado_por_omissao_e_producao_recusada(tmp_path):
    assert _cfg(tmp_path).modo_envio == "simulado"
    with pytest.raises(ConfiguracaoInvalida, match="P-53"):
        _cfg(tmp_path, SNCAP_MODO_ENVIO="real")


# F5, lote 0 (F5-T1, F5-T3, F5-T4) ------------------------------------------------------------

ENDERECO_PPR = f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"


def test_modo_envio_ausente_e_simulado_sem_endereco_nem_certificado(tmp_path):
    c = _cfg(tmp_path)
    assert c.modo_envio == "simulado"
    assert c.s3cp_endereco is None and c.s3cp_ca is None


def test_pre_producao_com_endereco_https_da_constante_aceite(tmp_path):
    c = _cfg(tmp_path, SNCAP_MODO_ENVIO="pre_producao", SNCAP_S3CP_ENDERECO=ENDERECO_PPR)
    assert c.modo_envio == "pre_producao"
    assert c.s3cp_endereco == ENDERECO_PPR
    assert c.s3cp_ca is None


@pytest.mark.parametrize("modo", ["producao", "real", "x", "PRE_PRODUCAO"])
def test_outros_modos_recusados_com_referencia_a_p53(tmp_path, modo):
    with pytest.raises(ConfiguracaoInvalida, match="P-53"):
        _cfg(tmp_path, SNCAP_MODO_ENVIO=modo, SNCAP_S3CP_ENDERECO=ENDERECO_PPR)


def test_modo_producao_no_env_tambem_recusado(tmp_path):
    (tmp_path / ".env").write_text("SNCAP_MODO_ENVIO=producao\n", encoding="utf-8")
    with pytest.raises(ConfiguracaoInvalida, match="P-53"):
        _cfg(tmp_path)


@pytest.mark.parametrize("endereco", [
    None,
    f"http://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx",
    "https://exemplo.invalid/catalogoEE3A77.asmx",
    f"https://{ANFITRIAO_PRE_PRODUCAO}.exemplo.invalid/catalogoEE3A77.asmx",
    f"https://exemplo.invalid@{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx",
    f"https://{ANFITRIAO_PRE_PRODUCAO}:porta/catalogoEE3A77.asmx",
])
def test_pre_producao_sem_endereco_valido_recusada(tmp_path, endereco):
    extra = {"SNCAP_MODO_ENVIO": "pre_producao"}
    if endereco is not None:
        extra["SNCAP_S3CP_ENDERECO"] = endereco
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_S3CP_ENDERECO"):
        _cfg(tmp_path, **extra)


def test_endereco_com_utilizador_e_senha_nao_aparece_na_mensagem(tmp_path):
    endereco = f"https://utilizador:SENHA-NA-URL@{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"
    with pytest.raises(ConfiguracaoInvalida) as erro:
        _cfg(tmp_path, SNCAP_MODO_ENVIO="pre_producao", SNCAP_S3CP_ENDERECO=endereco)
    assert "SENHA-NA-URL" not in str(erro.value)


def _pre_producao(tmp_path, ca):
    """O projeto fica em `tmp_path/projeto`; os certificados dos testes ficam fora dele, em `tmp_path`."""
    projeto = tmp_path / "projeto"
    projeto.mkdir(exist_ok=True)
    return carregar_config(
        {**LOCAL, "SNCAP_MODO_ENVIO": "pre_producao", "SNCAP_S3CP_ENDERECO": ENDERECO_PPR,
         "SNCAP_S3CP_CA": str(ca)},
        raiz=projeto,
    )


def test_certificado_inexistente_recusado(tmp_path):
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_S3CP_CA .*não existe"):
        _pre_producao(tmp_path, tmp_path / "nao_existe.cer")


def test_certificado_dentro_do_projeto_recusado(tmp_path):
    dentro = tmp_path / "projeto" / "ca" / "inst.cer"
    dentro.parent.mkdir(parents=True)
    dentro.write_bytes(Path(certifi.where()).read_bytes())
    with pytest.raises(ConfiguracaoInvalida, match="fora do projeto"):
        _pre_producao(tmp_path, dentro)


def test_certificado_ilegivel_recusado(tmp_path):
    lixo = tmp_path / "lixo.cer"
    lixo.write_bytes(b"isto nao e um certificado")
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_S3CP_CA .*certificado legível"):
        _pre_producao(tmp_path, lixo)
    vazio = tmp_path / "vazio.cer"
    vazio.write_bytes(b"")
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_S3CP_CA .*certificado legível"):
        _pre_producao(tmp_path, vazio)


def test_certificado_do_certifi_aceite_em_pem_e_der(tmp_path):
    pem = Path(certifi.where())
    assert _pre_producao(tmp_path, pem).s3cp_ca == pem.resolve()
    primeiro = re.search(
        r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", pem.read_text(encoding="ascii"), re.S
    ).group(0)
    der = tmp_path / "um.cer"
    der.write_bytes(ssl.PEM_cert_to_DER_cert(primeiro))
    assert _pre_producao(tmp_path, der).s3cp_ca == der.resolve()


def test_no_simulado_endereco_e_certificado_ignoram_se(tmp_path):
    c = _cfg(
        tmp_path,
        SNCAP_S3CP_ENDERECO="https://exemplo.invalid/x",
        SNCAP_S3CP_CA=str(tmp_path / "nao_existe.cer"),
    )
    assert c.modo_envio == "simulado"
    assert c.s3cp_endereco is None and c.s3cp_ca is None


def test_simulador_omissoes_e_valores_aceites(tmp_path):
    c = _cfg(tmp_path)
    assert c.simulador_cenario == "aceite" and c.simulador_atraso_s == 20
    for cenario in CENARIOS_SIMULADOR:
        assert _cfg(tmp_path, SNCAP_SIMULADOR_CENARIO=cenario).simulador_cenario == cenario
    assert _cfg(tmp_path, SNCAP_SIMULADOR_ATRASO_S="0").simulador_atraso_s == 0


@pytest.mark.parametrize("variavel, valor", [
    ("SNCAP_SIMULADOR_CENARIO", "desconhecido"),
    ("SNCAP_SIMULADOR_ATRASO_S", "-1"),
    ("SNCAP_SIMULADOR_ATRASO_S", "vinte"),
])
def test_simulador_cenario_desconhecido_ou_atraso_negativo_recusado(tmp_path, variavel, valor):
    with pytest.raises(ConfiguracaoInvalida, match=variavel):
        _cfg(tmp_path, **{variavel: valor})


def test_feriados_por_omissao_nenhum_e_lista_lida_ordenada_sem_repetidos(tmp_path):
    """F5-T14: SNCAP_FERIADOS, datas AAAA-MM-DD separadas por vírgulas (valores de teste, não feriados reais)."""
    from datetime import date

    assert _cfg(tmp_path).feriados == ()
    config = _cfg(tmp_path, SNCAP_FERIADOS=" 2026-06-22, 2026-01-02,2026-06-22 ")
    assert config.feriados == (date(2026, 1, 2), date(2026, 6, 22))


@pytest.mark.parametrize(
    "valor",
    [
        "2026-13-01", "22/06/2026", "2026-6-22", "2026-06-22,", "2026-06-22;2026-06-23",
        # E-187: formatos ISO que o `date.fromisoformat` aceita e que não são AAAA-MM-DD
        "20260622", "2026-W26-1", "2026W261", "2026W26",
    ],
)
def test_feriados_invalidos_recusados(tmp_path, valor):
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_FERIADOS"):
        _cfg(tmp_path, SNCAP_FERIADOS=valor)


def test_pagina_em_pre_producao_mostra_o_modo_e_nao_simulado(tmp_path):
    config = replace(config_temporaria(tmp_path), modo_envio="pre_producao", s3cp_endereco=ENDERECO_PPR)
    r = TestClient(criar_app(config)).get("/")
    assert r.status_code == 200
    assert "Envio: pré-produção do S3CP · testes, não é entrega oficial" in r.text
    assert 'class="modo-pre-producao"' in r.text
    assert "Envio: simulado" not in r.text
    # O cabeçalho por si (E-164): o mesmo texto e a mesma classe também estão no rodapé.
    cabecalho = r.text.split("<header>", 1)[1].split("</header>", 1)[0]
    assert (
        '<strong class="modo-pre-producao">'
        "Envio: pré-produção do S3CP · testes, não é entrega oficial</strong>"
    ) in cabecalho
    # O rodapé por si (E-165): no pre_producao não diz "nada é enviado ao S3CP" (I-89).
    rodape = r.text.split('<footer class="edia-rodape">', 1)[1].split("</footer>", 1)[0]
    assert (
        '<span class="modo-pre-producao">'
        "Envio: pré-produção do S3CP · testes, não é entrega oficial</span>"
    ) in rodape
    assert "nada é enviado ao S3CP" not in rodape


def test_pastas_por_omissao(tmp_path):
    c = _cfg(tmp_path)
    assert c.pasta_entrada == (tmp_path / "entrada").resolve()
    assert c.pasta_validados == (tmp_path / "validados").resolve()
    assert c.pasta_arquivo == (tmp_path / "arquivo").resolve()


def test_pastas_nao_dependem_do_diretorio_corrente(tmp_path, monkeypatch):
    antes = _cfg(tmp_path)
    outra = tmp_path / "outra_corrente"
    outra.mkdir()
    monkeypatch.chdir(outra)
    assert _cfg(tmp_path) == antes


def test_caminho_relativo_conta_a_partir_da_raiz(tmp_path):
    c = _cfg(tmp_path, SNCAP_PASTA_ENTRADA=r"..\fora_do_projeto")
    assert c.pasta_entrada == (tmp_path.parent / "fora_do_projeto").resolve()


def test_base_por_omissao(tmp_path):
    c = _cfg(tmp_path)
    esperado = Path(LOCAL["LOCALAPPDATA"]) / "SNC-AP_Report" / "snc_ap.sqlite3"
    assert c.base_dados == esperado.resolve()
    assert tmp_path.resolve() not in c.base_dados.parents


def test_base_recusa_unc_e_onedrive(tmp_path):
    with pytest.raises(ConfiguracaoInvalida):
        _cfg(tmp_path, SNCAP_BASE_DADOS=r"\\servidor\partilha\x.sqlite3")
    with pytest.raises(ConfiguracaoInvalida):
        _cfg(tmp_path, SNCAP_BASE_DADOS=r"C:\OneDrive\x\x.sqlite3")


def test_sem_localappdata_nem_base(tmp_path):
    with pytest.raises(ConfiguracaoInvalida):
        carregar_config({}, raiz=tmp_path)


def test_env_e_precedencia(tmp_path):
    (tmp_path / ".env").write_text(
        "# comentário\n\nSNCAP_PORTA=9000\n  \n# SNCAP_ANFITRIAO=0.0.0.0\n", encoding="utf-8"
    )
    assert _cfg(tmp_path).porta == 9000
    assert _cfg(tmp_path).anfitriao == "127.0.0.1"
    assert _cfg(tmp_path, SNCAP_PORTA="9100").porta == 9100
    assert ler_ficheiro_env(tmp_path / "nao_existe.env") == {}


def test_raiz_do_modulo_contem_app():
    assert (cfg.RAIZ / "app").is_dir()
    assert (cfg.RAIZ / "app" / "core" / "config.py").is_file()


# E-030: valor vazio ou só com espaços conta como não definido nessa fonte.

@pytest.mark.parametrize("vazio", ["", "   "])
def test_anfitriao_vazio_usa_omissao(tmp_path, vazio):
    assert _cfg(tmp_path, SNCAP_ANFITRIAO=vazio).anfitriao == "127.0.0.1"


@pytest.mark.parametrize("variavel", [
    "SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_VALIDADOS", "SNCAP_PASTA_ARQUIVO",
])
@pytest.mark.parametrize("vazio", ["", " "])
def test_pastas_vazias_usam_omissao(tmp_path, variavel, vazio):
    c = _cfg(tmp_path, **{variavel: vazio})
    omissao = _cfg(tmp_path)
    assert c == omissao
    for pasta in (c.pasta_entrada, c.pasta_validados, c.pasta_arquivo):
        assert pasta != tmp_path.resolve()


def test_base_vazia_usa_omissao(tmp_path):
    esperado = Path(LOCAL["LOCALAPPDATA"]) / "SNC-AP_Report" / "snc_ap.sqlite3"
    assert _cfg(tmp_path, SNCAP_BASE_DADOS=" ").base_dados == esperado.resolve()
    assert _cfg(tmp_path, SNCAP_BASE_DADOS="").base_dados == esperado.resolve()


def test_porta_e_intervalo_vazios_usam_omissao(tmp_path):
    assert _cfg(tmp_path, SNCAP_PORTA="").porta == 8000
    assert _cfg(tmp_path, SNCAP_INTERVALO_LEITURA_S="").intervalo_leitura_s == 300


def test_vazio_no_ambiente_passa_ao_env(tmp_path):
    (tmp_path / ".env").write_text("SNCAP_PORTA=9000\n", encoding="utf-8")
    assert _cfg(tmp_path, SNCAP_PORTA="").porta == 9000


def test_env_com_valores_vazios(tmp_path):
    (tmp_path / ".env").write_text("SNCAP_ANFITRIAO=\nSNCAP_PASTA_ARQUIVO=\n", encoding="utf-8")
    c = _cfg(tmp_path)
    assert c.anfitriao == "127.0.0.1"
    assert c.pasta_arquivo == (tmp_path / "arquivo").resolve()


# E-033: codificação do .env e intervalo da porta.

def test_env_utf16_recusado(tmp_path):
    (tmp_path / ".env").write_text("SNCAP_PORTA=9000\n", encoding="utf-16")
    with pytest.raises(ConfiguracaoInvalida, match="UTF-8"):
        _cfg(tmp_path)


def test_env_ansi_com_acentos_recusado(tmp_path):
    (tmp_path / ".env").write_bytes("SNCAP_PASTA_ENTRADA=C:\\Temp\\pasta_ção\n".encode("cp1252"))
    with pytest.raises(ConfiguracaoInvalida):
        _cfg(tmp_path)


def test_env_utf8_com_bom_aceite(tmp_path):
    (tmp_path / ".env").write_text("SNCAP_PORTA=9000\n", encoding="utf-8-sig")
    assert _cfg(tmp_path).porta == 9000


@pytest.mark.parametrize("codificacao", ["utf-16-le", "utf-16-be", "utf-32-le"])
def test_env_sem_bom_com_bytes_nulos_recusado(tmp_path, codificacao):
    """E-065: UTF-16 ou UTF-32 sem BOM lê-se como UTF-8 sem erro, mas com bytes nulos."""
    (tmp_path / ".env").write_bytes("SNCAP_PORTA=9000\n".encode(codificacao))
    with pytest.raises(ConfiguracaoInvalida, match="UTF-8"):
        _cfg(tmp_path)


def test_env_utf8_com_byte_nulo_recusado(tmp_path):
    (tmp_path / ".env").write_bytes(b"SNCAP_ANFITRIAO=127.0.0.1\x00\n")
    with pytest.raises(ConfiguracaoInvalida, match="UTF-8"):
        _cfg(tmp_path)


def test_porta_fora_do_intervalo(tmp_path):
    for invalida in ("70000", "65536", "0"):
        with pytest.raises(ConfiguracaoInvalida):
            _cfg(tmp_path, SNCAP_PORTA=invalida)
    assert _cfg(tmp_path, SNCAP_PORTA="65535").porta == 65535


# E-031: o que fica dentro do projeto é sempre o que o .gitignore exclui.

@pytest.mark.parametrize("variavel, valor", [
    ("SNCAP_PASTA_ENTRADA", "outra"),
    ("SNCAP_PASTA_ARQUIVO", r"sub\arquivo"),
    ("SNCAP_PASTA_VALIDADOS", None),  # a própria raiz, em absoluto
])
def test_pasta_dentro_do_projeto_fora_das_omissoes_recusada(tmp_path, variavel, valor):
    valor = str(tmp_path) if valor is None else valor
    with pytest.raises(ConfiguracaoInvalida, match=variavel):
        _cfg(tmp_path, **{variavel: valor})


def test_pasta_dentro_de_uma_omissao_aceite(tmp_path):
    c = _cfg(tmp_path, SNCAP_PASTA_ARQUIVO=r"arquivo\2027")
    assert c.pasta_arquivo == (tmp_path / "arquivo" / "2027").resolve()
    fora = tmp_path.parent / "fora"
    assert _cfg(tmp_path, SNCAP_PASTA_ENTRADA=str(fora)).pasta_entrada == fora.resolve()


@pytest.mark.parametrize("base", [r"bd\x.sqlite3", None])
def test_base_dentro_do_projeto_recusada(tmp_path, base):
    base = str(tmp_path / "x.dat") if base is None else base
    with pytest.raises(ConfiguracaoInvalida, match="projeto"):
        _cfg(tmp_path, SNCAP_BASE_DADOS=base)


# E-062: pastas de trabalho separadas, e a base fora de todas elas.

@pytest.mark.parametrize("variaveis, esperadas", [
    ({"SNCAP_PASTA_ARQUIVO": "entrada"}, ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_ARQUIVO")),
    ({"SNCAP_PASTA_ARQUIVO": r"entrada\arq"}, ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_ARQUIVO")),
    ({"SNCAP_PASTA_ENTRADA": "arquivo"}, ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_ARQUIVO")),
    ({"SNCAP_PASTA_VALIDADOS": "entrada"}, ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_VALIDADOS")),
    ({"SNCAP_PASTA_ENTRADA": r"arquivo\e"}, ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_ARQUIVO")),
    # Fora da raiz: {pai} é a pasta que contém a raiz temporária.
    ({"SNCAP_PASTA_ENTRADA": r"{pai}\fora_e", "SNCAP_PASTA_ARQUIVO": r"{pai}\fora_e\a"},
     ("SNCAP_PASTA_ENTRADA", "SNCAP_PASTA_ARQUIVO")),
])
def test_pastas_iguais_ou_encaixadas_recusadas(tmp_path, variaveis, esperadas):
    variaveis = {k: v.format(pai=tmp_path.parent) for k, v in variaveis.items()}
    with pytest.raises(ConfiguracaoInvalida) as erro:
        _cfg(tmp_path, **variaveis)
    for nome in esperadas:
        assert nome in str(erro.value)


def test_base_dentro_de_uma_pasta_de_trabalho_recusada(tmp_path):
    fora = tmp_path.parent / "fora_e2"
    with pytest.raises(ConfiguracaoInvalida, match="SNCAP_PASTA_ENTRADA"):
        _cfg(tmp_path, SNCAP_PASTA_ENTRADA=str(fora), SNCAP_BASE_DADOS=str(fora / "b.sqlite3"))


def test_pastas_separadas_fora_da_raiz_aceites(tmp_path):
    pai = tmp_path.parent
    c = _cfg(
        tmp_path,
        SNCAP_PASTA_ENTRADA=str(pai / "irma_e"),
        SNCAP_PASTA_VALIDADOS=str(pai / "irma_v"),
        SNCAP_PASTA_ARQUIVO=str(pai / "irma_a"),
    )
    assert c.pasta_entrada == (pai / "irma_e").resolve()
    assert c.pasta_validados == (pai / "irma_v").resolve()
    assert c.pasta_arquivo == (pai / "irma_a").resolve()
