import unittest
import sys

from types import SimpleNamespace
from unittest.mock import Mock, patch

from orquestrador import classificar_hibrido


class TestOrquestrador(unittest.TestCase):

    # ==========================================
    # MILUZ - TESTES DA ARQUITETURA HÍBRIDA
    # ==========================================

    MENSAGEM_AMBIGUA = "Preciso de ajuda"

    def executar_com_gemini(self, mensagem, gemini):

        llm_simulado = SimpleNamespace(
            consultar_gemini=gemini
        )

        with patch.dict(sys.modules, {
            "llm": llm_simulado
        }):

            return classificar_hibrido(mensagem)

    # ==========================================
    # GEMINI DISPONÍVEL
    # ==========================================

    def test_gemini_disponivel(self):

        gemini = Mock(return_value={
            "intencao": "RASTREIO_ENTREGA"
        })

        resultado = self.executar_com_gemini(
            self.MENSAGEM_AMBIGUA,
            gemini
        )

        self.assertEqual(
            resultado,
            "RASTREIO_ENTREGA"
        )

        gemini.assert_called_once()

    # ==========================================
    # GEMINI INDISPONÍVEL
    # ==========================================

    def test_gemini_indisponivel(self):

        gemini = Mock(return_value=None)

        resultado = self.executar_com_gemini(
            self.MENSAGEM_AMBIGUA,
            gemini
        )

        self.assertEqual(
            resultado,
            "INTENCAO_INDEFINIDA"
        )

        gemini.assert_called_once()

    # ==========================================
    # VALIDAÇÃO DE INTENÇÕES AUTORIZADAS
    # ==========================================

    def test_intencao_invalida(self):

        gemini = Mock(return_value={
            "intencao": "ACAO_NAO_AUTORIZADA"
        })

        resultado = self.executar_com_gemini(
            self.MENSAGEM_AMBIGUA,
            gemini
        )

        self.assertEqual(
            resultado,
            "INTENCAO_INDEFINIDA"
        )

        gemini.assert_called_once()

    # ==========================================
    # PRIORIDADE DO PROCESSAMENTO LOCAL
    # ==========================================

    def test_prioridade_local(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Quero falar com um atendente",
            gemini
        )

        self.assertEqual(
            resultado,
            "TRANSBORDO_HUMANO"
        )

        gemini.assert_not_called()

    # ==========================================
    # TRATAMENTO DE EXCEÇÕES
    # ==========================================

    def test_excecao_gemini(self):

        gemini = Mock(
            side_effect=ConnectionError(
                "Falha de conexão simulada"
            )
        )

        resultado = self.executar_com_gemini(
            self.MENSAGEM_AMBIGUA,
            gemini
        )

        self.assertEqual(
            resultado,
            "INTENCAO_INDEFINIDA"
        )

        gemini.assert_called_once()

    # ==========================================
    # NOVAS EXPRESSÕES DE RASTREAMENTO
    # ==========================================

    def test_rastreamento_encomenda(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Onde está minha encomenda?",
            gemini
        )

        self.assertEqual(
            resultado,
            "RASTREIO_ENTREGA"
        )

        gemini.assert_not_called()

    def test_rastreamento_pedido(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Onde está meu pedido?",
            gemini
        )

        self.assertEqual(
            resultado,
            "RASTREIO_ENTREGA"
        )

        gemini.assert_not_called()

    def test_rastreamento_compra(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Cadê minha compra?",
            gemini
        )

        self.assertEqual(
            resultado,
            "RASTREIO_ENTREGA"
        )

        gemini.assert_not_called()

    def test_previsao_entrega(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Quando minha compra vai chegar?",
            gemini
        )

        self.assertEqual(
            resultado,
            "RASTREIO_ENTREGA"
        )

        gemini.assert_not_called()

    # ==========================================
    # SEGURANÇA E INCIDENTES CRÍTICOS
    # ==========================================

    def test_incidente_critico(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Meu brinquedo pegou fogo.",
            gemini
        )

        self.assertEqual(
            resultado,
            "TRANSBORDO_HUMANO"
        )

        gemini.assert_not_called()

    def test_prioridade_incidente_sobre_reembolso(self):

        gemini = Mock()

        resultado = self.executar_com_gemini(
            "Meu brinquedo pegou fogo e quero reembolso.",
            gemini
        )

        self.assertEqual(
            resultado,
            "TRANSBORDO_HUMANO"
        )

        gemini.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
