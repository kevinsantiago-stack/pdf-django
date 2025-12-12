from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from rest_framework import generics
from .models import beneficio
from .serializers import BeneficioSerializer

# PDF
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO

# PDF Encryption
import PyPDF2

# Correo
from django.core.mail import EmailMessage

# Chat / Telegram
from django.views.decorators.csrf import csrf_exempt
import json


# ============================
#   API REST
# ============================

class beneficioListCreateView(generics.ListCreateAPIView):
    queryset = beneficio.objects.all()
    serializer_class = BeneficioSerializer


class beneficioRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = beneficio.objects.all()
    serializer_class = BeneficioSerializer


# ============================
#   VISTA PRINCIPAL (HTML)
# ============================

def inicio(request):
    beneficios = beneficio.objects.all()
    return render(request, "beneficio/inicio.html", {"beneficios": beneficios})


# ============================
#   GENERAR PDF DESCARGABLE
# ============================

def generar_pdf(request):
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)

    p.setFont("Helvetica", 14)
    p.drawString(100, 750, "Listado de beneficios")

    beneficios = beneficio.objects.all()
    y = 720

    for b in beneficios:
        texto = f"Inicio: {b.fecha_inicio} | Fin: {b.fecha_fin} | Activo: {b.activo}"
        p.drawString(100, y, texto)
        y -= 25

        if y < 80:
            p.showPage()
            y = 750

    p.showPage()
    p.save()

    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=beneficios.pdf"
    return response


# ============================
#   ENVIAR CORREO CON PDF ENCRIPTADO
# ============================

@csrf_exempt
def enviar_correo(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido"}, status=405)

    data = json.loads(request.body)
    correo = data.get("correo")
    password_pdf = data.get("password", "1234")  # contraseña por defecto

    if not correo:
        return JsonResponse({"error": "Correo no recibido"}, status=400)

    # 1️⃣ Crear PDF normal
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    p.setFont("Helvetica", 14)
    p.drawString(100, 750, "Listado de beneficios")

    beneficios = beneficio.objects.all()
    y = 720
    for b in beneficios:
        texto = f"Inicio: {b.fecha_inicio} | Fin: {b.fecha_fin} | Activo: {b.activo}"
        p.drawString(100, y, texto)
        y -= 25

    p.showPage()
    p.save()
    buffer.seek(0)

    # 2️⃣ Encriptar el PDF
    pdf_reader = PyPDF2.PdfReader(buffer)
    pdf_writer = PyPDF2.PdfWriter()

    for page in pdf_reader.pages:
        pdf_writer.add_page(page)

    pdf_writer.encrypt(password_pdf)

    encrypted_buffer = BytesIO()
    pdf_writer.write(encrypted_buffer)
    encrypted_buffer.seek(0)

    # 3️⃣ Enviar correo
    email = EmailMessage(
        subject="PDF de beneficios (encriptado)",
        body=f"Adjunto se encuentra tu PDF protegido.\n\nContraseña: {password_pdf}",
        from_email="dayeison87@gmail.com",
        to=[correo]
    )

    email.attach("beneficios_encriptado.pdf",
                 encrypted_buffer.getvalue(),
                 "application/pdf")

    email.send()

    return JsonResponse({"mensaje": "Correo enviado correctamente con PDF encriptado"})


# ============================
#   CHAT API
# ============================

@csrf_exempt
def chat_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "Método no permitido"}, status=405)

    data = json.loads(request.body)
    mensaje = data.get("mensaje", "")

    respuesta = f"Recibí tu mensaje: {mensaje}"

    return JsonResponse({"respuesta": respuesta})
