# events/views.py
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.views import View 
from django.utils import timezone

from .models import Event, Registration
from .forms import EventForm


class EventPermissionMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        perfil = getattr(u, "perfil", "")
        if not (u.is_staff or perfil in ["admin", "teacher"]):
            return False
        try:
            obj = self.get_object()
        except Exception:
            return True
        return u.is_staff or perfil in ["admin", "teacher"] or obj.admin_id == u.id


class EventCreateView(EventPermissionMixin, CreateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user  # passa o usuário para o form
        return kwargs

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.admin = self.request.user
        obj.save()
        messages.success(self.request, "Evento criado com sucesso.")
        return redirect("events:detail", pk=obj.pk)


class EventUpdateView(EventPermissionMixin, UpdateView):
    model = Event
    form_class = EventForm
    template_name = "events/event_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user  # passa o usuário para o form
        return kwargs

    def form_valid(self, form):
        resp = super().form_valid(form)
        messages.success(self.request, "Evento atualizado com sucesso.")
        return resp

    def get_success_url(self):
        return reverse_lazy("events:detail", kwargs={"pk": self.object.pk})


class EventDeleteView(EventPermissionMixin, DeleteView):
    model = Event
    template_name = "events/event_confirm_delete.html"
    success_url = reverse_lazy("events:list")

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.registrations.exists():
            messages.error(request, "Não é possível excluir um evento que possui inscrições.")
            return redirect("events:detail", pk=self.object.pk)
        self.object.delete()
        messages.success(request, "Evento excluído com sucesso.")
        return redirect(self.success_url)


class EventFinishView(EventPermissionMixin, View):

    def post(self, request, pk):
        event = get_object_or_404(Event, pk=pk)

        if event.is_finished:
            messages.info(request, "Este evento já está finalizado.")
        else:
            event.finalizado_em = timezone.now()
            event.save(update_fields=["finalizado_em"])
            messages.success(request, "Evento finalizado com sucesso.")

        return redirect("events:detail", pk=event.pk)


class EventListView(ListView):
    model = Event
    template_name = "events/event_list.html"
    context_object_name = "events"

    def get_queryset(self):
        qs = (
            Event.objects.annotate(qtd_inscritos=Count("registrations")).order_by(
                "dt_inicio", "titulo"
            )
        )
        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(
                Q(titulo__icontains=q)
                | Q(descricao__icontains=q)
                | Q(local__icontains=q)
                | Q(type__icontains=q)
                | Q(admin__username__icontains=q)
                | Q(admin__first_name__icontains=q)
                | Q(admin__last_name__icontains=q)
                | Q(professor_responsavel__username__icontains=q)
                | Q(professor_responsavel__first_name__icontains=q)
                | Q(professor_responsavel__last_name__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = (self.request.GET.get("q") or "").strip()

        ctx["banners"] = Event.objects.filter(banner__isnull=False).exclude(banner="")
        return ctx


class EventDetailView(DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        ev = self.object
        u = self.request.user
        perfil = getattr(u, "perfil", "")
        ctx["pode_gerir"] = (
            u.is_authenticated
            and (u.is_staff or perfil in ["admin", "teacher"] or ev.admin_id == u.id)
        )
        ctx["qtd_inscritos"] = ev.registrations.count()
        ctx["ja_inscrito"] = user.is_authenticated and Registration.objects.filter(
            user=user, event=ev
        ).exists()
        ctx["lotado"] = ev.capacidade and ev.registrations.count() >= ev.capacidade
        ctx["finalizado"] = ev.is_finished  # usa a propriedade centralizada
        return ctx


class MyRegistrationsView(LoginRequiredMixin, ListView):
    model = Registration
    template_name = "events/my_registrations.html"
    context_object_name = "regs"

    def get_queryset(self):
        return (
            Registration.objects.select_related("event")
            .filter(user=self.request.user)
            .order_by("-registered_at")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["agora"] = timezone.now()
        return ctx


@require_POST
@login_required
def register_event(request, pk):
    ev = get_object_or_404(Event, pk=pk)

    if ev.is_finished:
        messages.error(request, "Inscrições encerradas: evento já finalizado.")
        return redirect("events:detail", pk=pk)

    if Registration.objects.filter(user=request.user, event=ev).exists():
        messages.info(request, "Você já está inscrito neste evento.")
        return redirect("events:detail", pk=pk)

    if ev.capacidade and ev.registrations.count() >= ev.capacidade:
        messages.error(request, "Evento lotado. Não foi possível inscrever.")
        return redirect("events:detail", pk=pk)

    Registration.objects.create(user=request.user, event=ev)
    messages.success(request, "Inscrição realizada com sucesso!")
    return redirect("events:detail", pk=pk)


@require_POST
@login_required
def unregister_event(request, pk):
    ev = get_object_or_404(Event, pk=pk)
    qs = Registration.objects.filter(user=request.user, event=ev)

    if qs.exists():
        qs.delete()
        messages.success(request, "Inscrição cancelada.")
    else:
        messages.info(request, "Você não estava inscrito.")

    return redirect("events:detail", pk=pk)
