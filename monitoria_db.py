# ==========================================
# MILUZ - MONITORIA HUMANA
# ==========================================

from database import conectar_banco


CRITERIOS_MONITORIA = {

    "assertividade": 25,

    "procedimentos": 25,

    "resolucao": 20,

    "empatia": 10,

    "clareza": 10,

    "seguranca": 10

}


# ==========================================
# INICIALIZAR BANCO DE MONITORIA
# ==========================================

def inicializar_monitoria():

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.executescript("""

            CREATE TABLE IF NOT EXISTS atendimentos_humanos (

                id_atendimento INTEGER
                    PRIMARY KEY AUTOINCREMENT,

                id_atendente INTEGER NOT NULL,

                mensagem_cliente TEXT NOT NULL,

                resposta_atendente TEXT NOT NULL,

                intencao TEXT NOT NULL,

                canal TEXT NOT NULL,

                status_qualidade TEXT NOT NULL
                    DEFAULT 'PENDENTE'
                    CHECK (
                        status_qualidade IN (
                            'PENDENTE',
                            'AVALIADA'
                        )
                    ),

                data_atendimento TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (id_atendente)
                    REFERENCES usuarios(id_usuario)

            );

            CREATE TABLE IF NOT EXISTS monitorias_humanas (

                id_monitoria INTEGER
                    PRIMARY KEY AUTOINCREMENT,

                id_atendimento INTEGER NOT NULL UNIQUE,

                id_supervisor INTEGER NOT NULL,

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

                classificacao TEXT NOT NULL,

                resultado TEXT NOT NULL
                    CHECK (
                        resultado IN (
                            'APROVADA',
                            'CORRIGIDA',
                            'REPROVADA'
                        )
                    ),

                falha_critica INTEGER NOT NULL
                    DEFAULT 0
                    CHECK (falha_critica IN (0, 1)),

                feedback TEXT NOT NULL DEFAULT '',

                resposta_corrigida TEXT NOT NULL DEFAULT '',

                data_avaliacao TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (id_atendimento)
                    REFERENCES atendimentos_humanos(
                        id_atendimento
                    ),

                FOREIGN KEY (id_supervisor)
                    REFERENCES usuarios(id_usuario),

                CHECK (
                    falha_critica = 0
                    OR resultado = 'REPROVADA'
                ),

                CHECK (
                    resultado != 'APROVADA'
                    OR nota_final >= 90
                )

            );

            CREATE INDEX IF NOT EXISTS
                idx_atendimentos_atendente

            ON atendimentos_humanos(id_atendente);

            CREATE INDEX IF NOT EXISTS
                idx_atendimentos_qualidade

            ON atendimentos_humanos(status_qualidade);

        """)

        conexao.commit()

    finally:

        conexao.close()


# ==========================================
# VALIDAR PERFIL DO USUÁRIO
# ==========================================

def validar_usuario(conexao, id_usuario, perfis):

    usuario = conexao.execute("""

        SELECT id_usuario, nome, perfil, ativo

        FROM usuarios

        WHERE id_usuario = ?

    """, (id_usuario,)).fetchone()

    if not usuario or not usuario["ativo"]:

        raise ValueError("Usuário indisponível.")

    if usuario["perfil"] not in perfis:

        raise ValueError(
            "Perfil não autorizado para esta operação."
        )

    return usuario


# ==========================================
# REGISTRAR ATENDIMENTO HUMANO
# ==========================================

def registrar_atendimento_humano(
    id_atendente,
    mensagem_cliente,
    resposta_atendente,
    intencao,
    canal
):

    mensagem_cliente = mensagem_cliente.strip()

    resposta_atendente = resposta_atendente.strip()

    intencao = intencao.strip().upper()

    canal = canal.strip().upper()

    if not mensagem_cliente or not resposta_atendente:

        raise ValueError(
            "Informe a mensagem e a resposta."
        )

    if len(mensagem_cliente) > 2000:

        raise ValueError("Mensagem muito extensa.")

    if len(resposta_atendente) > 5000:

        raise ValueError("Resposta muito extensa.")

    intencoes_permitidas = (

        "RASTREIO_ENTREGA",

        "PAGAMENTO_REEMBOLSO",

        "TROCA_DEVOLUCAO",

        "CONSULTA_BRINQUEDO_PRESENTE",

        "DUVIDA_POLITICA",

        "TRANSBORDO_HUMANO",

        "INTENCAO_INDEFINIDA"

    )

    if intencao not in intencoes_permitidas:

        raise ValueError("Intenção inválida.")

    canais_permitidos = (

        "CHAT",

        "EMAIL",

        "WHATSAPP",

        "MARKETPLACE",

        "TELEFONE"

    )

    if canal not in canais_permitidos:

        raise ValueError("Canal inválido.")

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("BEGIN IMMEDIATE")

        validar_usuario(

            conexao,

            id_atendente,

            ("ATENDENTE",)

        )

        cursor = conexao.execute("""

            INSERT INTO atendimentos_humanos (

                id_atendente,

                mensagem_cliente,

                resposta_atendente,

                intencao,

                canal

            )

            VALUES (?, ?, ?, ?, ?)

        """, (

            id_atendente,

            mensagem_cliente,

            resposta_atendente,

            intencao,

            canal

        ))

        id_atendimento = cursor.lastrowid

        conexao.commit()

        return {

            "id_atendimento": id_atendimento,

            "status_qualidade": "PENDENTE",

            "mensagem":
                "Atendimento humano registrado com sucesso."

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()


# ==========================================
# CALCULAR NOTA DE QUALIDADE
# ==========================================

def calcular_nota_monitoria(notas):

    if set(notas) != set(CRITERIOS_MONITORIA):

        raise ValueError(
            "Informe os seis critérios de qualidade."
        )

    nota_final = 0

    for criterio, peso in CRITERIOS_MONITORIA.items():

        nota = notas[criterio]

        if type(nota) is not int or not 0 <= nota <= 5:

            raise ValueError(
                f"Nota inválida para {criterio}."
            )

        nota_final += (nota / 5) * peso

    return round(nota_final, 2)


# ==========================================
# CLASSIFICAR QUALIDADE
# ==========================================

def classificar_monitoria(nota, falha_critica):

    if falha_critica:

        return "REPROVADA"

    if nota >= 90:

        return "EXCELENTE"

    if nota >= 70:

        return "PRECISA_MELHORIAS"

    return "INSATISFATORIA"


# ==========================================
# REGISTRAR MONITORIA HUMANA
# ==========================================

def registrar_monitoria(

    id_atendimento,

    id_supervisor,

    notas,

    resultado,

    falha_critica=False,

    feedback="",

    resposta_corrigida=""

):

    resultado = resultado.strip().upper()

    feedback = feedback.strip()

    resposta_corrigida = resposta_corrigida.strip()

    if resultado not in (

        "APROVADA",

        "CORRIGIDA",

        "REPROVADA"

    ):

        raise ValueError("Resultado inválido.")

    nota_final = calcular_nota_monitoria(notas)

    if falha_critica:

        resultado = "REPROVADA"

    classificacao = classificar_monitoria(

        nota_final,

        falha_critica

    )

    if resultado == "APROVADA" and nota_final < 90:

        raise ValueError(

            "A aprovação exige pontuação mínima de 90%."

        )

    if resultado != "APROVADA" and not feedback:

        raise ValueError(

            "Informe as observações da supervisão."

        )

    if resultado == "CORRIGIDA" and not resposta_corrigida:

        raise ValueError(

            "Informe a resposta corrigida."

        )

    if len(feedback) > 3000:

        raise ValueError("Observações muito extensas.")

    if len(resposta_corrigida) > 5000:

        raise ValueError("Resposta corrigida muito extensa.")

    if resultado != "CORRIGIDA":

        resposta_corrigida = ""

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("BEGIN IMMEDIATE")

        validar_usuario(

            conexao,

            id_supervisor,

            ("SUPERVISOR", "ADMINISTRADOR")

        )

        atendimento = conexao.execute("""

            SELECT *

            FROM atendimentos_humanos

            WHERE id_atendimento = ?

        """, (id_atendimento,)).fetchone()

        if not atendimento:

            raise ValueError(

                "Atendimento não encontrado."

            )

        if atendimento["status_qualidade"] != "PENDENTE":

            raise ValueError(

                "Este atendimento já foi avaliado."

            )

        if atendimento["id_atendente"] == id_supervisor:

            raise ValueError(

                "Não é permitido avaliar o próprio atendimento."

            )

        cursor = conexao.execute("""

            INSERT INTO monitorias_humanas (

                id_atendimento,

                id_supervisor,

                assertividade,

                procedimentos,

                resolucao,

                empatia,

                clareza,

                seguranca,

                nota_final,

                classificacao,

                resultado,

                falha_critica,

                feedback,

                resposta_corrigida

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            id_atendimento,

            id_supervisor,

            notas["assertividade"],

            notas["procedimentos"],

            notas["resolucao"],

            notas["empatia"],

            notas["clareza"],

            notas["seguranca"],

            nota_final,

            classificacao,

            resultado,

            int(falha_critica),

            feedback,

            resposta_corrigida

        ))

        id_monitoria = cursor.lastrowid

        conexao.execute("""

            UPDATE atendimentos_humanos

            SET status_qualidade = 'AVALIADA'

            WHERE id_atendimento = ?

        """, (id_atendimento,))

        conexao.commit()

        return {

            "id_monitoria": id_monitoria,

            "id_atendimento": id_atendimento,

            "nota_final": nota_final,

            "classificacao": classificacao,

            "resultado": resultado,

            "falha_critica": bool(falha_critica),

            "mensagem":
                "Monitoria registrada com sucesso."

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()


# ==========================================
# CONSULTAR ATENDIMENTOS HUMANOS
# ==========================================

def listar_atendimentos_humanos():

    conexao = conectar_banco()

    try:

        registros = conexao.execute("""

            SELECT

                a.*,

                u.nome AS nome_atendente,

                m.id_monitoria,

                m.id_supervisor,

                s.nome AS nome_supervisor,

                m.assertividade,

                m.procedimentos,

                m.resolucao,

                m.empatia,

                m.clareza,

                m.seguranca,

                m.nota_final,

                m.classificacao,

                m.resultado,

                m.falha_critica,

                m.feedback,

                m.resposta_corrigida,

                m.data_avaliacao

            FROM atendimentos_humanos AS a

            INNER JOIN usuarios AS u

                ON u.id_usuario = a.id_atendente

            LEFT JOIN monitorias_humanas AS m

                ON m.id_atendimento = a.id_atendimento

            LEFT JOIN usuarios AS s

                ON s.id_usuario = m.id_supervisor

            ORDER BY a.id_atendimento DESC

        """).fetchall()

        return [

            dict(registro)

            for registro in registros

        ]

    finally:

        conexao.close()


# ==========================================
# INDICADORES DE MONITORIA HUMANA
# ==========================================

def obter_indicadores_monitoria():

    atendimentos = listar_atendimentos_humanos()

    avaliados = [

        item for item in atendimentos

        if item["id_monitoria"] is not None

    ]

    total_avaliados = len(avaliados)

    nota_media = (

        round(

            sum(
                item["nota_final"]
                for item in avaliados
            ) / total_avaliados,

            2

        )

        if total_avaliados else None

    )

    falhas_criticas = sum(

        item["falha_critica"] == 1

        for item in avaliados

    )

    desempenho_criterios = {}

    for criterio in CRITERIOS_MONITORIA:

        desempenho_criterios[criterio] = (

            round(

                sum(
                    item[criterio]
                    for item in avaliados
                ) / (total_avaliados * 5) * 100,

                2

            )

            if total_avaliados else None

        )

    desempenho_atendentes = {}

    for item in avaliados:

        identificador = item["id_atendente"]

        if identificador not in desempenho_atendentes:

            desempenho_atendentes[identificador] = {

                "id_atendente": identificador,

                "nome": item["nome_atendente"],

                "avaliacoes": 0,

                "soma_notas": 0,

                "falhas_criticas": 0

            }

        registro = desempenho_atendentes[identificador]

        registro["avaliacoes"] += 1

        registro["soma_notas"] += item["nota_final"]

        registro["falhas_criticas"] += int(

            item["falha_critica"]

        )

    for registro in desempenho_atendentes.values():

        registro["nota_media"] = round(

            registro.pop("soma_notas") /

            registro["avaliacoes"],

            2

        )

    return {

        "total_atendimentos": len(atendimentos),

        "pendentes": sum(

            item["status_qualidade"] == "PENDENTE"

            for item in atendimentos

        ),

        "avaliados": total_avaliados,

        "indice_qualidade": nota_media,

        "aprovados": sum(

            item["resultado"] == "APROVADA"

            for item in avaliados

        ),

        "corrigidos": sum(

            item["resultado"] == "CORRIGIDA"

            for item in avaliados

        ),

        "reprovados": sum(

            item["resultado"] == "REPROVADA"

            for item in avaliados

        ),

        "falhas_criticas": falhas_criticas,

        "taxa_falhas_criticas": (

            round(

                falhas_criticas / total_avaliados * 100,

                2

            )

            if total_avaliados else None

        ),

        "desempenho_criterios": desempenho_criterios,

        "desempenho_atendentes": list(

            desempenho_atendentes.values()

        )

    }


# ==========================================
# INICIALIZAÇÃO MANUAL
# ==========================================

if __name__ == "__main__":

    inicializar_monitoria()

    print(

        "Banco de Monitoria Humana da Miluz "
        "inicializado com sucesso!"

    )
