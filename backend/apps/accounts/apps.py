"""
Configuração do app Accounts - EstudoFlow.

Define as configurações de carregamento do aplicativo de contas
que gerencia usuários e autenticação.
"""

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """
    Configuração do app de Contas (Accounts).

    - default_auto_field: usa BigAutoField como chave primária padrão
    - name: caminho completo do app no projeto
    """
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
