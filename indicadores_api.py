# ==========================================
# MILUZ - INDICADORES AVANÇADOS DE QUALIDADE
# ==========================================

import sqlite3

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from database import conectar_banco

from auth_api import exigir_supervisor

from monitoria_db import obter_indicadores_monitoria


router = APIRouter(
    prefix="/quality-analytics",
    tags=["Indicadores de Qualidade"]
)


CRITERIOS = {

    "assertividade": 25,
    "procedimentos": 25,
    "resolucao": 20,
    "empatia": 10,
    "clareza": 10,
    "seguranca": 10

}


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def calcular_percentual(valor, total):

    if not total:
        return None

    return round(valor / total * 100, 2)


def calcular_media(valores):

    if not valores:
        return None

    return round(sum(valores) / len(valores), 2)


# ==========================================
# QUALIDADE DA INTELIGÊNCIA ARTIFICIAL
# ==========================================

def obter_qualidade_ia(conexao):

    registros = conexao.execute("""

        SELECT a.*

        FROM avaliacoes_qualidade AS a

        INNER JOIN historico_conversas AS h

            ON h.id_interacao = a.id_interacao

        WHERE h.origem_resposta = 'IA'

            AND h.id_conversa NOT LIKE 'TESTE-%'

    """).fetchall()

    avaliacoes = [dict(item) for item in registros]

    total = len(avaliacoes)

    aprovadas = sum(
        item["resultado"] == "APROVADA"
        for item in avaliacoes
    )

    corrigidas = sum(
        item["resultado"] == "CORRIGIDA"
        for item in avaliacoes
    )

    reprovadas = sum(
        item["resultado"] == "REPROVADA"
        for item in avaliacoes
    )

    falhas_criticas = sum(
        item["falha_critica"] == 1
        for item in avaliacoes
    )

    desempenho_criterios = {}

    for criterio in CRITERIOS:

        desempenho_criterios[criterio] = (
            calcular_percentual(
                sum(item[criterio] for item in avaliacoes),
                total * 5
            )
        )

    return {

        "avaliados": total,

        "indice_qualidade": calcular_media([
            item["nota_final"]
            for item in avaliacoes
        ]),

        "aprovados": aprovadas,

        "corrigidos": corrigidas,

        "reprovados": reprovadas,

        "falhas_criticas": falhas_criticas,

        "taxa_aprovacao": calcular_percentual(
            aprovadas, total
        ),

        "taxa_correcao": calcular_percentual(
            corrigidas, total
        ),

        "taxa_reprovacao": calcular_percentual(
            reprovadas, total
        ),

        "taxa_falhas_criticas": calcular_percentual(
            falhas_criticas, total
        ),

        "desempenho_criterios":
            desempenho_criterios

    }


# ==========================================
# QUALIDADE HUMANA
# ==========================================

def obter_qualidade_humana():

    dados = obter_indicadores_monitoria()

    total = dados["avaliados"]

    dados["taxa_aprovacao"] = calcular_percentual(

        dados["aprovados"],
        total

    )

    dados["taxa_correcao"] = calcular_percentual(

        dados["corrigidos"],
        total

    )

    dados["taxa_reprovacao"] = calcular_percentual(

        dados["reprovados"],
        total

    )

    return dados


# ==========================================
# BASE DE CONHECIMENTO
# ==========================================

def obter_indicadores_conhecimento(conexao):

    registros = conexao.execute("""

        SELECT

            status,
            total_utilizacoes

        FROM base_conhecimento

    """).fetchall()

    conhecimentos = [
        dict(item) for item in registros
    ]

    total = len(conhecimentos)

    validados = sum(
        item["status"] == "VALIDADO"
        for item in conhecimentos
    )

    pendentes = sum(
        item["status"] == "PENDENTE"
        for item in conhecimentos
    )

    rejeitados = sum(
        item["status"] == "REJEITADO"
        for item in conhecimentos
    )

    arquivados = sum(
        item["status"] == "ARQUIVADO"
        for item in conhecimentos
    )

    return {

        "total_conhecimentos": total,

        "validados": validados,

        "pendentes": pendentes,

        "rejeitados": rejeitados,

        "arquivados": arquivados,

        "taxa_validacao": calcular_percentual(
            validados, total
        ),

        "total_utilizacoes": sum(

            item["total_utilizacoes"]

            for item in conhecimentos

        )

    }

# ==========================================
# APROVEITAMENTO DAS SUGESTÕES DA IA
# ==========================================

def obter_indicadores_sugestoes(conexao):

    registros = conexao.execute("""

        SELECT status_sugestao AS status, COUNT(*) AS quantidade

FROM sugestoes_ia

GROUP BY status_sugestao

    """).fetchall()

    contagem = {

        item["status"]: item["quantidade"]

        for item in registros

    }

    aprovadas = contagem.get("APROVADA", 0)
    editadas = contagem.get("EDITADA", 0)
    descartadas = contagem.get("DESCARTADA", 0)
    pendentes = contagem.get("PENDENTE", 0)

    revisadas = aprovadas + editadas + descartadas

    total = revisadas + pendentes

    return {

        "total_sugestoes": total,

        "revisadas": revisadas,

        "pendentes": pendentes,

        "aprovadas": aprovadas,

        "editadas": editadas,

        "descartadas": descartadas,

        "taxa_aceitacao": calcular_percentual(
            aprovadas + editadas, revisadas
        ),

        "taxa_aprovacao": calcular_percentual(
            aprovadas, revisadas
        ),

        "taxa_edicao": calcular_percentual(
            editadas, revisadas
        ),

        "taxa_descarte": calcular_percentual(
            descartadas, revisadas
        )

    }


# ==========================================
# COMPARATIVO POR CRITÉRIO
# ==========================================

def comparar_criterios(ia, humano):

    comparativo = []

    for criterio, peso in CRITERIOS.items():

        nota_ia = (
            ia["desempenho_criterios"].get(criterio)
        )

        nota_humana = (
            humano["desempenho_criterios"].get(criterio)
        )

        diferenca = (

            round(nota_humana - nota_ia, 2)

            if nota_ia is not None
            and nota_humana is not None

            else None

        )

        comparativo.append({

            "criterio": criterio,

            "peso": peso,

            "qualidade_ia": nota_ia,

            "qualidade_humana": nota_humana,

            "diferenca_pontos_percentuais":
                diferenca

        })

    return comparativo


# ==========================================
# INDICADORES CONSOLIDADOS
# ==========================================

@router.get("/overview")
def consultar_indicadores_consolidados(

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    conexao = conectar_banco()

    try:

        qualidade_ia = obter_qualidade_ia(conexao)

        qualidade_humana = obter_qualidade_humana()

        conhecimento = (
            obter_indicadores_conhecimento(conexao)
        )

        total_ia = qualidade_ia["avaliados"]

        total_humano = qualidade_humana["avaliados"]

        total_avaliacoes = total_ia + total_humano

        media_ia = qualidade_ia["indice_qualidade"]

        media_humana = (
            qualidade_humana["indice_qualidade"]
        )

        indice_consolidado = (

            round(

                (

                    (media_ia or 0) * total_ia

                    +

                    (media_humana or 0) * total_humano

                ) / total_avaliacoes,

                2

            )

            if total_avaliacoes else None

        )

        total_falhas_criticas = (

            qualidade_ia["falhas_criticas"]

            +

            qualidade_humana["falhas_criticas"]

        )

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            "consolidado": {

                "total_avaliacoes":
                    total_avaliacoes,

                "avaliacoes_ia":
                    total_ia,

                "avaliacoes_humanas":
                    total_humano,

                "indice_qualidade":
                    indice_consolidado,

                "falhas_criticas":
                    total_falhas_criticas,

                "taxa_falhas_criticas":
                    calcular_percentual(
                        total_falhas_criticas,
                        total_avaliacoes
                    )

            },

            "qualidade_ia":
                qualidade_ia,

            "qualidade_humana":
                qualidade_humana,

            "base_conhecimento":
                conhecimento,

            "sugestoes_ia":
            obter_indicadores_sugestoes(conexao),

            "comparativo_criterios":
                comparar_criterios(
                    qualidade_ia,
                    qualidade_humana
                )

        }

    except sqlite3.Error:

        raise HTTPException(

            status_code=503,

            detail=(
                "Não foi possível consultar "
                "os indicadores de qualidade."
            )

        )

    finally:

        conexao.close()
