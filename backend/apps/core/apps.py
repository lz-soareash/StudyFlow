"""
Configuração do app Core - EstudoFlow.

Define as configurações de carregamento do aplicativo principal
que contém matérias, aulas, exercícios, conquistas e gamificação.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuração do app Core (principal).

    - default_auto_field: usa BigAutoField como chave primária padrão
    - name: caminho completo do app no projeto
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
