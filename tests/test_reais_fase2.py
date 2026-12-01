"""Fase 2: os 99 reportes reais pelo catálogo do NT2017 (PLANO 8; testes 1 a 4, o 3 do lote 2a).

Saltado sem `tests/fixtures_reais/`. Com a pasta presente, falha se faltar o registo de análise: cria-se com
`python scripts\\validar_reais.py --registo`. Nenhum valor real entra neste ficheiro.
"""
from __future__ import annotations

import importlib.util
import sys

import pytest

from conftest import RAIZ

REGISTO = RAIZ / "tests" / "fixtures_reais" / "fase2_nt2017" / "analise_nt2017.tsv"


def _carregar_script():
    # `scripts` não é um pacote (I-01): carrega-se por caminho e regista-se em `sys.modules`
    nome = "validar_reais_script"
    if nome in sys.modules:
        return sys.modules[nome]
    spec = importlib.util.spec_from_file_location(nome, RAIZ / "scripts" / "validar_reais.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(scope="module")
def script():
    return _carregar_script()


@pytest.fixture(scope="module")
def validados(pasta_plana, script):
    resultado, ignorados = script.validar_pasta(pasta_plana)
    assert len(ignorados) == 47
    return resultado


def test_99_reportes_validam_sem_excecao_e_sem_ocorrencias_de_nivel_1_ou_2(validados):
    assert len(validados) == 99
    for nome, v in validados.items():
        assert v.relatorio.perfil == "NT2017", nome
        assert v.relatorio.nivel_parado is None, nome
        assert [o for o in v.relatorio.ocorrencias if o.nivel in (1, 2)] == [], nome
        assert v.relatorio.estado in ("VALIDO", "COM_AVISOS", "COM_ERROS"), nome
        assert v.relatorio.resultados_regras, nome


def test_ocorrencias_de_nivel_3_e_app_igualam_o_registo_de_analise(validados, script, pasta_plana):
    assert REGISTO.is_file(), "falta o registo de análise: python scripts\\validar_reais.py --registo"
    contagem = script.combinacoes(validados)
    existentes = script.ler_registo(REGISTO)
    esperadas = {chave for chave, campos in existentes.items() if campos[5] != script.DESAPARECIDA}
    novas = sorted(set(contagem) - esperadas)
    desaparecidas = sorted(esperadas - set(contagem))
    assert not novas, f"ocorrências novas (listar com --registo e levar à pessoa): {novas}"
    assert not desaparecidas, f"combinações que deixaram de ocorrer (levar à pessoa): {desaparecidas}"


def test_aplicacao_reproduz_os_avisos_dos_relatorios_reais_do_s3cp(validados, script, pasta_plana):
    """Lote 2a (PLANO 8, teste 3): DOREC-001 nos DOREC de 008, 009 e 010 e DODES-037 nos DODES de 008, 009 e 010."""
    from lxml import etree

    contagem = script.combinacoes(validados)
    for periodo in ("008", "009", "010"):
        for tipo, codigo in (("DOREC", "DOREC-001"), ("DODES", "DODES-037")):
            nome = f"5034501892026{periodo}M{tipo}.xml"
            assert contagem[(nome, codigo, "aviso")] >= 1, (nome, codigo)
            # o relatório do S3CP desse ficheiro traz esse aviso e nenhum outro código de regra
            relatorio = next(p for p in sorted(pasta_plana.iterdir()) if p.name == f"5034501892026{periodo}M{tipo}_RELATORIO.XML")
            raiz = etree.fromstring(relatorio.read_bytes())
            codigos_do_s3cp = {
                (x.findtext("NumeroDaRegra") or "").strip()
                for x in raiz.findall("Registos/Registo")
                if (x.findtext("NumeroDaRegra") or "").strip() != "0"
            }
            nossos = {c for (n, c, _t) in contagem if n == nome}
            assert codigos_do_s3cp == {codigo} == nossos, (nome, codigos_do_s3cp, nossos)


def test_nenhuma_regra_nivel_3_com_erro_interno_nos_reais(validados):
    for nome, v in validados.items():
        for r in v.relatorio.resultados_regras:
            assert "erro interno" not in (r.motivo or ""), (nome, r.codigo)
        for o in v.relatorio.ocorrencias:  # nem nas verificações da aplicação (sem linha de resultado)
            assert "erro interno" not in o.mensagem, (nome, o.codigo)


def test_so_o_script_escreve_e_so_em_fixtures_reais(script, tmp_path):
    from pathlib import Path

    with pytest.raises(SystemExit):
        script.verificar_destino(tmp_path / "fora")
    with pytest.raises(SystemExit):
        script.verificar_destino(Path(RAIZ) / "docs")
    assert script.verificar_destino(script.DESTINO).name == "fase2_nt2017"


def test_registo_so_acrescenta_nunca_altera(script, tmp_path):
    from collections import Counter

    caminho = tmp_path / "analise.tsv"
    chave_a = ("A.xml", "DAPL-002", "erro")
    chave_b = ("B.xml", "DAPL-002", "erro")
    novas, desaparecidas = script.atualizar_registo(caminho, Counter({chave_a: 2}), {"a.xml": "aceite"})
    assert novas == [chave_a] and desaparecidas == []
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    assert linhas[1].split("\t")[4:6] == ["aceite", "por analisar"]
    # a pessoa decide: o estado muda na coluna, à mão
    caminho.write_text(caminho.read_text(encoding="utf-8").replace("por analisar", "regra a rever"), encoding="utf-8")
    antes = caminho.read_bytes()
    novas, desaparecidas = script.atualizar_registo(caminho, Counter({chave_b: 1}), {})
    assert novas == [chave_b] and desaparecidas == [chave_a]
    depois = caminho.read_bytes()
    assert depois.startswith(antes)  # só se acrescentou
    assert depois[len(antes):].decode("utf-8").split("\t")[4:6] == ["sem relatório", "por analisar"]
