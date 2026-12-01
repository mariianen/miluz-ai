# ==========================================
# MILUZ - API DA BASE DE CONHECIMENTO
# ==========================================

from typing import Optional, Literal

from fastapi import APIRouter, HTTPException, Query

from pydantic import BaseModel, Field

from conhecimento_db import (
    listar_conhecimentos,
    consultar_conhecimento_validado,
    importar_conhecimento,
    revisar_conhecimento
)


# ==========================================
# MODELOS DE VALIDAÇÃO
# ==========================================

class ImportacaoConhecimento(BaseModel):

    id_avaliacao: int = Field(gt=0)

    pergunta_referencia: str = Field(
        min_length=1,
        max_length=2000
    )

    resposta_revisada: str = Field(
        min_length=1,
        max_length=5000
    )


class RevisaoConhecimento(BaseModel):

    status: Literal[
        "VALIDADO",
        "REJEITADO",
        "ARQUIVADO"
    ]

    observacoes: str = Field(
        min_length=1,
        max_length=3000
    )


# ==========================================
# CONFIGURAÇÃO DAS ROTAS
# ==========================================

router = APIRouter(

    prefix="/knowledge",

    tags=["Base de Conhecimento"]

)


# ==========================================
# LISTAR CONHECIMENTOS
# ==========================================

@router.get("")
def obter_conhecimentos(

    status: Optional[Literal[
        "PENDENTE",
        "VALIDADO",
        "REJEITADO",
        "ARQUIVADO"
    ]] = None

):

    try:

        todos = listar_conhecimentos()

        conhecimentos = [

            item for item in todos

            if status is None
            or item["status"] == status

        ]

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            "total_conhecimentos": len(todos),

            "pendentes": sum(
                item["status"] == "PENDENTE"
                for item in todos
            ),

            "validados": sum(
                item["status"] == "VALIDADO"
                for item in todos
            ),

            "rejeitados": sum(
                item["status"] == "REJEITADO"
                for item in todos
            ),

            "arquivados": sum(
                item["status"] == "ARQUIVADO"
                for item in todos
            ),

            "total_utilizacoes": sum(
                item["total_utilizacoes"]
                for item in todos
            ),

            "total_filtrados": len(conhecimentos),

            "conhecimentos": conhecimentos

        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# ==========================================
# CONSULTAR CONHECIMENTOS VALIDADOS
# ==========================================

@router.get("/validated")
def obter_conhecimentos_validados(

    intencao: str = Query(
        min_length=1,
        max_length=100
    )

):

    try:

        conhecimentos = (
            consultar_conhecimento_validado(
                intencao
            )
        )

        return {

            "status": "sucesso",

            "ambiente": "demonstrativo",

            "intencao": intencao.strip().upper(),

            "total": len(conhecimentos),

            "conhecimentos": conhecimentos

        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# ==========================================
# IMPORTAR CONHECIMENTO CANDIDATO
# ==========================================

@router.post("", status_code=201)
def cadastrar_conhecimento(

    dados: ImportacaoConhecimento

):

    try:

        resultado = importar_conhecimento(

            id_avaliacao=dados.id_avaliacao,

            pergunta_referencia=(
                dados.pergunta_referencia
            ),

            resposta_revisada=(
                dados.resposta_revisada
            )

        )

        return {

            "ambiente": "demonstrativo",

            "treinamento_modelo_realizado": False,

            **resultado

        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )


# ==========================================
# REVISAR CONHECIMENTO
# ==========================================

@router.patch("/{id_conhecimento}")
def atualizar_conhecimento(

    id_conhecimento: int,

    dados: RevisaoConhecimento

):

    if id_conhecimento <= 0:

        raise HTTPException(

            status_code=400,

            detail="Identificador inválido."

        )

    try:

        resultado = revisar_conhecimento(

            id_conhecimento=id_conhecimento,

            novo_status=dados.status,

            observacoes=dados.observacoes

        )

        return {

            "ambiente": "demonstrativo",

            "treinamento_modelo_realizado": False,

            **resultado

        }

    except ValueError as erro:

        raise HTTPException(
            status_code=400,
            detail=str(erro)
        )
