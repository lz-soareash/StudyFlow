"""
Configuração do admin para o app Accounts - EstudoFlow.

Registra o modelo User no painel administrativo do Django
com campos personalizados de exibição e busca.
"""

from django.contrib import admin

from apps.accounts.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    Configuração de exibição do modelo User no Django Admin.

    Campos exibidos na lista: e-mail, nome completo, nível, XP e status
    Campos de busca: e-mail, primeiro nome e sobrenome
    """
    list_display = ("email", "get_full_name", "nivel", "xp", "is_active")
    search_fields = ("email", "first_name", "last_name")
