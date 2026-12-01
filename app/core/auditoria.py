"""Registo de auditoria (T1.3)."""
from __future__ import annotations

import getpass

from sqlalchemy.orm import Session

from app.core.modelos import Auditoria, Ficheiro, Versao


def autor_atual() -> str:
    """O autor é a conta Windows da sessão (pressuposto A-20; a resposta à P-01 não fala da identificação)."""
    return getpass.getuser()


def registar(
    sessao: Session,
    acao: str,
    detalhe: str,
    autor: str | None = None,
    ficheiro: Ficheiro | None = None,
    versao: Versao | None = None,
) -> Auditoria:
    linha = Auditoria(
        autor=autor or autor_atual(),
        acao=acao,
        detalhe=detalhe,
        ficheiro_id=ficheiro.id if ficheiro is not None else None,
        versao_id=versao.id if versao is not None else None,
    )
    sessao.add(linha)
    sessao.flush()
    return linha
