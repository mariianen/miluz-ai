import sqlite3

from fastapi import (
    APIRouter,
    Request,
    Response,
    HTTPException
)

from pydantic import BaseModel, Field
from typing import Literal, Optional

from sugestoes_db import (
    consultar_sugestoes,
    revisar_sugestao
)


# ==========================================
# MILUZ - AGENT ASSIST API
# ==========================================

class RevisaoSugestao(BaseModel):

    acao: Literal[
        "APROVAR",
        "EDITAR",
        "DESCARTAR"
    ]

    resposta_editada: Optional[str] = Field(
        default=None,
        max_length=5000
    )

    observacao: Optional[str] = Field(
        default=None,
        max_length=2000
    )


def criar_rotas_sugestoes(obter_sessao):

    router = APIRouter(
        prefix="/suggestions",
        tags=["Agent Assist"]
    )

    # ======================================
    # HISTORICO DE SUGESTOES
    # ======================================

    @router.get("")
    def listar_sugestoes(
        request: Request,
        response: Response
    ):

        memoria = obter_sessao(
            request,
            response
        )

        try:

            sugestoes = consultar_sugestoes(
                memoria["id_pedido"],
                memoria["id_cliente"]
            )

        except sqlite3.Error:

            raise HTTPException(
                status_code=503,
                detail="Sugestões indisponíveis."
            )

        return {
            "status": "concluido",
            "ambiente": "demonstrativo",
            "numero_pedido": memoria["numero_pedido"],

            "total_sugestoes": len(sugestoes),

            "pendentes": sum(
                s["status_sugestao"] == "PENDENTE"
                for s in sugestoes
            ),

            "aprovadas": sum(
                s["status_sugestao"] == "APROVADA"
                for s in sugestoes
            ),

            "editadas": sum(
                s["status_sugestao"] == "EDITADA"
                for s in sugestoes
            ),

            "descartadas": sum(
                s["status_sugestao"] == "DESCARTADA"
                for s in sugestoes
            ),

            "sugestoes": sugestoes
        }

    # ======================================
    # REVISAO HUMANA
    # ======================================

    @router.patch("/{id_sugestao}")
    def registrar_revisao(
        id_sugestao: int,
        dados: RevisaoSugestao,
        request: Request,
        response: Response
    ):

        memoria = obter_sessao(
            request,
            response
        )

        try:

            sugestao = revisar_sugestao(
                id_sugestao=id_sugestao,
                id_pedido=memoria["id_pedido"],
                id_cliente=memoria["id_cliente"],
                acao=dados.acao,
                resposta_editada=dados.resposta_editada,
                observacao=dados.observacao
            )

        except ValueError as erro:

            raise HTTPException(
                status_code=400,
                detail=str(erro)
            )

        except sqlite3.Error:

            raise HTTPException(
                status_code=503,
                detail="Não foi possível registrar a revisão."
            )

        return {
            "status": "concluido",
            "ambiente": "demonstrativo",
            "mensagem": "Revisão registrada com sucesso.",
            "envio_realizado": False,
            "sugestao": sugestao
        }

    return router
