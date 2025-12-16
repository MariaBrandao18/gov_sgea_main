from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from events.models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer
from .throttling import ConsultaRateThrottle, InscricaoRateThrottle


class EventViewSet(viewsets.ModelViewSet):

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ConsultaRateThrottle] 

    def get_queryset(self):
        queryset = super().get_queryset()
        titulo = self.request.query_params.get("titulo")

        if titulo:
            queryset = queryset.filter(titulo__iexact=titulo)

        return queryset

    @action(
        detail=True,
        methods=["post"],
        url_path="inscrever",
        permission_classes=[permissions.IsAuthenticated],
        throttle_classes=[ConsultaRateThrottle, InscricaoRateThrottle],
    )
    def inscrever(self, request, pk=None):
        event = self.get_object()
        user = request.user

        if Registration.objects.filter(user=user, event=event).exists():
            return Response(
                {"detail": "Você já está inscrito neste evento."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        registration = Registration.objects.create(user=user, event=event)
        serializer = RegistrationSerializer(registration)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
