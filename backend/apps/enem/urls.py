"""
URLs do app Enem - EstudoFlow.

Rotas da integração com a API pública de questões do ENEM,
todas montadas sob o prefixo /api/enem/.
"""

from django.urls import path

from apps.enem.views import provas_view, questao_detalhe_view, questoes_view

urlpatterns = [
    path("provas/", provas_view, name="api-enem-provas"),
    path("provas/<int:ano>/questoes/", questoes_view, name="api-enem-questoes"),
    path("provas/<int:ano>/questoes/<int:indice>/", questao_detalhe_view, name="api-enem-questao"),
]
