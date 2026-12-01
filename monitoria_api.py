# ==========================================
# MILUZ - API DE MONITORIA HUMANA
# ==========================================

import sqlite3

from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import BaseModel, Field

from auth_api import exigir_supervisor

from auth_db import listar_usuarios

from monitoria_db import (
    CRITERIOS_MONITORIA,
    registrar_atendimento_humano,
    registrar_monitoria,
    listar_atendimentos_humanos,
    obter_indicadores_monitoria
)


router = APIRouter(
    prefix="/human-quality",
    tags=["Monitoria Humana"]
)


# ==========================================
# MODELOS DE VALIDAÇÃO
# ==========================================

class AtendimentoDados(BaseModel):

    id_atendente: int = Field(gt=0)

    mensagem_cliente: str = Field(
        min_length=1,
        max_length=2000
    )

    resposta_atendente: str = Field(
        min_length=1,
        max_length=5000
    )

    intencao: Literal[
        "RASTREIO_ENTREGA",
        "PAGAMENTO_REEMBOLSO",
        "TROCA_DEVOLUCAO",
        "CONSULTA_BRINQUEDO_PRESENTE",
        "DUVIDA_POLITICA",
        "TRANSBORDO_HUMANO",
        "INTENCAO_INDEFINIDA"
    ]

    canal: Literal[
        "CHAT",
        "EMAIL",
        "WHATSAPP",
        "MARKETPLACE",
        "TELEFONE"
    ]


class NotasMonitoria(BaseModel):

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


class MonitoriaDados(BaseModel):

    notas: NotasMonitoria

    resultado: Literal[
        "APROVADA",
        "CORRIGIDA",
        "REPROVADA"
    ]

    falha_critica: bool = False

    feedback: str = Field(
        default="",
        max_length=3000
    )

    resposta_corrigida: str = Field(
        default="",
        max_length=5000
    )


# ==========================================
# CONSULTAR CRITÉRIOS
# ==========================================

@router.get("/criteria")
def consultar_criterios(

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    return {

        "status": "sucesso",

        "criterios": CRITERIOS_MONITORIA,

        "nota_minima": 0,

        "nota_maxima": 5,

        "pontuacao_minima_aprovacao": 90,

        "reprovacao_por_falha_critica": True

    }


# ==========================================
# CONSULTAR ATENDENTES ATIVOS
# ==========================================

@router.get("/agents")
def consultar_atendentes(

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    atendentes = [

        {
            "id_atendente": usuario["id_usuario"],
            "nome": usuario["nome"]
        }

        for usuario in listar_usuarios()

        if usuario["perfil"] == "ATENDENTE"
        and usuario["ativo"] == 1

    ]

    return {

        "status": "sucesso",

        "total_atendentes": len(atendentes),

        "atendentes": atendentes

    }


# ==========================================
# REGISTRAR ATENDIMENTO DEMONSTRATIVO
# ==========================================

@router.post("/interactions", status_code=201)
def registrar_atendimento(

    dados: AtendimentoDados,

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    try:

        resultado = registrar_atendimento_humano(

            id_atendente=dados.id_atendente,

            mensagem_cliente=dados.mensagem_cliente,

            resposta_atendente=dados.resposta_atendente,

            intencao=dados.intencao,

            canal=dados.canal

        )

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            **resultado

        }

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
                "o atendimento humano."
            )
        )


# ==========================================
# CONSULTAR ATENDIMENTOS
# ==========================================

@router.get("/interactions")
def consultar_atendimentos(

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    try:

        atendimentos = listar_atendimentos_humanos()

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            "total_atendimentos": len(atendimentos),

            "pendentes": sum(

                item["status_qualidade"] == "PENDENTE"

                for item in atendimentos

            ),

            "avaliados": sum(

                item["status_qualidade"] == "AVALIADA"

                for item in atendimentos

            ),

            "atendimentos": atendimentos

        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Histórico temporariamente indisponível."
        )


# ==========================================
# REGISTRAR AVALIAÇÃO DA SUPERVISÃO
# ==========================================

@router.post(
    "/reviews/{id_atendimento}",
    status_code=201
)
def avaliar_atendimento(

    id_atendimento: int,

    dados: MonitoriaDados,

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    try:

        resultado = registrar_monitoria(

            id_atendimento=id_atendimento,

            id_supervisor=supervisor["id_usuario"],

            notas=dados.notas.model_dump(),

            resultado=dados.resultado,

            falha_critica=dados.falha_critica,

            feedback=dados.feedback,

            resposta_corrigida=dados.resposta_corrigida

        )

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            **resultado

        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Não foi possível registrar a monitoria."
        )


# ==========================================
# INDICADORES DE QUALIDADE HUMANA
# ==========================================

@router.get("/metrics")
def consultar_indicadores(

    supervisor: dict = Depends(
        exigir_supervisor
    )

):

    try:

        indicadores = obter_indicadores_monitoria()

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            **indicadores

        }

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Indicadores temporariamente indisponíveis."
        )
