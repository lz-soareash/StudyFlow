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


@admin.register(Materia)
class MateriaAdmin(admin.ModelAdmin):
    list_display = ("nome", "ordem", "ativa")
    ordering = ("ordem",)


@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ("titulo", "materia", "ordem", "xp_recompensa", "ativa")
    list_filter = ("materia",)


@admin.register(Exercicio)
class ExercicioAdmin(admin.ModelAdmin):
    list_display = ("id", "pergunta", "materia", "dificuldade", "xp_recompensa")
    list_filter = ("materia",)


class AlternativaInline(admin.TabularInline):
    model = Alternativa


@admin.register(Conquista)
class ConquistaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome", "xp_recompensa", "ordem")


admin.site.register(AulaConcluida)
admin.site.register(Tentativa)
admin.site.register(Favorito)
admin.site.register(Anotacao)
admin.site.register(Revisao)
admin.site.register(ConquistaUsuario)
admin.site.register(Historico)
