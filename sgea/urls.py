from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from accounts.views import signup
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/signup/", signup, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("users/", include(("accounts.urls", "users"), namespace="users")),
    path("perfil/", include(("accounts.profile_urls", "account"), namespace="account")),
    path("events/", include(("events.urls", "events"), namespace="events")),
    path("", RedirectView.as_view(pattern_name="events:list", permanent=False)),
    path("certificates/", include(("certificates.urls", "certificates"), namespace="certificates")),
    path("logs/", include(("audit.urls", "audit"), namespace="audit")),
    path('api/', include('api.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)