"""
Testes do app Core - StudyFlow.

Cobre:
- Sistema de níveis e XP (xp_para_nivel, nivel, nivel_info)
- Cálculo de streak e XP do dia
- Precisão nos exercícios
- Progresso por matéria (com e sem lote)
- Revisão espaçada (registrar_revisao, questoes_para_revisao)
- Idempotência de conquistas (não dá XP duplicado)
- Views da API: dashboard, perfil, matérias, aulas, exercícios, favoritos,
  anotações, revisões, conquistas (com foco em XP não duplicado e valores corretos)
"""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import (
    Aula,
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Exercicio,
    Alternativa,
    Favorito,
    Materia,
    Revisao,
    Tentativa,
)
from apps.core.services import (
    calcular_precisao,
    calcular_streak,
    nivel,
    nivel_info,
    processar_ganho_xp,
    progresso_materia,
    questoes_para_revisao,
    registrar_revisao,
    verificar_conquistas,
    xp_para_nivel,
    xp_hoje,
)

User = get_user_model()


def _criar_usuario(email="aluno@teste.com", **kwargs):
    """Cria um usuário de teste com senha padrão."""
    return User.objects.create_user(email=email, password="senha123", **kwargs)


class TesteSistemaNiveis(TestCase):
    """Testes da lógica de níveis e XP."""

    def test_xp_para_nivel(self):
        self.assertEqual(xp_para_nivel(1), 0)
        self.assertEqual(xp_para_nivel(2), 100)
        self.assertEqual(xp_para_nivel(3), 300)

    def test_nivel(self):
        self.assertEqual(nivel(0), 1)
        self.assertEqual(nivel(100), 2)
        self.assertEqual(nivel(99), 1)
        self.assertEqual(nivel(1000), 5)

    def test_nivel_info(self):
        info = nivel_info(0)
        self.assertEqual(info["nivel"], 1)
        self.assertEqual(info["titulo"], "Iniciante")
        self.assertEqual(info["xp_faltando"], 100)


class TesteStreakEXpDoDia(TestCase):
    """Testes de streak e XP acumulado no dia."""

    def setUp(self):
        self.usuario = _criar_usuario()

    def test_sem_atividade_streak_zero(self):
        self.assertEqual(calcular_streak([]), 0)

    def test_streak_conta_dias_consecutivos(self):
        from apps.core.models import Historico

        Historico.objects.create(usuario=self.usuario, tipo="AULA", xp=10)
        Historico.objects.create(usuario=self.usuario, tipo="AULA", xp=10)
        historico = list(Historico.objects.filter(usuario=self.usuario).order_by("data"))
        self.assertEqual(calcular_streak(historico), 1)

        # Atividade ontem mantém o streak vivo
        # (update() é necessário: auto_now_add substitui qualquer data informada)
        Historico.objects.create(usuario=self.usuario, tipo="AULA", xp=10)
        Historico.objects.filter(usuario=self.usuario).update(
            data=timezone.now() - timedelta(days=1)
        )
        historico = list(Historico.objects.filter(usuario=self.usuario).order_by("data"))
        self.assertEqual(calcular_streak(historico), 1)

    def test_xp_hoje(self):
        from apps.core.models import Historico

        Historico.objects.create(usuario=self.usuario, tipo="QUESTAO", xp=10)
        Historico.objects.create(usuario=self.usuario, tipo="QUESTAO", xp=10)
        Historico.objects.create(usuario=self.usuario, tipo="QUESTAO", xp=50)
        # move as 3 criações para dias atrás, deixando hoje vazio
        Historico.objects.filter(usuario=self.usuario).update(
            data=timezone.now() - timedelta(days=2)
        )
        historico = list(Historico.objects.filter(usuario=self.usuario).order_by("data"))
        self.assertEqual(xp_hoje(historico), 0)

        # Registra atividade hoje (via queryset direto com data atual)
        Historico.objects.create(usuario=self.usuario, tipo="QUESTAO", xp=7)
        Historico.objects.create(usuario=self.usuario, tipo="QUESTAO", xp=13)
        historico = list(Historico.objects.filter(usuario=self.usuario).order_by("data"))
        self.assertEqual(xp_hoje(historico), 20)


class TestePrecisao(TestCase):
    """Testes do cálculo de precisão nos exercícios."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.materia = Materia.objects.create(nome="Matemática", nivel="Ensino Médio")
        self.aula = Aula.objects.create(materia=self.materia, titulo="Aula 1", ordem=1)
        self.exercicio = Exercicio.objects.create(materia=self.materia, aula=self.aula, pergunta="P?")
        Alternativa.objects.create(exercicio=self.exercicio, texto="A", correta=True)
        Alternativa.objects.create(exercicio=self.exercicio, texto="B")

    def test_sem_tentativas_precisao_zero(self):
        self.assertEqual(calcular_precisao([])["precisao"], 0)

    def test_precisao_retorna_dict_e_percentual(self):
        Tentativa.objects.create(usuario=self.usuario, exercicio=self.exercicio, acertou=True, xp_ganho=10)
        Tentativa.objects.create(usuario=self.usuario, exercicio=self.exercicio, acertou=False)
        res = calcular_precisao(self.usuario.tentativas.all())
        self.assertEqual(res["total"], 2)
        self.assertEqual(res["precisao"], 50)
        # Garante que o dict tem a chave correta usada pelas views
        self.assertIsInstance(res["precisao"], int)


class TesteProgressoMateria(TestCase):
    """Testes do progresso por matéria (incluindo lote)."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.materia = Materia.objects.create(nome="Português", nivel="Ensino Médio")
        self.aula1 = Aula.objects.create(materia=self.materia, titulo="Aula 1", ordem=1)
        self.aula2 = Aula.objects.create(materia=self.materia, titulo="Aula 2", ordem=2)

    def test_progresso_zero_inicialmente(self):
        self.assertEqual(progresso_materia(self.usuario, self.materia), 0)

    def test_progresso_com_lote(self):
        # Simula o valor pré-computado usado pelas views (evita N+1)
        AulaConcluida.objects.create(usuario=self.usuario, aula=self.aula1)
        feitas = AulaConcluida.objects.filter(
            usuario=self.usuario, aula__materia=self.materia
        ).count()
        self.assertEqual(progresso_materia(self.usuario, self.materia, feitas=feitas), 50)

    def test_progresso_sem_matérias_zero(self):
        materia_vazia = Materia.objects.create(nome="Vazia")
        self.assertEqual(progresso_materia(self.usuario, materia_vazia), 0)


class TesteRevisaoEspacada(TestCase):
    """Testes do algoritmo de repetição espaçada."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.materia = Materia.objects.create(nome="Biologia", nivel="Ensino Médio")
        self.exercicio = Exercicio.objects.create(materia=self.materia, pergunta="P?")

    def test_erro_agenda_amanha(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=False)
        revisao = Revisao.objects.get(usuario=self.usuario, exercicio=self.exercicio)
        self.assertEqual(revisao.proxima_revisao, timezone.localdate() + timedelta(days=1))
        self.assertEqual(revisao.erros, 1)
        self.assertEqual(revisao.acertos_seguidos, 0)

    def test_primeiro_acerto_agenda_1_dia(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=True)
        revisao = Revisao.objects.get(usuario=self.usuario, exercicio=self.exercicio)
        self.assertEqual(revisao.proxima_revisao, timezone.localdate() + timedelta(days=1))
        self.assertEqual(revisao.acertos_seguidos, 1)

    def test_segundo_acerto_agenda_3_dias(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=True)
        registrar_revisao(self.usuario, self.exercicio, acertou=True)
        revisao = Revisao.objects.get(usuario=self.usuario, exercicio=self.exercicio)
        self.assertEqual(revisao.proxima_revisao, timezone.localdate() + timedelta(days=3))
        self.assertEqual(revisao.acertos_seguidos, 2)

    def test_terceiro_acerto_remove_da_revisao(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=True)
        resultado = registrar_revisao(self.usuario, self.exercicio, acertou=True)
        resultado = registrar_revisao(self.usuario, self.exercicio, acertou=True)
        self.assertIsNone(resultado)
        self.assertFalse(Revisao.objects.filter(usuario=self.usuario, exercicio=self.exercicio).exists())

    def test_erro_reseta_acertos_seguidos(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=True)
        registrar_revisao(self.usuario, self.exercicio, acertou=False)
        revisao = Revisao.objects.get(usuario=self.usuario, exercicio=self.exercicio)
        self.assertEqual(revisao.acertos_seguidos, 0)
        self.assertEqual(revisao.erros, 1)

    def test_questoes_para_revisao_filtra_por_data(self):
        registrar_revisao(self.usuario, self.exercicio, acertou=False)  # Amanhã: ainda não pendente
        self.assertEqual(questoes_para_revisao(self.usuario), [])

        # Força a revisão para hoje manualmente
        Revisao.objects.filter(usuario=self.usuario).update(proxima_revisao=timezone.localdate())
        self.assertEqual(questoes_para_revisao(self.usuario), [self.exercicio])


class TesteConquistasIdempotentes(TestCase):
    """Garante que conquistas não concedem XP duplicado."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.materia = Materia.objects.create(nome="História", nivel="Ensino Médio")
        self.aula = Aula.objects.create(materia=self.materia, titulo="Aula 1", ordem=1)
        self.conquista = Conquista.objects.create(
            codigo="PRIMEIRA_AULA", nome="Primeiro Passo", xp_recompensa=50
        )

    def test_verificar_conquistas_idempotente(self):
        AulaConcluida.objects.create(usuario=self.usuario, aula=self.aula)

        desbloqueadas = verificar_conquistas(self.usuario)
        self.assertEqual(len(desbloqueadas), 1)
        xp_apos_primeira = self.usuario.xp

        # Segunda chamada não deve duplicar o XP nem criar nova conquista
        desbloqueadas = verificar_conquistas(self.usuario)
        self.assertEqual(desbloqueadas, [])
        self.assertEqual(self.usuario.xp, xp_apos_primeira)
        self.assertEqual(
            ConquistaUsuario.objects.filter(usuario=self.usuario).count(), 1
        )

    def test_processar_ganho_xp_nao_duplica_xp_de_conquista(self):
        AulaConcluida.objects.create(usuario=self.usuario, aula=self.aula)
        xp_inicial = self.usuario.xp

        processar_ganho_xp(self.usuario, 10, "QUESTAO", "Acertou uma questão")
        xp_depois = self.usuario.xp

        # 10 da questão + 50 da conquista + possível bônus de nível
        self.assertGreaterEqual(xp_depois - xp_inicial, 60)

        # Repete o processamento (outra questão): conquista NÃO é desbloqueada de novo
        processar_ganho_xp(self.usuario, 10, "QUESTAO", "Acertou outra questão")
        self.assertEqual(self.usuario.xp - xp_depois, 10)


class TesteViewsAutenticacaoCore(TestCase):
    """Testes das views principais com usuário autenticado."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.client = APIClient()
        self.client.force_authenticate(user=self.usuario)
        self.materia = Materia.objects.create(nome="Física", nivel="Ensino Médio")
        self.aula1 = Aula.objects.create(materia=self.materia, titulo="Aula 1", ordem=1)
        self.aula2 = Aula.objects.create(materia=self.materia, titulo="Aula 2", ordem=2)
        self.exercicio = Exercicio.objects.create(
            materia=self.materia, aula=self.aula1, pergunta="Quanto é 2+2?", xp_recompensa=10
        )
        self.alt_certa = Alternativa.objects.create(exercicio=self.exercicio, texto="4", correta=True, ordem=0)
        self.alt_errada = Alternativa.objects.create(exercicio=self.exercicio, texto="3", correta=False, ordem=1)

    def test_dashboard_retorna_precisao_como_numero(self):
        # Regressão: antes enviava dict (renderizava "[object Object]%")
        resposta = self.client.get("/api/dashboard/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertIsInstance(dados["usuario"]["precisao"], (int, float))

    def test_perfil_retorna_precisao_como_numero(self):
        resposta = self.client.get("/api/perfil/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertIsInstance(dados["usuario"]["precisao"], (int, float))

    def test_materias_filtram_por_nivel(self):
        Materia.objects.create(nome="Fundamental 5º ano", nivel="Ensino Fundamental")
        resposta = self.client.get("/api/materias/")
        self.assertEqual(resposta.status_code, 200)
        nomes = [m["nome"] for m in resposta.json()]
        self.assertNotIn("Fundamental 5º ano", nomes)

    def test_materia_detalhe_tem_aulas_com_status(self):
        resposta = self.client.get(f"/api/materias/{self.materia.id}/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertEqual(len(dados["aulas"]), 2)
        # Aula 2 está bloqueada (aula 1 ainda não foi concluída)
        aulas = {a["id"]: a for a in dados["aulas"]}
        self.assertTrue(aulas[self.aula1.id]["atual"])
        self.assertTrue(aulas[self.aula2.id]["bloqueada"])

    def test_aula_bloqueada_retorna_403(self):
        resposta = self.client.get(f"/api/aulas/{self.aula2.id}/")
        self.assertEqual(resposta.status_code, 403)

    def test_aula_detalhe_ok_quando_liberada(self):
        resposta = self.client.get(f"/api/aulas/{self.aula1.id}/")
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertEqual(dados["titulo"], "Aula 1")

    def test_concluir_aula_da_xp_uma_vez_so(self):
        resposta1 = self.client.post(f"/api/aulas/{self.aula1.id}/concluir/")
        self.assertEqual(resposta1.status_code, 200)
        self.assertFalse(resposta1.json()["ja_concluida"])
        self.assertEqual(resposta1.json()["xp_ganho"], self.aula1.xp_recompensa)
        xp_apos = self.usuario.xp

        # Clique duplo / refresh não dá XP de novo
        resposta2 = self.client.post(f"/api/aulas/{self.aula1.id}/concluir/")
        self.assertEqual(resposta2.status_code, 200)
        self.assertTrue(resposta2.json()["ja_concluida"])
        self.assertEqual(resposta2.json()["xp_ganho"], 0)
        self.assertEqual(self.usuario.xp, xp_apos)
        self.assertEqual(AulaConcluida.objects.filter(usuario=self.usuario).count(), 1)

        # Aula 2 agora está liberada
        resposta3 = self.client.get(f"/api/aulas/{self.aula2.id}/")
        self.assertEqual(resposta3.status_code, 200)

    def test_concluir_aula_duplicada_nao_duplica_xp(self):
        self.client.post(f"/api/aulas/{self.aula1.id}/concluir/")
        xp_apos_primeira = self.usuario.xp
        # tenta concluir novamente (simula corrida/refresh)
        self.client.post(f"/api/aulas/{self.aula1.id}/concluir/")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.xp, xp_apos_primeira)

    def test_exercicios_lista_com_respondido_antes(self):
        Tentativa.objects.create(usuario=self.usuario, exercicio=self.exercicio, acertou=True)
        resposta = self.client.get("/api/exercicios/")
        self.assertEqual(resposta.status_code, 200)
        itens = resposta.json()
        self.assertEqual(len(itens), 1)
        self.assertTrue(itens[0]["respondido_antes"])
        # A lista não expõe qual alternativa é correta
        self.assertNotIn("correta", itens[0]["alternativas"][0])

    def test_exercicios_filtra_por_aula(self):
        resposta = self.client.get(f"/api/exercicios/?aula={self.aula2.id}")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), [])

    def test_responder_exercicio_correto_da_xp(self):
        resposta = self.client.post(
            f"/api/exercicios/{self.exercicio.id}/responder/",
            {"alternativa_index": 0},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertTrue(dados["acertou"])
        self.assertEqual(dados["xp_ganho"], 10)
        self.assertEqual(dados["alternativa_correta_index"], 0)
        self.assertEqual(Tentativa.objects.filter(usuario=self.usuario).count(), 1)
        # Acerto agenda revisão espaçada (1 dia)
        self.assertTrue(Revisao.objects.filter(usuario=self.usuario, exercicio=self.exercicio).exists())

    def test_responder_exercicio_errado_nao_da_xp_e_agenda_revisao(self):
        resposta = self.client.post(
            f"/api/exercicios/{self.exercicio.id}/responder/",
            {"alternativa_index": 1},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200)
        dados = resposta.json()
        self.assertFalse(dados["acertou"])
        self.assertEqual(dados["xp_ganho"], 0)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.xp, 0)
        revisao = Revisao.objects.get(usuario=self.usuario, exercicio=self.exercicio)
        self.assertEqual(revisao.proxima_revisao, timezone.localdate() + timedelta(days=1))

    def test_responder_exercicio_alternativa_invalida(self):
        resposta = self.client.post(
            f"/api/exercicios/{self.exercicio.id}/responder/",
            {"alternativa_index": 99},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_responder_exercicio_sem_alternativa(self):
        resposta = self.client.post(f"/api/exercicios/{self.exercicio.id}/responder/", {}, format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_favoritar_toggle(self):
        resposta1 = self.client.post(f"/api/aulas/{self.aula1.id}/favoritar/")
        self.assertTrue(resposta1.json()["favoritada"])
        resposta2 = self.client.post(f"/api/aulas/{self.aula1.id}/favoritar/")
        self.assertFalse(resposta2.json()["favoritada"])

    def test_anotacao_update_nao_duplica(self):
        self.client.post(
            f"/api/aulas/{self.aula1.id}/anotacao/", {"texto": "Primeira"}, format="json"
        )
        self.client.post(
            f"/api/aulas/{self.aula1.id}/anotacao/", {"texto": "Atualizada"}, format="json"
        )
        from apps.core.models import Anotacao

        anotacoes = Anotacao.objects.filter(usuario=self.usuario, aula=self.aula1)
        self.assertEqual(anotacoes.count(), 1)
        self.assertEqual(anotacoes.first().texto, "Atualizada")

    def test_conquistas_lista_inclui_status(self):
        resposta = self.client.get("/api/conquistas/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), [])

    def test_revisoes_sem_pendencia_lista_vazia(self):
        resposta = self.client.get("/api/revisoes/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), [])

    def test_revisoes_com_pendencia_hoje(self):
        Revisao.objects.create(
            usuario=self.usuario,
            exercicio=self.exercicio,
            proxima_revisao=timezone.localdate(),
            erros=1,
        )
        resposta = self.client.get("/api/revisoes/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.json()), 1)

    def test_favoritos_lista_aulas_favoritadas(self):
        Favorito.objects.create(usuario=self.usuario, aula=self.aula1)
        resposta = self.client.get("/api/favoritos/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.json()), 1)
        self.assertEqual(resposta.json()[0]["id"], self.aula1.id)

    def test_perfil_put_atualiza_meta(self):
        resposta = self.client.put("/api/perfil/", {"meta_diaria_xp": 100}, format="json")
        self.assertEqual(resposta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.meta_diaria_xp, 100)

    def test_perfil_put_meta_invalida_nao_altera(self):
        self.client.put("/api/perfil/", {"meta_diaria_xp": -5}, format="json")
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.meta_diaria_xp, 50)

    def test_endpoints_exigem_autenticacao(self):
        anonimo = APIClient()
        for url in ["/api/dashboard/", "/api/materias/", "/api/perfil/", "/api/revisoes/"]:
            self.assertEqual(anonimo.get(url).status_code, 401, url)


class TesteDemoProgressao(TestCase):
    """Verifica a progressão do usuário demo (fluxo gamificado)."""

    def setUp(self):
        self.usuario = _criar_usuario()
        self.materia = Materia.objects.create(nome="Matemática", nivel="Ensino Médio")
        self.aula = Aula.objects.create(materia=self.materia, titulo="Aula 1", ordem=1)
        self.exercicio = Exercicio.objects.create(materia=self.materia, aula=self.aula, pergunta="P?")
        Alternativa.objects.create(exercicio=self.exercicio, texto="Certo", correta=True)
        Conquista.objects.create(codigo="PRIMEIRA_AULA", nome="Primeiro Passo", xp_recompensa=25)
        self.client = APIClient()
        self.client.force_authenticate(user=self.usuario)

    def test_fluxo_completo_concluir_e_acertar(self):
        # Conclui a aula
        self.client.post(f"/api/aulas/{self.aula.id}/concluir/")
        # Resolve a questão
        self.client.post(
            f"/api/exercicios/{self.exercicio.id}/responder/",
            {"alternativa_index": 0},
            format="json",
        )
        # História registra as ações e conquista foi desbloqueada
        from apps.core.models import Historico

        self.assertTrue(Historico.objects.filter(usuario=self.usuario).exists())
        self.assertTrue(ConquistaUsuario.objects.filter(usuario=self.usuario).exists())
        self.assertTrue(self.usuario.xp > 0)