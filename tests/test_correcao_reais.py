"""F4a, lote 1b (7.8): o formulário DTAS com os DTAS reais de `tests/fixtures_reais/2026_plana/`.

Saltado sem a pasta. Os reais só se lêem: nos testes copiam-se para pastas temporárias. Nenhum valor real entra neste
ficheiro: o que se afirma calcula-se a partir do próprio ficheiro.
"""
from __future__ import annotations

import hashlib
import html
import re
from decimal import Decimal
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient
from lxml import etree
from sqlalchemy import select

import construtores as construtor
from app.core.modelos import Alteracao, Ficheiro, Versao
from app.correcao.definicao import carregar_formularios
from app.correcao.grelha import diferencas, ler, recalcular, valores_editaveis
from app.correcao.xml import gerar
from app.normas.perfis import PERFIS
from app.rececao.nomes import identificar
from app.validacao.niveis import validar
from app.validacao.xsd import validar_xsd
from app.web.main import criar_app
from conftest import config_temporaria

PERFIL = PERFIS["NT2017"]
D = Decimal
UM = D("1.00")
A_111 = ("registos", "DTAS111", "A")
INTERVALOS_ANTIGOS = [
    "IntervalosAntiguidadeDividaVencidaMenor90Dias", "IntervalosAntiguidadeDividaVencidaDe90a180Dias",
    "IntervalosAntiguidadeDividaVencidaDe180a365Dias", "IntervalosAntiguidadeDividaVencidaMaior365Dias",
]


def _dtas_reais(pasta) -> list:
    return sorted(p for p in pasta.iterdir() if p.is_file() and re.fullmatch(r"\d{16}M?DTAS\.xml", p.name, re.I))


def _arvore(caminho_ou_bytes) -> etree._ElementTree:
    dados = caminho_ou_bytes if isinstance(caminho_ou_bytes, bytes) else caminho_ou_bytes.read_bytes()
    return etree.ElementTree(etree.fromstring(dados))


def _nomes_de_elementos(perfil) -> set[str]:
    xsd = etree.parse(str(perfil.pasta_xsd / perfil.xsd_por_tipo["DTAS"])).getroot()
    return {e.get("name") for e in xsd.iter("{http://www.w3.org/2001/XMLSchema}element")}


def _sha(caminho) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


# 33 ---------------------------------------------------------------------------------------------------------


def test_os_10_dtas_reais_abrem_e_recalculam_sem_diferencas(pasta_plana):
    """Fidelidade (C-F4a-1): `ler` não levanta `EstruturaIncompativel`, `recalcular` com os editáveis do próprio
    ficheiro dá zero diferenças face ao que o ficheiro traz e `gerar` sem mudanças devolve os bytes do ficheiro
    (E-129). Só `app/correcao/`, sobre os bytes, sem base."""
    reais = _dtas_reais(pasta_plana)
    assert len(reais) == 10, [p.name for p in reais]
    assert sum(p.name[9:13] == "2025" for p in reais) == 1 and sum(p.name[9:13] == "2026" for p in reais) == 9
    formulario = carregar_formularios(PERFIL)["DTAS"]
    for caminho in reais:
        lidos = ler(formulario, PERFIL, _arvore(caminho))
        assert len(lidos) == (20 + 14 + 2) * 11, caminho.name
        recalculados = recalcular(formulario, PERFIL, valores_editaveis(formulario, lidos))
        assert diferencas(lidos, recalculados) == [], caminho.name
        assert set(lidos) <= set(recalculados), caminho.name
        dados = caminho.read_bytes()
        assert gerar(dados, formulario, lidos, lidos) == dados, caminho.name  # reprodução byte a byte


# 34 ---------------------------------------------------------------------------------------------------------


def _campos(pagina: str) -> dict[str, str]:
    return {n: html.unescape(v) for n, v in re.findall(r'name="(v:[^"]+)" value="([^"]*)"', pagina)}


@pytest.mark.p40
def test_ponta_a_ponta_com_um_dtas_real_de_2026(pasta_plana, tmp_path):
    real = next(p for p in _dtas_reais(pasta_plana) if p.name[9:13] == "2026")
    sha_real, tamanho_real = _sha(real), real.stat().st_size
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    copia = config.pasta_entrada / real.name
    copia.write_bytes(real.read_bytes())
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    assert cliente.post("/ler-entrada").status_code == 303
    with app.state.fabrica() as sessao:
        ficheiro = sessao.scalars(select(Ficheiro)).one()
        ficheiro_id = ficheiro.id
        assert ficheiro.tipo == "DTAS" and ficheiro.perfil == "NT2017"
        assert ficheiro.estado in ("VALIDO", "COM_AVISOS"), ficheiro.estado  # abre sem erros de estrutura
        assert sessao.scalars(select(Versao)).one().sha256 == sha_real

    # GET: o formulário abre sem diferenças face ao SAP nem alterações por gravar
    r = cliente.get(f"/ficheiros/{ficheiro_id}/formulario")
    assert r.status_code == 200
    pagina = r.text
    assert "Sem diferenças face ao SAP." in pagina and 'data-sujo="0"' in pagina
    campos = _campos(pagina)
    assert len(campos) == 140

    # [A] de DTAS111 = valor lido do ficheiro + 1.00 (calculado aqui a partir do próprio ficheiro)
    formulario = carregar_formularios(PERFIL)["DTAS"]
    lidos = ler(formulario, PERFIL, _arvore(real))
    antes = lidos[A_111]
    novo = antes + UM
    assert campos["v:DTAS111:A"] == f"{antes:.2f}"

    # calcular: [F] e [H] da linha, [A], [F] e [H] de DTAS11 e de DTAS1 e a Soma sobem 1.00
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario/calcular",
        json={"versao_base": 1, "valores": {"DTAS111:A": f"{novo:.2f}"}},
    )
    assert r.status_code == 200
    j = r.json()
    soma_antes = {
        col: sum((lidos[("macros", m, col)] for m in ("DTAS1", "DTAS2")), D("0")) for col in ("A", "F", "H")
    }
    sobem = [
        ("registos", "DTAS111", "A"), ("registos", "DTAS111", "F"), ("registos", "DTAS111", "H"),
        ("agregadoras", "DTAS11", "A"), ("agregadoras", "DTAS11", "F"), ("agregadoras", "DTAS11", "H"),
        ("macros", "DTAS1", "A"), ("macros", "DTAS1", "F"), ("macros", "DTAS1", "H"),
    ]
    for celula in sobem:
        c = j["celulas"][":".join(celula)]
        assert D(c["valor"]) == lidos[celula] + UM and c["difere"] is True and D(c["sap"]) == lidos[celula], celula
    for col in ("A", "F", "H"):
        c = j["celulas"][f"soma:SOMA:{col}"]
        assert D(c["valor"]) == soma_antes[col] + UM and c["difere"] is True, col
    assert j["por_gravar"] == 9 and j["erros"] == {}
    regras = {x["codigo"]: x["resultado"] for x in j["regras"]}
    assert [regras[c] for c in ("DTAS-001", "DTAS-002", "DTAS-005")] == ["passou"] * 3
    assert regras["DTAS-003"] == regras["DTAS-004"] == "nao_verificada"

    # gravar com justificação
    campos["v:DTAS111:A"] = f"{novo:.2f}".replace(".", ",")
    corpo = urlencode(
        [("versao_base", "1"), ("justificacao", "Correção de teste."), *campos.items(), ("acao", "gravar")]
    )
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario", content=corpo,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{ficheiro_id}"

    with app.state.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v2.origem, v2.nome) == ("CORRECAO", real.name) and v2.sha256 != sha_real
        arquivado = config.pasta_arquivo / v2.caminho_arquivo
        dados = arquivado.read_bytes()
        assert hashlib.sha256(dados).hexdigest() == v2.sha256
        # o original arquivado, com o SHA-256 do ficheiro real
        assert v1.sha256 == sha_real
        assert hashlib.sha256((config.pasta_arquivo / v1.caminho_arquivo).read_bytes()).hexdigest() == sha_real
        alteracoes = sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v2.id)).all()
        assert len(alteracoes) == 9
        assert sorted(a.tipo for a in alteracoes) == ["calculado"] * 8 + ["editado"]
        assert {a.justificacao for a in alteracoes} == {"Correção de teste."}
        assert sessao.scalars(select(Ficheiro)).one().estado in ("VALIDO", "COM_AVISOS")

    # a versão gravada passa no XSD de trabalho do NT2017, com DTAS-001, 002 e 005 a passar
    arvore = _arvore(dados)
    assert validar_xsd(arvore, PERFIL, "DTAS") == []
    relatorio = validar(dados, identificar(real.name))
    assert [o for o in relatorio.ocorrencias if o.nivel in (1, 2) and o.tipo == "erro"] == []
    resultados = {r.codigo: r.resultado for r in relatorio.resultados_regras}
    assert [resultados[c] for c in ("DTAS-001", "DTAS-002", "DTAS-005")] == ["passou"] * 3
    # os quatro intervalos antigos presentes e nenhum elemento que só exista no XSD do NT2026
    raiz = arvore.getroot()
    for nome in INTERVALOS_ANTIGOS:
        assert len(raiz.findall(f"Registos/Registo/{nome}")) == 20
        assert len(raiz.findall(f"Resumo/ResumoRubricaAgregadora/Total{nome}")) == 14
        assert len(raiz.findall(f"Resumo/ResumoMacroRubrica/Total{nome}")) == 2
    do_perfil = _nomes_de_elementos(PERFIL)
    so_da_nt2026 = _nomes_de_elementos(PERFIS["NT2026"]) - do_perfil
    assert so_da_nt2026  # há elementos que só existem na outra norma
    usados = {e.tag for e in raiz.iter(tag=etree.Element)}
    assert usados <= do_perfil and not usados & so_da_nt2026
    # a forma do ficheiro real mantém-se (E-129), tudo comparado a partir do próprio ficheiro: o que vem antes da
    # etiqueta de abertura da raiz, os CRLF e, a voltar aos valores do ficheiro, os bytes do ficheiro real
    original = real.read_bytes()
    inicio = original.index(b"<DTAS")
    assert dados[:inicio] == original[:inicio]
    assert dados.count(b"\r\n") == original.count(b"\r\n")
    assert dados.count(b"\n") == dados.count(b"\r\n")  # nenhum LF sozinho
    assert gerar(dados, formulario, ler(formulario, PERFIL, arvore), lidos) == original
    # os valores novos são os esperados, calculados a partir do ficheiro real
    gravados = ler(formulario, PERFIL, arvore)
    for celula in sobem:
        assert gravados[celula] == lidos[celula] + UM, celula
    esperadas = set(sobem)
    assert {c for c, v in gravados.items() if v != lidos[c]} == esperadas

    # o relatório mostra a versão e as alterações
    texto = cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert "CORRECAO" in texto and "Alterações desta versão" in texto

    # a cópia na `entrada` temporária e o ficheiro real intactos
    assert _sha(copia) == sha_real and copia.stat().st_size == tamanho_real
    assert _sha(real) == sha_real and real.stat().st_size == tamanho_real


# --- lote 2: o formulário DDORC com os DDORC reais ---------------------------------------------------------------

DDORC_N1 = "N1"
# a lista do teste 56 (P-14): nomes de campos e contagens, nunca valores. Fontes: o protótipo do planeador de
# 2026-12-01 (docs/planos/F4a_lotes2e3_plano.md 2.1), repetido aqui pelo `ler` sobre os dois ficheiros.
OUTUBRO_REPRODUZIDAS = {("registos", "R6", "N1"), ("registos", "ROT1", "N1")}
OUTUBRO_IGUAIS_AO_FINAL = OUTUBRO_REPRODUZIDAS | {
    ("agregadoras", a, "N1") for a in ("RA02", "RA04", "RA06", "DA07", "DA11", "DA14")
}
OUTUBRO_SO_LEITURA_MUDADAS = {
    ("registos", "RI01", "RG"), ("agregadoras", "RA01", "RG"),
    *{("agregadoras", a, "EMPR") for a in ("DA06", "DA07", "DA09", "DA11", "DA12", "DA13")},
    ("agregadoras", "DA12", "RP"), ("agregadoras", "DA12", "UE"), ("agregadoras", "DA12", "TOTAL"),
}
OUTUBRO_CALCULADAS_DIFERENTES = {("agregadoras", a, "N1") for a in ("DA06", "DA08", "DA09", "DA12", "DA13")}


def _ddorc_reais(pasta) -> list:
    return sorted(p for p in pasta.iterdir() if p.is_file() and re.fullmatch(r"\d{16}MDDORC(_ant)?\.xml", p.name))


# 55 --------------------------------------------------------------------------------------------------------------


def test_os_10_ddorc_reais_abrem_recalculam_so_em_calculadas_e_reproduzem_os_bytes(pasta_plana):
    reais = _ddorc_reais(pasta_plana)
    assert len(reais) == 10, [p.name for p in reais]
    formulario = carregar_formularios(PERFIL)["DDORC"]
    calculadas = set(formulario.calculadas)
    diferencas_por_ficheiro = {}
    for caminho in reais:
        dados = caminho.read_bytes()
        lidos = ler(formulario, PERFIL, _arvore(dados))
        assert len(lidos) == 97 * 7, caminho.name
        recalculados = recalcular(formulario, PERFIL, valores_editaveis(formulario, lidos), lidos)
        mudadas = {c for c, _, _ in diferencas(lidos, recalculados)}
        assert mudadas <= calculadas, (caminho.name, sorted(mudadas - calculadas))  # nunca numa célula só de leitura
        assert gerar(dados, formulario, lidos, lidos) == dados, caminho.name  # reprodução byte a byte
        com_assinatura_b = b'standalone="yes"' in dados[:100]  # a assinatura B (L6 2.1.3): decide-se pelos bytes
        if not com_assinatura_b:
            assert not mudadas, caminho.name  # S10: um DDORC da assinatura A tem de fechar pela tabela
        else:
            diferencas_por_ficheiro[caminho.name[13:16]] = len(mudadas)
    # só os editados à mão não fecham, e só na coluna n-1 das agregadoras (D-39; plano 2.1, consequência 5)
    assert diferencas_por_ficheiro == {"001": 3, "002": 6, "010": 5}


# 56 --------------------------------------------------------------------------------------------------------------


def test_outubro_o_formulario_reproduz_as_alteracoes_do_final_que_cabem_nas_celulas_editaveis(pasta_plana, tmp_path, capsys):
    from app.correcao import gravacao
    from app.rececao.leitura import ler_entrada
    from conftest import nova_base

    ant = pasta_plana / "5034501892026010MDDORC_ant.xml"
    final = pasta_plana / "5034501892026010MDDORC.xml"
    sha_ant, sha_final = _sha(ant), _sha(final)
    formulario = carregar_formularios(PERFIL)["DDORC"]
    do_ant = ler(formulario, PERFIL, _arvore(ant))
    do_final = ler(formulario, PERFIL, _arvore(final))
    campos_do_final = {c for c in do_ant if do_ant[c] != do_final[c]}
    assert len(campos_do_final) == 23
    editaveis = set(formulario.editaveis)
    alteracoes_editaveis = {c for c in campos_do_final if c in editaveis}
    assert alteracoes_editaveis == OUTUBRO_REPRODUZIDAS  # S12

    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    copia = config.pasta_entrada / final.name  # o `_ant` com o nome oficial
    copia.write_bytes(ant.read_bytes())
    fabrica = nova_base(config)
    ler_entrada(config, fabrica, autor="teste")
    with fabrica() as sessao:
        ficheiro = sessao.scalars(select(Ficheiro)).one()
        ficheiro_id = ficheiro.id
        assert (ficheiro.tipo, ficheiro.perfil) == ("DDORC", "NT2017")
    entradas = {c: f"{do_final[c]:.2f}" for c in alteracoes_editaveis}
    resultado = gravacao.gravar(config, fabrica, ficheiro_id, 1, entradas, "Reprodução do final de outubro.", "teste")
    assert resultado.gravado, resultado.recusa
    with fabrica() as sessao:
        v1 = sessao.scalars(select(Versao).where(Versao.numero == 1)).one()
        v2 = sessao.scalars(select(Versao).where(Versao.numero == 2)).one()
        dados = (config.pasta_arquivo / v2.caminho_arquivo).read_bytes()
        sha_v1_no_arquivo = hashlib.sha256((config.pasta_arquivo / v1.caminho_arquivo).read_bytes()).hexdigest()
    corrigido = ler(formulario, PERFIL, _arvore(dados))

    # (1) as alterações do final em células editáveis ficam iguais ao final
    assert all(corrigido[c] == do_final[c] for c in alteracoes_editaveis)
    # (2) nenhuma célula só de leitura mudou face ao `_ant`
    assert all(corrigido[c] == do_ant[c] for c in formulario.so_leitura)
    # (3) cada diferença face ao final é ou uma célula só de leitura que o final mudou, ou uma calculada
    diferentes = {c for c in corrigido if corrigido[c] != do_final[c]}
    iguais_dos_23 = {c for c in campos_do_final if corrigido[c] == do_final[c]}
    so_leitura = diferentes & set(formulario.so_leitura)
    calculadas = diferentes & set(formulario.calculadas)
    assert diferentes == so_leitura | calculadas  # S12: nenhuma diferença fora dos dois grupos
    assert (len(alteracoes_editaveis), len(iguais_dos_23), len(so_leitura), len(calculadas)) == (2, 8, 11, 5)  # S12
    assert iguais_dos_23 == OUTUBRO_IGUAIS_AO_FINAL
    assert so_leitura == OUTUBRO_SO_LEITURA_MUDADAS and calculadas == OUTUBRO_CALCULADAS_DIFERENTES
    # (4) DDORC-003 a 010 e 012 passam; o XSD do NT2017 sem erros
    assert validar_xsd(_arvore(dados), PERFIL, "DDORC") == []
    relatorio = validar(dados, identificar(final.name))
    resultados = {r.codigo: r.resultado for r in relatorio.resultados_regras}
    assert [resultados[f"DDORC-0{n:02d}"] for n in (3, 4, 5, 6, 7, 8, 9, 10, 12)] == ["passou"] * 9
    # a lista para a pessoa: só nomes de campos e contagens
    def nomes(celulas):
        return ", ".join(f"{b[0]}:{c}/{col}" for b, c, col in sorted(celulas))

    print(
        "\nOUTUBRO (DDORC 010): campos alterados pelo final = 23; "
        f"alterações aplicadas pelo formulário = {len(alteracoes_editaveis)} [{nomes(alteracoes_editaveis)}]; "
        f"campos iguais ao final = {len(iguais_dos_23)} [{nomes(iguais_dos_23)}]; "
        f"diferenças face ao final = {len(diferentes)}: só de leitura que o final mudou = {len(so_leitura)} "
        f"[{nomes(so_leitura)}]; calculadas na coluna n-1 = {len(calculadas)} [{nomes(calculadas)}]"
    )
    # os reais intactos
    assert _sha(ant) == sha_ant and _sha(final) == sha_final
    # a cópia na `entrada` temporária e o ficheiro da versão 1 no arquivo (E-154)
    assert _sha(copia) == sha_ant and sha_v1_no_arquivo == sha_ant


# 57 --------------------------------------------------------------------------------------------------------------


def test_ponta_a_ponta_com_um_ddorc_real_de_2026_da_assinatura_a(pasta_plana, tmp_path):
    real = next(p for p in _ddorc_reais(pasta_plana) if p.name.endswith("003MDDORC.xml"))
    original = real.read_bytes()
    assert b'standalone="yes"' not in original[:100]
    sha_real, tamanho_real = _sha(real), real.stat().st_size
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    copia = config.pasta_entrada / real.name
    copia.write_bytes(original)
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    assert cliente.post("/ler-entrada").status_code == 303
    with app.state.fabrica() as sessao:
        ficheiro = sessao.scalars(select(Ficheiro)).one()
        ficheiro_id = ficheiro.id
        assert ficheiro.tipo == "DDORC" and ficheiro.perfil == "NT2017"
        assert ficheiro.estado in ("VALIDO", "COM_AVISOS"), ficheiro.estado
        assert sessao.scalars(select(Versao)).one().sha256 == sha_real
    r = cliente.get(f"/ficheiros/{ficheiro_id}/formulario")
    assert r.status_code == 200
    pagina = r.text
    assert "Sem diferenças face ao SAP." in pagina and 'data-sujo="0"' in pagina
    campos = _campos(pagina)
    assert len(campos) == 76 and all(n.endswith(":N1") for n in campos)

    formulario = carregar_formularios(PERFIL)["DDORC"]
    lidos = ler(formulario, PERFIL, _arvore(real))
    r6 = ("registos", "R6", DDORC_N1)
    novo = lidos[r6] + UM
    assert campos["v:R6:N1"] == f"{lidos[r6]:.2f}"
    sobem = [("agregadoras", a, DDORC_N1) for a in ("RA02", "RA04", "RA06", "DA06", "DA07", "DA09", "DA11", "DA13", "DA14")]
    sobem = [("registos", "R6", DDORC_N1), *sobem]
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario/calcular", json={"versao_base": 1, "valores": {"R6:N1": f"{novo:.2f}"}}
    )
    assert r.status_code == 200
    j = r.json()
    for celula in sobem:
        c = j["celulas"][":".join(celula)]
        assert D(c["valor"]) == lidos[celula] + UM and c["difere"] is True and D(c["sap"]) == lidos[celula], celula
    assert j["por_gravar"] == 10 and j["erros"] == {}
    regras = {x["codigo"]: x["resultado"] for x in j["regras"]}
    assert [regras[f"DDORC-0{n:02d}"] for n in (3, 4, 5, 6, 7, 8, 9, 10, 12)] == ["passou"] * 9

    campos["v:R6:N1"] = f"{novo:.2f}".replace(".", ",")
    corpo = urlencode([("versao_base", "1"), ("justificacao", "Correção de teste."), *campos.items(), ("acao", "gravar")])
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario", content=corpo,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{ficheiro_id}"
    with app.state.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v2.origem, v2.nome) == ("CORRECAO", real.name) and v2.sha256 != sha_real and v1.sha256 == sha_real
        dados = (config.pasta_arquivo / v2.caminho_arquivo).read_bytes()
        assert hashlib.sha256(dados).hexdigest() == v2.sha256
        assert hashlib.sha256((config.pasta_arquivo / v1.caminho_arquivo).read_bytes()).hexdigest() == sha_real
        alteracoes = sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v2.id)).all()
        assert len(alteracoes) == 10 and sorted(a.tipo for a in alteracoes) == ["calculado"] * 9 + ["editado"]
        assert sessao.scalars(select(Ficheiro)).one().estado in ("VALIDO", "COM_AVISOS")
    arvore = _arvore(dados)
    assert validar_xsd(arvore, PERFIL, "DDORC") == []
    relatorio = validar(dados, identificar(real.name))
    assert [o for o in relatorio.ocorrencias if o.nivel in (1, 2) and o.tipo == "erro"] == []
    resultados = {r.codigo: r.resultado for r in relatorio.resultados_regras}
    assert [resultados[f"DDORC-0{n:02d}"] for n in (3, 4, 5, 6, 7, 8, 9, 10, 12)] == ["passou"] * 9
    # a forma do ficheiro real mantém-se (E-129), comparada com o próprio ficheiro
    inicio = original.index(b"<DDORC")
    assert dados[:inicio] == original[:inicio]
    assert dados.count(b"\r\n") == original.count(b"\r\n") and dados.count(b"\n") == original.count(b"\n")
    gravados = ler(formulario, PERFIL, arvore)
    assert gerar(dados, formulario, gravados, lidos) == original
    assert {c for c, v in gravados.items() if v != lidos[c]} == set(sobem)
    for celula in sobem:
        assert gravados[celula] == lidos[celula] + UM, celula
    assert "CORRECAO" in cliente.get(f"/ficheiros/{ficheiro_id}").text
    assert _sha(copia) == sha_real and copia.stat().st_size == tamanho_real
    assert _sha(real) == sha_real and real.stat().st_size == tamanho_real


# --- lote 3: o formulário DFC com os DFC reais -------------------------------------------------------------------


def _dfc_reais(pasta) -> list:
    return sorted(p for p in pasta.iterdir() if p.is_file() and re.fullmatch(r"\d{16}MDFC\.xml", p.name))


# 65 --------------------------------------------------------------------------------------------------------------


def test_os_9_dfc_reais_abrem_com_o_espelho_igual_e_reproduzem_os_bytes(pasta_plana):
    reais = _dfc_reais(pasta_plana)
    assert len(reais) == 9, [p.name for p in reais]
    formulario = carregar_formularios(PERFIL)["DFC"]
    for caminho in reais:
        dados = caminho.read_bytes()
        lidos = ler(formulario, PERFIL, _arvore(dados))  # não levanta: o espelho coincide com os registos
        assert len(lidos) == (43 + 12) * 2, caminho.name
        recalculados = recalcular(formulario, PERFIL, valores_editaveis(formulario, lidos), lidos)
        assert diferencas(lidos, recalculados) == [], caminho.name  # S10
        assert gerar(dados, formulario, lidos, lidos) == dados, caminho.name


# 66 --------------------------------------------------------------------------------------------------------------


def test_ponta_a_ponta_com_um_dfc_real_de_2026(pasta_plana, tmp_path):
    real = next(p for p in _dfc_reais(pasta_plana) if p.name.endswith("003MDFC.xml"))
    original = real.read_bytes()
    sha_real, tamanho_real = _sha(real), real.stat().st_size
    config = config_temporaria(tmp_path)
    config.pasta_entrada.mkdir(parents=True)
    copia = config.pasta_entrada / real.name
    copia.write_bytes(original)
    app = criar_app(config)
    cliente = TestClient(app, follow_redirects=False)
    assert cliente.post("/ler-entrada").status_code == 303
    with app.state.fabrica() as sessao:
        ficheiro = sessao.scalars(select(Ficheiro)).one()
        ficheiro_id = ficheiro.id
        assert ficheiro.tipo == "DFC" and ficheiro.perfil == "NT2017"
        assert ficheiro.estado in ("VALIDO", "COM_AVISOS"), ficheiro.estado
    r = cliente.get(f"/ficheiros/{ficheiro_id}/formulario")
    assert r.status_code == 200
    pagina = r.text
    assert "Sem diferenças face ao SAP." in pagina and 'data-sujo="0"' in pagina
    campos = _campos(pagina)
    assert sorted(campos) == ["v:DFCX08:N1", "v:DFCX09:N1"]

    formulario = carregar_formularios(PERFIL)["DFC"]
    lidos = ler(formulario, PERFIL, _arvore(real))
    x08 = ("agregadoras", "DFCX08", "N1")
    novo = lidos[x08] + UM
    assert campos["v:DFCX08:N1"] == f"{lidos[x08]:.2f}"
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario/calcular", json={"versao_base": 1, "valores": {"DFCX08:N1": f"{novo:.2f}"}}
    )
    assert r.status_code == 200
    j = r.json()
    assert [k for k, c in j["celulas"].items() if c["difere"]] == ["agregadoras:DFCX08:N1"]
    assert j["por_gravar"] == 1 and j["erros"] == {}
    assert {x["codigo"]: x["resultado"] for x in j["regras"]}["DFC-004"] == "passou"

    campos["v:DFCX08:N1"] = f"{novo:.2f}".replace(".", ",")
    corpo = urlencode([("versao_base", "1"), ("justificacao", "Correção de teste."), *campos.items(), ("acao", "gravar")])
    r = cliente.post(
        f"/ficheiros/{ficheiro_id}/formulario", content=corpo,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 303 and r.headers["location"] == f"/ficheiros/{ficheiro_id}"
    with app.state.fabrica() as sessao:
        v1, v2 = sessao.scalars(select(Versao).order_by(Versao.numero)).all()
        assert (v2.origem, v2.nome) == ("CORRECAO", real.name) and v1.sha256 == sha_real and v2.sha256 != sha_real
        dados = (config.pasta_arquivo / v2.caminho_arquivo).read_bytes()
        assert hashlib.sha256(dados).hexdigest() == v2.sha256
        assert hashlib.sha256((config.pasta_arquivo / v1.caminho_arquivo).read_bytes()).hexdigest() == sha_real
        alteracoes = sessao.scalars(select(Alteracao).where(Alteracao.versao_id == v2.id)).all()
        assert [a.tipo for a in alteracoes] == ["editado"]
        assert alteracoes[0].campo == "Resumo/ResumoRubricaAgregadora[RubricaAgregadora=DFCX08]/TotalAnoAnterior"
    arvore = _arvore(dados)
    assert validar_xsd(arvore, PERFIL, "DFC") == []
    relatorio = validar(dados, identificar(real.name))
    assert [o for o in relatorio.ocorrencias if o.nivel in (1, 2) and o.tipo == "erro"] == []
    assert {r.codigo: r.resultado for r in relatorio.resultados_regras}["DFC-004"] == "passou"
    # a forma do ficheiro real mantém-se (E-129), comparada com o próprio ficheiro
    inicio = original.index(b"<DFC")
    assert dados[:inicio] == original[:inicio]
    assert dados.count(b"\r\n") == original.count(b"\r\n") and dados.count(b"\n") == original.count(b"\n")
    gravados = ler(formulario, PERFIL, arvore)
    assert gerar(dados, formulario, gravados, lidos) == original
    assert {c for c, v in gravados.items() if v != lidos[c]} == {x08} and gravados[x08] == novo
    assert _sha(copia) == sha_real and copia.stat().st_size == tamanho_real
    assert _sha(real) == sha_real and real.stat().st_size == tamanho_real
