"""Impressão e validade dos certificados de `SNCAP_S3CP_CA` (F5-T17, P-57; `docs/planos/F5_certificado_servidor_plano.md`).

Só lê o ficheiro e decifra o mínimo do DER (a `Validity`), sem dependência nova: o `ssl` público não decifra um
certificado final. A impressão é o SHA-256 do DER, em hexadecimal maiúsculo sem separadores (como o `certutil`).
Não verifica nada: a confiança é a do `contexto_tls` (`app/envio/cliente.py`).
"""
from __future__ import annotations

import base64
import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Aviso de expiração (pressuposto do plano, 2.4): quando todos os certificados válidos expiram em menos disto.
DIAS_AVISO_EXPIRACAO = 30

_BLOCO_PEM = re.compile(rb"-----BEGIN CERTIFICATE-----(.*?)-----END CERTIFICATE-----", re.S)


@dataclass(frozen=True)
class InfoCertificado:
    """Um certificado do ficheiro: impressão SHA-256 do DER e validade, em UTC."""

    sha256: str
    valido_de: datetime
    valido_ate: datetime


def _tlv(b: bytes, i: int) -> tuple[int, int, int]:
    """(etiqueta, início do conteúdo, fim do conteúdo) do elemento DER que começa em `i`."""
    etiqueta, n = b[i], b[i + 1]
    i += 2
    if n & 0x80:  # comprimento em forma longa
        k = n & 0x7F
        n = int.from_bytes(b[i:i + k], "big")
        i += k
    return etiqueta, i, i + n


def _validade(der: bytes) -> tuple[datetime, datetime]:
    t, i, fim = _tlv(der, 0)  # Certificate
    if t != 0x30 or fim != len(der):
        raise ValueError("não é um certificado DER")
    _, i, _ = _tlv(der, i)  # TBSCertificate
    t, _, fim = _tlv(der, i)
    if t == 0xA0:  # [0] version
        i = fim
    for _ in range(3):  # serial, signature, issuer
        _, _, i = _tlv(der, i)
    _, i, _ = _tlv(der, i)  # Validity
    datas = []
    for _ in range(2):
        t, a, b = _tlv(der, i)  # 0x17 UTCTime, 0x18 GeneralizedTime
        formato = "%y%m%d%H%M%SZ" if t == 0x17 else "%Y%m%d%H%M%SZ"
        datas.append(datetime.strptime(der[a:b].decode("ascii"), formato).replace(tzinfo=timezone.utc))
        i = b
    return datas[0], datas[1]


def _info(der: bytes) -> InfoCertificado:
    try:
        valido_de, valido_ate = _validade(der)
    except (IndexError, ValueError, UnicodeDecodeError):
        raise ValueError("certificado ilegível") from None
    return InfoCertificado(hashlib.sha256(der).hexdigest().upper(), valido_de, valido_ate)


def ler_certificados(caminho: Path) -> list[InfoCertificado]:
    """Os certificados do ficheiro, pela ordem do ficheiro: PEM com um ou mais blocos, ou DER (um só).

    `OSError` se o ficheiro não se lê; `ValueError` se não tem nenhum certificado legível."""
    dados = Path(caminho).read_bytes()
    if b"-----BEGIN" in dados:
        blocos = _BLOCO_PEM.findall(dados)
        if not blocos:
            raise ValueError("certificado ilegível")
        ders = []
        for bloco in blocos:
            try:
                ders.append(base64.b64decode(b"".join(bloco.split()), validate=True))
            except ValueError:
                raise ValueError("certificado ilegível") from None
    else:
        ders = [dados]
    return [_info(der) for der in ders]


def estado(info: InfoCertificado, agora: datetime) -> str:
    """`valido`, `a_expirar` (faltam menos de `DIAS_AVISO_EXPIRACAO` dias), `expirado` ou `ainda_nao_valido`."""
    if agora < info.valido_de:
        return "ainda_nao_valido"
    if agora > info.valido_ate:
        return "expirado"
    if info.valido_ate - agora < timedelta(days=DIAS_AVISO_EXPIRACAO):
        return "a_expirar"
    return "valido"


def resumo(infos: list[InfoCertificado], agora: datetime) -> str:
    """`sem_valido` se nenhum está válido agora; `a_expirar` se todos os válidos estão a expirar; senão `ok`."""
    estados = [estado(i, agora) for i in infos]
    validos = [e for e in estados if e in ("valido", "a_expirar")]
    if not validos:
        return "sem_valido"
    if all(e == "a_expirar" for e in validos):
        return "a_expirar"
    return "ok"
