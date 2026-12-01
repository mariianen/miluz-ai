import re
import sqlite3
import secrets

from time import perf_counter
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, RedirectResponse
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from analytics import analytics
from agente import normalizar_texto
from orquestrador import classificar_com_rastreabilidade

from memoria import (
    criar_memoria,
    limpar_memoria,
    vincular_pedido
)

from resposta import criar_resposta

from tools import (
    gerar_resposta,
    consultar_catalogo_brinquedos,
    formatar_catalogo
)

from pedidos import consultar_pedido

from atendimento import (
    responder_entrega,
    responder_pagamento,
    responder_devolucao
)

from handoff import (
    solicitar_atendimento,
    consultar_atendimentos,
    responder_transbordo,
    atualizar_status_atendimento
)

from historico_db import (
    registrar_interacao,
    consultar_historico
)

from evidence_api import criar_rotas_evidencias
from sugestoes_api import criar_rotas_sugestoes
from qualidade_api import criar_rotas_qualidade

from controle_atendimento import controlar_resposta
from motor_decisao import decidir_atendimento

from conhecimento_api import router as conhecimento_router
from conhecimento_db import inicializar_base_conhecimento

from conhecimento_motor import (
    recuperar_conhecimento,
    registrar_utilizacao_conhecimento
)

from auth_api import router as auth_router
from auth_api import COOKIE_AUTH

from auth_db import (
    inicializar_auth,
    consultar_sessao
)

from monitoria_api import router as monitoria_router
from monitoria_db import inicializar_monitoria

from indicadores_api import router as indicadores_router


# ==========================================
# MILUZ - CONFIGURAÇÃO DA API
# ==========================================

app = FastAPI(
    title="Miluz",
    description="Plataforma de Inteligência Conversacional",
    version="1.6.0"
)

USAR_GEMINI = True

FRONTEND = Path(__file__).parent / "frontend"

sessoes = {}

CENARIOS_DEMO = {
    1: (1, 1),
    2: (2, 2),
    3: (3, 3)
}

CENARIO_PADRAO = 3


# ==========================================
# MODELOS DE DADOS
# ==========================================

class MensagemCliente(BaseModel):

    mensagem: str = Field(
        min_length=1,
        max_length=2000
    )


class CenarioDemo(BaseModel):

    cenario: int = Field(
        ge=1,
        le=3
    )


class AtualizacaoHandoff(BaseModel):

    novo_status: str


# ==========================================
# GERENCIAMENTO DE SESSÕES
# ==========================================

def criar_sessao(response, cenario=CENARIO_PADRAO):

    memoria = criar_memoria()

    memoria["id_conversa"] = str(uuid4())

    id_cliente, id_pedido = CENARIOS_DEMO[cenario]

    pedido = consultar_pedido(
        id_pedido=id_pedido,
        id_cliente=id_cliente
    )

    if not pedido:

        raise HTTPException(
            status_code=503,
            detail="Pedido demonstrativo indisponível"
        )

    vincular_pedido(
        memoria,
        id_cliente,
        pedido
    )

    sessao_id = secrets.token_urlsafe(32)

    sessoes[sessao_id] = memoria

    response.set_cookie(
        key="miluz_session",
        value=sessao_id,
        httponly=True,
        samesite="strict"
    )

    return memoria


def obter_sessao(request, response):

    sessao_id = request.cookies.get(
        "miluz_session"
    )

    if sessao_id not in sessoes:

        return criar_sessao(response)

    return sessoes[sessao_id]


# ==========================================
# SEGURANÇA EM INCIDENTES FÍSICOS
# ==========================================

def obter_orientacao_seguranca(mensagem):

    texto = normalizar_texto(mensagem)

    termos_incendio = [
        "pegou fogo",
        "pegando fogo",
        "incendio",
        "fumaca",
        "explodiu",
        "explosao",
        "em chamas"
    ]

    termos_eletricos = [
        "choque eletrico",
        "levou choque",
        "deu choque",
        "curto circuito",
        "curto eletrico"
    ]

    termos_ferimentos = [
        "ferimento",
        "machucou",
        "queimadura",
        "acidente",
        "se feriu"
    ]

    def contem_termo(termos):

        return any(
            re.search(
                r"\b" + re.escape(termo) + r"\b",
                texto
            )
            for termo in termos
        )

    if contem_termo(termos_incendio):

        return (
            "Lamentamos muito o ocorrido. "
            "Sua segurança é nossa prioridade.\n\n"
            "Interrompa imediatamente o uso do produto "
            "e mantenha crianças e outras pessoas afastadas. "
            "Não toque no equipamento se houver fumaça, "
            "chamas ou risco elétrico.\n\n"
            "Caso exista incêndio ativo, afaste-se do local "
            "e acione o Corpo de Bombeiros pelo telefone 193. "
            "Se houver feridos ou emergência médica, "
            "acione o SAMU pelo telefone 192."
        )

    if contem_termo(termos_eletricos):

        return (
            "Lamentamos muito o ocorrido. "
            "Interrompa imediatamente o uso do produto "
            "e não toque no equipamento enquanto houver "
            "risco elétrico.\n\n"
            "Desligue a alimentação elétrica somente "
            "se isso puder ser realizado com segurança. "
            "Em caso de ferimentos ou emergência médica, "
            "acione o SAMU pelo telefone 192."
        )

    if contem_termo(termos_ferimentos):

        return (
            "Lamentamos muito o ocorrido. "
            "Por segurança, interrompa o uso do produto "
            "até que a situação seja avaliada.\n\n"
            "Se houver ferimentos, procure atendimento "
            "médico. Em situações de emergência, "
            "acione o SAMU pelo telefone 192."
        )

    return ""


# ==========================================
# COMPOSIÇÃO DO CONHECIMENTO VALIDADO
# ==========================================

def extrair_orientacao_complementar(
    resposta,
    orientacao
):

    resposta_normalizada = normalizar_texto(
        resposta
    )

    frases = re.split(
        r"(?<=[.!?])\s+",
        orientacao.strip()
    )

    complementos = []

    for frase in frases:

        frase = frase.strip()

        if not frase:
            continue

        frase_normalizada = normalizar_texto(
            frase
        )

        # Evitar duplicação literal.

        if frase_normalizada in resposta_normalizada:
            continue

        # Evitar repetição de orientações
        # sobre rastreamento na plataforma.

        repete_rastreamento = (
            (
                "rastreamento" in frase_normalizada
                or "rastreio" in frase_normalizada
            )
            and "detalhes" in frase_normalizada
            and (
                "rastreamento" in resposta_normalizada
                or "rastreio" in resposta_normalizada
            )
            and "detalhes" in resposta_normalizada
        )

        if repete_rastreamento:
            continue

        complementos.append(frase)

    return " ".join(complementos)


def complementar_com_conhecimento(
    resultado,
    mensagem,
    intencao,
    decisao
):

    resultado["conhecimento_utilizado"] = False

    # Recuperação restrita ao rastreamento.

    if intencao != "RASTREIO_ENTREGA":
        return resultado

    if resultado.get("status_acao") != "concluido":
        return resultado

    if resultado.get("requer_transbordo"):
        return resultado

    if not decisao.get("resposta_automatica"):
        return resultado

    if (
        decisao.get("requer_esclarecimento")
        or decisao.get("requer_aprovacao")
        or decisao.get("requer_encaminhamento")
    ):
        return resultado

    try:

        conhecimento = recuperar_conhecimento(
            mensagem=mensagem,
            intencao=intencao,
            nivel_risco=decisao["nivel_risco"],
            modo_atendimento=decisao["modo_atendimento"]
        )

        if not conhecimento:
            return resultado

        orientacao = conhecimento[
            "resposta_validada"
        ].strip()

        complemento = extrair_orientacao_complementar(
            resultado["resposta_cliente"],
            orientacao
        )

        if not complemento:
            return resultado

        registrado = registrar_utilizacao_conhecimento(
            conhecimento["id_conhecimento"]
        )

        if not registrado:
            return resultado

        resultado["resposta_cliente"] += (
            "\n\n" + complemento
        )

        resultado["conhecimento_utilizado"] = True

        resultado["id_conhecimento"] = (
            conhecimento["id_conhecimento"]
        )

        resultado["origem_conhecimento"] = (
            conhecimento["origem"]
        )

        resultado["relevancia_conhecimento"] = (
            conhecimento["relevancia"]
        )

    except sqlite3.Error:

        # A indisponibilidade da base não impede
        # a resposta original do pedido.

        pass

    return resultado


# ==========================================
# MONITORAMENTO DO BACKEND
# ==========================================

@app.get("/health")
def health():

    gemini_configurado = False

    gemini_status = "DESABILITADO"

    gemini_disponivel = None

    if USAR_GEMINI:

        try:

            from llm import gemini_configurado as verificar_gemini

            gemini_configurado = verificar_gemini()

            if gemini_configurado:

                gemini_status = "CONFIGURADO_NAO_VERIFICADO"

            else:

                gemini_status = "NAO_CONFIGURADO"

                gemini_disponivel = False

        except Exception:

            gemini_status = "ERRO_CONFIGURACAO"

            gemini_disponivel = False

    return {
        "status": "online",
        "projeto": "Miluz",
        "versao": app.version,
        "gemini_habilitado": USAR_GEMINI,
        "gemini_configurado": gemini_configurado,
        "gemini_disponivel": gemini_disponivel,
        "gemini_status": gemini_status,
        "ambiente": "demonstrativo"
    }


# ==========================================
# INDICADORES DE ATENDIMENTO
# ==========================================

@app.get("/metrics")
def obter_metricas():

    return analytics.obter_metricas()


# ==========================================
# GESTÃO DE PEDIDOS
# ==========================================

@app.get("/order")
def obter_pedido(
    request: Request,
    response: Response
):

    memoria = obter_sessao(
        request,
        response
    )

    pedido = consultar_pedido(
        id_pedido=memoria["id_pedido"],
        id_cliente=memoria["id_cliente"]
    )

    if not pedido:

        raise HTTPException(
            status_code=404,
            detail="Pedido indisponível"
        )

    return {
        "status": "concluido",
        "ambiente": "demonstrativo",
        "pedido": pedido
    }


# ==========================================
# ALTERAR CENÁRIO DEMONSTRATIVO
# ==========================================

@app.post("/demo/scenario")
def alterar_cenario(
    dados: CenarioDemo,
    request: Request,
    response: Response
):

    sessao_anterior = request.cookies.get(
        "miluz_session"
    )

    memoria = criar_sessao(
        response,
        dados.cenario
    )

    sessoes.pop(
        sessao_anterior,
        None
    )

    return {
        "status": "concluido",
        "cenario": dados.cenario,
        "numero_pedido": memoria["numero_pedido"],
        "memoria_reiniciada": True
    }


# ==========================================
# NOVA CONVERSA
# ==========================================

@app.post("/reset")
def reiniciar_conversa(
    request: Request,
    response: Response
):

    memoria = obter_sessao(
        request,
        response
    )

    limpar_memoria(memoria)

    memoria["id_conversa"] = str(uuid4())

    return {
        "status": "concluido",
        "memoria_reiniciada": True,
        "mensagem": (
            "Olá! Sou a Miluz, sua assistente "
            "virtual. Como posso ajudar você hoje?"
        )
    }


# ==========================================
# CHAT, RASTREABILIDADE E INDICADORES
# ==========================================

@app.post("/chat")
def conversar(
    dados: MensagemCliente,
    request: Request,
    response: Response
):

    inicio = perf_counter()

    resultado = processar_conversa(
        dados,
        request,
        response
    )

    tempo_ms = (
        perf_counter() - inicio
    ) * 1000

    processamento = getattr(
        request.state,
        "processamento",
        {
            "motor_processamento": "NAO_APLICAVEL",
            "gemini_habilitado": USAR_GEMINI,
            "gemini_consultado": False,
            "fallback_utilizado": False,
            "contexto_utilizado": False
        }
    )

    resultado.update({
        chave: valor
        for chave, valor in processamento.items()
        if chave != "intencao"
    })

    resultado.setdefault(
        "conhecimento_utilizado",
        False
    )

    resultado["tempo_processamento_ms"] = round(
        tempo_ms,
        2
    )

    analytics.registrar(
        resultado,
        tempo_ms
    )

    # HISTÓRICO DE CONVERSAS

    memoria = request.state.memoria

    try:

        historico = registrar_interacao(
            id_pedido=memoria["id_pedido"],
            id_cliente=memoria["id_cliente"],
            id_conversa=memoria["id_conversa"],
            mensagem_cliente=dados.mensagem,
            resposta_enviada=resultado["resposta_cliente"],
            intencao=resultado["intencao"],
            origem_resposta="IA",
            motor_processamento=resultado["motor_processamento"],
            modo_atendimento=getattr(
                request.state,
                "modo_atendimento",
                "ESCLARECIMENTO"
            ),
            status_operacao=resultado["status_acao"],
            tempo_processamento_ms=round(tempo_ms, 2)
        )

        resultado["id_interacao"] = (
            historico["id_interacao"]
        )

        resultado["historico_registrado"] = True

    except (sqlite3.Error, ValueError):

        resultado["historico_registrado"] = False

    return resultado


# ==========================================
# PROCESSAMENTO CONVERSACIONAL
# ==========================================

def processar_conversa(
    dados,
    request,
    response
):

    memoria = obter_sessao(
        request,
        response
    )

    if not memoria.get("id_conversa"):

        memoria["id_conversa"] = str(uuid4())

    request.state.memoria = memoria

    mensagem = dados.mensagem.strip()

    texto = normalizar_texto(mensagem)

    if not mensagem:

        return criar_resposta(
            "INTENCAO_INDEFINIDA",
            "Digite uma mensagem para continuar."
        )

    # ======================================
    # MOTOR DE PROCESSAMENTO HÍBRIDO
    # ======================================

    processamento = classificar_com_rastreabilidade(
        mensagem,
        usar_gemini=(
            USAR_GEMINI
            and memoria["intencao"] !=
            "CONSULTA_BRINQUEDO_PRESENTE"
        )
    )

    intencao = processamento["intencao"]

    processamento["gemini_habilitado"] = USAR_GEMINI

    processamento["contexto_utilizado"] = False

    if (
        intencao == "INTENCAO_INDEFINIDA"
        and memoria["intencao"] ==
        "CONSULTA_BRINQUEDO_PRESENTE"
    ):

        processamento["motor_processamento"] = (
            "CONTEXTO_SESSAO"
        )

        processamento["contexto_utilizado"] = True

    request.state.processamento = processamento

    # ======================================
    # CONTROLE DE AUTONOMIA E RISCO
    # ======================================

    intencao_efetiva = intencao

    if processamento["contexto_utilizado"]:

        intencao_efetiva = memoria["intencao"]

    decisao = decidir_atendimento(
        intencao_efetiva,
        mensagem
    )

    request.state.modo_atendimento = (
        decisao["modo_atendimento"]
    )

    orientacao_seguranca = (
        obter_orientacao_seguranca(mensagem)
    )

    # Incidentes físicos têm prioridade
    # sobre as demais intenções.

    if orientacao_seguranca:

        intencao = "TRANSBORDO_HUMANO"

        decisao = decidir_atendimento(
            intencao,
            mensagem
        )

        request.state.modo_atendimento = (
            decisao["modo_atendimento"]
        )

    elif decisao["requer_encaminhamento"]:

        intencao = "TRANSBORDO_HUMANO"

    elif decisao["requer_aprovacao"]:

        try:

            pedido = consultar_pedido(
                id_pedido=memoria["id_pedido"],
                id_cliente=memoria["id_cliente"]
            )

            if not pedido:

                raise ValueError(
                    "Pedido indisponível."
                )

            funcoes_sugestao = {
                "TROCA_DEVOLUCAO": responder_devolucao,
                "PAGAMENTO_REEMBOLSO": responder_pagamento,
                "RASTREIO_ENTREGA": responder_entrega
            }

            funcao = funcoes_sugestao.get(
                intencao_efetiva
            )

            if funcao:

                resposta_base = funcao(pedido)

            else:

                resposta_base = (
                    "Compreendemos sua solicitação. "
                    "Nossa equipe deverá analisar o caso."
                )

            controle = controlar_resposta(
                intencao_efetiva,
                mensagem,
                resposta_base,
                memoria["id_pedido"],
                memoria["id_cliente"],
                USAR_GEMINI
            )

            limpar_memoria(memoria)

            resultado = criar_resposta(
                intencao=intencao_efetiva,
                resposta_cliente=controle["resposta_cliente"],
                acao_api="salvar_sugestao",
                status_acao="pendente"
            )

            resultado["requer_aprovacao"] = True

            return resultado

        except (sqlite3.Error, ValueError):

            return criar_resposta(
                intencao=intencao_efetiva,
                resposta_cliente=(
                    "Não foi possível registrar sua "
                    "solicitação neste momento. "
                    "Por gentileza, tente novamente "
                    "ou solicite atendimento humano."
                ),
                acao_api="salvar_sugestao",
                status_acao="falhou",
                requer_transbordo=True
            )

    # ======================================
    # ENCAMINHAMENTO HUMANO
    # ======================================

    if intencao == "TRANSBORDO_HUMANO":

        try:

            atendimento = solicitar_atendimento(
                id_pedido=memoria["id_pedido"],
                id_cliente=memoria["id_cliente"],
                motivo=mensagem
            )

            resposta = responder_transbordo(
                atendimento
            )

            if orientacao_seguranca:

                resposta = (
                    orientacao_seguranca
                    + "\n\n"
                    + resposta
                )

            limpar_memoria(memoria)

            resultado = criar_resposta(
                intencao=intencao,
                resposta_cliente=resposta,
                acao_api="solicitar_atendimento",
                status_acao="concluido",
                requer_transbordo=True
            )

            resultado["atendimento"] = atendimento

            resultado["orientacao_seguranca"] = (
                bool(orientacao_seguranca)
            )

            return resultado

        except (sqlite3.Error, ValueError):

            resposta = (
                "No momento, não conseguimos registrar "
                "o seu atendimento. Por gentileza, "
                "tente novamente."
            )

            if orientacao_seguranca:

                resposta = (
                    orientacao_seguranca
                    + "\n\n"
                    + resposta
                )

            return criar_resposta(
                intencao=intencao,
                resposta_cliente=resposta,
                acao_api="solicitar_atendimento",
                status_acao="falhou",
                requer_transbordo=True
            )

    # ======================================
    # GERENCIAMENTO DO CONTEXTO
    # ======================================

    if intencao != "INTENCAO_INDEFINIDA":

        if intencao != memoria["intencao"]:

            limpar_memoria(memoria)

            memoria["intencao"] = intencao

    # ======================================
    # ATENDIMENTO CONTEXTUALIZADO
    # ======================================

    funcoes_atendimento = {

        "RASTREIO_ENTREGA":
            responder_entrega,

        "PAGAMENTO_REEMBOLSO":
            responder_pagamento,

        "TROCA_DEVOLUCAO":
            responder_devolucao
    }

    if intencao in funcoes_atendimento:

        try:

            pedido = consultar_pedido(
                id_pedido=memoria["id_pedido"],
                id_cliente=memoria["id_cliente"]
            )

            if not pedido:

                return criar_resposta(
                    intencao=intencao,
                    resposta_cliente=(
                        "Compreendemos a sua solicitação. "
                        "No momento, não conseguimos "
                        "localizar as informações da compra. "
                        "Será necessária uma análise "
                        "complementar pela equipe responsável."
                    ),
                    acao_api="consultar_pedido",
                    status_acao="falhou",
                    requer_transbordo=True
                )

            resposta = funcoes_atendimento[
                intencao
            ](pedido)

            resultado = criar_resposta(
                intencao=intencao,
                resposta_cliente=resposta,
                acao_api="consultar_pedido",
                status_acao="concluido"
            )

            resultado = complementar_com_conhecimento(
                resultado,
                mensagem,
                intencao,
                decisao
            )

            # CORREÇÃO PRINCIPAL:
            # Retornar sempre o resultado do pedido,
            # mesmo sem conhecimento complementar.

            return resultado

        except sqlite3.Error:

            return criar_resposta(
                intencao=intencao,
                resposta_cliente=(
                    "Pedimos desculpas pelo transtorno. "
                    "Estamos enfrentando uma indisponibilidade "
                    "temporária na consulta das informações "
                    "do seu pedido. Será necessário solicitar "
                    "o auxílio da equipe responsável."
                ),
                acao_api="consultar_pedido",
                status_acao="falhou",
                requer_transbordo=True
            )

    # ======================================
    # CONSULTA DE BRINQUEDOS
    # ======================================

    if memoria["intencao"] == "CONSULTA_BRINQUEDO_PRESENTE":

        intencao = memoria["intencao"]

        idade = re.search(
            r"\b(\d{1,2})\s*anos?\b",
            texto
        )

        if idade:

            memoria["idade"] = int(
                idade.group(1)
            )

        brinquedos = [

            "carrinho elétrico",
            "patinete",
            "kart",
            "boneca",
            "andador",
            "bicicleta",
            "blocos de montar"
        ]

        for brinquedo in brinquedos:

            nome_normalizado = normalizar_texto(
                brinquedo
            )

            if re.search(
                r"\b" +
                re.escape(nome_normalizado) +
                r"\b",
                texto
            ):

                memoria["tipo_brinquedo"] = brinquedo

                break

        if memoria["idade"] is None:

            memoria["aguardando"] = "idade"

            return criar_resposta(
                intencao,
                (
                    "Será um prazer auxiliar você na escolha! "
                    "Poderia nos informar a idade da criança?"
                ),
                status_acao="pendente"
            )

        if memoria["tipo_brinquedo"] is None:

            memoria["aguardando"] = "tipo_brinquedo"

            return criar_resposta(
                intencao,
                (
                    "Poderia nos informar que tipo de "
                    "brinquedo está procurando?"
                ),
                status_acao="pendente"
            )

        try:

            produtos = consultar_catalogo_brinquedos(
                memoria["tipo_brinquedo"],
                memoria["idade"]
            )

            resposta = formatar_catalogo(
                produtos
            )

            resultado = criar_resposta(
                intencao=intencao,
                resposta_cliente=resposta,
                acao_api="consultar_catalogo_brinquedos",
                status_acao="concluido"
            )

        except sqlite3.Error:

            resultado = criar_resposta(
                intencao=intencao,
                resposta_cliente=(
                    "Pedimos desculpas pelo transtorno. "
                    "O catálogo está temporariamente "
                    "indisponível. Será necessário solicitar "
                    "o auxílio da equipe responsável."
                ),
                acao_api="consultar_catalogo_brinquedos",
                status_acao="falhou",
                requer_transbordo=True
            )

        limpar_memoria(memoria)

        return resultado

    # ======================================
    # DEMAIS INTENÇÕES
    # ======================================

    resposta = gerar_resposta(intencao)

    resposta = resposta.replace(
        "Sou um assistente virtual especializado",
        "Sou a Miluz, sua assistente virtual especializada"
    )

    return criar_resposta(
        intencao=intencao,
        resposta_cliente=resposta
    )


# ==========================================
# HISTÓRICO DE CONVERSAS
# ==========================================

@app.get("/history", tags=["Treinamento e Qualidade"])
def obter_historico(
    request: Request,
    response: Response
):

    memoria = obter_sessao(
        request,
        response
    )

    try:

        interacoes = consultar_historico(
            memoria["id_pedido"],
            memoria["id_cliente"]
        )

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Histórico temporariamente indisponível."
        )

    return {
        "status": "concluido",
        "ambiente": "demonstrativo",
        "numero_pedido": memoria["numero_pedido"],
        "total_interacoes": len(interacoes),

        "pendentes": sum(
            i["status_qualidade"] == "PENDENTE"
            for i in interacoes
        ),

        "avaliadas": sum(
            i["status_qualidade"] == "AVALIADA"
            for i in interacoes
        ),

        "interacoes": interacoes
    }


# ==========================================
# FILA DE ATENDIMENTO HUMANO
# ==========================================

@app.get("/handoff", tags=["Atendimento Humano"])
def obter_atendimentos(
    request: Request,
    response: Response
):

    memoria = obter_sessao(
        request,
        response
    )

    try:

        atendimentos = consultar_atendimentos(
            memoria["id_pedido"],
            memoria["id_cliente"]
        )

    except sqlite3.Error:

        raise HTTPException(
            status_code=503,
            detail="Atendimentos indisponíveis."
        )

    return {

        "status": "concluido",

        "ambiente": "demonstrativo",

        "numero_pedido":
            memoria["numero_pedido"],

        "total_atendimentos": len(atendimentos),

        "aguardando": sum(
            a["status"] == "AGUARDANDO"
            for a in atendimentos
        ),

        "em_atendimento": sum(
            a["status"] == "EM_ATENDIMENTO"
            for a in atendimentos
        ),

        "finalizados": sum(
            a["status"] == "FINALIZADO"
            for a in atendimentos
        ),

        "atendimentos": atendimentos
    }


# ==========================================
# GESTÃO DA FILA DE ATENDIMENTO
# ==========================================

@app.patch(
    "/handoff/{id_atendimento}",
    tags=["Atendimento Humano"]
)
def alterar_status_handoff(
    id_atendimento: int,
    dados: AtualizacaoHandoff,
    request: Request,
    response: Response
):

    memoria = obter_sessao(
        request,
        response
    )

    novo_status = dados.novo_status.strip().upper()

    if novo_status not in [
        "EM_ATENDIMENTO",
        "FINALIZADO"
    ]:

        raise HTTPException(
            status_code=400,
            detail="Status não permitido."
        )

    try:

        atendimento = atualizar_status_atendimento(
            id_atendimento=id_atendimento,
            id_pedido=memoria["id_pedido"],
            id_cliente=memoria["id_cliente"],
            novo_status=novo_status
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
                "Não foi possível atualizar "
                "o atendimento."
            )
        )

    return {

        "status": "concluido",

        "ambiente": "demonstrativo",

        "mensagem": (
            "Status do atendimento atualizado "
            "com sucesso."
        ),

        "atendimento": atendimento
    }


# ==========================================
# INTEGRAÇÃO DOS MÓDULOS
# ==========================================

# Gestão de evidências

app.include_router(
    criar_rotas_evidencias(obter_sessao)
)

# Assistência ao atendente

app.include_router(
    criar_rotas_sugestoes(obter_sessao)
)

# Treinamento e qualidade

app.include_router(
    criar_rotas_qualidade(obter_sessao)
)

# Base de conhecimento

inicializar_base_conhecimento()

app.include_router(
    conhecimento_router
)

# Autenticação e gestão de usuários

inicializar_auth()

app.include_router(
    auth_router
)

# Monitoria humana

inicializar_monitoria()

app.include_router(
    monitoria_router
)

# Indicadores avançados de qualidade

app.include_router(
    indicadores_router
)


# ==========================================
# SEGURANÇA E CONTROLE DE ACESSO
# ==========================================

PERFIS_ATENDIMENTO = {

    "ATENDENTE",
    "SUPERVISOR",
    "ADMINISTRADOR"

}


PERFIS_QUALIDADE = {

    "SUPERVISOR",
    "ADMINISTRADOR"

}


PERFIS_ADMINISTRATIVOS = {

    "ADMINISTRADOR"

}


PERFIS_GERAIS = {

    "CLIENTE",
    "ATENDENTE",
    "SUPERVISOR",
    "ADMINISTRADOR"

}


# ==========================================
# RECURSOS PÚBLICOS
# ==========================================

ROTAS_PUBLICAS = {

    "/login.html",
    "/login.css",
    "/login.js",
    "/logo.svg",
    "/health",
    "/favicon.ico"

}


ARQUIVOS_VISUAIS = {

    "/quality-analytics.css",
    "/quality-analytics.js",
    "/human-quality.css",
    "/human-quality.js",
    "/users.css",
    "/users.js",
    "/session.js",
    "/style.css",
    "/script.js",
    "/brand.css",
    "/agent.css",
    "/agent.js",
    "/quality.css",
    "/quality.js",
    "/knowledge.css",
    "/knowledge.js"

}


# ==========================================
# PERMISSÕES DAS PÁGINAS
# ==========================================

PERMISSOES_PAGINAS = {

    "/": PERFIS_GERAIS,

    "/index.html": PERFIS_GERAIS,

    "/agent.html": PERFIS_ATENDIMENTO,

    "/quality.html": PERFIS_QUALIDADE,

    "/knowledge.html": PERFIS_QUALIDADE,

    "/human-quality.html": PERFIS_QUALIDADE,

    "/quality-analytics.html": PERFIS_QUALIDADE,

    "/users.html": PERFIS_ADMINISTRATIVOS,

    "/docs": PERFIS_ADMINISTRATIVOS,

    "/redoc": PERFIS_ADMINISTRATIVOS,

    "/openapi.json": PERFIS_ADMINISTRATIVOS

}


# ==========================================
# IDENTIFICAR PERMISSÕES DAS ROTAS
# ==========================================

def corresponde_rota(caminho, prefixo):

    return (

        caminho == prefixo

        or caminho.startswith(prefixo + "/")

    )


def obter_perfis_permitidos(caminho, metodo):

    if caminho in PERMISSOES_PAGINAS:

        return PERMISSOES_PAGINAS[caminho]

    if caminho in ARQUIVOS_VISUAIS:

        return PERFIS_GERAIS

    if corresponde_rota(caminho, "/knowledge"):

        return PERFIS_QUALIDADE

    if corresponde_rota(caminho, "/quality"):

        return PERFIS_QUALIDADE

    if corresponde_rota(caminho, "/history"):

        return PERFIS_QUALIDADE

    if corresponde_rota(caminho, "/human-quality"):

        return PERFIS_QUALIDADE

    if corresponde_rota(caminho, "/quality-analytics"):

        return PERFIS_QUALIDADE

    if corresponde_rota(caminho, "/suggestions"):

        return PERFIS_ATENDIMENTO

    if corresponde_rota(caminho, "/handoff"):

        if metodo == "GET" and caminho == "/handoff":

            return PERFIS_GERAIS

        return PERFIS_ATENDIMENTO

    if corresponde_rota(caminho, "/evidence"):

        if metodo in ("GET", "POST"):

            return PERFIS_GERAIS

        return PERFIS_ATENDIMENTO

    if caminho in {

        "/chat",
        "/reset",
        "/order",
        "/demo/scenario",
        "/metrics"

    }:

        return PERFIS_GERAIS

    return set()


# ==========================================
# MIDDLEWARE DE SEGURANÇA
# ==========================================

@app.middleware("http")
async def proteger_acessos(request, call_next):

    caminho = request.url.path

    metodo = request.method.upper()

    # Impedir caminhos ambíguos.

    if (

        "\\" in caminho

        or "//" in caminho

        or any(
            parte in (".", "..")
            for parte in caminho.split("/")
        )

    ):

        return JSONResponse(
            status_code=400,
            content={
                "detail": "Caminho inválido."
            }
        )

    # Recursos públicos.

    if (

        caminho in ROTAS_PUBLICAS

        and metodo in ("GET", "HEAD")

    ):

        return await call_next(request)

    # A autenticação possui suas próprias
    # verificações de permissões.

    if corresponde_rota(caminho, "/auth"):

        resposta = await call_next(request)

        resposta.headers["Cache-Control"] = "no-store"

        # Limpar o contexto demonstrativo
        # após login ou logout bem-sucedido.

        if (

            metodo == "POST"

            and caminho in (
                "/auth/login",
                "/auth/logout"
            )

            and 200 <= resposta.status_code < 300

        ):

            sessao_anterior = request.cookies.get(
                "miluz_session"
            )

            sessoes.pop(
                sessao_anterior,
                None
            )

            resposta.delete_cookie(
                key="miluz_session",
                path="/"
            )

        return resposta

    # Consultar sessão autenticada.

    token = request.cookies.get(
        COOKIE_AUTH
    )

    usuario = await run_in_threadpool(
        consultar_sessao,
        token
    )

    pagina_html = (

        caminho == "/"

        or caminho.endswith(".html")

        or caminho in ("/docs", "/redoc")

    )

    # Bloquear usuários não autenticados.

    if not usuario:

        if pagina_html and metodo == "GET":

            return RedirectResponse(
                url="/login.html",
                status_code=303,
                headers={
                    "Cache-Control": "no-store"
                }
            )

        return JSONResponse(
            status_code=401,
            content={
                "detail": "Autenticação necessária."
            },
            headers={
                "Cache-Control": "no-store"
            }
        )

    # Disponibilizar o usuário autenticado
    # para as demais funções do servidor.

    request.state.usuario = usuario

    perfis_permitidos = obter_perfis_permitidos(
        caminho,
        metodo
    )

    # Bloquear recursos não autorizados.

    if usuario["perfil"] not in perfis_permitidos:

        return JSONResponse(
            status_code=403,
            content={
                "detail": (
                    "Você não possui permissão "
                    "para acessar este recurso."
                )
            },
            headers={
                "Cache-Control": "no-store"
            }
        )

    resposta = await call_next(request)

    resposta.headers["Cache-Control"] = (
        "no-store"
    )

    resposta.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    resposta.headers["X-Frame-Options"] = (
        "DENY"
    )

    return resposta


# ==========================================
# INTERFACE DA PLATAFORMA
# ==========================================

# O frontend deve permanecer após as
# declarações das rotas da API.

app.mount(
    "/",
    StaticFiles(
        directory=str(FRONTEND),
        html=True
    ),
    name="frontend"
)
