import sqlite3

from datetime import datetime, timezone
from contextlib import closing

from database import conectar_banco


# ==========================================
# MILUZ - HUMAN HANDOFF
# ==========================================


# CRIAÇÃO DA TABELA DE ATENDIMENTOS

def criar_tabela_atendimentos():

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("""
                CREATE TABLE IF NOT EXISTS atendimentos (

                    id_atendimento INTEGER PRIMARY KEY
                        AUTOINCREMENT,

                    id_pedido INTEGER NOT NULL,

                    motivo TEXT NOT NULL,

                    setor TEXT NOT NULL
                        DEFAULT 'POS_VENDA',

                    prioridade TEXT NOT NULL
                        DEFAULT 'NORMAL'
                        CHECK (
                            prioridade IN (
                                'NORMAL',
                                'ALTA',
                                'URGENTE'
                            )
                        ),

                    status TEXT NOT NULL
                        DEFAULT 'AGUARDANDO'
                        CHECK (
                            status IN (
                                'AGUARDANDO',
                                'EM_ATENDIMENTO',
                                'FINALIZADO'
                            )
                        ),

                    data_abertura TEXT NOT NULL,

                    data_atualizacao TEXT NOT NULL,

                    data_encerramento TEXT,

                    FOREIGN KEY (id_pedido)
                        REFERENCES pedidos(id_pedido)
                )
            """)

            # Impede dois atendimentos ativos
            # para o mesmo pedido

            conexao.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                idx_atendimento_ativo

                ON atendimentos(id_pedido)

                WHERE status IN (
                    'AGUARDANDO',
                    'EM_ATENDIMENTO'
                )
            """)


# ==========================================
# CLASSIFICAÇÃO DE PRIORIDADE
# ==========================================

def classificar_prioridade(motivo):

    texto = motivo.lower()

    palavras_urgentes = [
        "fraude",
        "acidente",
        "incêndio",
        "incendio",
        "choque elétrico"
    ]

    palavras_alta = [
        "atraso",
        "atrasado",
        "reembolso",
        "defeito",
        "avaria",
        "quebrado"
    ]

    if any(
        palavra in texto
        for palavra in palavras_urgentes
    ):
        return "URGENTE"

    if any(
        palavra in texto
        for palavra in palavras_alta
    ):
        return "ALTA"

    return "NORMAL"


# ==========================================
# FORMATAR PROTOCOLO
# ==========================================

def formatar_atendimento(registro):

    resultado = dict(registro)

    resultado["protocolo"] = (
        f"MG-{resultado['id_atendimento']:06d}"
    )

    return resultado


# ==========================================
# REGISTRAR ATENDIMENTO HUMANO
# ==========================================

def solicitar_atendimento(
    id_pedido,
    id_cliente,
    motivo
):

    motivo = motivo.strip()

    if not motivo:
        motivo = "Solicitação de atendimento humano"

    prioridade = classificar_prioridade(motivo)

    agora = datetime.now(
        timezone.utc
    ).isoformat()

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            # Confirma o vínculo entre
            # o cliente e o pedido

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
                    "Pedido indisponível para esta sessão."
                )

            # Verifica atendimento ativo

            existente = conexao.execute("""

                SELECT *

                FROM atendimentos

                WHERE id_pedido = ?

                  AND status IN (
                      'AGUARDANDO',
                      'EM_ATENDIMENTO'
                  )

            """, (id_pedido,)).fetchone()

            # Atualiza a prioridade de um
            # atendimento existente, se necessário

            if existente:

                niveis_prioridade = {
                    "NORMAL": 1,
                    "ALTA": 2,
                    "URGENTE": 3
                }

                prioridade_atual = existente["prioridade"]

                prioridade_elevada = (
                    niveis_prioridade[prioridade]
                    > niveis_prioridade[prioridade_atual]
                )

                if prioridade_elevada:

                    conexao.execute("""

                        UPDATE atendimentos

                        SET prioridade = ?,
                            motivo = ?,
                            data_atualizacao = ?

                        WHERE id_atendimento = ?

                    """, (
                        prioridade,
                        motivo[:2000],
                        agora,
                        existente["id_atendimento"]
                    ))

                    existente = conexao.execute("""

                        SELECT *

                        FROM atendimentos

                        WHERE id_atendimento = ?

                    """, (
                        existente["id_atendimento"],
                    )).fetchone()

                resultado = formatar_atendimento(
                    existente
                )

                resultado["novo_atendimento"] = False

                resultado["prioridade_elevada"] = (
                    prioridade_elevada
                )

                return resultado

            # Cria um novo atendimento

            cursor = conexao.execute("""

                INSERT INTO atendimentos (

                    id_pedido,
                    motivo,
                    setor,
                    prioridade,
                    status,
                    data_abertura,
                    data_atualizacao

                )

                VALUES (?, ?, ?, ?, ?, ?, ?)

            """, (

                id_pedido,
                motivo[:2000],
                "POS_VENDA",
                prioridade,
                "AGUARDANDO",
                agora,
                agora

            ))

            registro = conexao.execute("""

                SELECT *

                FROM atendimentos

                WHERE id_atendimento = ?

            """, (cursor.lastrowid,)).fetchone()

            resultado = formatar_atendimento(
                registro
            )

            resultado["novo_atendimento"] = True

            resultado["prioridade_elevada"] = False

            return resultado


# ==========================================
# CONSULTAR HISTÓRICO DE ATENDIMENTOS
# ==========================================

def consultar_atendimentos(
    id_pedido,
    id_cliente
):

    with closing(conectar_banco()) as conexao:

        registros = conexao.execute("""

            SELECT

                a.*,

                p.numero_pedido,

                c.nome AS cliente,

                (
                    SELECT COUNT(*)

                    FROM evidencias AS e

                    WHERE e.id_pedido = a.id_pedido

                ) AS total_evidencias

            FROM atendimentos AS a

            INNER JOIN pedidos AS p

                ON a.id_pedido = p.id_pedido

            INNER JOIN clientes AS c

                ON p.id_cliente = c.id_cliente

            WHERE a.id_pedido = ?
              AND p.id_cliente = ?

            ORDER BY a.id_atendimento DESC

        """, (

            id_pedido,
            id_cliente

        )).fetchall()

        return [

            formatar_atendimento(registro)

            for registro in registros
        ]


# ==========================================
# ATUALIZAR STATUS DO ATENDIMENTO
# ==========================================

def atualizar_status_atendimento(
    id_atendimento,
    id_pedido,
    id_cliente,
    novo_status
):

    transicoes = {

        "AGUARDANDO": [
            "EM_ATENDIMENTO"
        ],

        "EM_ATENDIMENTO": [
            "FINALIZADO"
        ],

        "FINALIZADO": []
    }

    agora = datetime.now(
        timezone.utc
    ).isoformat()

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            registro = conexao.execute("""

                SELECT a.*

                FROM atendimentos AS a

                INNER JOIN pedidos AS p

                    ON a.id_pedido = p.id_pedido

                WHERE a.id_atendimento = ?
                  AND a.id_pedido = ?
                  AND p.id_cliente = ?

            """, (

                id_atendimento,
                id_pedido,
                id_cliente

            )).fetchone()

            if not registro:

                raise ValueError(
                    "Atendimento não localizado."
                )

            status_atual = registro["status"]

            if novo_status == status_atual:

                return formatar_atendimento(registro)

            if novo_status not in transicoes[status_atual]:

                raise ValueError(
                    "Alteração de status não permitida."
                )

            encerramento = (

                agora

                if novo_status == "FINALIZADO"

                else None
            )

            conexao.execute("""

                UPDATE atendimentos

                SET status = ?,

                    data_atualizacao = ?,

                    data_encerramento = ?

                WHERE id_atendimento = ?

            """, (

                novo_status,
                agora,
                encerramento,
                id_atendimento

            ))

            atualizado = conexao.execute("""

                SELECT *

                FROM atendimentos

                WHERE id_atendimento = ?

            """, (id_atendimento,)).fetchone()

            return formatar_atendimento(
                atualizado
            )


# ==========================================
# RESPOSTA HUMANIZADA
# ==========================================

def responder_transbordo(atendimento):

    protocolo = atendimento["protocolo"]

    # Atendimento existente com prioridade elevada

    if atendimento.get("prioridade_elevada", False):

        prioridade = atendimento["prioridade"]

        return (
            "Compreendemos a gravidade da situação "
            "relatada e lamentamos o ocorrido.\n\n"

            f"Atualizamos o atendimento registrado "
            f"sob o protocolo {protocolo}, "
            f"elevando sua prioridade para "
            f"{prioridade}.\n\n"

            "As novas informações foram registradas "
            "para análise do setor responsável.\n\n"

            "Não será necessário abrir uma nova "
            "solicitação para o mesmo atendimento."
        )

    # Atendimento existente sem alteração de prioridade

    if not atendimento["novo_atendimento"]:

        return (
            "Compreendemos a sua solicitação e "
            "lamentamos que a situação ainda não "
            "tenha sido solucionada.\n\n"

            f"Identificamos que já existe um atendimento "
            f"registrado sob o protocolo {protocolo}, "
            "vinculado ao seu pedido.\n\n"

            "Não será necessário abrir uma nova "
            "solicitação para o mesmo atendimento.\n\n"

            "Agradecemos a compreensão e permanecemos "
            "à disposição."
        )

    # Novo atendimento

    return (
        "Compreendemos a sua solicitação e lamentamos "
        "não ter conseguido solucionar a situação "
        "por meio do atendimento virtual.\n\n"

        f"Registramos o seu atendimento sob o "
        f"protocolo {protocolo} e encaminhamos "
        "a solicitação à fila do setor responsável, "
        "para continuidade da análise do seu caso.\n\n"

        "Agradecemos a compreensão e permanecemos "
        "à disposição."
    )


# ==========================================
# INICIALIZAÇÃO DO MÓDULO
# ==========================================

if __name__ == "__main__":

    criar_tabela_atendimentos()

    print("Tabela de atendimentos criada com sucesso!")

    print("Controle de protocolos preparado!")

    print("Prevencao de duplicidade habilitada!")

    print("Human Handoff: ONLINE")