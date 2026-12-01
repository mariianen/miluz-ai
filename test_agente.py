import unittest
import json

from agente import classificar_intencao
from memoria import criar_memoria, limpar_memoria
from resposta import criar_resposta, converter_json
from tools import consultar_catalogo_brinquedos
from tools import formatar_catalogo


class TestMiluz(unittest.TestCase):

    def test_presente(self):
        self.assertEqual(
            classificar_intencao("Quero um presente"),
            "CONSULTA_BRINQUEDO_PRESENTE"
        )

    def test_rastreamento(self):
        self.assertEqual(
            classificar_intencao("Meu pedido está atrasado"),
            "RASTREIO_ENTREGA"
        )

    def test_devolucao(self):
        self.assertEqual(
            classificar_intencao("Meu brinquedo veio quebrado"),
            "TROCA_DEVOLUCAO"
        )

    def test_reembolso(self):
        self.assertEqual(
            classificar_intencao("Quero meu reembolso"),
            "PAGAMENTO_REEMBOLSO"
        )

    def test_politica(self):
        self.assertEqual(
            classificar_intencao("Qual é a garantia?"),
            "DUVIDA_POLITICA"
        )

    def test_transbordo(self):
        self.assertEqual(
            classificar_intencao("Quero falar com um atendente"),
            "TRANSBORDO_HUMANO"
        )

    def test_intencao_indefinida(self):
        self.assertEqual(
            classificar_intencao("Bom dia"),
            "INTENCAO_INDEFINIDA"
        )

    def test_prioridade_humana(self):
        self.assertEqual(
            classificar_intencao(
                "Quero reembolso e falar com um atendente"
            ),
            "TRANSBORDO_HUMANO"
        )

    def test_memoria(self):
        memoria = criar_memoria()
        memoria["idade"] = 5

        self.assertEqual(memoria["idade"], 5)

        limpar_memoria(memoria)

        self.assertIsNone(memoria["idade"])

    def test_catalogo(self):
        produtos = consultar_catalogo_brinquedos(
            "carrinho elétrico", 5
        )

        self.assertTrue(len(produtos) > 0)

    def test_restricao_idade(self):
        produtos = consultar_catalogo_brinquedos(
            "kart", 4
        )

        self.assertEqual(produtos, [])

    def test_produto_inexistente(self):
        produtos = consultar_catalogo_brinquedos(
            "bicicleta", 8
        )

        self.assertEqual(produtos, [])

    def test_regra_cep(self):
        produtos = consultar_catalogo_brinquedos(
            "carrinho elétrico", 5
        )

        resposta = formatar_catalogo(produtos)

        self.assertIn("CEP", resposta)

    def test_contrato_json(self):
        resposta = criar_resposta(
            intencao="TRANSBORDO_HUMANO",
            resposta_cliente="Caso precisa de análise.",
            status_acao="pendente",
            requer_transbordo=True
        )

        resultado = json.loads(
            converter_json(resposta)
        )

        self.assertTrue(
            resultado["requer_transbordo"]
        )

        self.assertEqual(
            resultado["status_acao"],
            "pendente"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
