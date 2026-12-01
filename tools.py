import sqlite3
from database import BANCO


# ==========================================
# RESPOSTAS HUMANIZADAS DE ATENDIMENTO
# ==========================================

def gerar_resposta(intencao):

    respostas = {

        "CONSULTA_BRINQUEDO_PRESENTE": (
            "Será um prazer auxiliar você na escolha "
            "do brinquedo ideal! Poderia informar "
            "a idade da criança e o tipo de produto "
            "que está procurando?"
        ),

        "RASTREIO_ENTREGA": (
            "Compreendemos a sua preocupação e "
            "lamentamos o transtorno ocasionado.\n\n"
            "Poderia nos informar se sua dúvida está "
            "relacionada ao prazo de entrega, atraso "
            "ou atualização do rastreamento? "
            "Estamos à disposição para auxiliar."
        ),

        "TROCA_DEVOLUCAO": (
            "Compreendemos a sua solicitação e "
            "estamos à disposição para auxiliar.\n\n"
            "Poderia nos informar o motivo da "
            "solicitação de devolução?\n\n"
            "Caso o produto apresente algum problema, "
            "solicitamos, por gentileza, o envio de "
            "imagens e, se possível, um vídeo "
            "demonstrando a situação pelo canal "
            "de atendimento da plataforma de compra, "
            "para auxiliar na análise do caso."
        ),

        "PAGAMENTO_REEMBOLSO": (
            "Compreendemos a sua solicitação e "
            "estamos à disposição para auxiliar.\n\n"
            "Poderia nos informar se o reembolso "
            "já foi solicitado ou se deseja iniciar "
            "uma nova solicitação?\n\n"
            "Os procedimentos e prazos de estorno "
            "podem variar conforme a modalidade "
            "de pagamento e a plataforma de compra."
        ),

        "DUVIDA_POLITICA": (
            "Confira nossas orientações sobre "
            "trocas, devoluções e garantia:\n\n"

            "DIREITO DE ARREPENDIMENTO\n"
            "O prazo legal é de 7 dias corridos "
            "após o recebimento do produto em "
            "compras realizadas pela internet.\n\n"

            "GARANTIA LEGAL\n"
            "O prazo para reclamação de defeitos "
            "em produtos duráveis é de 90 dias. "
            "Para produtos não duráveis, o prazo "
            "é de 30 dias. Em caso de vício oculto, "
            "a contagem começa quando o problema "
            "se manifesta.\n\n"

            "POLÍTICA DO MARKETPLACE\n"
            "A plataforma de compra poderá oferecer "
            "prazos adicionais para trocas, devoluções "
            "e reembolsos, conforme suas condições "
            "comerciais, sem prejuízo dos direitos "
            "legais do consumidor."
        ),

        "TRANSBORDO_HUMANO": (
            "Compreendemos a sua solicitação e "
            "lamentamos não ter conseguido solucioná-la "
            "por meio do atendimento virtual.\n\n"
            "Sua solicitação necessita de atendimento "
            "especializado. Será necessário encaminhá-la "
            "ao setor responsável da nossa equipe "
            "de atendimento para continuidade da análise.\n\n"
            "Agradecemos a compreensão."
        ),

        "INTENCAO_INDEFINIDA": (
            "Sou um assistente virtual especializado "
            "em atendimento ao cliente.\n\n"
            "Posso auxiliar com os seguintes assuntos:\n\n"
            "• Informações sobre produtos\n"
            "• Pedidos e rastreamento\n"
            "• Entregas\n"
            "• Pagamentos e reembolsos\n"
            "• Trocas e devoluções\n"
            "• Garantias e políticas comerciais\n\n"
            "Em qual desses assuntos posso ajudar você?"
        )
    }

    return respostas.get(
        intencao,
        respostas["INTENCAO_INDEFINIDA"]
    )


# ==========================================
# CONSULTA AO CATÁLOGO SQLITE
# ==========================================

def consultar_catalogo_brinquedos(
    termo_busca,
    idade,
    apenas_em_estoque=True
):

    conexao = sqlite3.connect(BANCO)
    conexao.row_factory = sqlite3.Row

    try:

        consulta = """
            SELECT *
            FROM produtos
            WHERE nome LIKE ?
            AND idade_minima <= ?
        """

        parametros = [
            f"%{termo_busca}%",
            idade
        ]

        if apenas_em_estoque:

            consulta += " AND estoque > 0"

        cursor = conexao.execute(
            consulta,
            parametros
        )

        return [
            dict(produto)
            for produto in cursor.fetchall()
        ]

    finally:

        conexao.close()


# ==========================================
# FORMATAÇÃO DO CATÁLOGO
# ==========================================

def formatar_catalogo(produtos):

    if not produtos:

        return (
            "No momento, não encontramos produtos "
            "disponíveis que atendam aos critérios "
            "informados.\n\n"
            "Gostaria de consultar outras opções "
            "de brinquedos?"
        )

    respostas = []

    for produto in produtos:

        preco = (
            f"{produto['preco_centavos'] / 100:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

        embalagem = (
            "Sim"
            if produto["embalagem_presente"]
            else "Não"
        )

        respostas.append(
            f"Produto: {produto['nome']}\n"
            f"Preço: R$ {preco}\n"
            f"Idade mínima: {produto['idade_minima']} anos\n"
            f"Estoque: {produto['estoque']} unidades\n"
            f"Itens inclusos: {produto['itens_inclusos']}\n"
            f"Embalagem para presente: {embalagem}"
        )

    informacoes_entrega = (
        "\n\nINFORMAÇÕES SOBRE ENTREGA\n\n"

        "A disponibilidade de entrega está condicionada "
        "à cobertura logística da região informada.\n"

        "Os valores de frete e os prazos estimados são "
        "calculados diretamente pela plataforma de compra.\n"

        "Para consultar essas informações, informe seu CEP "
        "no anúncio do produto ou na etapa de finalização "
        "da compra. A previsão de entrega poderá variar "
        "conforme a região e as condições logísticas "
        "da plataforma."
    )

    return (
        "\n\n".join(respostas)
        + informacoes_entrega
    )
