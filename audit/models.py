from django.conf import settings
from django.db import models
import json


class UserActionLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="action_logs",
    )
    method = models.CharField("Método", max_length=10)
    path = models.CharField("Path", max_length=255)
    status_code = models.PositiveIntegerField("Status", default=200)
    ip_address = models.GenericIPAddressField("IP", null=True, blank=True)
    user_agent = models.CharField("User-Agent", max_length=255, blank=True)
    data = models.JSONField("Dados", null=True, blank=True)
    created_at = models.DateTimeField("Data/Hora", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Log de ação de usuário"
        verbose_name_plural = "Logs de ações de usuários"

    def __str__(self):
        return f"{self.user} {self.method} {self.path} em {self.created_at:%d/%m/%Y %H:%M}"
    @property
    def payload_pretty(self):
        if not self.data:
            return ""
        try:
            return json.dumps(self.data, ensure_ascii=False, indent=2)
        except Exception:
            return str(self.data)