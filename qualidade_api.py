import sqlite3

from typing import Literal

from fastapi import (
    APIRouter,
    Request,
    Response,
    HTTPException
)

from pydantic import BaseModel, Field

from qualidade_db import (
    registrar_avaliacao,
    consultar_avaliacoes,
    PESOS_AVALIACAO
)


# ==========================================
# MILUZ - QUALITY MANAGEMENT API
# ==========================================


# MODELO DE NOTAS

class NotasQualidade(BaseModel):

    assertividade: int = Field(
        ge=0, le=5, strict=True
    )

    procedimentos: int = Field(
        ge=0, le=5, strict=True
    )

    resolucao: int = Field(
        ge=0, le=5, strict=True
    )

    empatia: int = Field(
        ge=0, le=5, strict=True
    )

    clareza: int = Field(
        ge=0, le=5, strict=True
    )

    seguranca: int = Field(
        ge=0, le=5, strict=True
    )


# MODELO DE AVALIACAO

class AvaliacaoQualidade(BaseModel):

    notas: NotasQualidade

    resultado: Literal[
        "APROVADA",
        "CORRIGIDA",
        "REPROVADA"
    ]

    feedback: str = Field(
        default="",
        max_length=3000
    )

    resposta_corrigida: str = Field(
        default="",
        max_length=5000
    )

    falha_critica: bool = False

    elegivel_base_conhecimento: bool = False


# ==========================================
# ROTAS DE QUALIDADE
# ==========================================

def criar_rotas_qualidade(obter_sessao):

    router = APIRouter(
        prefix="/quality",
        tags=["Training & Quality"]
    )


    # ======================================
    # CRITERIOS DE AVALIACAO
    # ======================================

    @router.get("/criteria")
    def obter_criterios():

        return {

            "pesos": PESOS_AVALIACAO,

            "nota_minima": 0,

            "nota_maxima": 5,

            "nota_minima_aprovacao": 90,

            "falha_critica_impede_aprovacao": True
        }


    # ======================================
    # CONSULTAR AVALIACOES
    # ======================================

    @router.get("/reviews")
    def obter_avaliacoes(
        request: Request,
        response: Response
    ):

        memoria = obter_sessao(
            request,
            response
        )

        try:

            avaliacoes = consultar_avaliacoes(
                memoria["id_pedido"],
                memoria["id_cliente"]
            )

        except sqlite3.Error:

            raise HTTPException(
                status_code=503,
                detail="Avaliações indisponíveis."
            )

        # Excluir registros manuais de teste
        # dos indicadores operacionais.

        validas = [

            avaliacao

            for avaliacao in avaliacoes

            if not avaliacao[
                "id_conversa"
            ].startswith("TESTE-")
        ]

        total = len(validas)

        nota_media = (

            round(
                sum(
                    a["nota_final"]
                    for a in validas
                ) / total,
                2
            )

            if total else None
        )

        return {

            "status": "concluido",

            "ambiente": "demonstrativo",

            "numero_pedido":
                memoria["numero_pedido"],

            "total_avaliacoes":
                len(avaliacoes),

            "avaliacoes_validas": total,

            "registros_teste":
                len(avaliacoes) - total,

            "quality_score": nota_media,

            "aprovadas": sum(
                a["resultado"] == "APROVADA"
                for a in validas
            ),

            "corrigidas": sum(
                a["resultado"] == "CORRIGIDA"
                for a in validas
            ),

            "reprovadas": sum(
                a["resultado"] == "REPROVADA"
                for a in validas
            ),

            "falhas_criticas": sum(
                a["falha_critica"] == 1
                for a in validas
            ),

            "elegiveis_base_conhecimento": sum(
                a["elegivel_base_conhecimento"] == 1
                for a in validas
            ),

            "avaliacoes": avaliacoes
        }


    # ======================================
    # REGISTRAR AVALIACAO
    # ======================================

    @router.post("/reviews/{id_interacao}")
    def avaliar_interacao(
        id_interacao: int,
        dados: AvaliacaoQualidade,
        request: Request,
        response: Response
    ):

        memoria = obter_sessao(
            request,
            response
        )

        try:

            avaliacao = registrar_avaliacao(

                id_interacao=id_interacao,

                id_pedido=memoria["id_pedido"],

                id_cliente=memoria["id_cliente"],

                notas=dados.notas.model_dump(),

                resultado=dados.resultado,

                feedback=dados.feedback,

                resposta_corrigida=
                    dados.resposta_corrigida,

                falha_critica=
                    dados.falha_critica,

                elegivel_base_conhecimento=
                    dados.elegivel_base_conhecimento
            )

        except ValueError as erro:

            raise HTTPException(
                status_code=400,
                detail=str(erro)
            )

        except sqlite3.Error:

            raise HTTPException(
                status_code=503,
                detail=(
                    "Não foi possível registrar "
                    "a avaliação."
                )
            )

        return {

            "status": "concluido",

            "ambiente": "demonstrativo",

            "mensagem":
                "Avaliação registrada com sucesso!",

            "avaliacao": avaliacao,

            "treinamento_modelo_realizado": False
        }


    return router
