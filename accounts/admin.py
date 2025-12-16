from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Dados Academicos", {'fields': ('instituicao', 'telefone', 'perfil')}),
    )
    list_display = ("username", "email", "first_name", "last_name", "perfil")
    list_filter = ('perfil',)
    