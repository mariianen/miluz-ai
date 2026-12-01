from contextlib import closing
from database import conectar_banco


# ==========================================
# MILUZ - ORDER INTELLIGENCE
# ==========================================


def consultar_pedido(id_pedido, id_cliente):

    with closing(conectar_banco()) as conexao:

        consulta = """
            SELECT
                p.id_pedido,
                p.numero_pedido,
                p.canal_venda,
                p.data_compra,
                p.status_pedido,

                c.nome AS cliente,

                pg.forma_pagamento,
                pg.valor_centavos,
                pg.status_pagamento,

                e.codigo_rastreio,
                e.transportadora,
                e.previsao_entrega,
                e.data_entrega,
                e.status_logistico

            FROM pedidos AS p

            INNER JOIN clientes AS c
                ON p.id_cliente = c.id_cliente

            LEFT JOIN pagamentos AS pg
                ON p.id_pedido = pg.id_pedido

            LEFT JOIN entregas AS e
                ON p.id_pedido = e.id_pedido

            WHERE p.id_pedido = ?
              AND p.id_cliente = ?
        """

        pedido = conexao.execute(
            consulta,
            (id_pedido, id_cliente)
        ).fetchone()

        if pedido is None:
            return None

        resultado = dict(pedido)

        consulta_itens = """
            SELECT
                pr.nome AS produto,
                ip.quantidade,
                ip.preco_unitario_centavos,

                (
                    ip.quantidade *
                    ip.preco_unitario_centavos
                ) AS subtotal_centavos

            FROM itens_pedido AS ip

            INNER JOIN produtos AS pr
                ON ip.id_produto = pr.id_produto

            WHERE ip.id_pedido = ?
        """

        itens = conexao.execute(
            consulta_itens,
            (id_pedido,)
        ).fetchall()

        resultado["itens"] = [
            dict(item)
            for item in itens
        ]

        return resultado


# ==========================================
# FORMATAÇÃO MONETÁRIA
# ==========================================

def formatar_valor(centavos):

    if centavos is None:
        return "Não informado"

    valor = centavos / 100

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# ==========================================
# FORMATAÇÃO DE DATAS
# ==========================================

def formatar_data(data):

    if not data:
        return "Não informada"

    ano, mes, dia = data.split("-")

    return f"{dia}/{mes}/{ano}"


# ==========================================
# TESTE DEMONSTRATIVO
# ==========================================

if __name__ == "__main__":

    import json

    for identificador in [1, 2, 3]:

        pedido = consultar_pedido(
            id_pedido=identificador,
            id_cliente=identificador
        )

        print("\n" + "=" * 50)

        print(
            json.dumps(
                pedido,
                ensure_ascii=False,
                indent=4
            )
        )
