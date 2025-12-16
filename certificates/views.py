from io import BytesIO

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.http import HttpResponse, FileResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from django.utils import timezone

from xhtml2pdf import pisa

from events.models import Event, Registration
from .models import Certificate


def _render_pdf(template_name: str, context: dict) -> bytes:
    html = render_to_string(template_name, context)
    out = BytesIO()
    pisa.CreatePDF(src=html, dest=out)
    return out.getvalue()


@login_required
@require_POST
def emitir_certificado(request, event_pk: int):
    event = get_object_or_404(Event, pk=event_pk)
    reg = Registration.objects.filter(user=request.user, event=event).first()

    if not reg:
        messages.error(request, "Você não está inscrito neste evento.")
        return redirect("events:detail", pk=event_pk)

    if not event.is_finished:
        messages.info(
            request,
            "Certificado disponível apenas após o término ou finalização do evento.",
        )
        return redirect("events:detail", pk=event_pk)

    cert, _ = Certificate.objects.get_or_create(registration=reg)

    duracao = event.dt_fim - event.dt_inicio
    carga_horaria = int(duracao.total_seconds() // 3600)

    pdf_bytes = _render_pdf(
        "certificates/certificate_pdf.html",
        {
            "user": request.user,
            "event": event,
            "data": timezone.now(),
            "carga_horaria": carga_horaria,
        },
    )

    cert.file.save(f"cert_{reg.id}.pdf", ContentFile(pdf_bytes), save=True)

    return HttpResponse(
        pdf_bytes,
        content_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="certificado.pdf"'},
    )


@login_required
def baixar_certificado(request, cert_id: int):
    cert = get_object_or_404(
        Certificate,
        pk=cert_id,
        registration__user=request.user,
    )
    return FileResponse(
        cert.file.open("rb"),
        as_attachment=True,
        filename=cert.file.name.split("/")[-1],
    )
