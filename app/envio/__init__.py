"""Envio por webservice ao S3CP (Fase 5; `docs/planos/F5_plano.md`).

Nenhum teste contacta o S3CP: os testes usam só o simulador local. O modo de produção não existe nesta
versão (F5-T1; depende da resposta à P-53).
"""

# Único anfitrião admitido no modo `pre_producao` (F5-T1): um endereço de produção nunca entra por engano.
ANFITRIAO_PRE_PRODUCAO = "ppr-ws.s3cp.unileo.gov.pt"

MODOS_ENVIO = ("simulado", "pre_producao")

# Cenários do simulador (F5-T4).
CENARIOS_SIMULADOR = (
    "aceite",
    "aceite_com_avisos",
    "rejeitado",
    "erro_submissao",
    "falha_rede",
    "falha_depois_de_receber",
    "resultado_0",
    "tipo_desconhecido",
)
