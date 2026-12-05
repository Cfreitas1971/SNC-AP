"""Configuração da aplicação (F1-D1, F1-D2).

Ordem: variáveis de ambiente `SNCAP_*` > `.env` na raiz > omissão.
Não cria pastas: cria-as quem as usa.
"""
from __future__ import annotations

import os
import re
import ssl
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Mapping
from urllib.parse import urlsplit

from app.envio import ANFITRIAO_PRE_PRODUCAO, CENARIOS_SIMULADOR, MODOS_ENVIO

RAIZ = Path(__file__).resolve().parents[2]


class ConfiguracaoInvalida(Exception):
    """A configuração tem um valor que a aplicação recusa."""


@dataclass(frozen=True)
class Config:
    raiz: Path
    pasta_entrada: Path
    pasta_validados: Path
    pasta_arquivo: Path
    base_dados: Path
    anfitriao: str
    porta: int
    intervalo_leitura_s: int
    # Envio (F5-T1, F5-T3, F5-T4): com omissão, para os `Config(...)` já escritos continuarem a funcionar.
    modo_envio: str = "simulado"
    s3cp_endereco: str | None = None
    s3cp_ca: Path | None = None
    simulador_cenario: str = "aceite"
    simulador_atraso_s: int = 20
    # Feriados para o prazo (F5-T14; D-57, P-37): fornecidos pela equipa, nenhum no código.
    feriados: tuple[date, ...] = ()


def ler_ficheiro_env(caminho: Path) -> dict[str, str]:
    """Lê linhas `CHAVE=valor`; `#` comenta; sem aspas nem expansão; só UTF-8, com ou sem BOM."""
    valores: dict[str, str] = {}
    if not caminho.is_file():
        return valores
    try:
        texto = caminho.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ConfiguracaoInvalida(
            f"O ficheiro {caminho} não está em UTF-8. Grave-o em UTF-8 "
            "(no PowerShell 5.1: Out-File -Encoding utf8; o '>' grava em UTF-16)."
        ) from exc
    if "\x00" in texto:
        # Um .env em UTF-16 ou UTF-32 sem BOM lê-se como UTF-8 sem erro, mas com bytes nulos (E-065).
        raise ConfiguracaoInvalida(
            f"O ficheiro {caminho} tem bytes nulos: parece gravado em UTF-16 ou UTF-32 sem BOM. "
            "Grave-o em UTF-8 (no PowerShell 5.1: Out-File -Encoding utf8)."
        )
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.partition("=")
        chave = chave.strip()
        if chave:
            valores[chave] = valor.strip()
    return valores


def _inteiro(nome: str, texto: str, minimo: int, maximo: int | None = None) -> int:
    try:
        valor = int(texto)
    except ValueError:
        raise ConfiguracaoInvalida(f"{nome} tem de ser um número inteiro (recebido: {texto!r}).")
    if valor < minimo:
        raise ConfiguracaoInvalida(f"{nome} tem de ser pelo menos {minimo} (recebido: {valor}).")
    if maximo is not None and valor > maximo:
        raise ConfiguracaoInvalida(f"{nome} tem de ser no máximo {maximo} (recebido: {valor}).")
    return valor


def _caminho(texto: str, raiz: Path) -> Path:
    caminho = Path(texto)
    if not caminho.is_absolute():
        caminho = raiz / caminho
    return caminho.resolve()


def _validar_base(caminho: Path) -> None:
    texto = str(caminho)
    if texto.startswith("\\\\") or texto.startswith("//"):
        raise ConfiguracaoInvalida(
            f"A base de dados não pode ficar numa partilha de rede (UNC): {texto}. "
            "Use o disco local do PC."
        )
    if "onedrive" in texto.lower():
        raise ConfiguracaoInvalida(
            f"A base de dados não pode ficar numa pasta do OneDrive: {texto}. "
            "Use o disco local do PC."
        )


def _modo_envio(texto: str) -> str:
    if texto not in MODOS_ENVIO:
        raise ConfiguracaoInvalida(
            f"SNCAP_MODO_ENVIO tem de ser 'simulado' ou 'pre_producao' (recebido: {texto!r}). "
            "O envio em produção não está disponível nesta versão: depende da resposta à P-53 "
            "(docs/DUVIDAS.md) e só a pessoa o liga."
        )
    return texto


def _endereco_pre_producao(texto: str | None) -> str:
    """F5-T1: `https://` e o anfitrião exato da pré-produção; nunca o `soap:address` do WSDL."""
    exemplo = f"https://{ANFITRIAO_PRE_PRODUCAO}/catalogoEE3A77.asmx"
    if not texto:
        raise ConfiguracaoInvalida(
            f"No modo pre_producao, SNCAP_S3CP_ENDERECO é obrigatório (por exemplo {exemplo})."
        )
    try:
        partes = urlsplit(texto)
        partes.port  # uma porta inválida levanta ValueError
    except ValueError:
        partes = None
    # Não se repete o endereço recebido na mensagem: podia trazer utilizador e senha.
    if partes is None or partes.username is not None or partes.password is not None:
        raise ConfiguracaoInvalida(
            f"SNCAP_S3CP_ENDERECO não é um endereço válido sem utilizador nem senha (por exemplo {exemplo})."
        )
    if partes.scheme != "https" or partes.hostname != ANFITRIAO_PRE_PRODUCAO:
        raise ConfiguracaoInvalida(
            f"No modo pre_producao, SNCAP_S3CP_ENDERECO tem de ser https:// e do anfitrião "
            f"{ANFITRIAO_PRE_PRODUCAO} (recebido: esquema {partes.scheme!r}, anfitrião {partes.hostname!r})."
        )
    return texto


def _certificado(caminho: Path) -> Path:
    """F5-T3: o ficheiro existe e tem pelo menos um certificado legível, em PEM ou DER."""
    try:
        dados = caminho.read_bytes()
    except OSError as exc:
        raise ConfiguracaoInvalida(
            f"SNCAP_S3CP_CA aponta para {caminho}, que não existe ou não se consegue ler."
        ) from exc
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        if b"-----BEGIN" in dados:
            contexto.load_verify_locations(cadata=dados.decode("ascii"))
        else:
            contexto.load_verify_locations(cadata=dados)
    except (ssl.SSLError, ValueError, UnicodeDecodeError) as exc:
        raise ConfiguracaoInvalida(
            f"SNCAP_S3CP_CA aponta para {caminho}, que não tem um certificado legível (PEM ou DER)."
        ) from exc
    if not contexto.cert_store_stats()["x509"]:
        raise ConfiguracaoInvalida(f"SNCAP_S3CP_CA aponta para {caminho}, que não tem nenhum certificado.")
    return caminho


def _cenario_simulador(texto: str) -> str:
    if texto not in CENARIOS_SIMULADOR:
        raise ConfiguracaoInvalida(
            f"SNCAP_SIMULADOR_CENARIO tem de ser um de {', '.join(CENARIOS_SIMULADOR)} (recebido: {texto!r})."
        )
    return texto


def _feriados(texto: str | None) -> tuple[date, ...]:
    """`SNCAP_FERIADOS`: datas `AAAA-MM-DD` separadas por vírgulas (F5-T14). Sem valor, nenhum feriado."""
    if not texto:
        return ()
    datas = set()
    for parte in texto.split(","):
        parte = parte.strip()
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", parte):
                raise ValueError
            datas.add(date.fromisoformat(parte))
        except ValueError:
            raise ConfiguracaoInvalida(
                f"SNCAP_FERIADOS tem de ter datas AAAA-MM-DD separadas por vírgulas (valor inválido: {parte!r})."
            ) from None
    return tuple(sorted(datas))


def carregar_config(
    ambiente: Mapping[str, str] | None = None, raiz: Path | None = None
) -> Config:
    if ambiente is None:
        ambiente = os.environ
    raiz = Path(raiz) if raiz is not None else RAIZ

    env = ler_ficheiro_env(raiz / ".env")

    def obter(nome: str, omissao: str | None = None) -> str | None:
        # Vazio ou só com espaços conta como não definido nessa fonte (E-030).
        for fonte in (ambiente, env):
            valor = fonte.get(nome)
            if valor is not None and valor.strip():
                return valor.strip()
        return omissao

    def pasta(nome: str, subpasta: str) -> Path:
        return _caminho(obter(nome, subpasta), raiz)

    texto_base = obter("SNCAP_BASE_DADOS")
    if texto_base:
        # Recusa-se o UNC antes de resolver: resolver uma partilha de rede contacta a rede.
        _validar_base(Path(texto_base))
        base = _caminho(texto_base, raiz)
    else:
        local = ambiente.get("LOCALAPPDATA")
        if not local:
            raise ConfiguracaoInvalida(
                "Sem LOCALAPPDATA nem SNCAP_BASE_DADOS: não sei onde guardar a base de dados. "
                "Defina SNCAP_BASE_DADOS."
            )
        base = _caminho(str(Path(local) / "SNC-AP_Report" / "snc_ap.sqlite3"), raiz)
    _validar_base(base)

    # Dentro do projeto só fica o que o .gitignore exclui (restrição 9; E-031).
    raiz_resolvida = raiz.resolve()
    omissoes = [(raiz / nome).resolve() for nome in ("entrada", "validados", "arquivo")]

    def dentro(alvo: Path, pasta_mae: Path) -> bool:
        return alvo == pasta_mae or pasta_mae in alvo.parents

    def pasta_de_trabalho(nome: str, subpasta: str) -> Path:
        alvo = pasta(nome, subpasta)
        if dentro(alvo, raiz_resolvida) and not any(dentro(alvo, o) for o in omissoes):
            raise ConfiguracaoInvalida(
                f"{nome} aponta para {alvo}, dentro da pasta do projeto mas fora das pastas "
                "que o .gitignore exclui (entrada, validados, arquivo). "
                "Use uma destas ou uma pasta fora do projeto."
            )
        return alvo

    if dentro(base, raiz_resolvida):
        raise ConfiguracaoInvalida(
            f"A base de dados não pode ficar dentro da pasta do projeto: {base}. "
            "Use o disco local do PC (por omissão, %LOCALAPPDATA%\\SNC-AP_Report)."
        )

    entrada = pasta_de_trabalho("SNCAP_PASTA_ENTRADA", "entrada")
    validados = pasta_de_trabalho("SNCAP_PASTA_VALIDADOS", "validados")
    arquivo = pasta_de_trabalho("SNCAP_PASTA_ARQUIVO", "arquivo")

    # As pastas de trabalho são separadas, e a base não fica em nenhuma delas: a receção nunca
    # escreve na entrada (DT-07) e a base fica no disco local (F1-D2) (E-062).
    pastas = [
        ("SNCAP_PASTA_ENTRADA", entrada),
        ("SNCAP_PASTA_VALIDADOS", validados),
        ("SNCAP_PASTA_ARQUIVO", arquivo),
    ]
    for i, (nome_a, a) in enumerate(pastas):
        for nome_b, b in pastas[i + 1:]:
            if dentro(a, b) or dentro(b, a):
                raise ConfiguracaoInvalida(
                    f"{nome_a} ({a}) e {nome_b} ({b}) são a mesma pasta ou uma está dentro da outra. "
                    "As pastas de entrada, validados e arquivo têm de ser separadas."
                )
        if dentro(base, a):
            raise ConfiguracaoInvalida(
                f"A base de dados ({base}) não pode ficar dentro de {nome_a} ({a}). "
                "Use o disco local do PC (por omissão, %LOCALAPPDATA%\\SNC-AP_Report)."
            )

    # Envio (F5-T1, F5-T3): no `simulado`, o endereço e o certificado ignoram-se (nem se leem).
    modo_envio = _modo_envio(obter("SNCAP_MODO_ENVIO", "simulado"))
    s3cp_endereco = None
    s3cp_ca = None
    if modo_envio == "pre_producao":
        s3cp_endereco = _endereco_pre_producao(obter("SNCAP_S3CP_ENDERECO"))
        texto_ca = obter("SNCAP_S3CP_CA")
        if texto_ca:
            caminho_ca = _caminho(texto_ca, raiz)
            if dentro(caminho_ca, raiz_resolvida):
                raise ConfiguracaoInvalida(
                    f"SNCAP_S3CP_CA aponta para {caminho_ca}, dentro da pasta do projeto. Guarde o certificado "
                    "fora do projeto (por exemplo em %LOCALAPPDATA%\\SNC-AP_Report)."
                )
            s3cp_ca = _certificado(caminho_ca)

    return Config(
        raiz=raiz,
        pasta_entrada=entrada,
        pasta_validados=validados,
        pasta_arquivo=arquivo,
        base_dados=base,
        anfitriao=obter("SNCAP_ANFITRIAO", "127.0.0.1"),
        porta=_inteiro("SNCAP_PORTA", obter("SNCAP_PORTA", "8000"), 1, 65535),
        intervalo_leitura_s=_inteiro(
            "SNCAP_INTERVALO_LEITURA_S", obter("SNCAP_INTERVALO_LEITURA_S", "300"), 0
        ),
        modo_envio=modo_envio,
        s3cp_endereco=s3cp_endereco,
        s3cp_ca=s3cp_ca,
        simulador_cenario=_cenario_simulador(obter("SNCAP_SIMULADOR_CENARIO", "aceite")),
        simulador_atraso_s=_inteiro(
            "SNCAP_SIMULADOR_ATRASO_S", obter("SNCAP_SIMULADOR_ATRASO_S", "20"), 0
        ),
        feriados=_feriados(obter("SNCAP_FERIADOS")),
    )
