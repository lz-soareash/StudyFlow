from django.contrib import admin

from apps.accounts.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "get_full_name", "nivel", "xp", "is_active")
    search_fields = ("email", "first_name", "last_name")
