from django.urls import path

from .views import UsageLogView

app_name = "audit"

urlpatterns = [
    path("uso/", UsageLogView.as_view(), name="usage_log"),
]
