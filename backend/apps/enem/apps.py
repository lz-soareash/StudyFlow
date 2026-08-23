"""
Configuração do app Enem - EstudoFlow.

App responsável pela integração com a API pública de questões do ENEM
(api.enem.dev), permitindo consultar provas anteriores e suas questões.
"""

from django.apps import AppConfig


class EnemConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.enem"
    verbose_name = "Questões do ENEM"
