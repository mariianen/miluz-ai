# ==========================================
# MILUZ - AUTENTICAÇÃO E CONTROLE DE ACESSO
# ==========================================

import hashlib
import hmac
import secrets
import time
import re
from getpass import getpass

from database import conectar_banco


PERFIS = (
    "CLIENTE",
    "ATENDENTE",
    "SUPERVISOR",
    "ADMINISTRADOR"
)

ITERACOES_HASH = 600000

DURACAO_SESSAO = 8 * 60 * 60


# ==========================================
# INICIALIZAR BANCO DE AUTENTICAÇÃO
# ==========================================

def inicializar_auth():

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.executescript("""

            CREATE TABLE IF NOT EXISTS usuarios (

                id_usuario INTEGER
                    PRIMARY KEY AUTOINCREMENT,

                nome TEXT NOT NULL,

                email TEXT NOT NULL
                    COLLATE NOCASE UNIQUE,

                senha_hash TEXT NOT NULL,

                perfil TEXT NOT NULL
                    CHECK (
                        perfil IN (
                            'CLIENTE',
                            'ATENDENTE',
                            'SUPERVISOR',
                            'ADMINISTRADOR'
                        )
                    ),

                ativo INTEGER NOT NULL DEFAULT 1
                    CHECK (ativo IN (0, 1)),

                data_criacao TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP

            );

            CREATE TABLE IF NOT EXISTS sessoes_auth (

                token_hash TEXT PRIMARY KEY,

                id_usuario INTEGER NOT NULL,

                data_criacao INTEGER NOT NULL,

                expira_em INTEGER NOT NULL,

                FOREIGN KEY (id_usuario)

                    REFERENCES usuarios(id_usuario)

                    ON DELETE CASCADE

            );

            CREATE INDEX IF NOT EXISTS
                idx_sessoes_usuario

            ON sessoes_auth(id_usuario);

            CREATE INDEX IF NOT EXISTS
                idx_sessoes_expiracao

            ON sessoes_auth(expira_em);

        """)

        conexao.commit()

    finally:

        conexao.close()


# ==========================================
# PROTEÇÃO DE SENHAS
# ==========================================

def gerar_hash_senha(senha):

    salt = secrets.token_bytes(32)

    resultado = hashlib.pbkdf2_hmac(

        "sha256",

        senha.encode("utf-8"),

        salt,

        ITERACOES_HASH

    )

    return (

        f"pbkdf2_sha256$"
        f"{ITERACOES_HASH}$"
        f"{salt.hex()}$"
        f"{resultado.hex()}"

    )


def verificar_senha(senha, senha_hash):

    try:

        algoritmo, iteracoes, salt, hash_original = (
            senha_hash.split("$")
        )

        if algoritmo != "pbkdf2_sha256":
            return False

        calculado = hashlib.pbkdf2_hmac(

            "sha256",

            senha.encode("utf-8"),

            bytes.fromhex(salt),

            int(iteracoes)

        )

        return hmac.compare_digest(

            calculado.hex(),

            hash_original

        )

    except (ValueError, TypeError):

        return False


# ==========================================
# CADASTRAR USUÁRIO
# ==========================================

def criar_usuario(nome, email, senha, perfil):

    nome = nome.strip()

    email = email.strip().lower()

    perfil = perfil.strip().upper()

    if not nome or len(nome) > 150:

        raise ValueError("Nome inválido.")

    if (
        len(email) > 254 or
        not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        )
    ):

        raise ValueError("E-mail inválido.")

    if len(senha) < 12 or len(senha) > 128:

        raise ValueError(
            "A senha deve possuir entre "
            "12 e 128 caracteres."
        )

    if perfil not in PERFIS:

        raise ValueError("Perfil inválido.")

    senha_hash = gerar_hash_senha(senha)

    conexao = conectar_banco()

    try:

        conexao.execute("BEGIN IMMEDIATE")

        existente = conexao.execute("""

            SELECT id_usuario

            FROM usuarios

            WHERE email = ?

        """, (email,)).fetchone()

        if existente:

            raise ValueError(
                "E-mail já cadastrado."
            )

        cursor = conexao.execute("""

            INSERT INTO usuarios (

                nome,

                email,

                senha_hash,

                perfil

            )

            VALUES (?, ?, ?, ?)

        """, (

            nome,

            email,

            senha_hash,

            perfil

        ))

        id_usuario = cursor.lastrowid

        conexao.commit()

        return {

            "id_usuario": id_usuario,

            "nome": nome,

            "email": email,

            "perfil": perfil

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()


# ==========================================
# AUTENTICAR USUÁRIO
# ==========================================

def autenticar_usuario(email, senha):

    email = email.strip().lower()

    if not senha or len(senha) > 128:

        return None

    conexao = conectar_banco()

    try:

        usuario = conexao.execute("""

            SELECT *

            FROM usuarios

            WHERE email = ?

        """, (email,)).fetchone()

        if not usuario:

            hashlib.pbkdf2_hmac(

                "sha256",

                senha.encode("utf-8"),

                bytes(32),

                ITERACOES_HASH

            )

            return None

        senha_valida = verificar_senha(

            senha,

            usuario["senha_hash"]

        )

        if not senha_valida or not usuario["ativo"]:

            return None

        return {

            "id_usuario": usuario["id_usuario"],

            "nome": usuario["nome"],

            "email": usuario["email"],

            "perfil": usuario["perfil"]

        }

    finally:

        conexao.close()


# ==========================================
# PROTEGER TOKEN DE SESSÃO
# ==========================================

def gerar_hash_token(token):

    return hashlib.sha256(

        token.encode("utf-8")

    ).hexdigest()


# ==========================================
# CRIAR SESSÃO AUTENTICADA
# ==========================================

def criar_sessao(id_usuario):

    token = secrets.token_urlsafe(48)

    token_hash = gerar_hash_token(token)

    agora = int(time.time())

    expira_em = agora + DURACAO_SESSAO

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("BEGIN IMMEDIATE")

        usuario = conexao.execute("""

            SELECT id_usuario

            FROM usuarios

            WHERE id_usuario = ?

                AND ativo = 1

        """, (id_usuario,)).fetchone()

        if not usuario:

            raise ValueError(
                "Usuário indisponível."
            )

        conexao.execute("""

            DELETE FROM sessoes_auth

            WHERE expira_em <= ?

        """, (agora,))

        conexao.execute("""

            INSERT INTO sessoes_auth (

                token_hash,

                id_usuario,

                data_criacao,

                expira_em

            )

            VALUES (?, ?, ?, ?)

        """, (

            token_hash,

            id_usuario,

            agora,

            expira_em

        ))

        conexao.commit()

        return token

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()


# ==========================================
# CONSULTAR SESSÃO AUTENTICADA
# ==========================================

def consultar_sessao(token):

    if not token or len(token) > 256:

        return None

    token_hash = gerar_hash_token(token)

    agora = int(time.time())

    conexao = conectar_banco()

    try:

        usuario = conexao.execute("""

            SELECT

                u.id_usuario,

                u.nome,

                u.email,

                u.perfil,

                s.expira_em

            FROM sessoes_auth AS s

            INNER JOIN usuarios AS u

                ON u.id_usuario = s.id_usuario

            WHERE s.token_hash = ?

                AND s.expira_em > ?

                AND u.ativo = 1

        """, (

            token_hash,

            agora

        )).fetchone()

        return dict(usuario) if usuario else None

    finally:

        conexao.close()


# ==========================================
# ENCERRAR SESSÃO
# ==========================================

def encerrar_sessao(token):

    if not token or len(token) > 256:

        return

    token_hash = gerar_hash_token(token)

    conexao = conectar_banco()

    try:

        conexao.execute("""

            DELETE FROM sessoes_auth

            WHERE token_hash = ?

        """, (token_hash,))

        conexao.commit()

    finally:

        conexao.close()


# ==========================================
# LISTAR USUÁRIOS
# ==========================================

def listar_usuarios():

    conexao = conectar_banco()

    try:

        registros = conexao.execute("""

            SELECT

                id_usuario,

                nome,

                email,

                perfil,

                ativo,

                data_criacao

            FROM usuarios

            ORDER BY id_usuario

        """).fetchall()

        return [

            dict(registro)

            for registro in registros

        ]

    finally:

        conexao.close()

# ==========================================
# ALTERAR SENHA DO USUÁRIO
# ==========================================

def alterar_senha(
    id_usuario,
    senha_atual,
    nova_senha
):

    if not senha_atual or len(senha_atual) > 128:

        raise ValueError("Senha atual inválida.")

    if not 12 <= len(nova_senha) <= 128:

        raise ValueError(
            "A nova senha deve possuir entre "
            "12 e 128 caracteres."
        )

    if senha_atual == nova_senha:

        raise ValueError(
            "A nova senha deve ser diferente da atual."
        )

    conexao = conectar_banco()

    try:

        conexao.execute("PRAGMA foreign_keys = ON")

        conexao.execute("BEGIN IMMEDIATE")

        usuario = conexao.execute("""

            SELECT

                id_usuario,

                senha_hash,

                ativo

            FROM usuarios

            WHERE id_usuario = ?

        """, (id_usuario,)).fetchone()

        if not usuario or not usuario["ativo"]:

            raise ValueError(
                "Usuário indisponível."
            )

        if not verificar_senha(

            senha_atual,

            usuario["senha_hash"]

        ):

            raise ValueError(
                "A senha atual está incorreta."
            )

        novo_hash = gerar_hash_senha(nova_senha)

        conexao.execute("""

            UPDATE usuarios

            SET senha_hash = ?

            WHERE id_usuario = ?

        """, (

            novo_hash,

            id_usuario

        ))

        # Invalidar todas as sessões anteriores.

        conexao.execute("""

            DELETE FROM sessoes_auth

            WHERE id_usuario = ?

        """, (id_usuario,))

        conexao.commit()

        return {

            "status": "sucesso",

            "mensagem":
                "Senha alterada com sucesso. "
                "Realize o login novamente.",

            "sessoes_encerradas": True

        }

    except Exception:

        conexao.rollback()

        raise

    finally:

        conexao.close()

# ==========================================
# CADASTRO DO ADMINISTRADOR INICIAL
# ==========================================

def cadastrar_administrador_inicial():

    usuarios = listar_usuarios()

    if any(

        usuario["perfil"] == "ADMINISTRADOR"
        and usuario["ativo"]

        for usuario in usuarios

    ):

        print(
            "Já existe um administrador ativo."
        )

        return

    print("\n====================================")
    print("MILUZ - CADASTRO DO ADMINISTRADOR")
    print("====================================\n")

    nome = input("Nome: ").strip()

    email = input("E-mail: ").strip()

    print(
        "\nA senha deve possuir pelo menos "
        "12 caracteres."
    )

    print(
        "A senha ficara oculta "
        "durante a digitacao.\n"
    )

    while True:

        senha = getpass("Senha: ")

        if len(senha) < 12:

            print(
                "\nSenha muito curta. "
                "Digite pelo menos 12 caracteres.\n"
            )

            continue

        if len(senha) > 128:

            print(
                "\nSenha muito extensa.\n"
            )

            continue

        confirmacao = getpass(
            "Confirme a senha: "
        )

        if senha != confirmacao:

            print(
                "\nAs senhas não coincidem. "
                "Tente novamente.\n"
            )

            continue

        break

    try:

        usuario = criar_usuario(

            nome,

            email,

            senha,

            "ADMINISTRADOR"

        )

        print("\n====================================")

        print(
            "Administrador cadastrado com sucesso!"
        )

        print(
            f"Nome: {usuario['nome']}"
        )

        print(
            f"E-mail: {usuario['email']}"
        )

        print(
            f"Perfil: {usuario['perfil']}"
        )

        print("====================================")

    except ValueError as erro:

        print(f"\nErro: {erro}")


# ==========================================
# INICIALIZAÇÃO MANUAL
# ==========================================

if __name__ == "__main__":

    try:

        inicializar_auth()

        print(
            "Banco de autenticação da Miluz "
            "inicializado com sucesso!"
        )

        cadastrar_administrador_inicial()

    except KeyboardInterrupt:

        print("\nCadastro cancelado pelo usuário.")
