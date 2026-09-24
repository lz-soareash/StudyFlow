"""
Testes do app Enem - StudyFlow.

Cobre a integração com a API pública de questões do ENEM:
- Listagem de provas (com mock de listar_provas)
- Estatísticas do usuário (enem_status_view)
- Resposta a questões: XP na primeira vez, sem duplicação, validações,
  e tratamento de indisponibilidade da API externa
"""

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.enem.models import TentativaEnem

User = get_user_model()


def _questao_enem(correta="C"):
    """Monta um objeto de questão no formato retornado pela api.enem.dev."""
    return {
        "correctAlternative": correta,
        "discipline": "matematica",
        "context": "Contexto da questão.",
        "alternativesIntroduction": "",
    }


class TesteProvasView(TestCase):
    """Testes do endpoint de listagem de provas."""

    def setUp(self):
        self.usuario = User.objects.create_user(email="aluno@teste.com", password="senha123")
        self.client = APIClient()
        self.client.force_authenticate(user=self.usuario)

    @patch("apps.enem.views.listar_provas")
    def test_lista_provas(self, mock_provas):
        mock_provas.return_value = [
            {"title": "ENEM 2023", "year": 2023, "disciplines": ["matematica"], "languages": ["ingles"]}
        ]
        resposta = self.client.get("/api/enem/provas/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()[0]["year"], 2023)

    @patch("apps.enem.views.listar_provas")
    def test_api_indisponivel_retorna_502(self, mock_provas):
        from apps.enem.services import EnemApiError

        mock_provas.side_effect = EnemApiError("API fora do ar")
        resposta = self.client.get("/api/enem/provas/")
        self.assertEqual(resposta.status_code, 502)


class TesteStatusView(TestCase):
    """Testes das estatísticas do usuário no ENEM."""

    def setUp(self):
        self.usuario = User.objects.create_user(email="aluno@teste.com", password="senha123")
        self.client = APIClient()
        self.client.force_authenticate(user=self.usuario)

    def test_sem_tentativas_status_zerado(self):
        resposta = self.client.get("/api/enem/status/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertEqual(dados["total"], 0)
        self.assertEqual(dados["precisao"], 0)

    def test_com_tentativas_calcula_stats(self):
        TentativaEnem.objects.create(
            usuario=self.usuario, ano=2023, indice=1, disciplina="matematica", acertou=True, xp_ganho=10
        )
        TentativaEnem.objects.create(
            usuario=self.usuario, ano=2023, indice=2, disciplina="matematica", acertou=False
        )
        resposta = self.client.get("/api/enem/status/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertEqual(dados["total"], 2)
        self.assertEqual(dados["acertos"], 1)
        self.assertEqual(dados["erros"], 1)
        self.assertEqual(dados["precisao"], 50)


class TesteResponderView(TestCase):
    """Testes do endpoint de resposta a questão do ENEM."""

    def setUp(self):
        self.usuario = User.objects.create_user(email="aluno@teste.com", password="senha123")
        self.client = APIClient()
        self.client.force_authenticate(user=self.usuario)

    @patch("apps.enem.views.obter_questao")
    def test_acertou_primeira_vez_ganha_xp(self, mock_questao):
        mock_questao.return_value = _questao_enem("C")
        resposta = self.client.post(
            "/api/enem/responder/",
            {"ano": 2023, "indice": 136, "alternativa": "C"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertTrue(dados["acertou"])
        self.assertEqual(dados["xp_ganho"], 10)
        self.assertFalse(dados["ja_respondida"])
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.xp, 10)

    @patch("apps.enem.views.obter_questao")
    def test_nao_duplica_xp_em_respostas_repetidas(self, mock_questao):
        mock_questao.return_value = _questao_enem("C")
        dados = {"ano": 2023, "indice": 136, "alternativa": "C"}

        primeira = self.client.post("/api/enem/responder/", dados, format="json").json()
        self.assertEqual(primeira["xp_ganho"], 10)
        xp_apos = self.usuario.xp

        # Responde a mesma questão de novo (clique duplo / refresh)
        segunda = self.client.post("/api/enem/responder/", dados, format="json").json()
        self.assertTrue(segunda["ja_respondida"])
        self.assertEqual(segunda["xp_ganho"], 0)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.xp, xp_apos)
        self.assertEqual(TentativaEnem.objects.filter(usuario=self.usuario).count(), 1)

    @patch("apps.enem.views.obter_questao")
    def test_errou_nao_ganha_xp(self, mock_questao):
        mock_questao.return_value = _questao_enem("C")
        resposta = self.client.post(
            "/api/enem/responder/",
            {"ano": 2023, "indice": 136, "alternativa": "A"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertFalse(dados["acertou"])
        self.assertEqual(dados["xp_ganho"], 0)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.xp, 0)

    def test_alternativa_invalida_retorna_400(self):
        resposta = self.client.post(
            "/api/enem/responder/",
            {"ano": 2023, "indice": 136, "alternativa": "Z"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_campos_obrigatorios_retornam_400(self):
        resposta = self.client.post(
            "/api/enem/responder/",
            {"indice": 136, "alternativa": "A"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    @patch("apps.enem.views.obter_questao")
    def test_api_indisponivel_retorna_502(self, mock_questao):
        from apps.enem.services import EnemApiError

        mock_questao.side_effect = EnemApiError("API fora do ar")
        resposta = self.client.post(
            "/api/enem/responder/",
            {"ano": 2023, "indice": 136, "alternativa": "A"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 502)