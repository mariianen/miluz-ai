import unittest

from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app
from auth_api import COOKIE_AUTH


class TestSeguranca(unittest.TestCase):

    # ==========================================
    # MILUZ - TESTES DE SEGURANÇA E RBAC
    # ==========================================

    def setUp(self):

        self.client = TestClient(
            app,
            follow_redirects=False
        )

    def tearDown(self):

        self.client.close()

    # ==========================================
    # SESSÕES SIMULADAS
    # ==========================================

    def criar_usuario_simulado(self, perfil):

        return {
            "id_usuario": 999,
            "nome": "Usuario de Teste",
            "email": "teste@miluz.local",
            "perfil": perfil,
            "ativo": True
        }

    def acessar_rota(
        self,
        caminho,
        perfil=None,
        metodo="GET",
        dados=None
    ):

        usuario = (
            self.criar_usuario_simulado(perfil)
            if perfil
            else None
        )

        self.client.cookies.clear()

        if perfil:

            self.client.cookies.set(
                COOKIE_AUTH,
                "sessao-simulada"
            )

        with patch(
            "api.consultar_sessao",
            return_value=usuario
        ):

            return self.client.request(
                metodo,
                caminho,
                json=dados
            )

    # ==========================================
    # RECURSOS PÚBLICOS
    # ==========================================

    def test_health_publico(self):

        resposta = self.acessar_rota("/health")

        self.assertEqual(
            resposta.status_code,
            200
        )

    def test_login_publico(self):

        resposta = self.acessar_rota(
            "/login.html"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

    # ==========================================
    # USUÁRIO NÃO AUTENTICADO
    # ==========================================

    def test_redirecionamento_login(self):

        resposta = self.acessar_rota("/")

        self.assertEqual(
            resposta.status_code,
            303
        )

        self.assertEqual(
            resposta.headers.get("location"),
            "/login.html"
        )

    def test_chat_sem_autenticacao(self):

        resposta = self.acessar_rota(
            "/chat",
            metodo="POST",
            dados={
                "mensagem": "Teste de seguranca"
            }
        )

        self.assertEqual(
            resposta.status_code,
            401
        )

    def test_metricas_sem_autenticacao(self):

        resposta = self.acessar_rota(
            "/metrics"
        )

        self.assertEqual(
            resposta.status_code,
            401
        )

    def test_openapi_sem_autenticacao(self):

        resposta = self.acessar_rota(
            "/openapi.json"
        )

        self.assertEqual(
            resposta.status_code,
            401
        )

    # ==========================================
    # RESTRIÇÕES DO CLIENTE
    # ==========================================

    def test_cliente_sem_acesso_sugestoes(self):

        resposta = self.acessar_rota(
            "/suggestions",
            perfil="CLIENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_cliente_sem_acesso_historico(self):

        resposta = self.acessar_rota(
            "/history",
            perfil="CLIENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_cliente_sem_acesso_indicadores(self):

        resposta = self.acessar_rota(
            "/quality-analytics/overview",
            perfil="CLIENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_cliente_sem_acesso_monitoria(self):

        resposta = self.acessar_rota(
            "/human-quality/metrics",
            perfil="CLIENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_cliente_sem_alteracao_handoff(self):

        resposta = self.acessar_rota(
            "/handoff/999999",
            perfil="CLIENTE",
            metodo="PATCH",
            dados={
                "novo_status": "FINALIZADO"
            }
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    # ==========================================
    # RESTRIÇÕES DO ATENDENTE
    # ==========================================

    def test_atendente_sem_acesso_qualidade(self):

        resposta = self.acessar_rota(
            "/quality/criteria",
            perfil="ATENDENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_atendente_sem_acesso_monitoria(self):

        resposta = self.acessar_rota(
            "/human-quality/metrics",
            perfil="ATENDENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_atendente_sem_acesso_indicadores(self):

        resposta = self.acessar_rota(
            "/quality-analytics/overview",
            perfil="ATENDENTE"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    # ==========================================
    # RESTRIÇÕES DO SUPERVISOR
    # ==========================================

    def test_supervisor_sem_acesso_openapi(self):

        resposta = self.acessar_rota(
            "/openapi.json",
            perfil="SUPERVISOR"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_supervisor_sem_acesso_swagger(self):

        resposta = self.acessar_rota(
            "/docs",
            perfil="SUPERVISOR"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    def test_supervisor_sem_acesso_redoc(self):

        resposta = self.acessar_rota(
            "/redoc",
            perfil="SUPERVISOR"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    # ==========================================
    # PERMISSÕES AUTORIZADAS
    # ==========================================

    def test_supervisor_acesso_criterios(self):

        resposta = self.acessar_rota(
            "/quality/criteria",
            perfil="SUPERVISOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

    def test_admin_acesso_openapi(self):

        resposta = self.acessar_rota(
            "/openapi.json",
            perfil="ADMINISTRADOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

    def test_admin_acesso_swagger(self):

        resposta = self.acessar_rota(
            "/docs",
            perfil="ADMINISTRADOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

    # ==========================================
    # PERFIL NÃO AUTORIZADO
    # ==========================================

    def test_perfil_invalido(self):

        resposta = self.acessar_rota(
            "/metrics",
            perfil="PERFIL_INVALIDO"
        )

        self.assertEqual(
            resposta.status_code,
            403
        )

    # ==========================================
    # CABEÇALHOS DE SEGURANÇA
    # ==========================================

    def test_protecao_cache(self):

        resposta = self.acessar_rota(
            "/metrics",
            perfil="ADMINISTRADOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        self.assertEqual(
            resposta.headers.get("Cache-Control"),
            "no-store"
        )

    def test_protecao_clickjacking(self):

        resposta = self.acessar_rota(
            "/metrics",
            perfil="ADMINISTRADOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        self.assertEqual(
            resposta.headers.get("X-Frame-Options"),
            "DENY"
        )

    def test_protecao_mime(self):

        resposta = self.acessar_rota(
            "/metrics",
            perfil="ADMINISTRADOR"
        )

        self.assertEqual(
            resposta.status_code,
            200
        )

        self.assertEqual(
            resposta.headers.get(
                "X-Content-Type-Options"
            ),
            "nosniff"
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
