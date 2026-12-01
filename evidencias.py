import sqlite3
import secrets

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

from database import conectar_banco


# ==========================================
# MILUZ - EVIDENCE MANAGEMENT
# ==========================================

PASTA_EVIDENCIAS = (
    Path(__file__).parent / "uploads"
)

FORMATOS_PERMITIDOS = {

    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".mp4": "video/mp4",
    ".webm": "video/webm"
}

LIMITE_IMAGEM = 10 * 1024 * 1024

LIMITE_VIDEO = 50 * 1024 * 1024

MAXIMO_ARQUIVOS = 5


# ==========================================
# CRIAÇÃO DA TABELA DE EVIDÊNCIAS
# ==========================================

def criar_tabela_evidencias():

    with closing(conectar_banco()) as conexao:

        with conexao:

            conexao.execute("""
                CREATE TABLE IF NOT EXISTS evidencias (

                    id_evidencia INTEGER PRIMARY KEY,

                    id_pedido INTEGER NOT NULL,

                    nome_original TEXT NOT NULL,

                    nome_armazenado TEXT NOT NULL UNIQUE,

                    tipo_arquivo TEXT NOT NULL,

                    tamanho_bytes INTEGER NOT NULL
                        CHECK (tamanho_bytes > 0),

                    data_envio TEXT NOT NULL,

                    status_evidencia TEXT NOT NULL
                        DEFAULT 'AGUARDANDO_ANALISE'
                        CHECK (
                            status_evidencia IN (
                                'AGUARDANDO_ANALISE',
                                'EM_ANALISE',
                                'ANALISADA'
                            )
                        ),

                    FOREIGN KEY (id_pedido)
                        REFERENCES pedidos(id_pedido)
                )
            """)

    PASTA_EVIDENCIAS.mkdir(
        parents=True,
        exist_ok=True
    )


# ==========================================
# VALIDAÇÃO DOS ARQUIVOS
# ==========================================

def validar_arquivo(nome, tipo, conteudo):

    extensao = Path(nome).suffix.lower()

    if extensao not in FORMATOS_PERMITIDOS:

        raise ValueError(
            "Formato de arquivo não permitido."
        )

    tipo_esperado = FORMATOS_PERMITIDOS[extensao]

    if tipo != tipo_esperado:

        raise ValueError(
            "O tipo do arquivo não corresponde "
            "ao formato informado."
        )

    tamanho = len(conteudo)

    if tamanho == 0:

        raise ValueError(
            "O arquivo está vazio."
        )

    limite = (
        LIMITE_IMAGEM
        if tipo.startswith("image/")
        else LIMITE_VIDEO
    )

    if tamanho > limite:

        raise ValueError(
            "O arquivo excede o tamanho permitido."
        )

    # Verificação básica da assinatura do arquivo

    assinaturas_validas = {

        ".jpg": conteudo.startswith(
            b"\xff\xd8\xff"
        ),

        ".jpeg": conteudo.startswith(
            b"\xff\xd8\xff"
        ),

        ".png": conteudo.startswith(
            b"\x89PNG\r\n\x1a\n"
        ),

        ".webp": (
            conteudo.startswith(b"RIFF")
            and conteudo[8:12] == b"WEBP"
        ),

        ".mp4": (
            conteudo[4:8] == b"ftyp"
        ),

        ".webm": conteudo.startswith(
            b"\x1a\x45\xdf\xa3"
        )
    }

    if not assinaturas_validas.get(extensao):

        raise ValueError(
            "O conteúdo do arquivo não corresponde "
            "ao formato permitido."
        )

    return extensao


# ==========================================
# ARMAZENAMENTO DAS EVIDÊNCIAS
# ==========================================

def salvar_evidencia(
    id_pedido,
    id_cliente,
    nome,
    tipo,
    conteudo
):

    extensao = validar_arquivo(
        nome,
        tipo,
        conteudo
    )

    nome_seguro = (
        secrets.token_hex(24) + extensao
    )

    nome_original = Path(
        nome.replace("\\", "/")
    ).name[:255]

    caminho = PASTA_EVIDENCIAS / nome_seguro

    data_envio = datetime.now(
        timezone.utc
    ).isoformat()

    arquivo_criado = False

    try:

        with closing(conectar_banco()) as conexao:

            with conexao:

                pedido = conexao.execute("""
                    SELECT id_pedido
                    FROM pedidos
                    WHERE id_pedido = ?
                      AND id_cliente = ?
                """, (
                    id_pedido,
                    id_cliente
                )).fetchone()

                if not pedido:

                    raise ValueError(
                        "Pedido indisponível para "
                        "esta sessão."
                    )

                with caminho.open("xb") as arquivo:

                    arquivo_criado = True

                    arquivo.write(conteudo)

                cursor = conexao.execute("""
                    INSERT INTO evidencias (

                        id_pedido,
                        nome_original,
                        nome_armazenado,
                        tipo_arquivo,
                        tamanho_bytes,
                        data_envio,
                        status_evidencia

                    )

                    VALUES (?, ?, ?, ?, ?, ?, ?)

                """, (

                    id_pedido,
                    nome_original,
                    nome_seguro,
                    tipo,
                    len(conteudo),
                    data_envio,
                    "AGUARDANDO_ANALISE"

                ))

                id_evidencia = cursor.lastrowid

    except Exception:

        if arquivo_criado:

            caminho.unlink(missing_ok=True)

        raise

    return {

        "id_evidencia": id_evidencia,

        "id_pedido": id_pedido,

        "nome_arquivo": nome_original,

        "tipo_arquivo": tipo,

        "tamanho_bytes": len(conteudo),

        "data_envio": data_envio,

        "status": "AGUARDANDO_ANALISE"
    }


# ==========================================
# CONSULTA DE EVIDÊNCIAS DO PEDIDO
# ==========================================

def consultar_evidencias(id_pedido, id_cliente):

    with closing(conectar_banco()) as conexao:

        registros = conexao.execute("""

            SELECT

                e.id_evidencia,
                e.id_pedido,
                e.nome_original,
                e.tipo_arquivo,
                e.tamanho_bytes,
                e.data_envio,
                e.status_evidencia

            FROM evidencias AS e

            INNER JOIN pedidos AS p

                ON e.id_pedido = p.id_pedido

            WHERE e.id_pedido = ?
              AND p.id_cliente = ?

            ORDER BY e.id_evidencia DESC

        """, (
            id_pedido,
            id_cliente
        )).fetchall()

        return [
            dict(registro)
            for registro in registros
        ]


# ==========================================
# INICIALIZAÇÃO DO MÓDULO
# ==========================================

if __name__ == "__main__":

    criar_tabela_evidencias()

    print("Tabela de evidências criada com sucesso!")
    print("Diretório de armazenamento preparado!")
    print("Evidence Management: ONLINE")
