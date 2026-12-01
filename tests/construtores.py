"""XML sintéticos válidos contra o XSD de trabalho do NT2017, para os testes das regras de conteúdo (T2.6).

Cabeçalho `503450189`, `Ano` 2026, período e periodicidade por argumento. A lista de rubricas lê-se da tabela
fonte do perfil (é a norma, não o código em teste); os valores são `0.00`, salvo os que o teste passa. Os
valores dos resumos escrevem-se à mão em cada teste: nunca se calculam com `app/validacao/regras/`.
Os nomes dos elementos escrevem-se aqui por extenso (de propósito, sem importar `nt2017.py`) e conferem-se
contra o XSD em `tests/test_regras_lote1.py` (`test_construtores_usam_so_campos_do_xsd`).
"""
from __future__ import annotations

from lxml import etree

from app.normas.perfis import PERFIS
from app.normas.tabelas import TabelaRubricas, tabela_rubricas

PERFIL = PERFIS["NT2017"]
NIF = "503450189"

T_DTAS = "NT2017n1_RubricasDTAS.xml"
T_DDORC = "NT2017n1_RubricasDDORC_2019.xml"
T_BLC = "NT2017n1_RubricasBLC_2019.xml"
T_DR = "NT2017n1_RubricasDR_Desde2022.xml"
T_DAPL = "NT2017n1_RubricasDAPL_2019.xml"
T_DFC = "NT2017n1_RubricasDFC_2019.xml"

ZERO = "0.00"


def nome_do_ficheiro(tipo: str, periodo: str = "001", periodicidade: str = "M", ano: int = 2026) -> str:
    return f"{NIF}{ano}{periodo}{periodicidade}{tipo}.xml"


def _el(nome: str, valor: object) -> str:
    return f"<{nome}>{valor}</{nome}>"


def _bloco(nome: str, filhos: list[tuple[str, object]]) -> str:
    return f"<{nome}>" + "".join(_el(n, v) for n, v in filhos) + f"</{nome}>"


def _cabecalho(periodo: str, periodicidade: str, ano: int, plano: str = "SNC-AP") -> str:
    return (
        "<Cabecalho>"
        f"<Entidade>{NIF}</Entidade><Data>2026-02-10T10:00:00</Data><Ano>{ano}</Ano>"
        f"<Periodicidade>{periodicidade}</Periodicidade><Periodo>{periodo}</Periodo>"
        f"<PlanoContasLocal>{plano}</PlanoContasLocal></Cabecalho>"
    )


def _documento(raiz: str, periodo: str, periodicidade: str, ano: int, corpo: str, plano: str = "SNC-AP") -> bytes:
    texto = f'<?xml version="1.0" encoding="utf-8"?><{raiz}>{_cabecalho(periodo, periodicidade, ano, plano)}{corpo}</{raiz}>'
    return texto.encode("utf-8")


# --- formas do ficheiro (E-129): o construtor escreve a forma A1 (declaração e raiz sem nada entre elas) -------


def forma_a2(dados: bytes) -> bytes:
    """A2: `<?xml version="1.0" encoding="utf-8"?>`, LF e a raiz numa linha."""
    return b'<?xml version="1.0" encoding="utf-8"?>\n' + dados.split(b"?>", 1)[1]


def forma_b(dados: bytes) -> bytes:
    """B (a assinatura dos DTAS reais, L6 2.1.3): `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`, CRLF,
    `xmlns:xsi` na raiz, indentação com tabulações e CRLF em todas as linhas."""
    raiz = etree.fromstring(dados)
    etree.indent(raiz, space="\t")
    texto = etree.tostring(raiz, encoding="utf-8").decode("utf-8")
    texto = texto.replace(f"<{raiz.tag}>", f'<{raiz.tag} xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">', 1)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + texto).replace("\n", "\r\n").encode("utf-8")


# --- hierarquia da tabela (só para o XSD: o valor das colunas "agregadora" e "macro" de cada linha) -----------


def _pais(t: TabelaRubricas) -> tuple[dict[str, str], dict[str, str]]:
    ag_da_rubrica: dict[str, str] = {}
    for ag in t.agregadoras.values():
        for e in ag.elementos:
            if e.tipo == "Rubrica":
                ag_da_rubrica.setdefault(e.codigo, ag.codigo)
    macro_de: dict[str, str] = {}
    for m in t.macros.values():
        for e in m.elementos:
            macro_de.setdefault(e.codigo, m.codigo)
    return ag_da_rubrica, macro_de


def _agregadora_de(t: TabelaRubricas, rubrica: str) -> str:
    ag_da_rubrica, _ = _pais(t)
    return ag_da_rubrica.get(rubrica) or next(iter(t.agregadoras))


def _macro_de_rubrica(t: TabelaRubricas, rubrica: str) -> str:
    ag_da_rubrica, macro_de = _pais(t)
    if not t.macros:
        return ""
    ag = ag_da_rubrica.get(rubrica)
    return macro_de.get(ag or "") or macro_de.get(rubrica) or next(iter(t.macros))


def _macro_de_agregadora(t: TabelaRubricas, agregadora: str) -> str:
    _, macro_de = _pais(t)
    if not t.macros:
        return ""
    return macro_de.get(agregadora) or next(iter(t.macros))


def _valores(campos: tuple[str, ...], alterados: dict | None) -> list[tuple[str, object]]:
    alterados = alterados or {}
    desconhecidos = set(alterados) - set(campos)
    assert not desconhecidos, f"campos desconhecidos: {sorted(desconhecidos)}"
    return [(c, alterados.get(c, ZERO)) for c in campos]


# --- DTAS ------------------------------------------------------------------------------------------------

_DTAS_REGISTO = (
    "DividaVincendaCurtoPrazo", "DividaVincendaMedioLongoPrazo",
    "IntervalosAntiguidadeDividaVencidaMenor90Dias", "IntervalosAntiguidadeDividaVencidaDe90a180Dias",
    "IntervalosAntiguidadeDividaVencidaDe180a365Dias", "IntervalosAntiguidadeDividaVencidaMaior365Dias",
    "Excecoes", "PagamentosEmAtraso", "TotalDividaPorNaturezaDespesaCurtoPrazo",
    "TotalDividaPorNaturezaDespesaMedioLongoPrazo", "TotalDividaPorNaturezaDespesa",
)
_DTAS_RESUMO = (
    "TotalDividaVincendaCurtoPrazo", "TotalDividaVincendaMedioLongoPrazo",
    "TotalIntervalosAntiguidadeDividaVencidaMenor90Dias", "TotalIntervalosAntiguidadeDividaVencidaDe90a180Dias",
    "TotalIntervalosAntiguidadeDividaVencidaDe180a365Dias", "TotalIntervalosAntiguidadeDividaVencidaMaior365Dias",
    "TotalExcecoes", "TotalPagamentosEmAtraso", "TotalDividaPorNaturezaDespesaCurtoPrazo",
    "TotalDividaPorNaturezaDespesaMedioLongoPrazo", "TotalGeralDividaPorNaturezaDespesa",
)


def dtas(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, agregadoras: dict | None = None, macros: dict | None = None,
    omitir: tuple[str, ...] = (),
) -> bytes:
    """`registos`, `agregadoras` e `macros`: código -> {campo: valor}. `omitir`: rubricas que não vão no ficheiro."""
    t = tabela_rubricas(PERFIL, T_DTAS)
    resumo = []
    for i, codigo in enumerate(t.macros, 1):
        resumo.append(_bloco("ResumoMacroRubrica", [
            ("ID_ResumoMacroRubrica", i), ("MacroRubrica", codigo),
            *_valores(_DTAS_RESUMO, (macros or {}).get(codigo)),
        ]))
    for i, codigo in enumerate(t.agregadoras, 1):
        resumo.append(_bloco("ResumoRubricaAgregadora", [
            ("ID_ResumoRubricaAgregadora", i), ("RubricaAgregadora", codigo),
            ("MacroRubrica", _macro_de_agregadora(t, codigo)),
            *_valores(_DTAS_RESUMO, (agregadoras or {}).get(codigo)),
        ]))
    lista = []
    for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1):
        lista.append(_bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", codigo), ("RubricaAgregadora", _agregadora_de(t, codigo)),
            ("MacroRubrica", _macro_de_rubrica(t, codigo)),
            *_valores(_DTAS_REGISTO, (registos or {}).get(codigo)),
        ]))
    corpo = f"<Resumo>{''.join(resumo)}</Resumo><Registos>{''.join(lista)}</Registos>"
    return _documento("DTAS", periodo, periodicidade, ano, corpo)


# --- DDORC -----------------------------------------------------------------------------------------------

_DDORC_REGISTO = (
    "ReceitasProprias", "ReceitasGerais", "FinanciamentoUniaoEuropeia", "Emprestimos", "FundosAlheios",
    "Total", "TotalAnoAnterior",
)
_DDORC_RESUMO = (
    "TotalReceitasProprias", "TotalReceitasGerais", "TotalFinanciamentoUniaoEuropeia", "TotalEmprestimos",
    "TotalFundosAlheios", "TotalGeral", "TotalGeralAnoAnterior",
)


def ddorc(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, agregadoras: dict | None = None, omitir: tuple[str, ...] = (),
) -> bytes:
    t = tabela_rubricas(PERFIL, T_DDORC)
    resumo = []
    for i, codigo in enumerate(t.agregadoras, 1):
        resumo.append(_bloco("RubricasAgregadoras", [
            ("ID_RubricasAgregadoras", i), ("RubricaAgregadora", codigo),
            ("MacroRubrica", _macro_de_agregadora(t, codigo)),
            *_valores(_DDORC_RESUMO, (agregadoras or {}).get(codigo)),
        ]))
    lista = []
    for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1):
        lista.append(_bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", codigo), ("RubricaAgregadora", _agregadora_de(t, codigo)),
            ("MacroRubrica", _macro_de_rubrica(t, codigo)),
            *_valores(_DDORC_REGISTO, (registos or {}).get(codigo)),
        ]))
    corpo = f"<Resumo>{''.join(resumo)}</Resumo><Registos>{''.join(lista)}</Registos>"
    return _documento("DDORC", periodo, periodicidade, ano, corpo)


# --- BLC, DR, DFC (valores "AnoCorrente" e "AnoAnterior") -----------------------------------------------

_VALORES_ANO = ("ValorAnoCorrente", "ValorAnoAnterior")
_TOTAIS_ANO = ("TotalAnoCorrente", "TotalAnoAnterior")


def blc(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, agregadoras: dict | None = None, macros: dict | None = None,
    omitir: tuple[str, ...] = (), plano: str = "SNC-AP",
) -> bytes:
    t = tabela_rubricas(PERFIL, T_BLC)
    resumo = []
    for i, codigo in enumerate(t.macros, 1):
        resumo.append(_bloco("ResumoMacroRubrica", [
            ("ID_ResumoMacroRubrica", i), ("MacroRubrica", codigo),
            *_valores(_TOTAIS_ANO, (macros or {}).get(codigo)),
        ]))
    for i, codigo in enumerate(t.agregadoras, 1):
        resumo.append(_bloco("ResumoRubricaAgregadora", [
            ("ID_ResumoRubricaAgregadora", i), ("RubricaAgregadora", codigo),
            ("MacroRubrica", _macro_de_agregadora(t, codigo)),
            *_valores(_TOTAIS_ANO, (agregadoras or {}).get(codigo)),
        ]))
    lista = []
    for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1):
        lista.append(_bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", codigo), ("RubricaAgregadora", _agregadora_de(t, codigo)),
            ("MacroRubrica", _macro_de_rubrica(t, codigo)),
            *_valores(_VALORES_ANO, (registos or {}).get(codigo)),
        ]))
    corpo = f"<Resumo>{''.join(resumo)}</Resumo><Registos>{''.join(lista)}</Registos>"
    return _documento("BLC", periodo, periodicidade, ano, corpo, plano)


def dr(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, agregadoras: dict | None = None, omitir: tuple[str, ...] = (),
) -> bytes:
    t = tabela_rubricas(PERFIL, T_DR)
    resumo = [
        _bloco("ResumoRubricaAgregadora", [
            ("ID_ResumoRubricaAgregadora", i), ("RubricaAgregadora", codigo),
            *_valores(_TOTAIS_ANO, (agregadoras or {}).get(codigo)),
        ])
        for i, codigo in enumerate(t.agregadoras, 1)
    ]
    lista = [
        _bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", codigo), *_valores(_VALORES_ANO, (registos or {}).get(codigo)),
        ])
        for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1)
    ]
    corpo = f"<Resumo>{''.join(resumo)}</Resumo><Registos>{''.join(lista)}</Registos>"
    return _documento("DR", periodo, periodicidade, ano, corpo)


_DFC_CONCILIACAO = ("DFC31", "DFC32", "DFC33", "DFC34", "DFC35", "DFC36", "DFC42", "DFC43")


def dfc(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, agregadoras: dict | None = None, omitir: tuple[str, ...] = (),
    conciliacao_em_registos: bool = False,
) -> bytes:
    """As rubricas `DFC31`–`DFC36`, `DFC42` e `DFC43` vão em `RegistosConciliacao`; as outras em `Registos`.
    Com `conciliacao_em_registos`, as oito vão também em `Registos`, com os mesmos valores (a forma do SAP, F4a-T17)."""
    t = tabela_rubricas(PERFIL, T_DFC)
    resumo = [
        _bloco("ResumoRubricaAgregadora", [
            ("ID_ResumoRubricaAgregadora", i), ("RubricaAgregadora", codigo),
            *_valores(_TOTAIS_ANO, (agregadoras or {}).get(codigo)),
        ])
        for i, codigo in enumerate(t.agregadoras, 1)
    ]
    presentes = [c for c in t.rubricas if c not in omitir]
    lista = [
        _bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", c), ("RubricaAgregadora", _agregadora_de(t, c)),
            *_valores(_VALORES_ANO, (registos or {}).get(c)),
        ])
        for i, c in enumerate((c for c in presentes if conciliacao_em_registos or c not in _DFC_CONCILIACAO), 1)
    ]
    conciliacao = [
        _bloco("Conciliacao", [
            ("ID_Conciliacao", i), ("Rubrica", c), ("RubricaAgregadora", _agregadora_de(t, c)),
            *_valores(_VALORES_ANO, (registos or {}).get(c)),
        ])
        for i, c in enumerate((c for c in presentes if c in _DFC_CONCILIACAO), 1)
    ]
    corpo = (
        f"<Resumo>{''.join(resumo)}</Resumo><Registos>{''.join(lista)}</Registos>"
        f"<RegistosConciliacao>{''.join(conciliacao)}</RegistosConciliacao>"
    )
    return _documento("DFC", periodo, periodicidade, ano, corpo)


# --- DAPL ------------------------------------------------------------------------------------------------

_DAPL_CAMPOS = (
    "CapitalPatrimonioRealizado", "CapitalPatrimonioSubscrito", "AcoesQuotasProprias",
    "OutrosInstrumentosCapitalProprio", "PremiosEmissao", "ReservasLegais",
    "ReservasDecorrentesTransferenciaAtivos", "OutrasReservas", "Reservas", "ResultadosTransitados",
    "AjustamentosAtivosFinanceiros", "ExcedentesRevalorizacao", "OutrasVariacoesPatrimonioLiquido",
    "ResultadoLiquidoPeriodo", "Total", "InteressesQueNaoControlam", "TotalPatrimonioLiquido",
)


def dapl(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: dict | None = None, omitir: tuple[str, ...] = (),
) -> bytes:
    t = tabela_rubricas(PERFIL, T_DAPL)
    lista = [
        _bloco("Registo", [
            ("ID_Registo", i), ("Rubrica", codigo), ("Notas", ""),
            *_valores(_DAPL_CAMPOS, (registos or {}).get(codigo)),
        ])
        for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1)
    ]
    return _documento("DAPL", periodo, periodicidade, ano, f"<Registos>{''.join(lista)}</Registos>")


# --- DOREC e DODES -----------------------------------------------------------------------------------------

_DOREC_CAMPOS = (
    "PrevisoesCorrigidas", "PrevisoesPorLiquidar", "ReceitasPorCobrarDePeriodosAnteriores", "ReceitasLiquidadas",
    "LiquidacoesAnuladas", "ReceitasCobradasBrutas", "ReembolsosRestituicoesEmitidos",
    "ReembolsosRestituicoesPagos", "ReceitasCobradasLiquidasDePeriodosAnteriores",
    "ReceitasCobradasLiquidasDoPeriodoCorrente", "ReceitasCobradasLiquidasTotal", "RecebimentosDiferidos",
    "ReceitasPorCobrarFinalDoPeriodo", "LiquidacoesDePeriodosFuturosAnoNmais1",
    "LiquidacoesDePeriodosFuturosAnoNmais2", "LiquidacoesDePeriodosFuturosAnoNmais3",
    "LiquidacoesDePeriodosFuturosAnoNmais4", "LiquidacoesDePeriodosFuturosAnosSeguintes",
)
_DODES_CAMPOS = (
    "DespesasPorPagarPeriodosAnteriores", "DotacoesCorrigidas", "Cativos", "Descativos", "DotacoesDisponiveis",
    "Cabimentos", "Compromissos", "Obrigacoes", "DespesasPagasBrutas", "ReposicoesAbatidasAosPagamentosEmitidas",
    "ReposicoesAbatidasAosPagamentosRecebidas", "DespesasPagasLiquidasDePeriodosAnteriores",
    "DespesasPagasLiquidasDoPeriodoCorrente", "DespesasPagasLiquidasTotal", "CompromissosATransitar",
    "ObrigacoesPorPagar", "CompromissosAssumidosParaPeriodosFuturosAnoNmais1",
    "CompromissosAssumidosParaPeriodosFuturosAnoNmais2", "CompromissosAssumidosParaPeriodosFuturosAnoNmais3",
    "CompromissosAssumidosParaPeriodosFuturosAnoNmais4", "CompromissosAssumidosParaPeriodosFuturosAnosSeguintes",
    "ObrigacoesParaPeriodosFuturosAnoNmais1", "ObrigacoesParaPeriodosFuturosAnoNmais2",
    "ObrigacoesParaPeriodosFuturosAnoNmais3", "ObrigacoesParaPeriodosFuturosAnoNmais4",
    "ObrigacoesParaPeriodosFuturosAnosSeguintes",
)


def _nome_no_resumo(campo: str) -> str:
    if campo == "ReceitasCobradasLiquidasTotal":
        return "TotalGeralReceitasCobradasLiquidas"
    if campo == "DespesasPagasLiquidasTotal":
        return "TotalGeralDespesasPagasLiquidas"
    return "Total" + campo


def _tipo_receita_despesa(dados: dict) -> object:
    return dados.get("TipoReceitaDespesa", 1)


# classificações de cada registo (por omissão, "não aplicável"/zeros); o teste muda as que precisa
_CLASSIFICACAO_DOREC = {"TipoOrcamento": "NA", "Programa": "000", "Medida": "000", "FonteFinanciamento": "000",
                        "Economica": "0000000000"}
_CLASSIFICACAO_DODES = {"TipoOrcamento": "NA", "Funcional": "000", "Programa": "000", "Medida": "000",
                        "FonteFinanciamento": "000", "Economica": "0000000000", "Atividade": "000",
                        "Projeto": "00000"}


def _separar(r: dict, classificacao: dict) -> tuple[dict, dict]:
    """(classificações do registo com os valores por omissão, valores)."""
    cl = {k: r.get(k, v) for k, v in classificacao.items()}
    valores = {k: v for k, v in r.items() if k != "TipoReceitaDespesa" and k not in classificacao}
    return cl, valores


def dorec(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: list[dict] | None = None, resumo: dict[int, dict] | None = None,
) -> bytes:
    """`registos`: lista de {campo: valor} (campo do registo, incluindo as classificações `TipoOrcamento`,
    `Programa`, `Medida`, `FonteFinanciamento` e `Economica`; `TipoReceitaDespesa` por omissão 1).
    `resumo`: TipoReceitaDespesa -> {campo do resumo (`Total…`): valor}. Por omissão, um registo e um resumo a `0.00`."""
    registos = [{}] if registos is None else registos
    resumo = {1: {}} if resumo is None else resumo
    linhas_resumo = [
        _bloco("ResumoPorTipoDespesaReceita", [
            ("ID_ResumoPorTipoDespesaReceita", i), ("TipoReceitaDespesa", tipo),
            *_valores(tuple(_nome_no_resumo(c) for c in _DOREC_CAMPOS), valores),
        ])
        for i, (tipo, valores) in enumerate(resumo.items(), 1)
    ]
    linhas = []
    for i, r in enumerate(registos, 1):
        cl, valores = _separar(r, _CLASSIFICACAO_DOREC)
        linhas.append(_bloco("Registo", [
            ("ID_Registo", i), ("TipoOrcamento", cl["TipoOrcamento"]), ("Programa", cl["Programa"]),
            ("Medida", cl["Medida"]), ("FonteFinanciamento", cl["FonteFinanciamento"]),
            ("Economica", cl["Economica"]), ("TipoReceitaDespesa", _tipo_receita_despesa(r)),
            *_valores(_DOREC_CAMPOS, valores),
        ]))
    corpo = f"<Resumo>{''.join(linhas_resumo)}</Resumo><Registos>{''.join(linhas)}</Registos>"
    return _documento("DOREC", periodo, periodicidade, ano, corpo)


def dodes(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: list[dict] | None = None, resumo: dict[int, dict] | None = None,
) -> bytes:
    """Como o `dorec`, com os campos do DODES."""
    registos = [{}] if registos is None else registos
    resumo = {1: {}} if resumo is None else resumo
    linhas_resumo = [
        _bloco("ResumoPorTipoDespesaReceita", [
            ("ID_ResumoPorTipoDespesaReceita", i), ("TipoReceitaDespesa", tipo),
            *_valores(tuple(_nome_no_resumo(c) for c in _DODES_CAMPOS), valores),
        ])
        for i, (tipo, valores) in enumerate(resumo.items(), 1)
    ]
    linhas = []
    for i, r in enumerate(registos, 1):
        cl, valores = _separar(r, _CLASSIFICACAO_DODES)
        linhas.append(_bloco("Registo", [
            ("ID_Registo", i), ("TipoOrcamento", cl["TipoOrcamento"]), ("Funcional", cl["Funcional"]),
            ("Programa", cl["Programa"]), ("Medida", cl["Medida"]), ("FonteFinanciamento", cl["FonteFinanciamento"]),
            ("Economica", cl["Economica"]), ("Atividade", cl["Atividade"]), ("Projeto", cl["Projeto"]),
            ("TipoReceitaDespesa", _tipo_receita_despesa(r)),
            *_valores(_DODES_CAMPOS, valores),
        ]))
    corpo = f"<Resumo>{''.join(linhas_resumo)}</Resumo><Registos>{''.join(linhas)}</Registos>"
    return _documento("DODES", periodo, periodicidade, ano, corpo)


# --- BA --------------------------------------------------------------------------------------------------

_BA_SALDOS = ("BA01", "BA02", "BA03", "BA04")
# campos do registo que o teste pode mudar (os outros são sempre os valores por omissão)
_BA_CAMPOS = {
    "TipoMovimento": "NA", "NIFEntidadeParceira": "999999990", "TipoOrcamento": "NA", "Funcional": "000",
    "Programa": "000", "Medida": "000", "FonteFinanciamento": "000", "Economica": "0000000000",
    "TipoEconomica": "D", "Atividade": "000", "Projeto": "00000",
}


def ba(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: list[dict] | None = None, resumo: dict[str, tuple[str, str]] | None = None,
    plano: str = "SNC-AP",
) -> bytes:
    """`registos`: lista de {"ContaLocal": "01", "BA01": (débito, crédito), …, e os campos de `_BA_CAMPOS`};
    `resumo`: {"BA01": (débito, crédito), …}. Por omissão, um registo da conta `01` e um resumo, tudo a `0.00`."""
    registos = [{}] if registos is None else registos
    resumo = resumo or {}
    linhas_resumo = []
    for i, saldo in enumerate(_BA_SALDOS, 1):
        debito, credito = resumo.get(saldo, (ZERO, ZERO))
        linhas_resumo.append(_bloco("Resumo", [
            ("ID_Resumo", i), ("SaldosEMovimentos", saldo), ("Debito", debito), ("Credito", credito),
        ]))
    linhas = []
    for n, r in enumerate(registos, 1):
        detalhe = "".join(
            _bloco("DetalheResumo", [
                ("ID_DetalheResumo", i), ("ID_Registo", n), ("SaldosEMovimentos", saldo),
                ("Debito", r.get(saldo, (ZERO, ZERO))[0]), ("Credito", r.get(saldo, (ZERO, ZERO))[1]),
            ])
            for i, saldo in enumerate(_BA_SALDOS, 1)
        )
        campos = {k: r.get(k, v) for k, v in _BA_CAMPOS.items()}
        linhas.append(
            "<Registo>"
            + _el("ID_Registo", n) + _el("ContaLocal", r.get("ContaLocal", "01")) + _el("TipoMovimento", campos["TipoMovimento"])
            + _el("NIFEntidadeParceira", campos["NIFEntidadeParceira"]) + _el("TipoOrcamento", campos["TipoOrcamento"])
            + _el("Funcional", campos["Funcional"]) + _el("Programa", campos["Programa"])
            + _el("Medida", campos["Medida"]) + _el("FonteFinanciamento", campos["FonteFinanciamento"])
            + _el("Economica", campos["Economica"]) + _el("TipoEconomica", campos["TipoEconomica"])
            + _el("Atividade", campos["Atividade"]) + _el("Projeto", campos["Projeto"]) + detalhe + "</Registo>"
        )
    corpo = f"<LstResumo>{''.join(linhas_resumo)}</LstResumo><Registos>{''.join(linhas)}</Registos>"
    return _documento("BA", periodo, periodicidade, ano, corpo, plano)


# --- DPPI ------------------------------------------------------------------------------------------------------

_DPPI_FONTES = ("ReceitasGerais", "ReceitasProprias", "FinanciamentoUniaoEuropeia", "Emprestimos",
                "FontedeFinanciamentoNaoDefinida")
_DPPI_MONTANTES = (
    "MontantePrevistoAnoN", "MontantePrevistoAnoNmais1", "MontantePrevistoAnoNmais2", "MontantePrevistoAnoNmais3",
    "MontantePrevistoAnoNmais4", "MontantePrevistoAnosSeguintes", "MontantePrevistoTotal",
    "MontanteExecutadoAnosAnteriores", "MontanteExecutadoAnoN", "MontanteExecutadoTotal",
)
_DPPI_RESUMO = (
    "TotalReceitasGerais", "TotalReceitasProprias", "TotalFinanciamentoUniaoEuropeia", "TotalEmprestimos",
    "TotalFonteDeFinanciamentoNaoDefinida", "TotalMontantePrevistoAnoN", "TotalMontantePrevistoAnoNmais1",
    "TotalMontantePrevistoAnoNmais2", "TotalMontantePrevistoAnoNmais3", "TotalMontantePrevistoAnoNmais4",
    "TotalMontantePrevistoAnosSeguintes", "TotalMontantePrevistoTotal", "TotalMontanteExecutadoAnosAnteriores",
    "TotalMontanteExecutadoAnoN", "TotalMontanteExecutadoTotal",
)


def dppi(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *,
    registos: list[dict] | None = None, resumo: dict[str, dict] | None = None,
) -> bytes:
    """`registos`: lista de {"NumeroDoProjeto": "P1", "RubricaOrcamental": "D1", campo: valor, …} (campos de fontes e
    de montantes; os outros a `0.00`); `resumo`: número do projeto -> {campo do resumo (`Total…`): valor}.
    Por omissão, um registo do projeto `P1` e um resumo, tudo a `0.00`."""
    registos = [{}] if registos is None else registos
    resumo = {"P1": {}} if resumo is None else resumo
    linhas_resumo = [
        _bloco("Resumo", [("ID_Resumo", i), ("NumeroDoProjeto", projeto), *_valores(_DPPI_RESUMO, valores)])
        for i, (projeto, valores) in enumerate(resumo.items(), 1)
    ]
    linhas = []
    for i, r in enumerate(registos, 1):
        valores = {k: v for k, v in r.items() if k not in ("NumeroDoProjeto", "RubricaOrcamental")}
        desconhecidos = set(valores) - set(_DPPI_FONTES) - set(_DPPI_MONTANTES)
        assert not desconhecidos, f"campos desconhecidos: {sorted(desconhecidos)}"
        linhas.append(
            "<Registo>"
            + _el("ID_Registo", i) + _el("Objetivo", "Objetivo") + _el("NumeroDoProjeto", r.get("NumeroDoProjeto", "P1"))
            + _el("DesignacaoDoProjeto", "Projeto sintético") + _el("FormaDeRealizacao", "NA")
            + _el("RubricaOrcamental", r.get("RubricaOrcamental", "D1"))
            + "".join(_el(n, v) for n, v in _valores(_DPPI_FONTES, {k: v for k, v in valores.items() if k in _DPPI_FONTES}))
            + _el("DataInicio", "2026-01-01") + _el("FaseDeExecucao", "9")
            + "".join(_el(n, v) for n, v in _valores(_DPPI_MONTANTES, {k: v for k, v in valores.items() if k in _DPPI_MONTANTES}))
            + "</Registo>"
        )
    corpo = f"<LstResumo>{''.join(linhas_resumo)}</LstResumo><Registos>{''.join(linhas)}</Registos>"
    return _documento("DPPI", periodo, periodicidade, ano, corpo)


# --- EC --------------------------------------------------------------------------------------------------------

_EC_PAGAMENTO = (
    "PagamentosAnoCorrente", "PagamentosPrevistosAteFinalAnoCorrente", "PagamentosAcumuladosAteAnoAnterior",
    "PagamentosPrevistosParaAnosFuturosAnoNmais1", "PagamentosPrevistosParaAnosFuturosAnoNmais2",
    "PagamentosPrevistosParaAnosFuturosAnoNmais3", "PagamentosPrevistosParaAnosFuturosAnoNmais4",
    "PagamentosPrevistosParaAnosFuturosAnosSeguintes",
)


def ec(
    periodo: str = "001", periodicidade: str = "M", ano: int = 2026, *, rubricas: tuple[str, ...] = ("D1",),
) -> bytes:
    """Um contrato com um pagamento por rubrica de `rubricas`, tudo a `0.00`. Os IDs do contrato e dos filhos
    repetem-se de propósito como nos EC reais (D-04): só o primeiro `ID_…` de cada elemento é o seu."""
    pagamentos = "".join(
        _bloco("RegistoPagamento", [
            ("ID_RegistoPagamento", i), ("ID_Contrato", 1), ("FonteFinanciamento", "RG"), ("Rubrica", rubrica),
            *_valores(_EC_PAGAMENTO, None),
        ])
        for i, rubrica in enumerate(rubricas, 1)
    )
    contrato = (
        "<Contrato>"
        + _el("ID_Contrato", 1) + _el("NumeroContrato", "C1")
        + "<LstCPV>" + _bloco("RegistoCPV", [("ID_RegistoCPV", 1), ("ID_Contrato", 1), ("CPV", "00000000")]) + "</LstCPV>"
        + _el("NIFFornecedor", "999999990")
        + "<LstNumeroCompromisso></LstNumeroCompromisso>"
        + _el("DataCelebracao", "2026-01-01") + _el("PrecoBase", ZERO) + _el("DataConclusaoInicial", "2026-12-31")
        + "<LstVistoDoTribunalContas></LstVistoDoTribunalContas>"
        + f"<LstPagamentos>{pagamentos}</LstPagamentos>"
        + "</Contrato>"
    )
    return _documento("EC", periodo, periodicidade, ano, f"<Registos>{contrato}</Registos>")


# --- AI, AFT e PI (lote 2b) ---------------------------------------------------------------------------------------
# Cada ficheiro tem três quadros: o principal, a desagregação das adições e a das diminuições. As colunas do registo
# escrevem-se por extenso; as do resumo são `Total<coluna>` (e `TotalGeral` na coluna `Total` da desagregação).

T_AI = "NT2017n1_RubricasAI.xml"
T_AFT = "NT2017n1_RubricasAFT.xml"
T_PI = "NT2017n1_RubricasPI.xml"

_ADICOES_DESAGREGACAO = (
    "Internas", "Compra", "Cessao", "TransferenciaTroca", "DoacaoHerancaLegadoOuPerdidoFavorEstado", "DacaoPagamento",
    "LocacaoFinanceira", "FusaoCisaoReestruturacao", "Outras", "Total",
)
_ADICOES_DESAGREGACAO_AFT = (
    "Internas", "Compra", "Cessao", "TransferenciaTroca", "Expropriacao", "DoacaoHerancaLegadoOuPerdidoFavorEstado",
    "DacaoPagamento", "LocacaoFinanceira", "FusaoCisaoReestruturacao", "Outras", "Total",
)
_DIMINUICOES_DESAGREGACAO = ("AlienacaoTituloOneroso", "TransferenciaTroca", "FusaoCisaoReestruturacao", "Outras", "Total")
_DIMINUICOES_DESAGREGACAO_AFT = (
    "AlienacaoTituloOneroso", "TransferenciaTroca", "DevolucaoReversao", "FusaoCisaoReestruturacao", "Outras", "Total",
)
_AI_PRINCIPAL = (
    "QuantiaEscrituradaInicial", "Adicoes", "TransferenciasInternasEntidade", "Revalorizacoes",
    "ReversoesPerdasImparidade", "PerdasImparidade", "AmortizacoesPeriodo", "DiferencasCambiais", "Diminuicoes",
    "QuantiaEscrituradaFinal",
)
_AFT_PRINCIPAL = (
    "QuantiaEscrituradaInicial", "Adicoes", "TransferenciasInternasEntidade", "Revalorizacoes",
    "ReversoesPerdasImparidade", "PerdasImparidade", "DepreciacoesPeriodo", "DiferencasCambiais", "Diminuicoes",
    "QuantiaEscrituradaFinal",
)
_PI_JUSTO_VALOR = (
    "QuantiaEscrituradaInicial", "Adicoes", "TransferenciasInternasEntidade", "GanhosJustoValor", "PerdasJustoValor",
    "DiferencasCambiais", "Diminuicoes", "QuantiaEscrituradaFinal", "GastosPeriodo", "RendimentosPeriodoRendas",
    "RendimentosPeriodoOutros",
)
_PI_CUSTO = (
    "QuantiaEscrituradaInicial", "Adicoes", "TransferenciasInternasEntidade", "DepreciacoesPeriodo",
    "PerdasImparidade", "ReversoesPerdasImparidade", "DiferencasCambiais", "Diminuicoes", "QuantiaEscrituradaFinal",
    "GastosPeriodo", "RendimentosPeriodoRendas", "RendimentosPeriodoOutros",
)


def _total(campo: str) -> str:
    return "TotalGeral" if campo == "Total" else "Total" + campo


def _quadro(
    nome: str, colunas: tuple[str, ...], t: TabelaRubricas, dados: dict | None, omitir: tuple[str, ...],
    resumo: str = "Resumo", com_macros: bool = False, id_macros: str = "ID_MacroRubrica",
    nome_resumo_macros: str | None = None,
) -> str:
    """Um quadro: `dados` = {"registos": {rubrica: {coluna: valor}}, "resumo": {agregadora: {coluna: valor}},
    "macros": {macro: {coluna: valor}}} (as chaves em falta valem `0.00`). `resumo` é o nome do elemento do resumo."""
    dados = dados or {}
    campos_resumo = tuple(_total(c) for c in colunas)

    def linhas_resumo(elemento: str, id_nome: str, agregadoras: list[str], valores: dict, com_macro: bool) -> list[str]:
        saida = []
        for i, codigo in enumerate(agregadoras, 1):
            filhos = [(id_nome, i), ("RubricaAgregadora", codigo)]
            if com_macro:
                filhos.append(("MacroRubrica", _macro_de_agregadora(t, codigo)))
            filhos += _valores(campos_resumo, valores.get(codigo))
            saida.append(_bloco(elemento, filhos))
        return saida

    registos = []
    for i, codigo in enumerate((c for c in t.rubricas if c not in omitir), 1):
        filhos = [("ID_Registo", i), ("Rubrica", codigo), ("RubricaAgregadora", _agregadora_de(t, codigo))]
        if com_macros:
            filhos.append(("MacroRubrica", _macro_de_rubrica(t, codigo)))
        registos.append(_bloco("Registo", filhos + _valores(colunas, (dados.get("registos") or {}).get(codigo))))
    blocos_registos = f"<Registos>{''.join(registos)}</Registos>"
    if com_macros:
        macros = []
        for i, codigo in enumerate(t.macros, 1):
            macros.append(_bloco("MacroRubricas", [
                (id_macros, i), ("MacroRubrica", codigo), *_valores(campos_resumo, (dados.get("macros") or {}).get(codigo)),
            ]))
        agregadoras = linhas_resumo("RubricasAgregadoras", "ID_RubricasAgregadoras", list(t.agregadoras),
                                    dados.get("resumo") or {}, True)
        return f"<{nome}><{resumo}>{''.join(macros)}{''.join(agregadoras)}</{resumo}>{blocos_registos}</{nome}>"
    # um só `Resumo`, da agregadora do tipo (AI, PI)
    (agregadora,) = list(t.agregadoras)
    (linha,) = linhas_resumo(resumo, "ID_Resumo", [agregadora], dados.get("resumo") or {}, False)
    return f"<{nome}>{linha}{blocos_registos}</{nome}>"


def _quadros(prefixo: str, principal: tuple[str, ...], adicoes: tuple[str, ...], diminuicoes: tuple[str, ...],
             t: TabelaRubricas, quadros: dict | None, omitir: dict | None) -> list[str]:
    quadros = quadros or {}
    omitir = omitir or {}
    return [
        _quadro(f"{prefixo}{sufixo}", colunas, t, quadros.get(chave), omitir.get(chave, ()))
        for chave, sufixo, colunas in (
            ("principal", "", principal), ("adicoes", "DesagregacaoAdicoes", adicoes),
            ("diminuicoes", "DesagregacaoDiminuicoes", diminuicoes),
        )
    ]


def ai(
    periodo: str = "001", periodicidade: str = "T", ano: int = 2026, *,
    quadros: dict | None = None, omitir: dict | None = None,
) -> bytes:
    """`quadros`: {"principal" | "adicoes" | "diminuicoes": {"registos": {rubrica: {coluna: valor}}, "resumo":
    {agregadora: {coluna do resumo: valor}}}}; `omitir`: {quadro: rubricas que não vão no quadro}. Tudo a `0.00`
    por omissão."""
    t = tabela_rubricas(PERFIL, T_AI)
    corpo = "".join(_quadros("AtivosIntangiveis", _AI_PRINCIPAL, _ADICOES_DESAGREGACAO, _DIMINUICOES_DESAGREGACAO, t,
                             quadros, omitir))
    return _documento("AI", periodo, periodicidade, ano, corpo)


def aft(
    periodo: str = "001", periodicidade: str = "T", ano: int = 2026, *,
    quadros: dict | None = None, omitir: dict | None = None,
) -> bytes:
    """Como o `ai`, com o resumo do AFT: `"macros"` e `"resumo"` (as agregadoras) em cada quadro."""
    t = tabela_rubricas(PERFIL, T_AFT)
    quadros = quadros or {}
    omitir = omitir or {}
    corpo = "".join(
        _quadro(nome, colunas, t, quadros.get(chave), omitir.get(chave, ()), resumo=elemento_resumo, com_macros=True,
                id_macros=id_macros)
        for chave, nome, colunas, elemento_resumo, id_macros in (
            ("principal", "AtivosFixosTangiveis", _AFT_PRINCIPAL, "ResumoAFT", "ID_MacroRubrica"),
            ("adicoes", "AtivosFixosTangiveisDesagregacaoAdicoes", _ADICOES_DESAGREGACAO_AFT,
             "ResumoAFTDesagregacaoAdicoes", "ID_MacroRubricas"),
            ("diminuicoes", "AtivosFixosTangiveisDesagregacaoDiminuicoes", _DIMINUICOES_DESAGREGACAO_AFT,
             "ResumoAFTDesagregacaoDiminuicoes", "ID_MacroRubricas"),
        )
    )
    return _documento("AFT", periodo, periodicidade, ano, corpo)


def pi(
    periodo: str = "001", periodicidade: str = "T", ano: int = 2026, *,
    justo_valor: dict | None = None, custo: dict | None = None,
    omitir_justo_valor: dict | None = None, omitir_custo: dict | None = None,
) -> bytes:
    """Como o `ai`, com os dois modelos: `justo_valor` e `custo` são cada um o `quadros` do `ai`."""
    t = tabela_rubricas(PERFIL, T_PI)
    corpo = ""
    for modelo, principal, quadros, omitir in (
        ("ModeloJustoValor", _PI_JUSTO_VALOR, justo_valor, omitir_justo_valor),
        ("ModeloCusto", _PI_CUSTO, custo, omitir_custo),
    ):
        interior = "".join(_quadros("PropriedadesInvestimento", principal, _ADICOES_DESAGREGACAO,
                                    _DIMINUICOES_DESAGREGACAO, t, quadros, omitir))
        corpo += f"<{modelo}>{interior}</{modelo}>"
    return _documento("PI", periodo, periodicidade, ano, corpo, plano="SNC-AP")


# --- CPLC (lote 2b) ---------------------------------------------------------------------------------------------


def cplc(
    periodo: str = "000", periodicidade: str = "A", ano: int = 2026, *,
    contas: list[tuple[str, list[tuple[str, str, str]]]] | None = None,
) -> bytes:
    """`contas`: lista de (conta central, [(conta local, descrição, tipo de conta), …]). Por omissão, a conta central
    `01` (agregadora no plano) com a local `01` (`A`) e a central `01.1` (movimento) com a local `01.1` (`M`)."""
    contas = contas if contas is not None else [
        ("01", [("01", "Conta sintética", "A")]), ("01.1", [("01.1", "Conta sintética", "M")]),
    ]
    id_local = 0
    centrais = []
    for i, (central, locais) in enumerate(contas, 1):
        filhos_locais = []
        for local, descricao, tipo in locais:
            id_local += 1
            filhos_locais.append(_bloco("ContaLocal", [
                ("ID_ContaLocal", id_local), ("ID_ContaCentral", i), ("ContaLocal", local),
                ("Descricao", descricao), ("TipoConta", tipo),
            ]))
        centrais.append(
            "<ContaCentral>" + _el("ID_ContaCentral", i) + _el("ContaCentral", central) + _el("Descricao", "Conta sintética")
            + f"<ContasLocais>{''.join(filhos_locais)}</ContasLocais></ContaCentral>"
        )
    return _documento("CPLC", periodo, periodicidade, ano, f"<ContasCentrais>{''.join(centrais)}</ContasCentrais>")
