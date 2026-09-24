"""Configuração do app Curriculum - StudyFlow."""

from django.apps import AppConfig


class CurriculumConfig(AppConfig):
    """Configuração do Curriculum Engine (estrutura curricular)."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.curriculum"
    verbose_name = "Curriculum Engine"