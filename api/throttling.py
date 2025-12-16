from rest_framework.throttling import SimpleRateThrottle


class ConsultaRateThrottle(SimpleRateThrottle):
    scope = "consulta"

    def get_cache_key(self, request, view):
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            return None

        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return None

        ident = user.pk  # 1 usuário == 1 token lógico
        return self.cache_key % {"scope": self.scope, "ident": ident}


class InscricaoRateThrottle(SimpleRateThrottle):

    scope = "inscricao"

    def get_cache_key(self, request, view):
        if request.method != "POST":
            return None

        action = getattr(view, "action", None)
        if action != "inscrever":
            return None

        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return None

        ident = user.pk
        return self.cache_key % {"scope": self.scope, "ident": ident}