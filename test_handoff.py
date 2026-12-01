import unittest
import sqlite3
import tempfile

from pathlib import Path
from unittest.mock import patch
from contextlib import closing

from handoff import (
    criar_tabela_atendimentos,
    solicitar_atendimento
)


class TestHandoff(unittest.TestCase):

    def setUp(self):

        self.pasta_temporaria = (
            tempfile.TemporaryDirectory()
        )

        self.addCleanup(
            self.pasta_temporaria.cleanup
        )

        self.banco = (
            Path(self.pasta_temporaria.name)
            / "test_handoff.db"
        )

        self.patch_banco = patch(
            "handoff.conectar_banco",
            side_effect=self.conectar_banco
        )

        self.patch_banco.start()

        self.addCleanup(
            self.patch_banco.stop
        )

        # Cria estrutura fictícia de pedidos

        with closing(self.conectar_banco()) as conexao:

            with conexao:

                conexao.execute("""
                    CREATE TABLE pedidos (
                        id_pedido INTEGER PRIMARY KEY,
                        id_cliente INTEGER NOT NULL
                    )
                """)

                conexao.execute("""
                    INSERT INTO pedidos (
                        id_pedido,
                        id_cliente
                    )
                    VALUES (1, 1)
                """)

        criar_tabela_atendimentos()

    def conectar_banco(self):

        conexao = sqlite3.connect(
            self.banco
        )

        conexao.row_factory = sqlite3.Row

        conexao.execute(
            "PRAGMA foreign_keys = ON"
        )

        return conexao

    # ==========================================
    # TESTE 01 - CRIAÇÃO DE ATENDIMENTO
    # ==========================================

    def test_criar_atendimento_normal(self):

        atendimento = solicitar_atendimento(
            1,
            1,
            "Gostaria de falar com um atendente"
        )

        self.assertEqual(
            atendimento["prioridade"],
            "NORMAL"
        )

        self.assertTrue(
            atendimento["novo_atendimento"]
        )

    # ==========================================
    # TESTE 02 - ELEVAÇÃO PARA ALTA
    # ==========================================

    def test_elevar_prioridade_para_alta(self):

        solicitar_atendimento(
            1, 1, "Preciso de ajuda"
        )

        atendimento = solicitar_atendimento(
            1, 1, "O produto apresentou defeito"
        )

        self.assertEqual(
            atendimento["prioridade"],
            "ALTA"
        )

        self.assertTrue(
            atendimento["prioridade_elevada"]
        )

        self.assertFalse(
            atendimento["novo_atendimento"]
        )

    # ==========================================
    # TESTE 03 - ELEVAÇÃO PARA URGENTE
    # ==========================================

    def test_elevar_prioridade_para_urgente(self):

        solicitar_atendimento(
            1, 1, "Produto com defeito"
        )

        atendimento = solicitar_atendimento(
            1, 1, "O produto causou um incêndio"
        )

        self.assertEqual(
            atendimento["prioridade"],
            "URGENTE"
        )

        self.assertTrue(
            atendimento["prioridade_elevada"]
        )

        self.assertEqual(
            atendimento["motivo"],
            "O produto causou um incêndio"
        )

    # ==========================================
    # TESTE 04 - IMPEDIR REDUÇÃO DE PRIORIDADE
    # ==========================================

    def test_nao_reduzir_prioridade(self):

        solicitar_atendimento(
            1, 1, "O produto causou um incêndio"
        )

        atendimento = solicitar_atendimento(
            1, 1, "Gostaria de falar com um atendente"
        )

        self.assertEqual(
            atendimento["prioridade"],
            "URGENTE"
        )

        self.assertFalse(
            atendimento["prioridade_elevada"]
        )

    # ==========================================
    # TESTE 05 - PREVENÇÃO DE DUPLICIDADE
    # ==========================================

    def test_nao_duplicar_atendimento(self):

        solicitar_atendimento(
            1, 1, "Preciso de ajuda"
        )

        atendimento = solicitar_atendimento(
            1, 1, "Preciso de ajuda"
        )

        self.assertFalse(
            atendimento["novo_atendimento"]
        )

        with closing(self.conectar_banco()) as conexao:

            total = conexao.execute("""
                SELECT COUNT(*)
                FROM atendimentos
            """).fetchone()[0]

        self.assertEqual(total, 1)

    # ==========================================
    # TESTE 06 - PRESERVAÇÃO DO PROTOCOLO
    # ==========================================

    def test_preservar_protocolo(self):

        inicial = solicitar_atendimento(
            1, 1, "Preciso de ajuda"
        )

        atualizado = solicitar_atendimento(
            1, 1, "O produto causou um incêndio"
        )

        self.assertEqual(
            inicial["protocolo"],
            atualizado["protocolo"]
        )

        self.assertEqual(
            inicial["id_atendimento"],
            atualizado["id_atendimento"]
        )

        self.assertEqual(
            atualizado["prioridade"],
            "URGENTE"
        )

        self.assertEqual(
            inicial["data_abertura"],
            atualizado["data_abertura"]
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)