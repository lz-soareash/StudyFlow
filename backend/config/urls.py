"""
Configuração de URLs do projeto StudyFlow.

Este arquivo mapeia todas as URLs da aplicação, organizadas em:
- Admin: painel administrativo do Django
- Autenticação: login, registro, logout, demo e refresh de token
- API principal: dashboard, perfil, matérias, aulas, exercícios, revisões, conquistas, favoritos
- API do ENEM: provas e questões (integração com api.enem.dev)
- Frontend: servir páginas HTML do frontend via Django
"""

from django.contrib import admin
from django.urls import include, path, re_path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    demo_view,
    login_view,
    logout_view,
    me_view,
    register_view,
)
from apps.core.views import (
    aula_detalhe_view,
    aula_favoritar_view,
    aula_anotacao_view,
    aula_concluir_view,
    conquistas_view,
    dashboard_view,
    exercicio_responder_view,
    exercicios_view,
    favoritos_view,
    materia_detalhe_view,
    materias_view,
    perfil_view,
    revisoes_view,
)
from config.views import serve_frontend

urlpatterns = [
    # ========================================================================
    # PAINEL ADMINISTRATIVO
    # ========================================================================
    path("admin/", admin.site.urls),

    # ========================================================================
    # AUTENTICAÇÃO (AUTH)
    # ========================================================================
    path("api/auth/login/", login_view, name="api-login"),         # Login com e-mail e senha
    path("api/auth/register/", register_view, name="api-register"), # Registro de novo usuário
    path("api/auth/demo/", demo_view, name="api-demo"),            # Login com dados de exemplo
    path("api/auth/logout/", logout_view, name="api-logout"),      # Logout (blacklist do refresh token)
    path("api/auth/me/", me_view, name="api-me"),                  # Retorna dados do usuário logado
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),  # Atualiza access token

    # ========================================================================
    # DASHBOARD E PERFIL
    # ========================================================================
    path("api/dashboard/", dashboard_view, name="api-dashboard"),   # Dados do dashboard principal
    path("api/perfil/", perfil_view, name="api-perfil"),           # Dados e configurações do perfil

    # ========================================================================
    # MATÉRIAS
    # ========================================================================
    path("api/materias/", materias_view, name="api-materias"),                              # Lista todas as matérias
    path("api/materias/<int:materia_id>/", materia_detalhe_view, name="api-materia"),      # Detalhe de uma matéria (com aulas)

    # ========================================================================
    # AULAS
    # ========================================================================
    path("api/aulas/<int:aula_id>/", aula_detalhe_view, name="api-aula"),                  # Detalhe de uma aula
    path("api/aulas/<int:aula_id>/concluir/", aula_concluir_view, name="api-aula-concluir"), # Marca aula como concluída (+XP)
    path("api/aulas/<int:aula_id>/favoritar/", aula_favoritar_view, name="api-aula-favoritar"), # Alterna favorito na aula
    path("api/aulas/<int:aula_id>/anotacao/", aula_anotacao_view, name="api-aula-anotacao"), # Salva anotação na aula

    # ========================================================================
    # EXERCÍCIOS
    # ========================================================================
    path("api/exercicios/", exercicios_view, name="api-exercicios"),                                  # Lista exercícios (opcionalmente filtrando por aula)
    path("api/exercicios/<int:exercicio_id>/responder/", exercicio_responder_view, name="api-exercicio-responder"), # Responde um exercício

    # ========================================================================
    # REVISÕES ESPAÇADAS
    # ========================================================================
    path("api/revisoes/", revisoes_view, name="api-revisoes"),       # Lista exercícios pendentes de revisão

    # ========================================================================
    # CONQUISTAS
    # ========================================================================
    path("api/conquistas/", conquistas_view, name="api-conquistas"), # Lista todas as conquistas do usuário

    # ========================================================================
    # FAVORITOS
    # ========================================================================
    path("api/favoritos/", favoritos_view, name="api-favoritos"),    # Lista aulas favoritadas pelo usuário

    # ========================================================================
    # ENEM (integração com api.enem.dev)
    # ========================================================================
    path("api/enem/", include("apps.enem.urls")),                  # Provas e questões do ENEM

    # ========================================================================
    # CURRÍCULOS (Curriculum Engine)
    # ========================================================================
    path("api/", include("apps.curriculum.urls")),                   # Currículos, instituições e cursos

    # ========================================================================
    # FRONTEND (servir páginas HTML)
    # ========================================================================
    path("", serve_frontend, name="frontend-index"),                              # Página inicial (login.html)
    re_path(r"^(?P<path>.+)$", serve_frontend, name="frontend-files"),           # Qualquer outro arquivo do frontend
]
