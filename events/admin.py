from django.contrib import admin
from .models import Event, Registration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'type','dt_inicio', 'dt_fim', 'local', 'capacidade', 'admin')
    search_fields = ('titulo', 'local')
    list_filter = ('type','dt_inicio', 'admin')

@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'registered_at')
    search_fields = ('user__username', 'event__titulo')
    list_filter = ('event',)
    