from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView

from .models import UserActionLog

User = get_user_model()


class UsageLogView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = UserActionLog
    template_name = "audit/usage_log.html"
    context_object_name = "logs"
    paginate_by = 50

    def test_func(self):
        u = self.request.user
        return u.is_staff or getattr(u, "perfil", "") == "admin"

    def get_queryset(self):
        qs = (
            super()
            .get_queryset()
            .select_related("user")
            .order_by("user__username", "-created_at")
        )
        user_id = self.request.GET.get("user")
        if user_id:
            qs = qs.filter(user_id=user_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["users"] = User.objects.filter(is_active=True).order_by("username")
        ctx["selected_user_id"] = self.request.GET.get("user") or ""
        return ctx
