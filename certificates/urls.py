from django.urls import path
from . import views

urlpatterns = [
    path("emitir/<int:event_pk>/", views.emitir_certificado, name="emitir"),
    path("download/<int:cert_id>/", views.baixar_certificado, name="download"),
]