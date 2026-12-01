# ==========================================
# MILUZ - BASE DE CONHECIMENTO INTELIGENTE
# ==========================================

from database import conectar_banco


def inicializar_base_conhecimento():

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("""

            CREATE TABLE IF NOT EXISTS base_conhecimento (

                id_conhecimento INTEGER
                    PRIMARY KEY AUTOINCREMENT,

                id_avaliacao INTEGER
                    NOT NULL UNIQUE,

                intencao TEXT NOT NULL,

                pergunta_referencia TEXT NOT NULL
                    CHECK (
                        LENGTH(TRIM(pergunta_referencia)) > 0
                    ),

                resposta_validada TEXT NOT NULL
                    CHECK (
                        LENGTH(TRIM(resposta_validada)) > 0
                    ),

                status TEXT NOT NULL
                    DEFAULT 'PENDENTE'
                    CHECK (
                        status IN (
                            'PENDENTE',
                            'VALIDADO',
                            'REJEITADO',
                            'ARQUIVADO'
                        )
                    ),

                data_criacao TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                data_validacao TEXT,

                observacoes TEXT NOT NULL
                    DEFAULT '',

                total_utilizacoes INTEGER NOT NULL
                    DEFAULT 0
                    CHECK (total_utilizacoes >= 0),

                FOREIGN KEY (id_avaliacao)
                    REFERENCES avaliacoes_qualidade (
                        id_avaliacao
                    )
                    ON DELETE RESTRICT,

                CHECK (
                    status != 'VALIDADO'
                    OR data_validacao IS NOT NULL
                )

            )

        """)

        conexao.execute("""

            CREATE INDEX IF NOT EXISTS
                idx_conhecimento_intencao_status

            ON base_conhecimento (
                intencao,
                status
            )

        """)

        conexao.commit()

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()

# ==========================================
# IMPORTAR CONHECIMENTO CANDIDATO
# ==========================================

def importar_conhecimento(
    id_avaliacao,
    pergunta_referencia,
    resposta_revisada
):

    pergunta_referencia = pergunta_referencia.strip()

    resposta_revisada = resposta_revisada.strip()

    if not pergunta_referencia:
        raise ValueError(
            "Informe uma pergunta de referência."
        )

    if not resposta_revisada:
        raise ValueError(
            "Informe uma resposta revisada."
        )

    if len(pergunta_referencia) > 2000:
        raise ValueError("Pergunta muito extensa.")

    if len(resposta_revisada) > 5000:
        raise ValueError("Resposta muito extensa.")

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("BEGIN IMMEDIATE")

        avaliacao = conexao.execute("""

            SELECT

                a.id_avaliacao,

                a.resultado,

                a.nota_final,

                a.falha_critica,

                a.elegivel_base_conhecimento,

                h.intencao,

                h.id_conversa,

                h.origem_resposta

            FROM avaliacoes_qualidade AS a

            INNER JOIN historico_conversas AS h

                ON h.id_interacao = a.id_interacao

            WHERE a.id_avaliacao = ?

        """, (id_avaliacao,)).fetchone()

        if not avaliacao:

            raise ValueError(
                "Avaliação não encontrada."
            )

        if avaliacao["origem_resposta"] != "IA":

            raise ValueError(
                "Origem da resposta não permitida."
            )

        if avaliacao["falha_critica"]:

            raise ValueError(
                "Avaliação possui falha crítica."
            )

        if avaliacao["resultado"] not in (
            "APROVADA",
            "CORRIGIDA"
        ):

            raise ValueError(
                "Avaliação não autorizada."
            )

        if not avaliacao[
            "elegivel_base_conhecimento"
        ]:

            raise ValueError(
                "Avaliação não elegível."
            )

        if str(
            avaliacao["id_conversa"]
        ).startswith("TESTE-"):

            raise ValueError(
                "Registro de teste não permitido."
            )

        existente = conexao.execute("""

            SELECT id_conhecimento

            FROM base_conhecimento

            WHERE id_avaliacao = ?

        """, (id_avaliacao,)).fetchone()

        if existente:

            raise ValueError(
                "Esta avaliação já foi importada."
            )

        cursor = conexao.execute("""

            INSERT INTO base_conhecimento (

                id_avaliacao,

                intencao,

                pergunta_referencia,

                resposta_validada,

                status,

                observacoes

            )

            VALUES (?, ?, ?, ?, 'PENDENTE', ?)

        """, (

            id_avaliacao,

            avaliacao["intencao"],

            pergunta_referencia,

            resposta_revisada,

            "Aguardando validação humana."

        ))

        id_conhecimento = cursor.lastrowid

        conexao.commit()

        return {

            "id_conhecimento": id_conhecimento,

            "id_avaliacao": id_avaliacao,

            "intencao": avaliacao["intencao"],

            "status": "PENDENTE",

            "mensagem":
                "Conhecimento importado com sucesso."

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()

# ==========================================
# VALIDAR CONHECIMENTO
# ==========================================

def revisar_conhecimento(
    id_conhecimento,
    novo_status,
    observacoes
):

    novo_status = novo_status.strip().upper()

    observacoes = observacoes.strip()

    if novo_status not in (
        "VALIDADO",
        "REJEITADO",
        "ARQUIVADO"
    ):

        raise ValueError(
            "Status de revisão inválido."
        )

    if not observacoes:

        raise ValueError(
            "Informe as observações da revisão."
        )

    if len(observacoes) > 3000:

        raise ValueError(
            "Observações muito extensas."
        )

    conexao = conectar_banco()

    try:

        conexao.execute(
            "PRAGMA foreign_keys = ON"
        )

        conexao.execute("BEGIN IMMEDIATE")

        conhecimento = conexao.execute("""

            SELECT *

            FROM base_conhecimento

            WHERE id_conhecimento = ?

        """, (id_conhecimento,)).fetchone()

        if not conhecimento:

            raise ValueError(
                "Conhecimento não encontrado."
            )

        status_atual = conhecimento["status"]

        transicoes_permitidas = {

            "PENDENTE": (
                "VALIDADO",
                "REJEITADO"
            ),

            "VALIDADO": (
                "ARQUIVADO",
            ),

            "REJEITADO": (
                "ARQUIVADO",
            ),

            "ARQUIVADO": ()

        }

        if novo_status not in (
            transicoes_permitidas.get(
                status_atual, ()
            )
        ):

            raise ValueError(
                f"Transição não permitida: "
                f"{status_atual} para {novo_status}."
            )

        conexao.execute("""

            UPDATE base_conhecimento

            SET

                status = ?,

                observacoes = ?,

                data_validacao = CASE

                    WHEN ? = 'VALIDADO'

                    THEN CURRENT_TIMESTAMP

                    ELSE data_validacao

                END

            WHERE id_conhecimento = ?

        """, (

            novo_status,

            observacoes,

            novo_status,

            id_conhecimento

        ))

        conexao.commit()

        return {

            "id_conhecimento": id_conhecimento,

            "status_anterior": status_atual,

            "status": novo_status,

            "observacoes": observacoes,

            "mensagem":
                "Revisão registrada com sucesso."

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()

# ==========================================
# LISTAR CONHECIMENTOS
# ==========================================

def listar_conhecimentos(status=None):

    status_permitidos = (
        "PENDENTE",
        "VALIDADO",
        "REJEITADO",
        "ARQUIVADO"
    )

    conexao = conectar_banco()

    try:

        consulta = """

            SELECT *

            FROM base_conhecimento

        """

        parametros = []

        if status is not None:

            status = status.strip().upper()

            if status not in status_permitidos:

                raise ValueError(
                    "Status de conhecimento inválido."
                )

            consulta += " WHERE status = ?"

            parametros.append(status)

        consulta += """

            ORDER BY id_conhecimento DESC

        """

        registros = conexao.execute(
            consulta,
            parametros
        ).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]

    finally:

        conexao.close()


# ==========================================
# CONSULTAR CONHECIMENTOS VALIDADOS
# ==========================================

def consultar_conhecimento_validado(intencao):

    intencao = intencao.strip().upper()

    if not intencao:

        raise ValueError(
            "Informe uma intenção de atendimento."
        )

    conexao = conectar_banco()

    try:

        registros = conexao.execute("""

            SELECT

                id_conhecimento,

                intencao,

                pergunta_referencia,

                resposta_validada,

                data_validacao,

                total_utilizacoes

            FROM base_conhecimento

            WHERE intencao = ?

                AND status = 'VALIDADO'

                AND data_validacao IS NOT NULL

            ORDER BY

                data_validacao DESC,

                id_conhecimento DESC

            LIMIT 5

        """, (intencao,)).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]

    finally:

        conexao.close()




# ==========================================
# INICIALIZAÇÃO MANUAL
# ==========================================

if __name__ == "__main__":

    inicializar_base_conhecimento()

    print(
        "Base de conhecimento da Miluz "
        "inicializada com sucesso!"
    )
