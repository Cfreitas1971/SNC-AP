"""Preparação para envio: passagem a `PRONTO` e cópia para `validados` (T5.7; DT-13; F5-T6, F5-T12).

Só a última versão de um ficheiro `VALIDO` ou `COM_AVISOS` se prepara. Copiam-se para `validados\\<nome oficial>` os
bytes exatos dessa versão, lidos do arquivo e conferidos pelo SHA-256 (o original do SAP sem alterações segue byte a
byte: restrição 4). Nos períodos 013 e 014 nada se copia: o ficheiro fica `VALIDADO_PARA_TDC` (restrição 11). Um
ficheiro diferente já presente em `validados` só se substitui com confirmação, que mostra os dois SHA-256. A entrada e
o arquivo nunca se escrevem aqui. Usa o bloqueio da receção (F1-D6): nenhuma versão nova chega a meio. Uma cópia
gravada que não confere com o SHA-256 da versão não fica: repõe-se o que lá estava (ou nada, se não havia nenhum) e a
tentativa fica na auditoria (`preparacao_falhada`; P-54, decisão 2; F5-T16).
"""
from __future__ import annotations

import hashlib
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

from app.core.auditoria import autor_atual, registar
from app.core.config import Config
from app.core.modelos import (
    COM_AVISOS,
    PRONTO,
    VALIDADO_PARA_TDC,
    VALIDO,
    Ficheiro,
    Preparacao,
)
from app.normas.perfis import PERFIS
from app.rececao.leitura import BLOQUEIO, LIMITE_CAMINHO, _comprimento

ESTADOS_PREPARAVEIS = (VALIDO, COM_AVISOS)  # MEGA_PROMPT §8.6: "só ficheiros sem erros"
PERIODOS_TDC = ("013", "014")  # prestação de contas: segue pelo eContas, nunca por webservice

MENSAGEM_SEM_CATALOGO = "este perfil ainda não tem regras de conteúdo"


class ErroPreparacao(Exception):
    """Motivo, em português, de a preparação não se fazer; nada foi alterado. `codigo_http`: 404 ficheiro inexistente,
    409 estado, versão ou ficheiros que não o permitem."""

    def __init__(self, mensagem: str, codigo_http: int = 409):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.codigo_http = codigo_http


@dataclass(frozen=True)
class ConfirmacaoNecessaria:
    """Em `validados` já há um ficheiro com o mesmo nome e outro conteúdo: só se substitui com confirmação explícita
    (o pedido repete `sha256_existente`). Nada foi alterado."""

    ficheiro_id: int
    versao_id: int
    versao_numero: int
    nome: str
    destino: Path
    sha256_existente: str
    sha256_versao: str


@dataclass(frozen=True)
class Preparado:
    estado: str  # PRONTO ou VALIDADO_PARA_TDC
    versao_numero: int
    sha256: str
    destino: str | None  # relativo a `validados`; None nos períodos 013 e 014
    escrito: bool  # False se o destino já tinha o mesmo conteúdo (ou nos períodos 013 e 014)
    sha256_substituido: str | None


def _sha256(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def _repor(destino: Path, anteriores: bytes | None) -> bool:
    """Repõe em `destino` o que lá estava antes da tentativa (`anteriores`; None: não havia ficheiro). Devolve se
    `validados` ficou como antes. Pelo `os` do módulo, como a escrita da cópia (P-54, decisão 2; F5-T16)."""
    if anteriores is None:
        try:
            os.remove(destino)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        return True
    temporario = destino.with_name(f".{uuid.uuid4().hex}.tmp")
    try:
        try:
            temporario.write_bytes(anteriores)
            os.replace(temporario, destino)
        finally:
            if temporario.exists():
                temporario.unlink()
        return _sha256(destino.read_bytes()) == _sha256(anteriores)
    except OSError:
        return False


def pode_preparar(ficheiro: Ficheiro) -> bool:
    """O botão "Preparar para envio" aparece? As condições da preparação que se leem do ficheiro (a última versão, o
    arquivo e `validados` verificam-se ao preparar)."""
    perfil = PERFIS.get(ficheiro.perfil or "")
    sem_catalogo = perfil is not None and perfil.catalogo is None
    return bool(ficheiro.versoes) and ficheiro.estado in ESTADOS_PREPARAVEIS and not sem_catalogo


def preparar(
    config: Config,
    fabrica_sessoes,
    ficheiro_id: int,
    autor: str | None = None,
    substituir_sha256: str | None = None,
    versao_id: int | None = None,
) -> Preparado | ConfirmacaoNecessaria:
    """Prepara a última versão do ficheiro para envio (T5.7).

    `versao_id`: a versão que a equipa viu na página; se já não é a última, recusa. `substituir_sha256`: o SHA-256 do
    ficheiro de `validados` que a equipa confirmou substituir; se o ficheiro de lá já não tem esse SHA-256, volta a
    pedir confirmação. Recusa com `ErroPreparacao`; com um ficheiro diferente em `validados` e sem confirmação,
    devolve `ConfirmacaoNecessaria`. Em nenhum destes casos se altera nada.
    """
    with BLOQUEIO:
        return _preparar(config, fabrica_sessoes, ficheiro_id, autor or autor_atual(), substituir_sha256, versao_id)


def _preparar(
    config: Config, fabrica_sessoes, ficheiro_id: int, autor: str, substituir_sha256: str | None, versao_id: int | None
) -> Preparado | ConfirmacaoNecessaria:
    with fabrica_sessoes() as sessao:
        ficheiro = sessao.get(Ficheiro, ficheiro_id)
        if ficheiro is None or not ficheiro.versoes:
            raise ErroPreparacao(f"Não existe o ficheiro {ficheiro_id}.", 404)
        perfil = PERFIS.get(ficheiro.perfil or "")
        if perfil is not None and perfil.catalogo is None:
            raise ErroPreparacao(
                f"Não se prepara para envio: {MENSAGEM_SEM_CATALOGO} (perfil {perfil.codigo}). Nada foi alterado."
            )
        ultima = ficheiro.versoes[-1]
        if versao_id is not None and versao_id != ultima.id:
            raise ErroPreparacao(
                f"A versão pedida já não é a última do ficheiro (a última é a versão {ultima.numero}): só a última "
                "versão se prepara para envio. Nada foi alterado."
            )
        if ficheiro.estado not in ESTADOS_PREPARAVEIS:
            raise ErroPreparacao(
                f"O ficheiro está no estado {ficheiro.estado}: só se prepara para envio um ficheiro "
                f"{' ou '.join(ESTADOS_PREPARAVEIS)} (sem erros). Nada foi alterado."
            )
        estado_antes = ficheiro.estado

        if ficheiro.periodo in PERIODOS_TDC:
            sessao.add(
                Preparacao(
                    ficheiro_id=ficheiro.id, versao_id=ultima.id, sha256=ultima.sha256, destino=None, autor=autor
                )
            )
            ficheiro.estado = VALIDADO_PARA_TDC
            registar(
                sessao,
                "preparacao",
                f"{ultima.nome}: versão {ultima.numero} ({ultima.origem}), SHA-256 {ultima.sha256}; período "
                f"{ficheiro.periodo}: validado para o Tribunal de Contas (eContas), não se envia por webservice; nada "
                f"copiado para validados; estado anterior {estado_antes}, agora {VALIDADO_PARA_TDC}",
                autor=autor,
                ficheiro=ficheiro,
                versao=ultima,
            )
            sessao.commit()
            return Preparado(VALIDADO_PARA_TDC, ultima.numero, ultima.sha256, None, False, None)

        try:
            dados = (config.pasta_arquivo / ultima.caminho_arquivo).read_bytes()
        except OSError:
            raise ErroPreparacao(
                f"Não foi possível ler o original arquivado da versão {ultima.numero} ({ultima.nome}). "
                "Nada foi alterado."
            ) from None
        lido = _sha256(dados)
        if lido != ultima.sha256:
            raise ErroPreparacao(
                f"O original arquivado da versão {ultima.numero} não confere com o SHA-256 registado "
                f"(registado {ultima.sha256}, lido {lido}). Nada foi alterado."
            )

        destino = config.pasta_validados / ultima.nome
        temporario = destino.with_name(f".{uuid.uuid4().hex}.tmp")
        maior = max(_comprimento(destino), _comprimento(temporario))
        if maior > LIMITE_CAMINHO:
            pasta = _comprimento(config.pasta_validados)
            raise ErroPreparacao(
                f"O caminho em validados ficaria com {maior} carateres e o Windows só aceita {LIMITE_CAMINHO}: "
                f"a pasta validados ({config.pasta_validados}) tem {pasta} carateres e pode ter, no máximo, "
                f"{pasta - (maior - LIMITE_CAMINHO)}. Configure SNCAP_PASTA_VALIDADOS com um caminho mais curto. "
                "Nada foi alterado."
            )

        substituido = None
        escrever = True
        anteriores = None
        existente = None
        if destino.exists():
            try:
                anteriores = destino.read_bytes()
                existente = _sha256(anteriores)
            except OSError:
                raise ErroPreparacao(
                    f"Já existe {destino} e não foi possível lê-lo para o comparar. Nada foi alterado."
                ) from None
            if existente == ultima.sha256:
                escrever = False
            elif substituir_sha256 != existente:
                return ConfirmacaoNecessaria(
                    ficheiro.id, ultima.id, ultima.numero, ultima.nome, destino, existente, ultima.sha256
                )
            else:
                substituido = existente

        relativo = Path(ultima.nome).as_posix()
        if escrever:
            try:
                destino.parent.mkdir(parents=True, exist_ok=True)
                try:
                    temporario.write_bytes(dados)
                    os.replace(temporario, destino)
                finally:
                    if temporario.exists():
                        temporario.unlink()
            except OSError:
                raise ErroPreparacao(
                    f"Não foi possível gravar {destino}. Verifique se o ficheiro está aberto noutro programa e se há "
                    "permissão para escrever na pasta validados. O estado do ficheiro não mudou."
                ) from None
            try:
                escrito_sha = _sha256(destino.read_bytes())
            except OSError:  # uma cópia que não se lê depois de gravada não está conferida
                escrito_sha = None
            if escrito_sha != ultima.sha256:
                reposto = _repor(destino, anteriores)
                mensagem = f"O ficheiro gravado em validados não confere com o SHA-256 da versão: {destino}."
                if reposto and anteriores is not None:
                    mensagem += f" Foi reposto o ficheiro que lá estava (SHA-256 {existente})."
                    reposicao = (
                        f"reposto o ficheiro que lá estava (SHA-256 {existente}), cuja substituição tinha sido "
                        "confirmada"
                    )
                elif reposto:
                    mensagem += " Foi retirado: antes não havia ficheiro com este nome em validados."
                    reposicao = "retirada a cópia: antes não havia ficheiro"
                else:
                    o_que_estava = (
                        f"o ficheiro com o SHA-256 {existente}" if anteriores is not None else "nenhum ficheiro"
                    )
                    mensagem += (
                        f" Não foi possível repor o que lá estava ({o_que_estava}): o ficheiro em validados pode não "
                        "ser o da versão; confira-o ou retire-o antes de o usar."
                    )
                    reposicao = "a reposição falhou: em validados pode ter ficado um ficheiro que não confere"
                mensagem += " O estado do ficheiro não mudou."
                registar(
                    sessao,
                    "preparacao_falhada",
                    f"{ultima.nome}: versão {ultima.numero} ({ultima.origem}), SHA-256 {ultima.sha256}; destino "
                    f"validados/{relativo}: a cópia gravada não confere (SHA-256 lido {escrito_sha or 'ilegível'}); "
                    f"{reposicao}; estado {estado_antes}, não mudou",
                    autor=autor,
                    ficheiro=ficheiro,
                    versao=ultima,
                )
                sessao.commit()
                raise ErroPreparacao(mensagem)

        sessao.add(
            Preparacao(
                ficheiro_id=ficheiro.id,
                versao_id=ultima.id,
                sha256=ultima.sha256,
                destino=relativo,
                sha256_substituido=substituido,
                autor=autor,
            )
        )
        ficheiro.estado = PRONTO
        if not escrever:
            copia = "validados já tinha o mesmo conteúdo: nada escrito"
        elif substituido is not None:
            copia = f"substituído, com confirmação, o ficheiro que lá estava (SHA-256 {substituido})"
        else:
            copia = "copiado"
        registar(
            sessao,
            "preparacao",
            f"{ultima.nome}: versão {ultima.numero} ({ultima.origem}), SHA-256 {ultima.sha256}; destino "
            f"validados/{relativo}: {copia}; estado anterior {estado_antes}, agora {PRONTO}",
            autor=autor,
            ficheiro=ficheiro,
            versao=ultima,
        )
        sessao.commit()
        return Preparado(PRONTO, ultima.numero, ultima.sha256, relativo, escrever, substituido)
