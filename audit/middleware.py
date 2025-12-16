import json

from django.utils.deprecation import MiddlewareMixin
from .models import UserActionLog


class UserActionLogMiddleware(MiddlewareMixin):
    SENSITIVE_FIELDS = {"password", "password1", "password2"}

    def _safe_data(self, querydict):
        data = {}
        for k, v in querydict.items():
            if k.lower() in self.SENSITIVE_FIELDS:
                data[k] = "***"
            else:
                data[k] = v
        return data

    def process_response(self, request, response):
        try:
            user = getattr(request, "user", None)
            if (
                user
                and user.is_authenticated
                and not request.path.startswith("/static/")
            ):

                xff = request.META.get("HTTP_X_FORWARDED_FOR")
                ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")

                data = {
                    "GET": self._safe_data(request.GET),
                    "POST": self._safe_data(request.POST),
                }

                UserActionLog.objects.create(
                    user=user,
                    method=request.method,
                    path=request.path,
                    status_code=response.status_code,
                    ip_address=ip,
                    user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
                    data=data,
                )
        except Exception:
            pass

        return response
