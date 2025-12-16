from rest_framework import serializers
from events.models import Event, Registration
from accounts.models import User 


class AdminSerializer(serializers.ModelSerializer):
    perfil = serializers.CharField(source="get_perfil_display")

    class Meta:
        model = User
        fields = [
            "username",
            "perfil",
        ]


class EventSerializer(serializers.ModelSerializer):
    professor_responsavel = AdminSerializer(read_only=True)

    class Meta:
        model = Event
        fields = [
            "id",
            "titulo",
            "type",
            "local",
            "professor_responsavel",
        ]


class RegistrationSerializer(serializers.ModelSerializer):
    event = EventSerializer(read_only=True)

    class Meta:
        model = Registration
        fields = [
            "id",
            "event",
            "registered_at",
        ]
