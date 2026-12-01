import sqlite3

from fastapi import (
    APIRouter,
    Request,
    Response,
    UploadFile,
    File,
    HTTPException
)

from evidencias import (
    salvar_evidencia,
    consultar_evidencias,
    validar_arquivo,
    FORMATOS_PERMITIDOS,
    LIMITE_IMAGEM,
    LIMITE_VIDEO,
    MAXIMO_ARQUIVOS
)

from pathlib import Path
from starlette.concurrency import run_in_threadpool


# ==========================================
# MILUZ - EVIDENCE API
# ==========================================

def criar_rotas_evidencias(obter_sessao):

    router = APIRouter(
        tags=["Evidence Management"]
    )

    # ======================================
    # RECEBIMENTO DE EVIDÊNCIAS
    # ======================================

    @router.post("/evidence")
    async def enviar_evidencias(
        request: Request,
        response: Response,
        arquivos: list[UploadFile] = File(...)
    ):

        try:

            if not arquivos:

                raise HTTPException(
                    status_code=400,
                    detail="Nenhum arquivo enviado."
                )

            if len(arquivos) > MAXIMO_ARQUIVOS:

                raise HTTPException(
                    status_code=400,
                    detail="Envie até 5 arquivos por vez."
                )

            memoria = await run_in_threadpool(
                obter_sessao,
                request,
                response
            )

            id_pedido = memoria.get("id_pedido")
            id_cliente = memoria.get("id_cliente")

            if not id_pedido or not id_cliente:

                raise HTTPException(
                    status_code=400,
                    detail="Nenhum pedido vinculado."
                )

            recebidos = []
            rejeitados = []

            for arquivo in arquivos:

                nome = arquivo.filename or ""
                tipo = arquivo.content_type or ""

                try:

                    extensao = Path(nome).suffix.lower()

                    if extensao not in FORMATOS_PERMITIDOS:

                        raise ValueError(
                            "Formato não permitido."
                        )

                    tipo_esperado = FORMATOS_PERMITIDOS[
                        extensao
                    ]

                    limite = (
                        LIMITE_IMAGEM
                        if tipo_esperado.startswith("image/")
                        else LIMITE_VIDEO
                    )

                    # Leitura limitada do arquivo

                    conteudo = await arquivo.read(
                        limite + 1
                    )

                    validar_arquivo(
                        nome,
                        tipo,
                        conteudo
                    )

                    evidencia = await run_in_threadpool(
                        salvar_evidencia,
                        id_pedido,
                        id_cliente,
                        nome,
                        tipo,
                        conteudo
                    )

                    recebidos.append(evidencia)

                except ValueError as erro:

                    rejeitados.append({

                        "arquivo": nome,
                        "motivo": str(erro)

                    })

                except (sqlite3.Error, OSError):

                    rejeitados.append({

                        "arquivo": nome,
                        "motivo": (
                            "Não foi possível armazenar "
                            "o arquivo."
                        )

                    })

            # ==================================
            # RESULTADO DO ENVIO
            # ==================================

            if recebidos and not rejeitados:

                status = "concluido"

                mensagem = (
                    "Agradecemos pela colaboração! "
                    "Compreendemos o transtorno ocasionado "
                    "e sabemos o quanto é importante "
                    "solucionar essa situação.\n\n"

                    "Os arquivos encaminhados foram "
                    "recebidos e vinculados ao seu pedido, "
                    "podendo auxiliar na análise do "
                    "problema apresentado.\n\n"

                    "Agradecemos a sua colaboração e "
                    "permanecemos à disposição para "
                    "auxiliar no que for necessário."
                )

            elif recebidos:

                status = "parcial"

                mensagem = (
                    "Agradecemos pelo envio das evidências. "
                    "Recebemos parte dos arquivos, porém "
                    "alguns não puderam ser processados.\n\n"

                    "Pedimos, por gentileza, que verifique "
                    "os formatos e tamanhos permitidos "
                    "e tente encaminhá-los novamente."
                )

            else:

                status = "falhou"

                mensagem = (
                    "Pedimos desculpas pelo transtorno. "
                    "Não foi possível receber os arquivos "
                    "encaminhados.\n\n"

                    "Por gentileza, verifique os motivos "
                    "informados e tente novamente. "
                    "Estamos à disposição para auxiliar."
                )

            return {

                "status": status,

                "ambiente": "demonstrativo",

                "numero_pedido":
                    memoria.get("numero_pedido"),

                "total_recebidos": len(recebidos),

                "total_rejeitados": len(rejeitados),

                "arquivos_recebidos": recebidos,

                "arquivos_rejeitados": rejeitados,

                "mensagem": mensagem

            }

        finally:

            for arquivo in arquivos:

                await arquivo.close()

    # ======================================
    # HISTÓRICO DE EVIDÊNCIAS
    # ======================================

    @router.get("/evidence")
    def listar_evidencias(
        request: Request,
        response: Response
    ):

        memoria = obter_sessao(
            request,
            response
        )

        try:

            evidencias = consultar_evidencias(
                memoria["id_pedido"],
                memoria["id_cliente"]
            )

        except sqlite3.Error:

            raise HTTPException(
                status_code=503,
                detail="Evidências indisponíveis."
            )

        return {

            "status": "concluido",

            "ambiente": "demonstrativo",

            "numero_pedido":
                memoria.get("numero_pedido"),

            "total_evidencias":
                len(evidencias),

            "evidencias": evidencias

        }

    return router
