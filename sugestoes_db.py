from contextlib import closing
from datetime import datetime, timezone

from database import conectar_banco


# ==========================================
# MILUZ - SUGGESTION MANAGEMENT
# ==========================================

def criar_tabela_sugestoes():

    with closing(conectar_banco()) as conexao:

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS sugestoes_ia (

                id_sugestao INTEGER PRIMARY KEY AUTOINCREMENT,

                id_pedido INTEGER NOT NULL,

                intencao TEXT NOT NULL,

                mensagem_cliente TEXT NOT NULL,

                sugestao_original TEXT NOT NULL,

                resposta_final TEXT,

                origem_sugestao TEXT NOT NULL
                    CHECK (
                        origem_sugestao IN (
                            'PYTHON_LOCAL',
                            'GEMINI'
                        )
                    ),

                nivel_risco TEXT NOT NULL
                    CHECK (
                        nivel_risco IN (
                            'BAIXO',
                            'MODERADO',
                            'ALTO',
                            'CRITICO'
                        )
                    ),

                motivo_risco TEXT NOT NULL,

                status_sugestao TEXT NOT NULL
                    DEFAULT 'PENDENTE'
                    CHECK (
                        status_sugestao IN (
                            'PENDENTE',
                            'APROVADA',
                            'EDITADA',
                            'DESCARTADA'
                        )
                    ),

                data_criacao TEXT NOT NULL,

                data_revisao TEXT,

                observacao_revisor TEXT,

                FOREIGN KEY (id_pedido)
                    REFERENCES pedidos(id_pedido)

            )
        """)

        conexao.execute("""
            CREATE INDEX IF NOT EXISTS
                idx_sugestoes_pedido_status

            ON sugestoes_ia (
                id_pedido,
                status_sugestao
            )
        """)

        conexao.commit()


# ==========================================
# SALVAR SUGESTAO PENDENTE
# ==========================================

def salvar_sugestao(
    id_pedido,
    id_cliente,
    sugestao
):

    data_criacao = datetime.now(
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
                INSERT INTO sugestoes_ia (
                    id_pedido,
                    intencao,
                    mensagem_cliente,
                    sugestao_original,
                    origem_sugestao,
                    nivel_risco,
                    motivo_risco,
                    status_sugestao,
                    data_criacao
                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, (
                id_pedido,
                sugestao["intencao"],
                sugestao["mensagem_cliente"],
                sugestao["sugestao"],
                sugestao["origem_sugestao"],
                sugestao["nivel_risco"],
                sugestao["motivo_risco"],
                "PENDENTE",
                data_criacao
            ))

            id_sugestao = cursor.lastrowid

    return {
        "id_sugestao": id_sugestao,
        "id_pedido": id_pedido,
        "status_sugestao": "PENDENTE",
        "requer_aprovacao": True,
        "envio_automatico": False,
        "data_criacao": data_criacao
    }


# ==========================================
# CONSULTAR HISTORICO DE SUGESTOES
# ==========================================

def consultar_sugestoes(
    id_pedido,
    id_cliente
):

    with closing(conectar_banco()) as conexao:

        registros = conexao.execute("""
            SELECT s.*

            FROM sugestoes_ia AS s

            INNER JOIN pedidos AS p
                ON p.id_pedido = s.id_pedido

            WHERE s.id_pedido = ?
            AND p.id_cliente = ?

            ORDER BY s.id_sugestao DESC

        """, (
            id_pedido,
            id_cliente
        )).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]


# ==========================================
# HUMAN APPROVAL ENGINE
# ==========================================

def revisar_sugestao(
    id_sugestao,
    id_pedido,
    id_cliente,
    acao,
    resposta_editada=None,
    observacao=None
):

    if not isinstance(acao, str):

        raise ValueError(
            "Ação de revisão inválida."
        )

    acao = acao.strip().upper()

    acoes_validas = {

        "APROVAR": "APROVADA",

        "EDITAR": "EDITADA",

        "DESCARTAR": "DESCARTADA"

    }

    if acao not in acoes_validas:

        raise ValueError(
            "Ação de revisão inválida."
        )

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            # Verifica a sugestao e o pedido vinculado

            registro = conexao.execute("""
                SELECT s.*

                FROM sugestoes_ia AS s

                INNER JOIN pedidos AS p
                    ON p.id_pedido = s.id_pedido

                WHERE s.id_sugestao = ?
                AND s.id_pedido = ?
                AND p.id_cliente = ?

            """, (
                id_sugestao,
                id_pedido,
                id_cliente
            )).fetchone()

            if not registro:

                raise ValueError(
                    "Sugestão não encontrada."
                )

            # Impede revisoes duplicadas

            if registro["status_sugestao"] != "PENDENTE":

                raise ValueError(
                    "Esta sugestão já foi revisada."
                )

            # Aprovar sem alteracoes

            if acao == "APROVAR":

                resposta_final = registro[
                    "sugestao_original"
                ]

            # Editar e aprovar

            elif acao == "EDITAR":

                if (
                    not isinstance(resposta_editada, str)
                    or not resposta_editada.strip()
                ):

                    raise ValueError(
                        "Informe a resposta corrigida."
                    )

                resposta_final = resposta_editada.strip()

                if len(resposta_final) > 5000:

                    raise ValueError(
                        "A resposta excede o limite permitido."
                    )

            # Descartar sugestao

            else:

                resposta_final = None

            novo_status = acoes_validas[acao]

            data_revisao = datetime.now(
                timezone.utc
            ).isoformat()

            # Registra a decisao humana

            cursor = conexao.execute("""
                UPDATE sugestoes_ia

                SET status_sugestao = ?,
                    resposta_final = ?,
                    data_revisao = ?,
                    observacao_revisor = ?

                WHERE id_sugestao = ?
                AND status_sugestao = 'PENDENTE'

            """, (
                novo_status,
                resposta_final,
                data_revisao,
                observacao,
                id_sugestao
            ))

            if cursor.rowcount != 1:

                raise ValueError(
                    "Não foi possível registrar a revisão."
                )

            # Recupera o registro atualizado

            atualizado = conexao.execute("""
                SELECT *

                FROM sugestoes_ia

                WHERE id_sugestao = ?

            """, (
                id_sugestao,
            )).fetchone()

            return dict(atualizado)


# ==========================================
# INICIALIZACAO
# ==========================================

if __name__ == "__main__":

    criar_tabela_sugestoes()

    print("=" * 45)
    print("MILUZ - SUGGESTION MANAGEMENT")
    print("=" * 45)

    print(
        "Tabela sugestoes_ia criada com sucesso!"
    )
