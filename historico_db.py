from contextlib import closing
from datetime import datetime, timezone

from database import conectar_banco


# ==========================================
# MILUZ - CONVERSATION HISTORY
# ==========================================

def criar_tabela_historico():

    with closing(conectar_banco()) as conexao:

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS historico_conversas (

                id_interacao INTEGER PRIMARY KEY AUTOINCREMENT,

                id_pedido INTEGER NOT NULL,

                id_conversa TEXT NOT NULL,

                mensagem_cliente TEXT NOT NULL,

                resposta_enviada TEXT NOT NULL,

                intencao TEXT NOT NULL,

                origem_resposta TEXT NOT NULL
                    CHECK (
                        origem_resposta IN (
                            'IA',
                            'HUMANO'
                        )
                    ),

                motor_processamento TEXT NOT NULL,

                modo_atendimento TEXT NOT NULL,

                status_operacao TEXT NOT NULL,

                tempo_processamento_ms REAL NOT NULL
                    DEFAULT 0
                    CHECK (tempo_processamento_ms >= 0),

                status_qualidade TEXT NOT NULL
                    DEFAULT 'PENDENTE'
                    CHECK (
                        status_qualidade IN (
                            'PENDENTE',
                            'AVALIADA'
                        )
                    ),

                data_interacao TEXT NOT NULL,

                FOREIGN KEY (id_pedido)
                    REFERENCES pedidos(id_pedido)

            )
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
                idx_historico_pedido

            ON historico_conversas (
                id_pedido,
                id_interacao
            )
        """)

        conexao.commit()


# ==========================================
# REGISTRAR INTERACAO
# ==========================================

def registrar_interacao(
    id_pedido,
    id_cliente,
    id_conversa,
    mensagem_cliente,
    resposta_enviada,
    intencao,
    origem_resposta,
    motor_processamento,
    modo_atendimento,
    status_operacao,
    tempo_processamento_ms=0
):

    data_interacao = datetime.now(
        timezone.utc
    ).isoformat()

    with closing(conectar_banco()) as conexao:

        with conexao:

            pedido = conexao.execute("""
                SELECT id_pedido

                FROM pedidos

                WHERE id_pedido = ?
                AND id_cliente = ?

            """, (
                id_pedido,
                id_cliente
            )).fetchone()

            if not pedido:

                raise ValueError(
                    "Pedido indisponível para este cliente."
                )

            cursor = conexao.execute("""
                INSERT INTO historico_conversas (

                    id_pedido,
                    id_conversa,
                    mensagem_cliente,
                    resposta_enviada,
                    intencao,
                    origem_resposta,
                    motor_processamento,
                    modo_atendimento,
                    status_operacao,
                    tempo_processamento_ms,
                    data_interacao

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (
                id_pedido,
                id_conversa,
                mensagem_cliente,
                resposta_enviada,
                intencao,
                origem_resposta,
                motor_processamento,
                modo_atendimento,
                status_operacao,
                tempo_processamento_ms,
                data_interacao
            ))

            id_interacao = cursor.lastrowid

    return {
        "id_interacao": id_interacao,
        "id_pedido": id_pedido,
        "id_conversa": id_conversa,
        "origem_resposta": origem_resposta,
        "status_qualidade": "PENDENTE",
        "data_interacao": data_interacao
    }


# ==========================================
# CONSULTAR HISTORICO
# ==========================================

def consultar_historico(
    id_pedido,
    id_cliente
):

    with closing(conectar_banco()) as conexao:

        registros = conexao.execute("""
            SELECT h.*

            FROM historico_conversas AS h

            INNER JOIN pedidos AS p
                ON p.id_pedido = h.id_pedido

            WHERE h.id_pedido = ?
            AND p.id_cliente = ?

            ORDER BY h.id_interacao DESC

        """, (
            id_pedido,
            id_cliente
        )).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]


# ==========================================
# INICIALIZACAO
# ==========================================

if __name__ == "__main__":

    criar_tabela_historico()

    print("=" * 45)
    print("MILUZ - CONVERSATION HISTORY")
    print("=" * 45)
    print("Tabela historico_conversas criada com sucesso!")
