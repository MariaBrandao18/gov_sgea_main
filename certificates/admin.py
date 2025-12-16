from django.contrib import admin
from .models import Certificate

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('id', 'registration', 'issued_at')
    search_fields = ('registration__user__username', 'registration__event__title')
