import unicodedata
import re


# ==========================================
# MILUZ - NORMALIZAÇÃO DE TEXTO
# ==========================================

def normalizar_texto(mensagem):

    mensagem = str(mensagem or "").lower().strip()

    mensagem = unicodedata.normalize(
        "NFD",
        mensagem
    )

    mensagem = "".join(
        caractere
        for caractere in mensagem
        if unicodedata.category(caractere) != "Mn"
    )

    mensagem = re.sub(
        r"[^\w\s]",
        " ",
        mensagem
    )

    return " ".join(mensagem.split())


# ==========================================
# RECONHECIMENTO DE PALAVRAS-CHAVE
# ==========================================

def contem_palavras(mensagem, palavras):

    return any(
        re.search(
            r"\b" + re.escape(
                normalizar_texto(palavra)
            ) + r"\b",
            mensagem
        )
        for palavra in palavras
    )


# ==========================================
# CLASSIFICAÇÃO DE INTENÇÕES
# ==========================================

def classificar_intencao(mensagem):

    mensagem = normalizar_texto(mensagem)

    # 1. INCIDENTES CRÍTICOS E ATENDIMENTO HUMANO

    if contem_palavras(mensagem, [

        "atendente",
        "humano",
        "fraude",
        "falar com uma pessoa",
        "atendimento humano",
        "falar com alguem",
        "falar com supervisor",
        "falar com gerente",
        "acidente",
        "pegou fogo",
        "incendio",
        "explosao",
        "explodiu",
        "choque eletrico",
        "ferimento",
        "machucou",
        "queimadura",
        "fumaca"

    ]):

        return "TRANSBORDO_HUMANO"

    # 2. PAGAMENTO E REEMBOLSO

    if contem_palavras(mensagem, [

        "pagamento",
        "pagamentos",
        "pix",
        "reembolso",
        "estorno",
        "reembolsar",
        "cartao recusado",
        "cobranca indevida",
        "dinheiro de volta",
        "devolver meu dinheiro",
        "pagamento duplicado",
        "cobrado duas vezes",
        "pagamento aprovado",
        "valor do reembolso"

    ]):

        return "PAGAMENTO_REEMBOLSO"

    # 3. TROCAS E DEVOLUÇÕES

    if contem_palavras(mensagem, [

        "troca",
        "trocas",
        "trocar",
        "devolucao",
        "devolucoes",
        "devolver",
        "defeito",
        "defeituoso",
        "quebrado",
        "quebrada",
        "danificado",
        "danificada",
        "produto errado",
        "peca faltando",
        "peca quebrada",
        "nao funciona",
        "parou de funcionar",
        "veio com problema",
        "produto incompleto",
        "produto diferente",
        "produto com avaria"

    ]):

        return "TROCA_DEVOLUCAO"

    # 4. RASTREAMENTO E ENTREGA

    if contem_palavras(mensagem, [

        "rastreio",
        "rastrear",
        "rastreamento",
        "entrega",
        "atraso",
        "atrasado",
        "atrasada",
        "nao chegou",
        "nao recebi",
        "codigo de rastreio",
        "quando chega",
        "quando vai chegar",
        "quando sera entregue",
        "transportadora",
        "onde esta meu pedido",
        "onde esta o meu pedido",
        "cade meu pedido",
        "cade minha compra",
        "onde esta minha compra",
        "onde esta minha encomenda",
        "acompanhar meu pedido",
        "acompanhar minha compra",
        "status do pedido",
        "situacao do pedido",
        "localizar meu pedido",
        "previsao de entrega",
        "prazo de entrega",
        "pedido em transporte",
        "pedido enviado",
        "pedido atrasado",
        "encomenda atrasada",
        "compra atrasada",
        "quando minha compra vai chegar",
        "quando meu pedido vai chegar",
        "como rastrear minha compra"

    ]):

        return "RASTREIO_ENTREGA"

    # 5. POLÍTICAS COMERCIAIS

    if contem_palavras(mensagem, [

        "politica",
        "politicas",
        "garantia",
        "frete",
        "cobertura logistica",
        "prazo de garantia",
        "direito de arrependimento",
        "termos de compra",
        "politica comercial"

    ]):

        return "DUVIDA_POLITICA"

    # 6. CONSULTA DE BRINQUEDOS

    if contem_palavras(mensagem, [

        "brinquedo",
        "brinquedos",
        "presente",
        "presentes",
        "estoque",
        "carrinho",
        "carrinhos",
        "carrinho eletrico",
        "patinete",
        "patinetes",
        "kart",
        "karts",
        "boneca",
        "bonecas",
        "andador",
        "andadores",
        "bicicleta",
        "bicicletas",
        "blocos de montar",
        "catalogo",
        "comprar",
        "preco",
        "quanto custa",
        "recomendacao",
        "recomendar",
        "disponibilidade",
        "tem em estoque"

    ]):

        return "CONSULTA_BRINQUEDO_PRESENTE"

    # 7. INTENÇÃO NÃO IDENTIFICADA

    return "INTENCAO_INDEFINIDA"
