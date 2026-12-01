"""T1.6: receção (nomes oficiais, leitura da entrada, arquivo e versões)."""
from __future__ import annotations

import dataclasses
import hashlib
import pathlib

import pytest
from sqlalchemy import func, select

from app.core.modelos import Auditoria, Ficheiro, Versao
from app.normas.perfis import TIPOS
from app.rececao import nomes
from app.rececao import leitura
from app.rececao.leitura import arquivar, ler_entrada
from app.rececao.nomes import IdentificacaoNome, Ignorado, identificar
from conftest import config_temporaria, copiar_sintetico, impressoes, nova_base

NIF = "503450189"


# 1. identificar ----------------------------------------------------------------------------

@pytest.mark.parametrize("tipo", TIPOS)
@pytest.mark.parametrize("periodicidade", ["M", "T", "A"])
def test_identificar_nomes_oficiais(tipo, periodicidade):
    ident = identificar(f"{NIF}2026001{periodicidade}{tipo}.xml")
    assert isinstance(ident, IdentificacaoNome)
    assert (ident.nif, ident.ano, ident.periodo, ident.periodicidade, ident.tipo) == (
        NIF, 2026, "001", periodicidade, tipo,
    )
    assert not ident.forma_cplc_data


def test_identificar_extensao_maiuscula_aceite():
    assert isinstance(identificar(f"{NIF}2026001MBA.XML"), IdentificacaoNome)


def test_identificar_motivos_de_exclusao():
    assert identificar(f"{NIF}2026001MBA.Xml") == Ignorado(f"{NIF}2026001MBA.Xml", nomes.MOTIVO_EXTENSAO)
    assert identificar(f"{NIF}2026010MDODES.HTML").motivo == nomes.MOTIVO_EXTENSAO
    assert identificar(f"{NIF}2026010MBA_ant.xml").motivo == nomes.MOTIVO_ANT
    assert identificar(f"{NIF}2026001MBA_RELATORIO.XML").motivo == nomes.MOTIVO_RELATORIO
    assert identificar(f"{NIF}2026001MBA_RELATORIO (1).XML").motivo == nomes.MOTIVO_RELATORIO
    assert identificar(f"{NIF}202601MBA.xml").motivo == nomes.MOTIVO_NOME  # período com 2 dígitos
    assert identificar("qualquer coisa.xml").motivo == nomes.MOTIVO_NOME
    assert identificar("sem_extensao").motivo == nomes.MOTIVO_EXTENSAO


def test_identificar_nome_com_fim_de_linha_nao_passa():
    assert isinstance(identificar(f"{NIF}2026001MBA.xml\n"), Ignorado)


def test_identificar_cplc_com_mes_e_dia():
    ident = identificar(f"{NIF}20270115CPLC.xml")
    assert isinstance(ident, IdentificacaoNome)
    assert ident.forma_cplc_data and ident.periodo == "000" and ident.periodicidade == "A"
    assert (ident.mes, ident.dia, ident.ano, ident.tipo) == ("01", "15", 2027, "CPLC")


NOMES_COM_DIGITOS_NAO_ASCII = [
    "\u0665\u0660\u0663\u0664\u0665\u0660\u0661\u0668\u0669" "\u0662\u0660\u0662\u0666\u0660\u0660\u0661MBA.xml",  # tudo árabe-índico
    "".join(chr(0xFF10 + int(c)) for c in "5034501892026001") + "MBA.xml",  # largura total
    f"{NIF}202600\u0661MBA.xml",  # só o último dígito do período
    f"{NIF}2027011\u0665CPLC.xml",  # CPLC com mês e dia, um dígito trocado
    f"{NIF}\u0662\u0660\u0662\u0667" "0115CPLC.xml",  # CPLC com mês e dia, o ano trocado
]


@pytest.mark.parametrize("nome", NOMES_COM_DIGITOS_NAO_ASCII)
def test_nome_com_digitos_nao_ascii_e_ignorado(nome):
    """E-144: `\\d` aceitava qualquer dígito Unicode e o `int()` convertia-o; o nome oficial só tem 0-9."""
    assert identificar(nome) == Ignorado(nome, nomes.MOTIVO_NOME)


def test_identificar_periodicidade_s_e_identificada():
    ident = identificar(f"{NIF}2026001SBA.xml")
    assert isinstance(ident, IdentificacaoNome) and ident.periodicidade == "S"  # a recusa é do nível 1


# 2. pasta plana ----------------------------------------------------------------------------

def test_pasta_plana_99_novos_47_ignorados(leitura_plana):
    r = leitura_plana.primeira
    assert len(r.novos) == 99
    assert r.versoes_novas == [] and r.sem_alteracao == [] and r.erros == []
    assert len(r.ignorados) == 47
    assert all(i.motivo for i in r.ignorados)
    por_motivo = {}
    for i in r.ignorados:
        por_motivo[i.motivo] = por_motivo.get(i.motivo, 0) + 1
    assert por_motivo == {nomes.MOTIVO_EXTENSAO: 2, nomes.MOTIVO_ANT: 2, nomes.MOTIVO_RELATORIO: 43}


def test_pasta_plana_nao_foi_alterada(leitura_plana):
    assert len(leitura_plana.antes) == 146
    assert leitura_plana.antes == leitura_plana.depois


def test_pasta_plana_arquivo_confere(leitura_plana):
    cfg = leitura_plana.config
    with leitura_plana.fabrica() as sessao:
        versoes = sessao.scalars(select(Versao)).all()
        assert len(versoes) == 99
        for v in versoes:
            arquivado = cfg.pasta_arquivo / v.caminho_arquivo
            original = cfg.pasta_entrada / v.nome
            assert hashlib.sha256(arquivado.read_bytes()).hexdigest() == v.sha256
            assert hashlib.sha256(original.read_bytes()).hexdigest() == v.sha256
            assert arquivado.name == v.nome and arquivado.parent.name == v.sha256


def test_pasta_plana_segunda_leitura_sem_alteracao(leitura_plana):
    r = leitura_plana.segunda
    assert r.novos == [] and r.versoes_novas == [] and r.erros == []
    assert len(r.sem_alteracao) == 99
    with leitura_plana.fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 99


# 3. versão nova ----------------------------------------------------------------------------

def _mudar_data(caminho, de="2026-02-10T10:00:00", para="2026-02-10T10:00:01"):
    dados = caminho.read_bytes()
    assert de.encode() in dados
    caminho.write_bytes(dados.replace(de.encode(), para.encode()))


def test_versao_nova_quando_o_conteudo_muda(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    ficheiro = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    r1 = ler_entrada(cfg, fabrica, autor="teste")
    assert r1.novos == [ficheiro.name]
    _mudar_data(ficheiro)
    r2 = ler_entrada(cfg, fabrica, autor="teste")
    assert r2.versoes_novas == [ficheiro.name] and r2.novos == []
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Ficheiro)) == 1
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v1.numero, v2.numero) == (1, 2)
        assert v1.sha256 != v2.sha256 and v1.caminho_arquivo != v2.caminho_arquivo
        assert (cfg.pasta_arquivo / v1.caminho_arquivo).is_file()
        assert (cfg.pasta_arquivo / v2.caminho_arquivo).is_file()
        # o primeiro arquivado continua com o seu SHA-256 (intocado)
        assert hashlib.sha256((cfg.pasta_arquivo / v1.caminho_arquivo).read_bytes()).hexdigest() == v1.sha256


# 4. CPLC (P-03) ----------------------------------------------------------------------------

def test_cplc_mesmo_nome_conteudo_novo_e_forma_com_data(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    nome = "5034501892027000ACPLC.xml"
    alvo = copiar_sintetico("5034501892026000ACPLC.xml", cfg.pasta_entrada, nome)
    alvo.write_bytes(alvo.read_bytes().replace(b"<Ano>2026</Ano>", b"<Ano>2027</Ano>"))
    ler_entrada(cfg, fabrica)
    _mudar_data(alvo)
    ler_entrada(cfg, fabrica)
    outro = cfg.pasta_entrada / "50345018920270115CPLC.xml"
    outro.write_bytes(alvo.read_bytes().replace(b"10:00:01", b"10:00:02"))
    # E-046: com os dois nomes na entrada nada se recebia; a aplicação nunca apaga na entrada, o teste sim
    alvo.unlink()
    r = ler_entrada(cfg, fabrica)
    assert r.versoes_novas == [outro.name]
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Ficheiro)) == 1
        versoes = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert [v.numero for v in versoes] == [1, 2, 3]
        assert versoes[0].nome == versoes[1].nome == nome
        assert versoes[2].nome == outro.name
        assert versoes[2].caminho_arquivo.replace("\\", "/").startswith("2027/000/")


def _cplc_com_dois_nomes(cfg):
    """Escreve na entrada as duas formas do CPLC de 2027 (mesma identidade, conteúdos diferentes)."""
    a = copiar_sintetico("5034501892026000ACPLC.xml", cfg.pasta_entrada, "5034501892027000ACPLC.xml")
    a.write_bytes(a.read_bytes().replace(b"<Ano>2026</Ano>", b"<Ano>2027</Ano>"))
    b = cfg.pasta_entrada / "50345018920270115CPLC.xml"
    b.write_bytes(a.read_bytes().replace(b"10:00:00", b"10:00:02"))
    return a, b


def test_dois_nomes_do_mesmo_reporte_nao_criam_versoes(tmp_path):
    """E-046: nenhum dos dois é recebido, ambos vão para `erros`, e não há versões a crescer."""
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    a, b = _cplc_com_dois_nomes(cfg)
    for _ in range(3):
        r = ler_entrada(cfg, fabrica, autor="teste")
        assert r.novos == [] and r.versoes_novas == [] and r.sem_alteracao == []
        assert len(r.erros) == 2
        assert {nome for nome, _ in r.erros} == {a.name, b.name}
        for _, mensagem in r.erros:
            assert a.name in mensagem and b.name in mensagem
            assert "Há mais de um ficheiro" in mensagem
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Ficheiro)) == 0
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0
        assert sessao.scalar(select(func.count()).select_from(Auditoria).where(Auditoria.acao == "rececao")) == 0
        assert (
            sessao.scalar(select(func.count()).select_from(Auditoria).where(Auditoria.acao == "leitura_entrada")) == 3
        )
        for detalhe in sessao.scalars(select(Auditoria.detalhe).where(Auditoria.acao == "leitura_entrada")):
            assert a.name in detalhe and b.name in detalhe


def test_segundo_nome_com_versao_anterior_nao_cria_versoes(tmp_path):
    """E-046: com uma versão já recebida, a chegada do segundo nome não cria versões enquanto os dois lá estiverem."""
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    a, b = _cplc_com_dois_nomes(cfg)
    guardado = b.read_bytes()
    b.unlink()
    r = ler_entrada(cfg, fabrica)
    assert r.novos == [a.name]
    b.write_bytes(guardado)
    for _ in range(2):
        r = ler_entrada(cfg, fabrica)
        assert len(r.erros) == 2 and r.versoes_novas == []
        with fabrica() as sessao:
            assert sessao.scalar(select(func.count()).select_from(Versao)) == 1
    a.unlink()
    r = ler_entrada(cfg, fabrica)
    assert r.versoes_novas == [b.name] and r.erros == []
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 2


# 5. subpasta -------------------------------------------------------------------------------

def test_subpasta_e_ignorada_e_nao_e_lida(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    sub = cfg.pasta_entrada / "antigos"
    copiar_sintetico("5034501892026001MBA.xml", sub)
    r = ler_entrada(cfg, fabrica)
    assert r.ignorados == [Ignorado("antigos", nomes.MOTIVO_PASTA)]
    assert r.novos == [] and r.erros == []
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0


def test_ficheiro_com_digitos_nao_ascii_na_entrada_nao_e_recebido(tmp_path):
    """E-144: um nome com dígitos árabe-índicos ou de largura total fica nos ignorados, sem `Ficheiro`, `Versao` nem arquivo."""
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    conteudo = origem.read_bytes()
    origem.unlink()
    nomes_falsos = [n for n in NOMES_COM_DIGITOS_NAO_ASCII if n.endswith("MBA.xml")]
    assert len(nomes_falsos) == 3
    for nome in nomes_falsos:
        (cfg.pasta_entrada / nome).write_bytes(conteudo)
    r = ler_entrada(cfg, fabrica)
    assert sorted(r.ignorados, key=lambda i: i.nome) == sorted(
        (Ignorado(n, nomes.MOTIVO_NOME) for n in nomes_falsos), key=lambda i: i.nome
    )
    assert r.novos == [] and r.versoes_novas == [] and r.erros == []
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Ficheiro)) == 0
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0
    assert not any(p.is_file() for p in cfg.pasta_arquivo.rglob("*"))


# 6. o arquivo não sobrescreve --------------------------------------------------------------

def test_arquivo_nao_sobrescreve(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    sha = hashlib.sha256(origem.read_bytes()).hexdigest()
    destino = cfg.pasta_arquivo / "2026" / "001" / sha / origem.name
    destino.parent.mkdir(parents=True)
    destino.write_bytes(b"conteudo diferente")
    r = ler_entrada(cfg, fabrica)
    assert [n for n, _ in r.erros] == [origem.name]
    assert "não é sobrescrito" in r.erros[0][1]  # o texto da aplicação passa sem ser trocado (E-050)
    assert r.novos == []
    assert destino.read_bytes() == b"conteudo diferente"
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0
        assert origem.name in _detalhe_da_leitura(sessao)


def _detalhe_da_leitura(sessao) -> str:
    """O detalhe da última auditoria `leitura_entrada`."""
    return sessao.scalars(
        select(Auditoria).where(Auditoria.acao == "leitura_entrada").order_by(Auditoria.id.desc())
    ).first().detalhe


def test_erro_inesperado_mensagem_em_portugues_e_auditoria_com_nome(tmp_path, monkeypatch):
    """E-050: a mensagem para a equipa é em português; o detalhe técnico e o nome ficam na auditoria."""
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)

    def falha(*args, **kwargs):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(leitura, "arquivar", falha)
    r = ler_entrada(cfg, fabrica, autor="teste")
    assert [n for n, _ in r.erros] == [origem.name] and r.novos == []
    mensagem = r.erros[0][1]
    assert mensagem == leitura.MENSAGEM_REGISTO
    assert "Permission denied" not in mensagem and "Errno" not in mensagem
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0
        detalhe = _detalhe_da_leitura(sessao)
        assert origem.name in detalhe and "erros (1)" in detalhe and "Permission denied" in detalhe


def test_ficheiro_ilegivel_mensagem_em_portugues(tmp_path, monkeypatch):
    """E-050: a falha ao ler os bytes da entrada dá mensagem em português e deixa o detalhe na auditoria."""
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    original = pathlib.Path.read_bytes

    def ler_com_falha(self):
        if self.parent == cfg.pasta_entrada:
            raise PermissionError(13, "Permission denied", str(self))
        return original(self)

    monkeypatch.setattr(pathlib.Path, "read_bytes", ler_com_falha)
    r = ler_entrada(cfg, fabrica, autor="teste")
    assert [n for n, _ in r.erros] == [origem.name]
    mensagem = r.erros[0][1]
    assert mensagem == leitura.MENSAGEM_LEITURA
    assert "Permission denied" not in mensagem and "Errno" not in mensagem
    with fabrica() as sessao:
        detalhe = _detalhe_da_leitura(sessao)
        assert origem.name in detalhe and "Permission denied" in detalhe


def test_arquivar_conteudo_igual_nao_regrava(tmp_path):
    ident = identificar(f"{NIF}2026001MBA.xml")
    dados = b"<BA/>"
    sha = hashlib.sha256(dados).hexdigest()
    rel = arquivar(dados, sha, ident, tmp_path)
    antes = (tmp_path / rel).stat().st_mtime_ns
    assert arquivar(dados, sha, ident, tmp_path) == rel
    assert (tmp_path / rel).stat().st_mtime_ns == antes
    assert not list(tmp_path.rglob("*.tmp"))


def _pasta_com_comprimento(base: pathlib.Path, n: int) -> pathlib.Path:
    """Um caminho dentro de `base` com exatamente `n` carateres (a pasta não é criada)."""
    if len(str(base)) > n - 10:
        pytest.skip("a pasta temporária do pytest é longa demais para este teste")
    p = base / ("a" * (n - len(str(base)) - 1))
    assert len(str(p)) == n
    return p


def test_arquivar_caminho_longo_nao_cria_nada(tmp_path):
    """E-061: se o caminho passar de 259 carateres, `ErroArquivo` com a causa e nada criado."""
    pasta = _pasta_com_comprimento(tmp_path, 148)
    pasta.mkdir()
    ident = identificar(f"{NIF}2026010MDDORC.xml")
    dados = b"<DDORC/>"
    with pytest.raises(leitura.ErroArquivo) as erro:
        arquivar(dados, hashlib.sha256(dados).hexdigest(), ident, pasta)
    mensagem = str(erro.value)
    assert "259" in mensagem and "147" in mensagem and "SNCAP_PASTA_ARQUIVO" in mensagem
    assert "Errno" not in mensagem and "FileNotFoundError" not in mensagem
    assert list(pasta.iterdir()) == []


def test_arquivar_no_limite_arquiva(tmp_path):
    """E-061: com 147 carateres cabe (guarda contra um limite mal contado)."""
    pasta = _pasta_com_comprimento(tmp_path, 147)
    pasta.mkdir()
    ident = identificar(f"{NIF}2026010MDDORC.xml")
    dados = b"<DDORC/>"
    sha = hashlib.sha256(dados).hexdigest()
    relativo = arquivar(dados, sha, ident, pasta)
    assert hashlib.sha256((pasta / relativo).read_bytes()).hexdigest() == sha


def test_leitura_com_arquivo_longo_diz_a_causa(tmp_path):
    """E-061: a equipa vê a causa, não "erro inesperado", e não ficam pastas vazias."""
    cfg = dataclasses.replace(config_temporaria(tmp_path), pasta_arquivo=_pasta_com_comprimento(tmp_path, 148))
    fabrica = nova_base(cfg)
    origem = copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    r = ler_entrada(cfg, fabrica, autor="teste")
    assert [n for n, _ in r.erros] == [origem.name]
    mensagem = r.erros[0][1]
    assert "SNCAP_PASTA_ARQUIVO" in mensagem and mensagem != leitura.MENSAGEM_REGISTO
    assert r.novos == []
    assert not cfg.pasta_arquivo.exists() or list(cfg.pasta_arquivo.iterdir()) == []
    with fabrica() as sessao:
        assert sessao.scalar(select(func.count()).select_from(Versao)) == 0
        assert origem.name in _detalhe_da_leitura(sessao)


# 7. auditoria ------------------------------------------------------------------------------

def test_auditoria_da_rececao_e_da_leitura(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    copiar_sintetico("5034501892026001MDTAS.xml", cfg.pasta_entrada)
    (cfg.pasta_entrada / "x_ant.xml").write_bytes(b"x")
    ler_entrada(cfg, fabrica, autor="maria")
    ler_entrada(cfg, fabrica, autor="maria")
    with fabrica() as sessao:
        rececao = sessao.scalars(select(Auditoria).where(Auditoria.acao == "rececao")).all()
        leituras = sessao.scalars(select(Auditoria).where(Auditoria.acao == "leitura_entrada")).all()
        assert len(rececao) == 2 and all(a.autor == "maria" and a.versao_id for a in rececao)
        assert len(leituras) == 2 and all(a.autor == "maria" for a in leituras)
        assert "x_ant.xml" in leituras[0].detalhe and "sem alteração: 2" in leituras[1].detalhe


def test_entrada_nao_e_alterada(tmp_path):
    cfg = config_temporaria(tmp_path)
    fabrica = nova_base(cfg)
    copiar_sintetico("5034501892026001MBA.xml", cfg.pasta_entrada)
    antes = impressoes(cfg.pasta_entrada)
    ler_entrada(cfg, fabrica)
    assert impressoes(cfg.pasta_entrada) == antes
