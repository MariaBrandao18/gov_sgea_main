import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class StrongPasswordValidator:
    """
    Senha com no mínimo 8 caracteres, contendo:
    - pelo menos 1 letra
    - pelo menos 1 número
    - pelo menos 1 caractere especial
    """

    def validate(self, password, user=None):
        if len(password) < 8:
            raise ValidationError(
                _("A senha deve ter pelo menos 8 caracteres."),
                code="password_too_short",
            )

        if not re.search(r"[A-Za-z]", password):
            raise ValidationError(
                _("A senha deve conter pelo menos uma letra."),
                code="password_no_letter",
            )

        if not re.search(r"\d", password):
            raise ValidationError(
                _("A senha deve conter pelo menos um número."),
                code="password_no_number",
            )

        if not re.search(r"[^A-Za-z0-9]", password):
            raise ValidationError(
                _("A senha deve conter pelo menos um caractere especial."),
                code="password_no_special",
            )

    def get_help_text(self):
        return _(
            "Sua senha deve ter pelo menos 8 caracteres, incluindo letras, "
            "números e caracteres especiais."
        )