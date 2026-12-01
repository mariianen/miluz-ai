from pedidos import formatar_data, formatar_valor


# ==========================================
# RASTREAMENTO E ENTREGA
# ==========================================

def responder_entrega(pedido):

    status = pedido.get("status_logistico")

    numero = pedido["numero_pedido"]

    previsao = formatar_data(
        pedido.get("previsao_entrega")
    )

    if status == "ATRASADO":

        return (
            "Compreendemos a sua preocupação e pedimos "
            "sinceras desculpas pelo transtorno ocasionado. "
            "Sabemos o quanto é frustrante aguardar por "
            "uma compra e não recebê-la dentro do prazo "
            "previsto.\n\n"

            f"Ao consultarmos as informações do seu pedido "
            f"{numero}, identificamos que a entrega apresenta "
            "um atraso em relação à previsão inicial.\n\n"

            "Infelizmente, até o momento, não consta "
            "uma nova previsão de entrega em nosso sistema. "
            "Orientamos, por gentileza, que acompanhe as "
            "atualizações de rastreamento diretamente "
            "nos detalhes do seu pedido.\n\n"

            "Lamentamos a experiência e permanecemos "
            "à disposição para auxiliar no que for necessário."
        )

    elif status == "EM_TRANSPORTE":

        return (
            "Compreendemos a sua expectativa em receber "
            "o produto e será um prazer auxiliar!\n\n"

            f"Verificamos que o seu pedido {numero} "
            "já está em transporte.\n\n"

            f"A previsão de entrega registrada em nosso "
            f"sistema é {previsao}.\n\n"

            "Ressaltamos que essa previsão poderá sofrer "
            "alterações conforme as condições logísticas "
            "da plataforma de compra.\n\n"

            "Permanecemos à disposição!"
        )

    elif status == "ENTREGUE":

        data_entrega = formatar_data(
            pedido.get("data_entrega")
        )

        return (
            "Agradecemos o seu contato! Será um prazer "
            "auxiliar com as informações do pedido.\n\n"

            f"Consta em nosso sistema que o pedido "
            f"{numero} foi entregue em {data_entrega}.\n\n"

            "Caso não reconheça o recebimento, pedimos, "
            "por gentileza, que nos informe para que "
            "o caso possa ser encaminhado para análise "
            "da equipe responsável."
        )

    elif status == "AGUARDANDO_COLETA":

        return (
            "Compreendemos a sua expectativa em receber "
            "o produto.\n\n"

            f"Identificamos que o pedido {numero} "
            "está aguardando a coleta pela transportadora "
            "responsável.\n\n"

            "Orientamos que acompanhe as atualizações "
            "diretamente nos detalhes do seu pedido.\n\n"

            "Agradecemos a compreensão e permanecemos "
            "à disposição."
        )

    elif status == "CANCELADO":

        return (
            "Compreendemos a sua preocupação e lamentamos "
            "eventuais transtornos.\n\n"

            f"Identificamos que a entrega do pedido "
            f"{numero} consta como cancelada.\n\n"

            "Será necessário analisar as informações "
            "do cancelamento para orientar você sobre "
            "os próximos procedimentos."
        )

    return (
        "Compreendemos a sua solicitação. No momento, "
        "não temos informações logísticas suficientes "
        "para confirmar a situação da entrega.\n\n"

        "O caso necessita de uma análise complementar "
        "pela equipe responsável."
    )


# ==========================================
# PAGAMENTOS E REEMBOLSOS
# ==========================================

def responder_pagamento(pedido):

    status = pedido.get("status_pagamento")

    valor = formatar_valor(
        pedido.get("valor_centavos")
    )

    if status == "REEMBOLSO_SOLICITADO":

        return (
            "Compreendemos a sua preocupação e sabemos "
            "o quanto é importante receber um retorno "
            "sobre a restituição do valor da compra.\n\n"

            f"Identificamos uma solicitação de reembolso "
            f"vinculada ao seu pedido, no valor de {valor}.\n\n"

            "Até o momento, não consta a confirmação "
            "da conclusão do estorno em nosso sistema.\n\n"

            "Os prazos de restituição poderão variar "
            "conforme a modalidade de pagamento e os "
            "procedimentos da plataforma de compra.\n\n"

            "Agradecemos a compreensão e permanecemos "
            "à disposição para auxiliar."
        )

    elif status == "REEMBOLSADO":

        return (
            "Compreendemos a sua solicitação.\n\n"

            f"Consta em nosso sistema que o reembolso "
            f"no valor de {valor} foi processado.\n\n"

            "Caso ainda não identifique a restituição, "
            "orientamos que consulte os detalhes do "
            "pagamento na plataforma de compra.\n\n"

            "Permanecemos à disposição para auxiliar."
        )

    elif status == "APROVADO":

        return (
            "Compreendemos a sua solicitação e estamos "
            "à disposição para auxiliar.\n\n"

            "Verificamos que o pagamento do seu pedido "
            "foi aprovado e, até o momento, não consta "
            "uma solicitação de reembolso registrada "
            "em nosso sistema.\n\n"

            "Poderia nos informar o motivo pelo qual "
            "deseja solicitar o reembolso? Assim, "
            "poderemos orientar você sobre os "
            "procedimentos aplicáveis ao seu caso."
        )

    return (
        "Compreendemos a sua preocupação. Para evitar "
        "o fornecimento de informações incorretas, "
        "será necessária uma análise complementar "
        "da situação financeira do pedido."
    )


# ==========================================
# TROCAS E DEVOLUÇÕES
# ==========================================

def responder_devolucao(pedido):

    return (
        "Lamentamos que a sua experiência com a compra "
        "não tenha atendido às suas expectativas. "
        "Estamos à disposição para compreender melhor "
        "a situação e auxiliar da melhor maneira possível.\n\n"

        "Poderia nos informar o motivo pelo qual "
        "deseja solicitar a devolução?\n\n"

        "Caso o produto apresente algum defeito, "
        "avaria ou problema de funcionamento, "
        "solicitamos, por gentileza, imagens e, "
        "se possível, um vídeo demonstrando a situação, "
        "pelo canal de atendimento da plataforma.\n\n"

        "Essas informações poderão auxiliar na análise "
        "do ocorrido, sem prejuízo dos seus direitos "
        "como consumidor.\n\n"

        "Agradecemos a colaboração e permanecemos "
        "à disposição."
    )
