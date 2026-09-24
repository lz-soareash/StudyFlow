"""
Testes do app Accounts - StudyFlow.

Cobre os endpoints de autenticação:
- Registro (validação de e-mail, senha curta, e-mail duplicado)
- Login (sucesso e credenciais inválidas)
- Usuário demo
- Logout (204)
- /auth/me/ (dados do usuário logado)
"""

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

User = get_user_model()


class TesteRegistro(TestCase):
    """Testes do endpoint de criação de conta."""

    def setUp(self):
        self.client = APIClient()

    def test_registro_sucesso_retorna_201_e_tokens(self):
        resposta = self.client.post(
            "/api/auth/register/",
            {
                "nome": "Ana Silva",
                "email": "ana@exemplo.com",
                "password": "segredo123",
                "nivel": "Ensino Médio",
            },
            format="json",
        )
        self.assertEqual(resposta.status_code, 201)
        dados = resposta.json()
        self.assertIn("access", dados)
        self.assertIn("refresh", dados)
        self.assertEqual(dados["user"]["email"], "ana@exemplo.com")
        self.assertTrue(User.objects.filter(email="ana@exemplo.com").exists())

    def test_registro_email_invalido_retorna_400(self):
        resposta = self.client.post(
            "/api/auth/register/",
            {"nome": "Ana", "email": "email-sem-arroba", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()["detail"], "Informe um e-mail válido.")

    def test_registro_email_invalido_sem_dominio_retorna_400(self):
        resposta = self.client.post(
            "/api/auth/register/",
            {"nome": "Ana", "email": "ana@", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_registro_senha_curta_retorna_400(self):
        resposta = self.client.post(
            "/api/auth/register/",
            {"nome": "Ana", "email": "ana@exemplo.com", "password": "123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_registro_sem_nome_retorna_400(self):
        resposta = self.client.post(
            "/api/auth/register/",
            {"nome": "", "email": "ana@exemplo.com", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_registro_email_duplicado_retorna_400(self):
        User.objects.create_user(email="ana@exemplo.com", password="segredo123")
        resposta = self.client.post(
            "/api/auth/register/",
            {"nome": "Outra", "email": "ana@exemplo.com", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Já existe uma conta", resposta.json()["detail"])


class TesteLogin(TestCase):
    """Testes do endpoint de login."""

    def setUp(self):
        self.client = APIClient()
        User.objects.create_user(email="ana@exemplo.com", password="segredo123")

    def test_login_sucesso(self):
        resposta = self.client.post(
            "/api/auth/login/",
            {"email": "ana@exemplo.com", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertIn("access", dados)
        self.assertIn("refresh", dados)

    def test_login_ignora_caixa_no_email(self):
        resposta = self.client.post(
            "/api/auth/login/",
            {"email": "ANA@EXEMPLO.COM", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)

    def test_login_senha_errada_retorna_401(self):
        resposta = self.client.post(
            "/api/auth/login/",
            {"email": "ana@exemplo.com", "password": "errada"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 401)

    def test_login_email_inexistente_retorna_401(self):
        resposta = self.client.post(
            "/api/auth/login/",
            {"email": "ninguem@exemplo.com", "password": "segredo123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 401)


class TesteDemoELogout(TestCase):
    """Testes do usuário demo e do logout."""

    def setUp(self):
        self.client = APIClient()

    def test_demo_retorna_tokens(self):
        resposta = self.client.post("/api/auth/demo/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertIn("access", dados)
        self.assertEqual(dados["user"]["email"], "demo@studyflow.com")

    def test_demo_idempotente_mantem_um_usuario(self):
        self.client.post("/api/auth/demo/")
        self.client.post("/api/auth/demo/")
        self.assertEqual(User.objects.filter(email="demo@studyflow.com").count(), 1)

    def test_logout_retorna_204(self):
        conta = self.client.post(
            "/api/auth/register/",
            {"nome": "Ana", "email": "ana@exemplo.com", "password": "segredo123"},
            format="json",
        ).json()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {conta['access']}")
        resposta = self.client.post("/api/auth/logout/", {"refresh": conta["refresh"]}, format="json")
        self.assertEqual(resposta.status_code, 204)

    def test_me_retorna_dados_do_usuario(self):
        conta = self.client.post(
            "/api/auth/register/",
            {"nome": "Ana Silva", "email": "ana@exemplo.com", "password": "segredo123"},
            format="json",
        ).json()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {conta['access']}")
        resposta = self.client.get("/api/auth/me/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["email"], "ana@exemplo.com")

    def test_me_sem_token_retorna_401(self):
        resposta = self.client.get("/api/auth/me/")
        self.assertEqual(resposta.status_code, 401)