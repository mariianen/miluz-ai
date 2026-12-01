# ==========================================
# MILUZ - CONVERSATIONAL MEMORY
# ==========================================


def criar_memoria():

    return {

        # Contexto conversacional

        "id_conversa": None,
        "intencao": None,
        "idade": None,
        "tipo_brinquedo": None,
        "aguardando": None,

        # Contexto do cliente

        "id_cliente": None,
        "nome_cliente": None,

        # Contexto do pedido

        "id_pedido": None,
        "numero_pedido": None,
        "canal_venda": None,

        # Controle do ambiente

        "modo_demonstrativo": True
    }


# ==========================================
# ATUALIZAÇÃO DA MEMÓRIA
# ==========================================

def atualizar_memoria(memoria, chave, valor):

    memoria[chave] = valor


# ==========================================
# VINCULAR CONTEXTO DO PEDIDO
# ==========================================

def vincular_pedido(memoria, id_cliente, pedido):

    if not pedido:
        return False

    memoria.update({

        "id_cliente": id_cliente,

        "nome_cliente":
            pedido.get("cliente"),

        "id_pedido":
            pedido.get("id_pedido"),

        "numero_pedido":
            pedido.get("numero_pedido"),

        "canal_venda":
            pedido.get("canal_venda")
    })

    return True


# ==========================================
# CONSULTAR CONTEXTO DO ATENDIMENTO
# ==========================================

def obter_contexto(memoria):

    return {

        "id_conversa":
            memoria.get("id_conversa"),

        "id_cliente":
            memoria.get("id_cliente"),

        "nome_cliente":
            memoria.get("nome_cliente"),

        "id_pedido":
            memoria.get("id_pedido"),

        "numero_pedido":
            memoria.get("numero_pedido"),

        "canal_venda":
            memoria.get("canal_venda"),

        "modo_demonstrativo":
            memoria.get("modo_demonstrativo", True)
    }


# ==========================================
# LIMPAR CONTEXTO CONVERSACIONAL
# ==========================================

def limpar_memoria(memoria):

    contexto = obter_contexto(memoria)

    memoria.clear()

    memoria.update(criar_memoria())

    memoria.update(contexto)


# ==========================================
# REINICIAR TODA A MEMÓRIA
# ==========================================

def reiniciar_memoria_completa(memoria):

    memoria.clear()

    memoria.update(criar_memoria())
