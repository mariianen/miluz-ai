# ==========================================
# MILUZ - MOTOR DE CONHECIMENTO VALIDADO
# ==========================================

import re
import sqlite3
import unicodedata
import logging

from conhecimento_db import (
    consultar_conhecimento_validado
)

from database import conectar_banco


logger = logging.getLogger(__name__)


# ==========================================
# CONFIGURAÇÕES DE RECUPERAÇÃO
# ==========================================

LIMIAR_RELEVANCIA = 0.60

INTENCOES_PERMITIDAS = {

    "RASTREIO_ENTREGA",

    "DUVIDA_POLITICA"

}

PALAVRAS_IRRELEVANTES = {

    "a", "o", "as", "os",

    "de", "da", "do", "das", "dos",

    "em", "no", "na", "nos", "nas",

    "um", "uma", "uns", "umas",

    "meu", "minha", "meus", "minhas",

    "eu", "voce", "ele", "ela",

    "que", "qual", "como", "para",

    "por", "com", "e", "ou",

    "posso", "gostaria", "quero",

    "saber", "favor", "sobre"

}

TERMOS_SENSIVEIS = {

    "fraude",

    "acidente",

    "incendio",

    "choque",

    "explosao",

    "ferimento",

    "machucado",

    "processo",

    "ameaca",

    "vazamento"

}

SINONIMOS = {

    "acompanhar": "rastrear",

    "acompanhamento": "rastrear",

    "rastreamento": "rastrear",

    "rastreio": "rastrear",

    "rastreando": "rastrear",

    "previsao": "prazo",

    "data": "prazo",

    "chegada": "entrega",

    "entregue": "entrega",

    "compras": "pedido",

    "compra": "pedido",

    "pedidos": "pedido"

}


# ==========================================
# NORMALIZAÇÃO DE TEXTO
# ==========================================

def normalizar_texto(texto):

    texto = unicodedata.normalize(
        "NFD",
        str(texto or "").lower()
    )

    texto = "".join(

        caractere

        for caractere in texto

        if not unicodedata.combining(caractere)

    )

    texto = re.sub(
        r"[^a-z0-9\s]",
        " ",
        texto
    )

    return " ".join(texto.split())


# ==========================================
# EXTRAIR TERMOS RELEVANTES
# ==========================================

def extrair_termos(texto):

    palavras = normalizar_texto(texto).split()

    return {

        SINONIMOS.get(palavra, palavra)

        for palavra in palavras

        if palavra not in PALAVRAS_IRRELEVANTES

        and len(palavra) >= 3

    }


# ==========================================
# CALCULAR RELEVÂNCIA
# ==========================================

def calcular_relevancia(
    mensagem,
    pergunta_referencia
):

    termos_mensagem = extrair_termos(mensagem)

    termos_referencia = extrair_termos(
        pergunta_referencia
    )

    if not termos_mensagem or not termos_referencia:

        return 0.0

    intersecao = (
        termos_mensagem & termos_referencia
    )

    uniao = (
        termos_mensagem | termos_referencia
    )

    if not uniao:

        return 0.0

    return round(

        len(intersecao) / len(uniao),

        4

    )


# ==========================================
# VERIFICAR SEGURANÇA
# ==========================================

def permite_recuperacao(
    mensagem,
    intencao,
    nivel_risco,
    modo_atendimento
):

    if intencao not in INTENCOES_PERMITIDAS:

        return False

    if nivel_risco not in (
        "BAIXO",
        "MODERADO"
    ):

        return False

    if modo_atendimento != "AUTOMATICO":

        return False

    termos = set(
        normalizar_texto(mensagem).split()
    )

    if termos & TERMOS_SENSIVEIS:

        return False

    return True


# ==========================================
# RECUPERAR CONHECIMENTO RELEVANTE
# ==========================================

def recuperar_conhecimento(

    mensagem,

    intencao,

    nivel_risco="BAIXO",

    modo_atendimento="AUTOMATICO"

):

    if not permite_recuperacao(

        mensagem,

        intencao,

        nivel_risco,

        modo_atendimento

    ):

        return None

    try:

        conhecimentos = (
            consultar_conhecimento_validado(
                intencao
            )
        )

    except sqlite3.Error:

        logger.warning(
            "Base de conhecimento indisponível."
        )

        return None

    candidatos = []

    for conhecimento in conhecimentos:

        relevancia = calcular_relevancia(

            mensagem,

            conhecimento["pergunta_referencia"]

        )

        if relevancia >= LIMIAR_RELEVANCIA:

            candidatos.append({

                "id_conhecimento":
                    conhecimento["id_conhecimento"],

                "intencao":
                    conhecimento["intencao"],

                "pergunta_referencia":
                    conhecimento["pergunta_referencia"],

                "resposta_validada":
                    conhecimento["resposta_validada"],

                "relevancia":
                    relevancia,

                "origem":
                    "BASE_CONHECIMENTO_VALIDADA"

            })

    if not candidatos:

        return None

    candidatos.sort(

        key=lambda item: item["relevancia"],

        reverse=True

    )

    return candidatos[0]


# ==========================================
# REGISTRAR UTILIZAÇÃO DO CONHECIMENTO
# ==========================================

def registrar_utilizacao_conhecimento(
    id_conhecimento
):

    conexao = conectar_banco()

    try:

        cursor = conexao.execute("""

            UPDATE base_conhecimento

            SET total_utilizacoes =
                total_utilizacoes + 1

            WHERE id_conhecimento = ?

                AND status = 'VALIDADO'

        """, (id_conhecimento,))

        conexao.commit()

        return cursor.rowcount == 1

    except sqlite3.Error:

        conexao.rollback()

        logger.warning(
            "Não foi possível registrar a utilização."
        )

        return False

    finally:

        conexao.close()


# ==========================================
# TESTE MANUAL DE RECUPERAÇÃO
# ==========================================

if __name__ == "__main__":

    resultado = recuperar_conhecimento(

        mensagem=(
            "Como acompanhar a previsão "
            "de entrega do meu pedido?"
        ),

        intencao="RASTREIO_ENTREGA",

        nivel_risco="BAIXO",

        modo_atendimento="AUTOMATICO"

    )

    if resultado:

        print(
            "Conhecimento relevante encontrado!"
        )

        print(resultado)

    else:

        print(
            "Nenhum conhecimento relevante encontrado."
        )
