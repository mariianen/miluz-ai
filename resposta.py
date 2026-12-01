import json


def criar_resposta(
    intencao,
    resposta_cliente,
    acao_api="none",
    status_acao="nao_aplicavel",
    requer_transbordo=False
):
    return {
        "intencao": intencao,
        "acao_api": acao_api,
        "status_acao": status_acao,
        "requer_transbordo": requer_transbordo,
        "resposta_cliente": resposta_cliente
    }


def converter_json(resposta):
    return json.dumps(
        resposta,
        ensure_ascii=False,
        indent=4
    )


if __name__ == "__main__":
    resposta = criar_resposta(
        intencao="CONSULTA_BRINQUEDO_PRESENTE",
        resposta_cliente="Qual é a idade da criança?"
    )

    print(converter_json(resposta))
