from django.db import models
from events.models import Registration

class Certificate(models.Model):
    registration = models.OneToOneField(
        Registration, on_delete=models.CASCADE, related_name="certificate", verbose_name="Inscrição"
    )
    issued_at = models.DateTimeField("Emitido em", auto_now_add=True)
    file = models.FileField("Arquivo", upload_to="certificates/", blank=True, null=True)

    def __str__(self):
        return f'Certificado #{self.id} - {self.registration}'
        