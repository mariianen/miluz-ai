from contextlib import closing
from datetime import datetime, timezone

from database import conectar_banco


# ==========================================
# MILUZ - QUALITY MANAGEMENT
# ==========================================

PESOS_AVALIACAO = {

    "assertividade": 25,
    "procedimentos": 25,
    "resolucao": 20,
    "empatia": 10,
    "clareza": 10,
    "seguranca": 10
}


# ==========================================
# CRIAR TABELA DE AVALIACOES
# ==========================================

def criar_tabela_qualidade():

    with closing(conectar_banco()) as conexao:

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS avaliacoes_qualidade (

                id_avaliacao INTEGER PRIMARY KEY AUTOINCREMENT,

                id_interacao INTEGER NOT NULL UNIQUE,

                assertividade INTEGER NOT NULL
                    CHECK (assertividade BETWEEN 0 AND 5),

                procedimentos INTEGER NOT NULL
                    CHECK (procedimentos BETWEEN 0 AND 5),

                resolucao INTEGER NOT NULL
                    CHECK (resolucao BETWEEN 0 AND 5),

                empatia INTEGER NOT NULL
                    CHECK (empatia BETWEEN 0 AND 5),

                clareza INTEGER NOT NULL
                    CHECK (clareza BETWEEN 0 AND 5),

                seguranca INTEGER NOT NULL
                    CHECK (seguranca BETWEEN 0 AND 5),

                nota_final REAL NOT NULL
                    CHECK (nota_final BETWEEN 0 AND 100),

                resultado TEXT NOT NULL
                    CHECK (
                        resultado IN (
                            'APROVADA',
                            'CORRIGIDA',
                            'REPROVADA'
                        )
                    ),

                falha_critica INTEGER NOT NULL DEFAULT 0
                    CHECK (falha_critica IN (0, 1)),

                feedback TEXT,

                resposta_corrigida TEXT,

                elegivel_base_conhecimento INTEGER
                    NOT NULL DEFAULT 0
                    CHECK (
                        elegivel_base_conhecimento IN (0, 1)
                    ),

                data_avaliacao TEXT NOT NULL,

                FOREIGN KEY (id_interacao)
                    REFERENCES historico_conversas(id_interacao)

            )
        """)

        conexao.commit()


# ==========================================
# CALCULAR QUALITY SCORE
# ==========================================

def calcular_nota(notas):

    pontuacao = 0

    for criterio, peso in PESOS_AVALIACAO.items():

        valor = notas.get(criterio)

        if (
            type(valor) is not int
            or not 0 <= valor <= 5
        ):

            raise ValueError(
                f"Nota inválida para {criterio}."
            )

        pontuacao += (valor / 5) * peso

    return round(pontuacao, 2)


# ==========================================
# CLASSIFICAR QUALIDADE
# ==========================================

def classificar_qualidade(nota, falha_critica=False):

    if falha_critica:
        return "REPROVADA"

    if nota >= 90:
        return "EXCELENTE"

    if nota >= 70:
        return "PRECISA_MELHORIAS"

    return "INSATISFATORIA"


# ==========================================
# REGISTRAR AVALIACAO
# ==========================================

def registrar_avaliacao(
    id_interacao,
    id_pedido,
    id_cliente,
    notas,
    resultado,
    feedback=None,
    resposta_corrigida=None,
    falha_critica=False,
    elegivel_base_conhecimento=False
):

    nota_final = calcular_nota(notas)

    resultado = resultado.strip().upper()

    feedback = (feedback or "").strip()

    resposta_corrigida = (
        resposta_corrigida or ""
    ).strip()

    resultados_validos = [
        "APROVADA",
        "CORRIGIDA",
        "REPROVADA"
    ]

    if resultado not in resultados_validos:

        raise ValueError(
            "Resultado de avaliação inválido."
        )

    if falha_critica:

        resultado = "REPROVADA"

    if resultado == "APROVADA" and nota_final < 90:

        raise ValueError(
            "A aprovação exige nota mínima de 90."
        )

    if resultado == "CORRIGIDA" and not resposta_corrigida:

        raise ValueError(
            "Informe a resposta corrigida."
        )

    if resultado != "APROVADA" and not feedback:

        raise ValueError(
            "Informe o feedback da avaliação."
        )

    if resultado != "CORRIGIDA":

        resposta_corrigida = None

    # Uma falha crítica impede o reaproveitamento
    # direto da interação na base de conhecimento.

    if falha_critica or resultado == "REPROVADA":

        elegivel_base_conhecimento = False

    data_avaliacao = datetime.now(
        timezone.utc
    ).isoformat()

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            interacao = conexao.execute("""
                SELECT h.*

                FROM historico_conversas AS h

                INNER JOIN pedidos AS p
                    ON p.id_pedido = h.id_pedido

                WHERE h.id_interacao = ?
                AND h.id_pedido = ?
                AND p.id_cliente = ?

            """, (
                id_interacao,
                id_pedido,
                id_cliente
            )).fetchone()

            if not interacao:

                raise ValueError(
                    "Interação indisponível."
                )

            if interacao["origem_resposta"] != "IA":

                raise ValueError(
                    "Esta etapa avalia apenas respostas da IA."
                )

            if interacao["status_qualidade"] == "AVALIADA":

                raise ValueError(
                    "Esta interação já foi avaliada."
                )

            if interacao["id_conversa"].startswith("TESTE-"):

                elegivel_base_conhecimento = False

            cursor = conexao.execute("""
                INSERT INTO avaliacoes_qualidade (

                    id_interacao,
                    assertividade,
                    procedimentos,
                    resolucao,
                    empatia,
                    clareza,
                    seguranca,
                    nota_final,
                    resultado,
                    falha_critica,
                    feedback,
                    resposta_corrigida,
                    elegivel_base_conhecimento,
                    data_avaliacao

                )

                VALUES (
                    ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?
                )

            """, (
                id_interacao,
                notas["assertividade"],
                notas["procedimentos"],
                notas["resolucao"],
                notas["empatia"],
                notas["clareza"],
                notas["seguranca"],
                nota_final,
                resultado,
                int(falha_critica),
                feedback,
                resposta_corrigida,
                int(elegivel_base_conhecimento),
                data_avaliacao
            ))

            id_avaliacao = cursor.lastrowid

            conexao.execute("""
                UPDATE historico_conversas

                SET status_qualidade = 'AVALIADA'

                WHERE id_interacao = ?

            """, (id_interacao,))

    return {

        "id_avaliacao": id_avaliacao,

        "id_interacao": id_interacao,

        "nota_final": nota_final,

        "classificacao": classificar_qualidade(
            nota_final,
            falha_critica
        ),

        "resultado": resultado,

        "falha_critica": falha_critica,

        "feedback": feedback,

        "resposta_corrigida": resposta_corrigida,

        "elegivel_base_conhecimento":
            bool(elegivel_base_conhecimento),

        "data_avaliacao": data_avaliacao
    }


# ==========================================
# CONSULTAR AVALIACOES
# ==========================================

def consultar_avaliacoes(id_pedido, id_cliente):

    with closing(conectar_banco()) as conexao:

        registros = conexao.execute("""
            SELECT

                a.*,

                h.mensagem_cliente,

                h.resposta_enviada,

                h.intencao,

                h.origem_resposta,

                h.motor_processamento,

                h.id_conversa

            FROM avaliacoes_qualidade AS a

            INNER JOIN historico_conversas AS h
                ON h.id_interacao = a.id_interacao

            INNER JOIN pedidos AS p
                ON p.id_pedido = h.id_pedido

            WHERE h.id_pedido = ?
            AND p.id_cliente = ?

            ORDER BY a.id_avaliacao DESC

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

    criar_tabela_qualidade()

    print("=" * 45)
    print("MILUZ - QUALITY MANAGEMENT")
    print("=" * 45)
    print("Tabela avaliacoes_qualidade criada com sucesso!")
