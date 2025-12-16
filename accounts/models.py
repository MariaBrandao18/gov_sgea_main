from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r'^\(\d{2}\) \d{5}-\d{4}$',
    message='Informe o telefone no formato (XX) XXXXX-XXXX.'
)

class User(AbstractUser):
    telefone = models.CharField("Telefone",max_length=20, blank=True, validators=[phone_validator])
    instituicao = models.CharField("Instituição", max_length=255, blank=True)
    class Profile(models.TextChoices):
        STUDENT = 'student', 'Estudante'
        TEACHER = 'teacher', 'Professor'
        ADMIN = 'admin', 'Administrador'

    perfil = models.CharField("Perfil", max_length=20, choices=Profile.choices, default=Profile.STUDENT)
    
    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_perfil_display()})'