from agente import normalizar_texto


# ==========================================
# MILUZ - RISK ASSESSMENT ENGINE
# ==========================================

def avaliar_risco(intencao, mensagem):

    texto = normalizar_texto(mensagem)

    termos_criticos = [
        "acidente",
        "incendio",
        "choque eletrico",
        "fraude",
        "machucou",
        "ferimento",
        "explodiu",
        "pegou fogo"
    ]

    termos_alto_risco = [
        "reembolso",
        "estorno",
        "defeito",
        "quebrado",
        "avaria",
        "procon",
        "processo judicial",
        "compensacao"
    ]

    termos_moderados = [
        "atraso",
        "atrasado",
        "reclamacao",
        "insatisfeito",
        "nao chegou"
    ]

    if any(termo in texto for termo in termos_criticos):

        nivel = "CRITICO"
        motivo = "Possível situação de segurança ou fraude."

    elif (
        any(termo in texto for termo in termos_alto_risco)
        or intencao in {
            "TROCA_DEVOLUCAO",
            "PAGAMENTO_REEMBOLSO"
        }
    ):

        nivel = "ALTO"
        motivo = "Solicitação com impacto financeiro ou operacional."

    elif (
        any(termo in texto for termo in termos_moderados)
        or intencao in {
            "TRANSBORDO_HUMANO",
            "INTENCAO_INDEFINIDA"
        }
    ):

        nivel = "MODERADO"
        motivo = "Solicitação que necessita de atenção adicional."

    else:

        nivel = "BAIXO"
        motivo = "Solicitação de rotina."

    return {
        "nivel_risco": nivel,
        "motivo_risco": motivo,
        "requer_revisao_humana": nivel in {
            "ALTO",
            "CRITICO"
        },
        "encaminhamento_prioritario": nivel == "CRITICO"
    }
