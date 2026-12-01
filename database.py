import sqlite3

from pathlib import Path
from datetime import date, timedelta
from contextlib import closing


BANCO = Path(__file__).with_name("miluz.db")


# ==========================================
# CONEXÃO COM O BANCO DE DADOS
# ==========================================

def conectar_banco():

    conexao = sqlite3.connect(BANCO)

    conexao.row_factory = sqlite3.Row

    conexao.execute("PRAGMA foreign_keys = ON")

    return conexao


# ==========================================
# CRIAÇÃO DAS TABELAS
# ==========================================

def criar_banco():

    with closing(conectar_banco()) as conexao:

        with conexao:

            cursor = conexao.cursor()

            # TABELA DE PRODUTOS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS produtos (
                    id_produto INTEGER PRIMARY KEY,
                    nome TEXT NOT NULL UNIQUE,
                    idade_minima INTEGER NOT NULL
                        CHECK (idade_minima >= 0),
                    preco_centavos INTEGER NOT NULL
                        CHECK (preco_centavos > 0),
                    estoque INTEGER NOT NULL
                        CHECK (estoque >= 0),
                    itens_inclusos TEXT NOT NULL,
                    embalagem_presente INTEGER NOT NULL
                        CHECK (embalagem_presente IN (0, 1))
                )
            """)

            # TABELA DE CLIENTES

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    id_cliente INTEGER PRIMARY KEY,
                    nome TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE
                )
            """)

            # TABELA DE PEDIDOS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pedidos (
                    id_pedido INTEGER PRIMARY KEY,
                    numero_pedido TEXT NOT NULL UNIQUE,
                    id_cliente INTEGER NOT NULL,
                    canal_venda TEXT NOT NULL,
                    data_compra TEXT NOT NULL,
                    status_pedido TEXT NOT NULL
                        CHECK (
                            status_pedido IN (
                                'CONFIRMADO',
                                'EM_PREPARACAO',
                                'EM_TRANSPORTE',
                                'ENTREGUE',
                                'CANCELADO'
                            )
                        ),
                    FOREIGN KEY (id_cliente)
                        REFERENCES clientes(id_cliente)
                )
            """)

            # TABELA DE ITENS DO PEDIDO

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS itens_pedido (
                    id_item INTEGER PRIMARY KEY,
                    id_pedido INTEGER NOT NULL,
                    id_produto INTEGER NOT NULL,
                    quantidade INTEGER NOT NULL
                        CHECK (quantidade > 0),
                    preco_unitario_centavos INTEGER NOT NULL
                        CHECK (preco_unitario_centavos > 0),
                    UNIQUE (id_pedido, id_produto),
                    FOREIGN KEY (id_pedido)
                        REFERENCES pedidos(id_pedido),
                    FOREIGN KEY (id_produto)
                        REFERENCES produtos(id_produto)
                )
            """)

            # TABELA DE PAGAMENTOS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS pagamentos (
                    id_pagamento INTEGER PRIMARY KEY,
                    id_pedido INTEGER NOT NULL UNIQUE,
                    forma_pagamento TEXT NOT NULL,
                    valor_centavos INTEGER NOT NULL
                        CHECK (valor_centavos > 0),
                    status_pagamento TEXT NOT NULL
                        CHECK (
                            status_pagamento IN (
                                'PENDENTE',
                                'APROVADO',
                                'RECUSADO',
                                'REEMBOLSO_SOLICITADO',
                                'REEMBOLSADO'
                            )
                        ),
                    FOREIGN KEY (id_pedido)
                        REFERENCES pedidos(id_pedido)
                )
            """)

            # TABELA DE ENTREGAS

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS entregas (
                    id_entrega INTEGER PRIMARY KEY,
                    id_pedido INTEGER NOT NULL UNIQUE,
                    codigo_rastreio TEXT UNIQUE,
                    transportadora TEXT NOT NULL,
                    previsao_entrega TEXT,
                    data_entrega TEXT,
                    status_logistico TEXT NOT NULL
                        CHECK (
                            status_logistico IN (
                                'AGUARDANDO_COLETA',
                                'EM_TRANSPORTE',
                                'ATRASADO',
                                'ENTREGUE',
                                'CANCELADO'
                            )
                        ),
                    CHECK (
                        status_logistico != 'ENTREGUE'
                        OR data_entrega IS NOT NULL
                    ),
                    FOREIGN KEY (id_pedido)
                        REFERENCES pedidos(id_pedido)
                )
            """)

            # ==========================================
            # CATÁLOGO DE PRODUTOS
            # ==========================================

            produtos = [

                (
                    1, "Carrinho elétrico", 3,
                    89990, 8,
                    "Carregador e bateria", 0
                ),

                (
                    2, "Patinete", 5,
                    19990, 15,
                    "Kit de montagem", 1
                ),

                (
                    3, "Boneca", 3,
                    7990, 20,
                    "Acessórios", 1
                ),

                (
                    4, "Kart elétrico", 6,
                    129990, 4,
                    "Bateria e carregador", 0
                ),

                (
                    5, "Blocos de montar", 4,
                    5990, 30,
                    "100 peças", 1
                )
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO produtos
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, produtos)

            # ==========================================
            # CLIENTES FICTÍCIOS
            # ==========================================

            clientes = [

                (
                    1,
                    "Cliente Demo 01",
                    "cliente01@example.com"
                ),

                (
                    2,
                    "Cliente Demo 02",
                    "cliente02@example.com"
                ),

                (
                    3,
                    "Cliente Demo 03",
                    "cliente03@example.com"
                )
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO clientes
                VALUES (?, ?, ?)
            """, clientes)

            # ==========================================
            # DATAS DEMONSTRATIVAS
            # ==========================================

            hoje = date.today()

            def data_relativa(dias):
                return (
                    hoje + timedelta(days=dias)
                ).isoformat()

            # ==========================================
            # PEDIDOS FICTÍCIOS
            # ==========================================

            pedidos = [

                (
                    1,
                    "MG20260001",
                    1,
                    "Marketplace Demo",
                    data_relativa(-5),
                    "EM_TRANSPORTE"
                ),

                (
                    2,
                    "MG20260002",
                    2,
                    "Marketplace Demo",
                    data_relativa(-10),
                    "ENTREGUE"
                ),

                (
                    3,
                    "MG20260003",
                    3,
                    "Marketplace Demo",
                    data_relativa(-15),
                    "EM_TRANSPORTE"
                )
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO pedidos
                VALUES (?, ?, ?, ?, ?, ?)
            """, pedidos)

            # ==========================================
            # ITENS DOS PEDIDOS
            # ==========================================

            itens_pedido = [

                (1, 1, 1, 1, 89990),

                (2, 2, 2, 1, 19990),

                (3, 3, 4, 1, 129990)
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO itens_pedido
                VALUES (?, ?, ?, ?, ?)
            """, itens_pedido)

            # ==========================================
            # PAGAMENTOS
            # ==========================================

            pagamentos = [

                (
                    1, 1,
                    "PIX",
                    89990,
                    "APROVADO"
                ),

                (
                    2, 2,
                    "CARTAO",
                    19990,
                    "REEMBOLSO_SOLICITADO"
                ),

                (
                    3, 3,
                    "PIX",
                    129990,
                    "APROVADO"
                )
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO pagamentos
                VALUES (?, ?, ?, ?, ?)
            """, pagamentos)

            # ==========================================
            # ENTREGAS
            # ==========================================

            entregas = [

                (
                    1, 1,
                    "DEMO-BR-0001",
                    "Transportadora Demo",
                    data_relativa(3),
                    None,
                    "EM_TRANSPORTE"
                ),

                (
                    2, 2,
                    "DEMO-BR-0002",
                    "Transportadora Demo",
                    data_relativa(-5),
                    data_relativa(-6),
                    "ENTREGUE"
                ),

                (
                    3, 3,
                    "DEMO-BR-0003",
                    "Transportadora Demo",
                    data_relativa(-3),
                    None,
                    "ATRASADO"
                )
            ]

            cursor.executemany("""
                INSERT OR IGNORE INTO entregas
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, entregas)

    print("Banco de dados atualizado com sucesso!")
    print("Catalogo ficticio preservado!")
    print("Clientes demonstrativos cadastrados!")
    print("Pedidos demonstrativos cadastrados!")
    print("Pagamentos e entregas cadastrados!")
    print("Order Intelligence Database: ONLINE")


# ==========================================
# INICIALIZAÇÃO DO BANCO
# ==========================================

def inicializar_banco_completo():

    criar_banco()

    from handoff import criar_tabela_atendimentos
    from evidencias import criar_tabela_evidencias
    from historico_db import criar_tabela_historico
    from sugestoes_db import criar_tabela_sugestoes
    from qualidade_db import criar_tabela_qualidade
    from conhecimento_db import inicializar_base_conhecimento
    from auth_db import inicializar_auth
    from monitoria_db import inicializar_monitoria

    criar_tabela_atendimentos()
    criar_tabela_evidencias()
    criar_tabela_historico()
    criar_tabela_sugestoes()
    criar_tabela_qualidade()
    inicializar_base_conhecimento()
    inicializar_auth()
    inicializar_monitoria()

    print("=" * 45)
    print("MILUZ - DATABASE INITIALIZATION")
    print("=" * 45)
    print("Todos os modulos inicializados!")
    print("Banco de dados completo: ONLINE")


if __name__ == "__main__":

    inicializar_banco_completo()
