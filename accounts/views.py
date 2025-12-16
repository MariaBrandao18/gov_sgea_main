from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import get_user_model, login
from django.db.models import Q, Count
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.core.mail import EmailMultiAlternatives
from django.contrib import messages
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.http import HttpResponse
from django.template.loader import render_to_string

from .forms import UserCreateForm, UserUpdateForm, PublicSignupForm, MyProfileForm
from events.models import Event, Registration

User = get_user_model()

class AdminOnlyMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

class UserListView(AdminOnlyMixin, ListView):
    model = User
    template_name = "accounts/users_list.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        q = (self.request.GET.get("q") or "").strip()
        qs = User.objects.all().order_by("username")
        if q:
            qs = qs.filter(
                Q(username__icontains=q) |
                Q(email__icontains=q) |
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(perfil__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()
        return ctx

class UserCreateView(AdminOnlyMixin, CreateView):
    model = User
    form_class = UserCreateForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("users:list")

    def form_valid(self, form):
        messages.success(self.request, "Usuário criado com sucesso.")
        return super().form_valid(form)

class UserUpdateView(AdminOnlyMixin, UpdateView):
    model = User
    form_class = UserUpdateForm
    template_name = "accounts/user_form.html"
    success_url = reverse_lazy("users:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if self.object.pk == self.request.user.pk and not form.cleaned_data.get("is_staff", True):
            form.add_error("is_staff", "Você não pode remover seu próprio status de staff.")
            return self.form_invalid(form)
        messages.success(self.request, "Usuário atualizado com sucesso.")
        return super().form_valid(form)

# EXCLUIR
class UserDeleteView(AdminOnlyMixin, DeleteView):
    model = User
    template_name = "accounts/user_confirm_delete.html"
    success_url = reverse_lazy("users:list")

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.pk == request.user.pk:
            messages.error(request, "Você não pode excluir a si mesmo.")
            return redirect("users:list")
        if self.object.is_superuser and not request.user.is_superuser:
            messages.error(request, "Apenas um superusuário pode excluir outro superusuário.")
            return redirect("users:list")
        self.object.delete()
        messages.success(request, "Usuário excluído com sucesso.")
        return redirect(self.success_url)

class UserDetailView(AdminOnlyMixin, DetailView):
    model = User
    template_name = "accounts/user_detail.html"
    context_object_name = "u"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        u = self.object
        ctx["events_created"] = (Event.objects
                                 .filter(admin=u)
                                 .order_by("-dt_inicio")[:50])
        ctx["registrations"] = (Registration.objects
                                .select_related("event")
                                .filter(user=u)
                                .order_by("-registered_at")[:50])
        return ctx

def signup(request):
    if request.user.is_authenticated:
        return redirect("events:list")

    next_url = request.GET.get("next") or request.POST.get("next")
    if request.method == "POST":
        form = PublicSignupForm(request.POST)
        if form.is_valid():
            user = form.save()

            html = render_to_string("emails/confirmacao.html", {
                "usuario": user,
                "link_confirmacao": "http://127.0.0.1:8000/events/",
            })

            plain_text = f"Olá {user.first_name}, confirme seu cadastro."

            email = EmailMultiAlternatives(
                subject="Bem-vindo ao SGEA",
                body=plain_text,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[user.email],
            )
            email.attach_alternative(html, "text/html")

            email.attach(
                "logo.png",
                open("/home/brandao/Downloads/sgea-main/static/img/logo.png", "rb").read(),
                "image/png"
            )

            email.send()

            login(request, user)
            messages.success(request, "Conta criada com sucesso. Verifique seu e-mail!")
            return redirect(next_url or "events:list")
    else:
        form = PublicSignupForm()

    return render(request, "accounts/signup.html", {"form": form, "next": next_url})

class MyProfileView(LoginRequiredMixin, DetailView):
    template_name = "accounts/profile_me.html"
    context_object_name = "me"

    def get_object(self, queryset=None):
        return self.request.user


class MyProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = MyProfileForm
    template_name = "accounts/profile_form.html"

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Perfil atualizado com sucesso.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy("account:me")
    
def confirmar_usuario(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        usuario = User.objects.get(pk=uid)
    except:
        usuario = None

    if usuario and default_token_generator.check_token(usuario, token):
        usuario.is_active = True
        usuario.save()
        return redirect('login')  # ou uma tela "conta confirmada"

    return HttpResponse("Link inválido ou expirado.")