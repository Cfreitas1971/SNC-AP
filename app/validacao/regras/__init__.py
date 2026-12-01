"""Regras de conteúdo (nível 3): motor, famílias de verificadores e registo por perfil (F2-T1)."""
from __future__ import annotations

from typing import Mapping

from app.validacao.regras import nt2017
from app.validacao.regras.motor import Verificador

# Registo de verificadores por perfil: escolhido por `perfil.codigo`, sem `if ano` (MEGA_PROMPT §7.3).
REGISTOS: Mapping[str, Mapping[str, Verificador]] = {"NT2017": nt2017.REGRAS}

# Verificações da aplicação sem regra numerada (F2-T9; E-092): código -> (tipo da ocorrência, verificador, tipos de
# ficheiro a que se aplica; `None` = todos). Deixam ocorrências e têm linha de resultado nos tipos a que se aplicam.
VERIFICACOES_APP: Mapping[str, Mapping[str, tuple[str, Verificador, frozenset[str] | None]]] = {
    "NT2017": nt2017.VERIFICACOES_APP
}
