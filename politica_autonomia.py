# ==========================================
# MILUZ - AUTONOMY POLICY
# ==========================================

POLITICAS_AUTONOMIA = {

    "RASTREIO_ENTREGA": "AUTOMATICO",

    "CONSULTA_BRINQUEDO_PRESENTE": "AUTOMATICO",

    "DUVIDA_POLITICA": "AUTOMATICO",

    "TROCA_DEVOLUCAO": "REVISAO_HUMANA",

    "PAGAMENTO_REEMBOLSO": "REVISAO_HUMANA",

    "TRANSBORDO_HUMANO": "ENCAMINHAMENTO_HUMANO",

    "INTENCAO_INDEFINIDA": "ESCLARECIMENTO"

}


def avaliar_autonomia(intencao):

    modo = POLITICAS_AUTONOMIA.get(
        intencao,
        "REVISAO_HUMANA"
    )

    return {
        "modo_atendimento": modo,

        "resposta_automatica":
            modo == "AUTOMATICO",

        "requer_aprovacao":
            modo == "REVISAO_HUMANA",

        "requer_encaminhamento":
            modo == "ENCAMINHAMENTO_HUMANO",

        "requer_esclarecimento":
            modo == "ESCLARECIMENTO"
    }
