"""
Configuração do admin para o app Core - EstudoFlow.

Registra todos os modelos educacionais e de gamificação no painel
administrativo do Django, com configurações de exibição personalizadas.
"""

from django.contrib import admin

from apps.core.models import (
    Alternativa,
    Anotacao,
    Aula,
    AulaConcluida,
    Conquista,
    ConquistaUsuario,
    Exercicio,
    Favorito,
    Historico,
    Materia,
    Revisao,
    Tentativa,
)


# ==============================================================================
# CONFIGURAÇÕES DE EXIBIÇÃO NO ADMIN
# ==============================================================================


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    """Configuração de exibição de Matérias no admin."""
    list_display = ("nome", "ordem", "ativa")
    ordering = ("ordem",)


@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    """Configuração de exibição de Aulas no admin, filtrável por matéria."""
    list_display = ("titulo", "materia", "ordem", "xp_recompensa", "ativa")
    list_filter = ("materia",)


@admin.register(Exercicio)
class ExercicioAdmin(admin.ModelAdmin):
    """Configuração de exibição de Exercícios no admin, filtrável por matéria."""
    list_display = ("id", "pergunta", "materia", "dificuldade", "xp_recompensa")
    list_filter = ("materia",)


class AlternativaInline(admin.TabularInline):
    """Exibe alternativas diretamente na página de edição do exercício."""
    model = Alternativa


@admin.register(Conquista)
class ConquistaAdmin(admin.ModelAdmin):
    """Configuração de exibição de Conquistas no admin."""
    list_display = ("codigo", "nome", "xp_recompensa", "ordem")


# ==============================================================================
# REGISTRO SIMPLES (sem personalização de exibição)
# ==============================================================================

admin.site.register(AulaConcluida)   # Registro de aulas concluídas
admin.site.register(Tentativa)       # Registro de tentativas de exercícios
admin.site.register(Favorito)        # Aulas favoritadas
admin.site.register(Anotacao)        # Anotações dos usuários
admin.site.register(Revisao)         # Revisões espaçadas agendadas
admin.site.register(ConquistaUsuario) # Conquistas desbloqueadas
admin.site.register(Historico)       # Histórico de atividades
