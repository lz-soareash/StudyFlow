from django.contrib import admin
from django.urls import path, re_path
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
    path("admin/", admin.site.urls),
    path("api/auth/login/", login_view, name="api-login"),
    path("api/auth/register/", register_view, name="api-register"),
    path("api/auth/demo/", demo_view, name="api-demo"),
    path("api/auth/logout/", logout_view, name="api-logout"),
    path("api/auth/me/", me_view, name="api-me"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("api/dashboard/", dashboard_view, name="api-dashboard"),
    path("api/perfil/", perfil_view, name="api-perfil"),
    path("api/materias/", materias_view, name="api-materias"),
    path("api/materias/<int:materia_id>/", materia_detalhe_view, name="api-materia"),
    path("api/aulas/<int:aula_id>/", aula_detalhe_view, name="api-aula"),
    path("api/aulas/<int:aula_id>/concluir/", aula_concluir_view, name="api-aula-concluir"),
    path("api/aulas/<int:aula_id>/favoritar/", aula_favoritar_view, name="api-aula-favoritar"),
    path("api/aulas/<int:aula_id>/anotacao/", aula_anotacao_view, name="api-aula-anotacao"),
    path("api/exercicios/", exercicios_view, name="api-exercicios"),
    path("api/exercicios/<int:exercicio_id>/responder/", exercicio_responder_view, name="api-exercicio-responder"),
    path("api/revisoes/", revisoes_view, name="api-revisoes"),
    path("api/conquistas/", conquistas_view, name="api-conquistas"),
    path("api/favoritos/", favoritos_view, name="api-favoritos"),
    path("", serve_frontend, name="frontend-index"),
    re_path(r"^(?P<path>.+)$", serve_frontend, name="frontend-files"),
]
