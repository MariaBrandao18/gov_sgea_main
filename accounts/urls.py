from django.urls import path
from . import views

urlpatterns = [
    path("", views.UserListView.as_view(), name="list"),
    path("novo/", views.UserCreateView.as_view(), name="create"),
    path("<int:pk>/editar/", views.UserUpdateView.as_view(), name="update"),
    path("<int:pk>/excluir/", views.UserDeleteView.as_view(), name="delete"),
    path("<int:pk>/", views.UserDetailView.as_view(), name="detail"),
]