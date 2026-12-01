"""Validação de nível 1: nomenclatura e cabeçalho (T1.7; F1-D5).

Os códigos `APP-NOM-xx` são verificações da aplicação sem regra correspondente na norma:
nunca aparecem como regras da norma.
"""
from __future__ import annotations

import re
from functools import lru_cache

from lxml import etree

from app.normas.perfis import PERFIS, Perfil, perfil_para_ano
from app.rececao.nomes import IdentificacaoNome
from app.validacao.ocorrencias import AVISO, ERRO, Ocorrencia

NIF_EDIA = "503450189"
NIVEL = 1

_CAMPOS_CABECALHO = ("Entidade", "Ano", "Periodicidade", "Periodo")


@lru_cache(maxsize=None)
def _pares_periodo(codigo_perfil: str) -> frozenset[tuple[str, str]]:
    """Pares (Periodo, Periodicidade) da tabela `Periodo` copiada do perfil."""
    perfil = PERFIS[codigo_perfil]
    raiz = etree.parse(str(perfil.pasta_tabelas / perfil.tabela_periodo)).getroot()
    pares = set()
    for bloco in raiz.iter("Periodos"):
        periodo = (bloco.findtext("Periodo") or "").strip()
        periodicidade = (bloco.findtext("Periodicidade") or "").strip()
        if periodo and periodicidade:
            pares.add((periodo, periodicidade))
    return frozenset(pares)


def _o(codigo: str, tipo: str, mensagem: str, caminho: str | None = None) -> Ocorrencia:
    return Ocorrencia(nivel=NIVEL, codigo=codigo, tipo=tipo, mensagem=mensagem, caminho=caminho)


def _regista_nao_verificadas(
    nao_verificadas: dict[str, str],
    entidade: str | None,
    periodo: str | None,
    periodicidade: str | None,
) -> None:
    """Regista as VG de nível 1 que as verificações saltadas deixaram por fazer (F2-T11, E-075)."""
    motivo_sd = None
    if periodicidade in ("S", "D"):
        motivo_sd = (
            f"Não verificada: a periodicidade {periodicidade} não é aceite pela aplicação (ver APP-NOM-02)"
        )
    if periodicidade is None:
        nao_verificadas["VG-009"] = "Não verificada: o cabeçalho não tem Periodicidade (ver VG-000)"
    elif motivo_sd:
        nao_verificadas["VG-009"] = motivo_sd
    em_falta = [c for c, v in (("Periodo", periodo), ("Periodicidade", periodicidade)) if v is None]
    if em_falta:
        nao_verificadas["VG-019"] = f"Não verificada: o cabeçalho não tem {', '.join(em_falta)} (ver VG-000)"
    elif motivo_sd:
        nao_verificadas["VG-019"] = motivo_sd
    if entidade is None:
        nao_verificadas["VG-020"] = (
            "Não verificada: o cabeçalho não tem Entidade (ver VG-000); "
            "só se comparou o NIF do nome do ficheiro"
        )


def validar_nomenclatura(
    raiz_xml: etree._Element | None,
    erro_leitura: str | None,
    ident: IdentificacaoNome,
    *,
    nao_verificadas: dict[str, str] | None = None,
) -> tuple[list[Ocorrencia], Perfil | None]:
    """`nao_verificadas`, se dado, recebe código -> motivo das VG que este nível não chegou a verificar
    (só quando há perfil). Não altera as ocorrências nem o retorno."""
    ocorrencias: list[Ocorrencia] = []

    # N1: XML bem formado
    if raiz_xml is None:
        posicao = re.search(r"line (\d+), column (\d+)", erro_leitura or "")
        if posicao:
            mensagem = (
                f"O ficheiro não é um XML bem formado (erro de sintaxe na linha {posicao.group(1)}, "
                f"coluna {posicao.group(2)})."
            )
            linha = int(posicao.group(1))
        else:
            mensagem = "O ficheiro não é um XML bem formado."
            linha = None
        return [
            Ocorrencia(
                nivel=NIVEL,
                codigo="VG-000",
                tipo=ERRO,
                mensagem=mensagem,
                linha=linha,
                detalhe_tecnico=erro_leitura,
            )
        ], None

    # N2: cabeçalho com os quatro campos
    cabecalho = raiz_xml.find("Cabecalho")
    valores: dict[str, str | None] = {c: None for c in _CAMPOS_CABECALHO}
    if cabecalho is None:
        ocorrencias.append(_o("VG-000", ERRO, "O ficheiro não tem o elemento Cabecalho.", "/" + raiz_xml.tag))
        em_falta = list(_CAMPOS_CABECALHO)
    else:
        em_falta = []
        for campo in _CAMPOS_CABECALHO:
            texto = (cabecalho.findtext(campo) or "").strip()
            if texto:
                valores[campo] = texto
            else:
                em_falta.append(campo)
        if em_falta:
            ocorrencias.append(
                _o(
                    "VG-000",
                    ERRO,
                    "O Cabecalho não tem, ou tem vazio, o elemento: " + ", ".join(em_falta) + ".",
                    f"/{raiz_xml.tag}/Cabecalho",
                )
            )

    entidade, ano_txt = valores["Entidade"], valores["Ano"]
    periodo, periodicidade = valores["Periodo"], valores["Periodicidade"]

    # N3, N4: NIF
    if entidade is not None and entidade != NIF_EDIA:
        ocorrencias.append(
            _o("VG-020", ERRO, f"A Entidade do cabeçalho ({entidade}) não é o NIF da EDIA ({NIF_EDIA}).",
               f"/{raiz_xml.tag}/Cabecalho/Entidade")
        )
    if ident.nif != NIF_EDIA:
        ocorrencias.append(
            _o("VG-020", ERRO, f"O NIF do nome do ficheiro ({ident.nif}) não é o NIF da EDIA ({NIF_EDIA}).")
        )

    # N5: Ano inteiro; decide o perfil
    perfil: Perfil | None = None
    ano: int | None = None
    if ano_txt is not None:
        if re.fullmatch(r"[0-9]+", ano_txt):
            ano = int(ano_txt)
            perfil = perfil_para_ano(ano)
        else:
            ocorrencias.append(
                _o("VG-018", ERRO, f"O Ano do cabeçalho ({ano_txt}) não é um número inteiro.",
                   f"/{raiz_xml.tag}/Cabecalho/Ano")
            )

    # N6: nome = cabeçalho
    if ano is not None and ano != ident.ano:
        ocorrencias.append(
            _o("APP-NOM-01", ERRO, f"O ano do nome ({ident.ano}) é diferente do ano do cabeçalho ({ano}).")
        )
    if not ident.forma_cplc_data:
        if periodo is not None and periodo != ident.periodo:
            ocorrencias.append(
                _o("APP-NOM-01", ERRO,
                   f"O período do nome ({ident.periodo}) é diferente do período do cabeçalho ({periodo}).")
            )
        if periodicidade is not None and periodicidade != ident.periodicidade:
            ocorrencias.append(
                _o("APP-NOM-01", ERRO,
                   f"A periodicidade do nome ({ident.periodicidade}) é diferente da do cabeçalho ({periodicidade}).")
            )

    # N7: raiz = tipo do nome
    if raiz_xml.tag != ident.tipo:
        ocorrencias.append(
            _o("APP-NOM-01", ERRO,
               f"O elemento raiz ({raiz_xml.tag}) é diferente do tipo do nome do ficheiro ({ident.tipo}).")
        )

    # N8 a N11: periodicidade e período do cabeçalho, no perfil
    if periodicidade in ("S", "D"):
        ocorrencias.append(
            _o("APP-NOM-02", ERRO,
               f"A periodicidade {periodicidade} (semanal ou diária) não é aceite pela aplicação.",
               f"/{raiz_xml.tag}/Cabecalho/Periodicidade")
        )
    elif perfil is not None and periodicidade is not None:
        esperada = perfil.periodicidade_por_tipo.get(ident.tipo)
        if esperada is not None and periodicidade != esperada:
            ocorrencias.append(
                _o("VG-009", ERRO,
                   f"A periodicidade {periodicidade} não é admitida para o tipo {ident.tipo} "
                   f"(esperada: {esperada}).",
                   f"/{raiz_xml.tag}/Cabecalho/Periodicidade")
            )
        par_existe = True
        if periodo is not None:
            par_existe = (periodo, periodicidade) in _pares_periodo(perfil.codigo)
            if not par_existe:
                ocorrencias.append(
                    _o("VG-019", ERRO,
                       f"A combinação período {periodo} e periodicidade {periodicidade} não existe "
                       f"na tabela Periodo da {perfil.codigo}.",
                       f"/{raiz_xml.tag}/Cabecalho/Periodo")
                )
        if periodo is not None and par_existe:
            admitidos = perfil.periodos_obrigatorios.get(ident.tipo, frozenset()) | \
                perfil.periodos_facultativos.get(ident.tipo, frozenset())
            if periodo not in admitidos:
                ocorrencias.append(
                    _o("APP-NOM-03", AVISO,
                       f"O período {periodo} não é obrigatório nem facultativo para o tipo {ident.tipo} "
                       f"na {perfil.codigo}.",
                       f"/{raiz_xml.tag}/Cabecalho/Periodo")
                )

    # N12: CPLC na forma com mês e dia
    if ident.forma_cplc_data:
        mes_ok = ident.mes is not None and 1 <= int(ident.mes) <= 12
        dia_ok = ident.dia is not None and 1 <= int(ident.dia) <= 31
        if mes_ok and dia_ok:
            ocorrencias.append(
                _o("APP-NOM-04", AVISO,
                   "Nome do CPLC na forma escrita na norma (com mês e dia); o S3CP aceitou em 2026 "
                   "a forma com 000A. Confirme a forma a usar.")
            )
        else:
            ocorrencias.append(
                _o("APP-NOM-04", ERRO,
                   f"Nome do CPLC com mês ou dia inválido (mês {ident.mes}, dia {ident.dia}).")
            )

    if nao_verificadas is not None and perfil is not None:
        _regista_nao_verificadas(nao_verificadas, entidade, periodo, periodicidade)
    return ocorrencias, perfil
