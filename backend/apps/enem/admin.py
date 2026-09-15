"""
Configuração do admin para o app Enem - EstudoFlow.

Registra as tentativas de questões do ENEM no painel administrativo,
com filtros por usuário, ano e disciplina.
"""

from django.contrib import admin

from apps.enem.models import TentativaEnem


@admin.register(TentativaEnem)
class TentativaEnemAdmin(admin.ModelAdmin):
    """Configuração de exibição das tentativas do ENEM no admin."""
    list_display = ("usuario", "ano", "indice", "disciplina", "alternativa", "acertou", "xp_ganho", "data")
    list_filter = ("acertou", "ano", "disciplina")
    search_fields = ("usuario__email",)