from agente import classificar_intencao


# ==========================================
# MILUZ - HYBRID PROCESSING ENGINE
# ==========================================

INTENCOES_VALIDAS = {
    "TRANSBORDO_HUMANO",
    "PAGAMENTO_REEMBOLSO",
    "TROCA_DEVOLUCAO",
    "RASTREIO_ENTREGA",
    "CONSULTA_BRINQUEDO_PRESENTE",
    "DUVIDA_POLITICA",
    "INTENCAO_INDEFINIDA"
}


# ==========================================
# RESULTADO DO PROCESSAMENTO
# ==========================================

def criar_resultado_processamento(
    intencao,
    motor,
    gemini_habilitado,
    gemini_consultado=False,
    fallback_utilizado=False
):

    return {
        "intencao": intencao,
        "motor_processamento": motor,
        "gemini_habilitado": gemini_habilitado,
        "gemini_consultado": gemini_consultado,
        "fallback_utilizado": fallback_utilizado
    }


# ==========================================
# CLASSIFICACAO COM RASTREABILIDADE
# ==========================================

def classificar_com_rastreabilidade(
    mensagem,
    usar_gemini=True
):

    intencao_local = classificar_intencao(mensagem)

    # Prioridade para o processamento local

    if (
        intencao_local != "INTENCAO_INDEFINIDA"
        or not usar_gemini
    ):

        return criar_resultado_processamento(
            intencao=intencao_local,
            motor="PYTHON_LOCAL",
            gemini_habilitado=usar_gemini
        )

    # Consulta ao modelo de inteligencia artificial

    gemini_consultado = False

    try:

        from llm import consultar_gemini

        gemini_consultado = True

        resultado = consultar_gemini(mensagem)

        if isinstance(resultado, dict):

            intencao = resultado.get("intencao")

            if (
                isinstance(intencao, str)
                and intencao in INTENCOES_VALIDAS
            ):

                print("[LOG] Classificacao via Gemini.")

                return criar_resultado_processamento(
                    intencao=intencao,
                    motor="GEMINI",
                    gemini_habilitado=True,
                    gemini_consultado=True
                )

    except Exception as erro:

        print(
            "[LOG] Falha na integracao:",
            type(erro).__name__
        )

    # Fallback em caso de falha ou resposta invalida

    print("[LOG] Fallback local ativado.")

    return criar_resultado_processamento(
        intencao=intencao_local,
        motor="FALLBACK_LOCAL",
        gemini_habilitado=True,
        gemini_consultado=gemini_consultado,
        fallback_utilizado=True
    )


# ==========================================
# COMPATIBILIDADE COM A VERSAO ANTERIOR
# ==========================================

def classificar_hibrido(mensagem):

    resultado = classificar_com_rastreabilidade(
        mensagem,
        usar_gemini=True
    )

    return resultado["intencao"]
