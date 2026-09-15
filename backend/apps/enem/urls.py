"""
URLs do app Enem - EstudoFlow.

Rotas da integração com a API pública de questões do ENEM,
todas montadas sob o prefixo /api/enem/.
"""

from django.urls import path

from apps.enem.views import (
    enem_responder_view,
    enem_status_view,
    provas_view,
    questao_detalhe_view,
    questoes_view,
)

urlpatterns = [
    # --- Consulta às provas e questões ---
    path("provas/", provas_view, name="api-enem-provas"),
    path("provas/<int:ano>/questoes/", questoes_view, name="api-enem-questoes"),
    path("provas/<int:ano>/questoes/<int:indice>/", questao_detalhe_view, name="api-enem-questao"),
    # --- Treino (gamificação) ---
    path("status/", enem_status_view, name="api-enem-status"),
    path("responder/", enem_responder_view, name="api-enem-responder"),
]
