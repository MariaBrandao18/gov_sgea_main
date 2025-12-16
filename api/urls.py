from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api.views import EventViewSet

router = DefaultRouter()
router.register(r'eventos', EventViewSet, basename='eventos')

urlpatterns=[
    path('', include(router.urls)),
]