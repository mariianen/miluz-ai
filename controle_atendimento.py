from motor_decisao import decidir_atendimento
from sugestoes_ia import gerar_sugestao_ia
from sugestoes_db import salvar_sugestao


def controlar_resposta(
    intencao,
    mensagem,
    resposta_base,
    id_pedido,
    id_cliente,
    usar_gemini=True
):

    decisao = decidir_atendimento(
        intencao,
        mensagem
    )

    resultado = {
        "decisao": decisao,
        "resposta_cliente": None,
        "id_sugestao": None,
        "requer_aprovacao": False,
        "requer_encaminhamento": False
    }

    modo = decisao["modo_atendimento"]

    if modo == "ENCAMINHAMENTO_HUMANO":

        resultado["requer_encaminhamento"] = True

        return resultado

    if modo == "REVISAO_HUMANA":

        sugestao = gerar_sugestao_ia(
            intencao,
            mensagem,
            resposta_base,
            usar_gemini
        )

        if sugestao is None:

            raise ValueError(
                "Não foi possível preparar a sugestão."
            )

        registro = salvar_sugestao(
            id_pedido,
            id_cliente,
            sugestao
        )

        resultado["id_sugestao"] = registro[
            "id_sugestao"
        ]

        resultado["requer_aprovacao"] = True

        resultado["resposta_cliente"] = (
            "Compreendemos sua solicitação. "
            "Registramos seu caso para análise "
            "da nossa equipe de atendimento."
        )

        return resultado

    if modo == "ESCLARECIMENTO":

        resultado["resposta_cliente"] = (
            "Poderia nos fornecer mais detalhes "
            "sobre sua solicitação?"
        )

        return resultado

    if modo == "AUTOMATICO":

        resultado["resposta_cliente"] = resposta_base

        return resultado

    raise ValueError(
        "Modo de atendimento não reconhecido."
    )
