import re
import sqlite3

from agente import classificar_intencao
from orquestrador import classificar_hibrido
from tools import gerar_resposta
from tools import consultar_catalogo_brinquedos
from tools import formatar_catalogo
from memoria import criar_memoria, limpar_memoria
from resposta import criar_resposta, converter_json

memoria = criar_memoria()

MODO_DEBUG = True

# False permite testar sem consumir a cota do Gemini
USAR_GEMINI = True


def exibir_resposta(
    intencao,
    mensagem,
    acao_api="none",
    status_acao="nao_aplicavel",
    requer_transbordo=False
):
    resultado = criar_resposta(
        intencao=intencao,
        resposta_cliente=mensagem,
        acao_api=acao_api,
        status_acao=status_acao,
        requer_transbordo=requer_transbordo
    )

    print("\nMiluz:", resultado["resposta_cliente"])

    if MODO_DEBUG:
        print("\n--- LOG DE INTEGRAÇÃO ---")
        print(converter_json(resultado))


print("=" * 45)
print("MILUZ - Versão 0.7")
print("Arquitetura híbrida: Gemini + Python + SQLite")
print("Ambiente demonstrativo - dados fictícios")
print("=" * 45)
print("Miluz: Olá! Como posso ajudar?")
print("Digite 'sair' para encerrar.")

while True:
    mensagem = input("\nCliente: ").strip()
    texto = mensagem.lower()

    if texto == "sair":
        print("Miluz: Obrigado pelo contato!")
        break

    if not mensagem:
        continue

    # Preserva o contexto e evita chamadas
    # desnecessárias ao Gemini
    if (
        memoria["intencao"] == "CONSULTA_BRINQUEDO_PRESENTE"
        or not USAR_GEMINI
    ):
        intencao = classificar_intencao(mensagem)
    else:
        intencao = classificar_hibrido(mensagem)

    # Atendimento humano tem prioridade
    if intencao == "TRANSBORDO_HUMANO":

        limpar_memoria(memoria)

        exibir_resposta(
            intencao,
            gerar_resposta(intencao),
            status_acao="pendente",
            requer_transbordo=True
        )

        continue

    # Atualiza a intenção da sessão
    if intencao != "INTENCAO_INDEFINIDA":

        if intencao != memoria["intencao"]:
            limpar_memoria(memoria)
            memoria["intencao"] = intencao

    # Fluxo de consulta ao catálogo
    if memoria["intencao"] == "CONSULTA_BRINQUEDO_PRESENTE":

        intencao = memoria["intencao"]

        idade = re.search(
            r"\b(\d{1,2})\s*anos?\b", texto
        )

        if idade:
            memoria["idade"] = int(idade.group(1))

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

            if brinquedo in texto:
                memoria["tipo_brinquedo"] = brinquedo
                break

        if memoria["idade"] is None:

            memoria["aguardando"] = "idade"

            exibir_resposta(
                intencao,
                "Qual é a idade da criança?",
                status_acao="pendente"
            )

        elif memoria["tipo_brinquedo"] is None:

            memoria["aguardando"] = "tipo_brinquedo"

            exibir_resposta(
                intencao,
                "Que tipo de brinquedo você procura?",
                status_acao="pendente"
            )

        else:

            try:

                produtos = consultar_catalogo_brinquedos(
                    memoria["tipo_brinquedo"],
                    memoria["idade"]
                )

                resposta = formatar_catalogo(produtos)

                exibir_resposta(
                    intencao,
                    resposta,
                    acao_api="consultar_catalogo_brinquedos",
                    status_acao="concluido"
                )

            except sqlite3.Error:

                exibir_resposta(
                    intencao,
                    "O catálogo está temporariamente "
                    "indisponível. Este caso precisa "
                    "de suporte humano.",
                    acao_api="consultar_catalogo_brinquedos",
                    status_acao="falhou",
                    requer_transbordo=True
                )

            limpar_memoria(memoria)

    else:

        exibir_resposta(
            intencao,
            gerar_resposta(intencao)
        )
