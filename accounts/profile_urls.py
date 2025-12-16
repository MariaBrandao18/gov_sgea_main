from django.urls import path
from .views import MyProfileView, MyProfileUpdateView

urlpatterns = [
    path("", MyProfileView.as_view(), name="me"),
    path("editar/", MyProfileUpdateView.as_view(), name="me_edit"),
]