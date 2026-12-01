from politica_autonomia import avaliar_autonomia
from avaliacao_risco import avaliar_risco


# ==========================================
# MILUZ - DECISION ENGINE
# ==========================================

def decidir_atendimento(intencao, mensagem):

    autonomia = avaliar_autonomia(intencao)

    risco = avaliar_risco(intencao, mensagem)

    modo = autonomia["modo_atendimento"]

    # Prioridade para situações críticas

    if risco["nivel_risco"] == "CRITICO":

        modo = "ENCAMINHAMENTO_HUMANO"

    elif autonomia["requer_encaminhamento"]:

        modo = "ENCAMINHAMENTO_HUMANO"

    elif risco["requer_revisao_humana"]:

        modo = "REVISAO_HUMANA"

    return {
        "intencao": intencao,

        "nivel_risco": risco["nivel_risco"],

        "motivo_risco": risco["motivo_risco"],

        "modo_atendimento": modo,

        "resposta_automatica":
            modo == "AUTOMATICO",

        "gerar_sugestao":
            modo == "REVISAO_HUMANA",

        "requer_aprovacao":
            modo == "REVISAO_HUMANA",

        "requer_encaminhamento":
            modo == "ENCAMINHAMENTO_HUMANO",

        "requer_esclarecimento":
            modo == "ESCLARECIMENTO",

        "encaminhamento_prioritario":
            risco["encaminhamento_prioritario"]
    }
