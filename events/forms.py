from django import forms
from .models import Event
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["type", "titulo", "dt_inicio", "dt_fim", "local", "capacidade", "descricao", "professor_responsavel", "banner"]
        widgets = {
            "dt_inicio": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "dt_fim": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "descricao": forms.Textarea(attrs={"rows": 4}),
        }
    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        self.fields["titulo"].widget.attrs.update({"placeholder": "Ex.: Semana Acadêmica de TI"})
        self.fields["local"].widget.attrs.update({"placeholder": "Auditório Principal / Online"})

        if "professor_responsavel" in self.fields:
            self.fields["professor_responsavel"].queryset = User.objects.filter(
                perfil=User.Profile.TEACHER
            ).order_by("first_name", "last_name", "username")
            self.fields["professor_responsavel"].label = "Professor responsável"

        if (
            user is not None
            and getattr(user, "perfil", "") == User.Profile.TEACHER
            and not self.instance.pk
                ):
            self.initial.setdefault("professor_responsavel", user.pk)

    def clean_banner(self):
        banner = self.cleaned_data.get("banner")
        if banner:
            content_type = getattr(banner, "content_type", "")
            if content_type not in ("image/jpeg", "image/png", "image/jpg"):
                raise ValidationError("O banner deve ser uma imagem nos formatos JPG ou PNG.")

            if banner.size > 5 * 1024 * 1024:
                raise ValidationError("O banner não pode ultrapassar 5MB.")

        return banner

    def clean(self):
        cleaned = super().clean()
        dt_inicio = cleaned.get("dt_inicio")
        dt_fim = cleaned.get("dt_fim")
        capacidade = cleaned.get("capacidade")

        if dt_inicio and dt_fim and dt_fim <= dt_inicio:
            self.add_error("dt_fim", "A data de término deve ser posterior à data de início.")
        if capacidade is not None and capacidade < 0:
            self.add_error("capacidade", "Capacidade não pode ser negativa.")
        return cleaned
