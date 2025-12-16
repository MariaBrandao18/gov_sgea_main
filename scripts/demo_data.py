from datetime import timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone

from events.models import Event, EventType, Registration

User = get_user_model()


def get_or_create_user(username, email, perfil, is_superuser=False, is_staff=False):
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            "email": email,
            "perfil": perfil,
            "is_superuser": is_superuser,
            "is_staff": is_staff,
            "is_active": True,
            "first_name": username.capitalize(),
        },
    )
    if created:
        user.set_password("123456")
        user.save()
    return user


def create_demo_data():
    now = timezone.now()

    admin = get_or_create_user(
        username="admin",
        email="admin@sgea.local",
        perfil="admin",
        is_superuser=True,
        is_staff=True,
    )

    teacher = get_or_create_user(
        username="prof",
        email="prof@sgea.local",
        perfil="teacher",
    )

    student = get_or_create_user(
        username="aluno",
        email="aluno@sgea.local",
        perfil="student",
    )

    # Eventos de demo
    event1, _ = Event.objects.get_or_create(
        titulo="Semana de Computacao 2024",
        defaults={
            "type": EventType.WEEK,
            "dt_inicio": now + timedelta(days=7),
            "dt_fim": now + timedelta(days=10),
            "local": "Auditorio Principal",
            "capacidade": 100,
            "admin": admin,
            "professor_responsavel": teacher,
            "descricao": "Evento de demonstracao gerado automaticamente (Semana Academica).",
        },
    )

    event2, _ = Event.objects.get_or_create(
        titulo="Minicurso de Django REST",
        defaults={
            "type": EventType.WORKSHOP,
            "dt_inicio": now + timedelta(days=1),
            "dt_fim": now + timedelta(days=1, hours=4),
            "local": "Laboratorio 101",
            "capacidade": 30,
            "admin": admin,
            "professor_responsavel": teacher,
            "descricao": "Minicurso hands-on de Django REST Framework.",
        },
    )

    event3, _ = Event.objects.get_or_create(
        titulo="Palestra: Introducao a IA Generativa",
        defaults={
            "type": EventType.TALK,
            "dt_inicio": now + timedelta(days=3),
            "dt_fim": now + timedelta(days=3, hours=2),
            "local": "Auditorio 2",
            "capacidade": 80,
            "admin": admin,
            "professor_responsavel": teacher,
            "descricao": "Palestra sobre fundamentos de IA generativa e aplicacoes.",
        },
    )

    # Inscricoes de exemplo
    Registration.objects.get_or_create(user=student, event=event1)
    Registration.objects.get_or_create(user=student, event=event2)

    print("=== Usuarios de demonstracao ===")
    print("admin  (perfil=admin)   senha: 123456")
    print("prof   (perfil=teacher) senha: 123456")
    print("aluno  (perfil=student) senha: 123456\n")

    print("=== Eventos de demonstracao ===")
    for ev in [event1, event2, event3]:
        print(f"- {ev.titulo} ({ev.get_type_display()}) em {ev.local}")

    print("\nInscricoes criadas para o usuario 'aluno'.")


if __name__ == "__main__":
    create_demo_data()
else:
    create_demo_data()