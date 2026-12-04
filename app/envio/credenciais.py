"""Credencial do S3CP no Gestor de Credenciais do Windows (Fase 5, lote 2; F5-T2).

Só leitura (`advapi32.CredReadW`, tipo `CRED_TYPE_GENERIC`; `CredFree` sempre). A senha lê-se a cada operação e
nunca se guarda em atributo, base, log ou mensagem; não há variável de ambiente nem `.env` para ela (restrição 8).
"""
from __future__ import annotations

import ctypes
import sys
from functools import lru_cache

# Nome da credencial genérica de cada modo. O `simulado` não lê credencial nenhuma.
NOME_CREDENCIAL = {"pre_producao": "SNCAP_S3CP_PPR"}

CRED_TYPE_GENERIC = 1
ERROR_NOT_FOUND = 1168


class CredencialEmFalta(Exception):
    """A credencial não existe ou não se consegue ler: nada se envia."""


@lru_cache(maxsize=1)
def _estruturas():
    from ctypes import wintypes

    class FILETIME(ctypes.Structure):
        _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]

    class CREDENTIALW(ctypes.Structure):
        _fields_ = [
            ("Flags", wintypes.DWORD),
            ("Type", wintypes.DWORD),
            ("TargetName", wintypes.LPWSTR),
            ("Comment", wintypes.LPWSTR),
            ("LastWritten", FILETIME),
            ("CredentialBlobSize", wintypes.DWORD),
            ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
            ("Persist", wintypes.DWORD),
            ("AttributeCount", wintypes.DWORD),
            ("Attributes", ctypes.c_void_p),
            ("TargetAlias", wintypes.LPWSTR),
            ("UserName", wintypes.LPWSTR),
        ]

    return CREDENTIALW


def _advapi32():
    """As duas funções do `advapi32` que se usam (substituível nos testes)."""
    from ctypes import wintypes

    biblioteca = ctypes.WinDLL("advapi32", use_last_error=True)
    ler = biblioteca.CredReadW
    ler.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    ler.restype = wintypes.BOOL
    libertar = biblioteca.CredFree
    libertar.argtypes = [ctypes.c_void_p]
    libertar.restype = None
    return ler, libertar


def ler_credencial(nome: str) -> tuple[str, str]:
    """(utilizador, senha) da credencial genérica `nome`; `CredencialEmFalta` se não existir ou não se ler."""
    if sys.platform != "win32":
        raise CredencialEmFalta(f"A credencial {nome} só se lê do Gestor de Credenciais do Windows.")
    CREDENTIALW = _estruturas()
    ler, libertar = _advapi32()
    ponteiro = ctypes.POINTER(CREDENTIALW)()
    if not ler(nome, CRED_TYPE_GENERIC, 0, ctypes.byref(ponteiro)):
        codigo = ctypes.get_last_error()
        if codigo == ERROR_NOT_FOUND:
            raise CredencialEmFalta(
                f"A credencial {nome} não existe no Gestor de Credenciais do Windows deste utilizador. "
                "Crie-a como credencial genérica (utilizador e senha do S3CP); nada foi enviado."
            )
        raise CredencialEmFalta(
            f"Não foi possível ler a credencial {nome} do Gestor de Credenciais (erro do Windows {codigo}); "
            "nada foi enviado."
        )
    try:
        credencial = ponteiro.contents
        utilizador = credencial.UserName or ""
        tamanho = credencial.CredentialBlobSize
        blob = ctypes.string_at(credencial.CredentialBlob, tamanho) if tamanho else b""
    finally:
        libertar(ponteiro)
    try:
        senha = blob.decode("utf-16-le")
    except UnicodeDecodeError:
        raise CredencialEmFalta(f"A senha da credencial {nome} não está em UTF-16; nada foi enviado.") from None
    if not utilizador.strip() or not senha:
        raise CredencialEmFalta(f"A credencial {nome} não tem utilizador ou senha; nada foi enviado.")
    return utilizador, senha
