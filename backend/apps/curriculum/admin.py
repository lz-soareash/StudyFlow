"""Configuração do admin para o app Curriculum - EstudoFlow."""

from django.contrib import admin

from apps.curriculum.models import (
    AcademicStage,
    Course,
    Curriculum,
    CurriculumSource,
    CurriculumSubject,
    CurriculumUnit,
    EducationLevel,
    Institution,
    LearningObjective,
    SubjectArea,
)


@admin.register(EducationLevel)
class EducationLevelAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome", "ordem")
    ordering = ("ordem",)


@admin.register(CurriculumSource)
class CurriculumSourceAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome", "tipo", "versao", "ativo")
    list_filter = ("tipo", "ativo")
    search_fields = ("nome",)


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("nome", "sigla", "tipo", "uf", "cidade")
    search_fields = ("nome", "sigla")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("nome", "instituicao", "grau", "duracao_semestres")
    list_filter = ("instituicao",)
    search_fields = ("nome",)


@admin.register(Curriculum)
class CurriculumAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome", "nivel", "fonte", "status", "eh_padrao")
    list_filter = ("nivel", "status")
    search_fields = ("codigo", "nome")


@admin.register(AcademicStage)
class AcademicStageAdmin(admin.ModelAdmin):
    list_display = ("nome", "curriculo", "tipo", "ordem")
    list_filter = ("tipo",)


@admin.register(SubjectArea)
class SubjectAreaAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nome")
    search_fields = ("nome",)


@admin.register(CurriculumSubject)
class CurriculumSubjectAdmin(admin.ModelAdmin):
    list_display = ("nome", "curriculo", "etapa", "area", "ordem")
    list_filter = ("curriculo", "area")
    search_fields = ("nome",)


@admin.register(CurriculumUnit)
class CurriculumUnitAdmin(admin.ModelAdmin):
    list_display = ("nome", "assunto", "codigo", "ordem")
    search_fields = ("nome", "codigo")


@admin.register(LearningObjective)
class LearningObjectiveAdmin(admin.ModelAdmin):
    list_display = ("codigo", "natureza", "ano")
    list_filter = ("natureza",)
    search_fields = ("codigo", "descricao")