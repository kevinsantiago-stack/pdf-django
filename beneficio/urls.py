from django.urls import path
from . import views

urlpatterns = [

    # ==============================
    # VISTA HTML
    # ==============================
    path("inicio/", views.inicio, name="inicio"),

    # ==============================
    # API REST
    # ==============================
    path("beneficio/", views.beneficioListCreateView.as_view(), name="beneficio-list-create"),
    path("beneficio/<int:pk>/", views.beneficioRetrieveUpdateDestroyView.as_view(), name="beneficio-detail"),

    # ==============================
    # PDF
    # ==============================
    path("pdf/", views.generar_pdf, name="generar_pdf"),

    # ==============================
    # CORREO
    # ==============================
    path("correo/", views.enviar_correo, name="enviar_correo"),
]
