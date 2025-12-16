from django import forms
from .models import User
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError

from .validators import StrongPasswordValidator

User = get_user_model()

def _build_user_for_password_validation(instance, cleaned_data):
    """
    Monta um objeto de usuário com os dados do formulário
    para o validador de senha poder comparar (nome, email, etc.).
    """
    user = instance or User()
    for attr in ("username", "first_name", "last_name", "email"):
        value = cleaned_data.get(attr)
        if value:
            setattr(user, attr, value)
    return user

class UserCreateForm(forms.ModelForm):
    password1 = forms.CharField(label="Senha", widget=forms.PasswordInput, required=True)
    password2 = forms.CharField(label="Confirmar senha", widget=forms.PasswordInput, required=True)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email",
                  "telefone", "instituicao", "perfil", "is_active", "is_staff"]

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "As senhas não conferem.")

        if p1:
            user = _build_user_for_password_validation(self.instance, cleaned)
            try:
                password_validation.validate_password(p1, user)
            except ValidationError as e:
                self.add_error("password1", e)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class UserUpdateForm(forms.ModelForm):
    password1 = forms.CharField(label="Nova senha", widget=forms.PasswordInput, required=False)
    password2 = forms.CharField(label="Confirmar nova senha", widget=forms.PasswordInput, required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email",
                  "telefone", "instituicao", "perfil", "is_active", "is_staff"]

    def __init__(self, *args, **kwargs):
        self.request_user = kwargs.pop("request_user", None)
        super().__init__(*args, **kwargs)
        if self.request_user and self.request_user.is_superuser:
            self.fields["is_superuser"] = forms.BooleanField(
                label="Superusuário", required=False, initial=self.instance.is_superuser
            )

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get("password1")
        p2 = cleaned.get("password2")

        if p1 or p2:
            if not p1 or not p2 or p1 != p2:
                self.add_error("password2", "As senhas não conferem.")
            else:
                user = _build_user_for_password_validation(self.instance, cleaned)
                try:
                    password_validation.validate_password(p1, user)
                except ValidationError as e:
                    self.add_error("password1", e)

        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        if "is_superuser" in self.cleaned_data and self.request_user and self.request_user.is_superuser:
            user.is_superuser = self.cleaned_data["is_superuser"]
        if self.cleaned_data.get("password1"):
            user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user
        
class PublicSignupForm(forms.ModelForm):
    password1 = forms.CharField(label="Senha", widget=forms.PasswordInput, required=True)
    password2 = forms.CharField(label="Confirmar senha", widget=forms.PasswordInput, required=True)

    senha_validador = StrongPasswordValidator()

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "telefone", "instituicao", "perfil"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update({"placeholder": "seu@email.gov.br", "inputmode": "email"})
        self.fields["telefone"].widget.attrs.update({"placeholder": "(61) 99999-9999", "inputmode": "tel"})
        self.fields["first_name"].widget.attrs.update({"placeholder": "Seu nome"})
        self.fields["last_name"].widget.attrs.update({"placeholder": "Seu sobrenome"})
        self.fields["username"].widget.attrs.update({"placeholder": "Usuário para login"})
        self.fields["instituicao"].widget.attrs.update({"placeholder": "Órgão/Instituição"})
        self.fields["password1"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["password2"].widget.attrs.update({"autocomplete": "new-password"})
        self.fields["perfil"].label = "Perfil"
        self.fields["perfil"].choices = [
            ("student", "Aluno"),
            ("teacher", "Professor"),
        ]
        self.fields["perfil"].initial = "student"
        self.fields["password1"].help_text = self.senha_validador.get_help_text()

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "As senhas não conferem.")
        if p1:
            password_validation.validate_password(p1, self.instance)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user
    
class MyProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "telefone", "instituicao"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].widget.attrs.update({"placeholder": "Seu nome"})
        self.fields["last_name"].widget.attrs.update({"placeholder": "Seu sobrenome"})
        self.fields["email"].widget.attrs.update({"placeholder": "seu@email.gov.br", "inputmode": "email"})
        self.fields["telefone"].widget.attrs.update({"placeholder": "(61) 99999-9999", "inputmode": "tel"})
        self.fields["instituicao"].widget.attrs.update({"placeholder": "Órgão/Instituição"})

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip()
        if not email:
            return email
        qs = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Já existe uma conta usando este e-mail.")
        return email