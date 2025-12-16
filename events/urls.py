from django.urls import path
from . import views

urlpatterns = [
    path('', views.EventListView.as_view(), name="list"),
    path("<int:pk>/", views.EventDetailView.as_view(), name="detail"),
    path("<int:pk>/inscrever/", views.register_event, name="register"),
    path("<int:pk>/cancelar/", views.unregister_event, name="unregister"),
    path("minhas", views.MyRegistrationsView.as_view(), name="my_regs"),
    path("novo/", views.EventCreateView.as_view(), name="create"),
    path("<int:pk>/editar/", views.EventUpdateView.as_view(), name="update"),
    path("<int:pk>/excluir/", views.EventDeleteView.as_view(), name="delete"),
    path("<int:pk>/finish/", views.EventFinishView.as_view(), name="finish"),
]