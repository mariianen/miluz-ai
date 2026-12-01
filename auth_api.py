# ==========================================
# MILUZ - API DE AUTENTICAÇÃO
# ==========================================

import time

from threading import Lock

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
    Depends
)

from pydantic import BaseModel, Field

from typing import Literal

from auth_db import (
    autenticar_usuario,
    criar_sessao,
    consultar_sessao,
    encerrar_sessao,
    criar_usuario,
    listar_usuarios,
    DURACAO_SESSAO
)


# ==========================================
# CONFIGURAÇÕES
# ==========================================

COOKIE_AUTH = "miluz_auth"

COOKIE_SEGURO = False

MAX_TENTATIVAS = 5

TEMPO_BLOQUEIO = 300

tentativas_login = {}

lock_tentativas = Lock()


router = APIRouter(

    prefix="/auth",

    tags=["Autenticação e Controle de Acesso"]

)


# ==========================================
# MODELOS DE VALIDAÇÃO
# ==========================================

class LoginDados(BaseModel):

    email: str = Field(
        min_length=3,
        max_length=254
    )

    senha: str = Field(
        min_length=1,
        max_length=128
    )


class UsuarioDados(BaseModel):

    nome: str = Field(
        min_length=1,
        max_length=150
    )

    email: str = Field(
        min_length=3,
        max_length=254
    )

    senha: str = Field(
        min_length=12,
        max_length=128
    )

    perfil: Literal[
        "CLIENTE",
        "ATENDENTE",
        "SUPERVISOR",
        "ADMINISTRADOR"
    ]


# ==========================================
# PROTEÇÃO CONTRA TENTATIVAS REPETIDAS
# ==========================================

def verificar_tentativas(chave):

    agora = time.monotonic()

    with lock_tentativas:

        expiradas = [

            item

            for item, registro
            in tentativas_login.items()

            if agora >= registro["expira"]

        ]

        for item in expiradas:

            tentativas_login.pop(item, None)

        registro = tentativas_login.get(chave)

        if registro is None:

            registro = {

                "total": 0,

                "expira": agora + TEMPO_BLOQUEIO

            }

            tentativas_login[chave] = registro

        if registro["total"] >= MAX_TENTATIVAS:

            raise HTTPException(

                status_code=429,

                detail=(
                    "Limite de tentativas atingido. "
                    "Tente novamente em alguns minutos."
                )

            )

        registro["total"] += 1


# ==========================================
# IDENTIFICAR USUÁRIO AUTENTICADO
# ==========================================

def obter_usuario_atual(request: Request):

    token = request.cookies.get(COOKIE_AUTH)

    usuario = consultar_sessao(token)

    if not usuario:

        raise HTTPException(

            status_code=401,

            detail="Autenticação necessária."

        )

    return usuario


# ==========================================
# CONTROLE DE PERMISSÕES
# ==========================================

def exigir_perfis(*perfis):

    def verificar_perfil(

        usuario: dict = Depends(
            obter_usuario_atual
        )

    ):

        if usuario["perfil"] not in perfis:

            raise HTTPException(

                status_code=403,

                detail=(
                    "Você não possui permissão "
                    "para acessar este recurso."
                )

            )

        return usuario

    return verificar_perfil


exigir_administrador = exigir_perfis(

    "ADMINISTRADOR"

)


exigir_supervisor = exigir_perfis(

    "SUPERVISOR",

    "ADMINISTRADOR"

)


exigir_atendente = exigir_perfis(

    "ATENDENTE",

    "SUPERVISOR",

    "ADMINISTRADOR"

)


# ==========================================
# LOGIN
# ==========================================

@router.post("/login")
def login(

    dados: LoginDados,

    request: Request,

    response: Response

):

    endereco_ip = (

        request.client.host

        if request.client

        else "desconhecido"

    )

    chave = endereco_ip

    verificar_tentativas(chave)

    usuario = autenticar_usuario(

        dados.email,

        dados.senha

    )

    if not usuario:

        raise HTTPException(

            status_code=401,

            detail="E-mail ou senha inválidos."

        )

    token_anterior = request.cookies.get(

        COOKIE_AUTH

    )

    if token_anterior:

        encerrar_sessao(token_anterior)

    token = criar_sessao(

        usuario["id_usuario"]

    )

    with lock_tentativas:

        tentativas_login.pop(chave, None)

    response.set_cookie(

        key=COOKIE_AUTH,

        value=token,

        httponly=True,

        secure=COOKIE_SEGURO,

        samesite="strict",

        max_age=DURACAO_SESSAO,

        path="/"

    )

    response.headers["Cache-Control"] = "no-store"

    return {

        "status": "sucesso",

        "mensagem":
            "Autenticação realizada com sucesso.",

        "usuario": usuario

    }


# ==========================================
# CONSULTAR USUÁRIO CONECTADO
# ==========================================

@router.get("/me")
def consultar_usuario(

    response: Response,

    usuario: dict = Depends(
        obter_usuario_atual
    )

):

    response.headers["Cache-Control"] = "no-store"

    return {

        "status": "sucesso",

        "autenticado": True,

        "usuario": usuario

    }


# ==========================================
# LOGOUT
# ==========================================

@router.post("/logout")
def logout(

    request: Request,

    response: Response

):

    token = request.cookies.get(COOKIE_AUTH)

    if token:

        encerrar_sessao(token)

    response.delete_cookie(

        key=COOKIE_AUTH,

        path="/",

        httponly=True,

        secure=COOKIE_SEGURO,

        samesite="strict"

    )

    response.headers["Cache-Control"] = "no-store"

    return {

        "status": "sucesso",

        "mensagem":
            "Sessão encerrada com sucesso."

    }


# ==========================================
# LISTAR USUÁRIOS
# ==========================================

@router.get("/users")
def obter_usuarios(

    response: Response,

    administrador: dict = Depends(
        exigir_administrador
    )

):

    usuarios = listar_usuarios()

    response.headers["Cache-Control"] = "no-store"

    return {

        "status": "sucesso",

        "total_usuarios": len(usuarios),

        "usuarios": usuarios

    }


# ==========================================
# CADASTRAR USUÁRIO
# ==========================================

@router.post("/users", status_code=201)
def cadastrar_usuario(

    dados: UsuarioDados,

    administrador: dict = Depends(
        exigir_administrador
    )

):

    try:

        usuario = criar_usuario(

            nome=dados.nome,

            email=dados.email,

            senha=dados.senha,

            perfil=dados.perfil

        )

        return {

            "status": "sucesso",

            "mensagem":
                "Usuário cadastrado com sucesso.",

            "usuario": usuario

        }

    except ValueError as erro:

        raise HTTPException(

            status_code=400,

            detail=str(erro)

        )


# ==========================================
# CONSULTAR PERMISSÕES
# ==========================================

@router.get("/permissions")
def consultar_permissoes(

    usuario: dict = Depends(
        obter_usuario_atual
    )

):

    perfil = usuario["perfil"]

    return {

        "status": "sucesso",

        "perfil": perfil,

        "permissoes": {

            "experiencia_cliente": True,

            "assistencia_atendente": perfil in (

                "ATENDENTE",

                "SUPERVISOR",

                "ADMINISTRADOR"

            ),

            "treinamento_qualidade": perfil in (

                "SUPERVISOR",

                "ADMINISTRADOR"

            ),

            "monitoria_humana": perfil in (

                "SUPERVISOR",

                "ADMINISTRADOR"

            ),

            "base_conhecimento": perfil in (

                "SUPERVISOR",

                "ADMINISTRADOR"

            ),

            "indicadores_qualidade": perfil in (

                "SUPERVISOR",

                "ADMINISTRADOR"

            ),

            "gestao_usuarios":
                perfil == "ADMINISTRADOR"

        }

    }
# ==========================================
# MILUZ - ALTERAÇÃO DE SENHA
# ==========================================

from auth_db import alterar_senha


class AlteracaoSenhaDados(BaseModel):

    senha_atual: str = Field(

        min_length=1,

        max_length=128

    )

    nova_senha: str = Field(

        min_length=12,

        max_length=128

    )


@router.post("/change-password")
def atualizar_senha(

    dados: AlteracaoSenhaDados,

    request: Request,

    response: Response,

    usuario: dict = Depends(
        obter_usuario_atual
    )

):

    chave = (
        f"senha:{usuario['id_usuario']}"
    )

    verificar_tentativas(chave)

    try:

        resultado = alterar_senha(

            id_usuario=usuario["id_usuario"],

            senha_atual=dados.senha_atual,

            nova_senha=dados.nova_senha

        )

        response.delete_cookie(

            key=COOKIE_AUTH,

            path="/",

            httponly=True,

            secure=COOKIE_SEGURO,

            samesite="strict"

        )

        response.delete_cookie(

            key="miluz_session",

            path="/"

        )

        response.headers["Cache-Control"] = "no-store"

        with lock_tentativas:

            tentativas_login.pop(chave, None)

        return resultado

    except ValueError as erro:

        raise HTTPException(

            status_code=400,

            detail=str(erro)

        )
