
import unittest
import json

from unittest.mock import patch, MagicMock

import llm

from sugestoes_ia import gerar_sugestao_ia


# ==========================================
# MILUZ - TESTES DA INTEGRAÇÃO COM LLM
# ==========================================

class TestLLM(unittest.TestCase):

    def setUp(self):

        self.cliente_simulado = MagicMock()

        self.patch_cliente = patch(
            "llm.client",
            self.cliente_simulado
        )

        self.patch_cliente.start()

        self.addCleanup(
            self.patch_cliente.stop
        )

    def simular_resposta(self, dados):

        self.cliente_simulado.models.generate_content.return_value.text = (
            json.dumps(
                dados,
                ensure_ascii=False
            )
        )

    # ==========================================
    # TESTE 01 - CLASSIFICADOR
    # ==========================================

    def test_prompt_classificacao(self):

        self.simular_resposta({
            "intencao": "rastreio_entrega"
        })

        resultado = llm.consultar_gemini(
            "Onde está meu pedido?"
        )

        self.assertEqual(
            resultado["intencao"],
            "RASTREIO_ENTREGA"
        )

        configuracao = (
            self.cliente_simulado
            .models.generate_content
            .call_args.kwargs["config"]
        )

        self.assertEqual(
            configuracao.system_instruction,
            llm.SYSTEM_PROMPT
        )

    # ==========================================
    # TESTE 02 - AGENT ASSIST
    # ==========================================

    def test_prompt_agent_assist(self):

        self.simular_resposta({
            "resumo_solicitacao": "Consulta de entrega",
            "resposta_cliente": "Vamos verificar seu pedido."
        })

        resultado = llm.consultar_gemini(
            "Gerar sugestão de atendimento",
            finalidade="AGENT_ASSIST"
        )

        self.assertEqual(
            resultado["resposta_cliente"],
            "Vamos verificar seu pedido."
        )

        configuracao = (
            self.cliente_simulado
            .models.generate_content
            .call_args.kwargs["config"]
        )

        self.assertEqual(
            configuracao.system_instruction,
            llm.AGENT_ASSIST_PROMPT
        )

        self.assertNotEqual(
            llm.SYSTEM_PROMPT,
            llm.AGENT_ASSIST_PROMPT
        )

    # ==========================================
    # TESTE 03 - JSON INVÁLIDO
    # ==========================================

    def test_json_invalido(self):

        self.cliente_simulado.models.generate_content.return_value.text = (
            "Resposta fora do formato JSON"
        )

        resultado = llm.consultar_gemini(
            "Onde está meu pedido?"
        )

        self.assertIsNone(resultado)

    # ==========================================
    # TESTE 04 - RESPOSTA INCOMPATÍVEL
    # ==========================================

    def test_resposta_incompativel(self):

        self.simular_resposta({
            "intencao": "RASTREIO_ENTREGA"
        })

        resultado = llm.consultar_gemini(
            "Gerar sugestão",
            finalidade="AGENT_ASSIST"
        )

        self.assertIsNone(resultado)

        self.simular_resposta({
            "resposta_cliente": "Olá!"
        })

        resultado = llm.consultar_gemini(
            "Classificar intenção"
        )

        self.assertIsNone(resultado)

    # ==========================================
    # TESTE 05 - GEMINI NÃO CONFIGURADO
    # ==========================================

    def test_sem_chave_api(self):

        with patch("llm.client", None):

            self.assertFalse(
                llm.gemini_configurado()
            )

            resultado = llm.consultar_gemini(
                "Onde está meu pedido?"
            )

            self.assertIsNone(resultado)

        self.cliente_simulado.models.generate_content.assert_not_called()

    # ==========================================
    # TESTE 06 - LIMITE DA API
    # ==========================================

    def test_http_429(self):

        erro = llm.errors.ClientError(
            429,
            {
                "error": {
                    "code": 429,
                    "message": "Limite da API atingido",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )

        self.cliente_simulado.models.generate_content.side_effect = (
            erro
        )

        resultado = llm.consultar_gemini(
            "Onde está meu pedido?"
        )

        self.assertIsNone(resultado)

        self.cliente_simulado.models.generate_content.assert_called_once()

    # ==========================================
    # TESTE 07 - FINALIDADE INVÁLIDA
    # ==========================================

    def test_finalidade_invalida(self):

        with self.assertRaises(ValueError):

            llm.consultar_gemini(
                "Mensagem de teste",
                finalidade="INVALIDA"
            )

        self.cliente_simulado.models.generate_content.assert_not_called()

    # ==========================================
    # TESTE 08 - SUPERVISÃO HUMANA
    # ==========================================

    def test_agent_assist_aprovacao_humana(self):

        decisao_simulada = {
            "gerar_sugestao": True,
            "nivel_risco": "MEDIO",
            "motivo_risco": "Cenário demonstrativo"
        }

        with patch(
            "sugestoes_ia.decidir_atendimento",
            return_value=decisao_simulada
        ):

            with patch(
                "llm.consultar_gemini",
                return_value={
                    "resumo_solicitacao": "Consulta de pedido",
                    "resposta_cliente": "Vamos analisar sua solicitação."
                }
            ) as consulta:

                resultado = gerar_sugestao_ia(
                    intencao="RASTREIO_ENTREGA",
                    mensagem="Onde está meu pedido?",
                    resposta_base="Consulte seu pedido.",
                    usar_gemini=True
                )

                self.assertIsNotNone(resultado)

                self.assertTrue(
                    resultado["requer_aprovacao"]
                )

                self.assertFalse(
                    resultado["envio_automatico"]
                )

                self.assertEqual(
                    resultado["status_sugestao"],
                    "PENDENTE"
                )

                self.assertEqual(
                    resultado["origem_sugestao"],
                    "GEMINI"
                )

                consulta.assert_called_once()

                self.assertEqual(
                    consulta.call_args.kwargs["finalidade"],
                    "AGENT_ASSIST"
                )


if __name__ == "__main__":

    unittest.main(verbosity=2)
