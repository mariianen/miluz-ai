
import json

from motor_decisao import decidir_atendimento


# ==========================================
# MILUZ - AGENT ASSIST
# ==========================================

def gerar_sugestao_ia(
    intencao,
    mensagem,
    resposta_base,
    usar_gemini=True
):

    decisao = decidir_atendimento(
        intencao,
        mensagem
    )

    if not decisao["gerar_sugestao"]:
        return None

    sugestao = resposta_base

    origem = "PYTHON_LOCAL"

    if usar_gemini:

        dados_atendimento = {

            "intencao_identificada": intencao,

            "mensagem_consumidor": mensagem,

            "nivel_risco": decisao["nivel_risco"],

            "resposta_referencia": resposta_base
        }

        prompt = (
            "Analise os dados do atendimento abaixo "
            "e gere uma sugestão de resposta, "
            "respeitando as instruções de sistema.\n\n"
            + json.dumps(
                dados_atendimento,
                ensure_ascii=False,
                indent=2
            )
        )

        try:

            from llm import consultar_gemini

            resultado = consultar_gemini(

                prompt,

                finalidade="AGENT_ASSIST"
            )

            if isinstance(resultado, dict):

                resposta = resultado.get(
                    "resposta_cliente"
                )

                if (
                    isinstance(resposta, str)
                    and resposta.strip()
                ):

                    sugestao = resposta.strip()

                    origem = "GEMINI"

        except Exception as erro:

            print(
                "[LOG] Falha ao gerar sugestão:",
                type(erro).__name__
            )

    return {
        "intencao": intencao,
        "mensagem_cliente": mensagem,
        "sugestao": sugestao,
        "origem_sugestao": origem,
        "nivel_risco": decisao["nivel_risco"],
        "motivo_risco": decisao["motivo_risco"],
        "status_sugestao": "PENDENTE",
        "requer_aprovacao": True,
        "envio_automatico": False
    }
