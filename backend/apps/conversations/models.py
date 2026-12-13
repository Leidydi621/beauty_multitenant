"""Conversaciones y mensajes de WhatsApp (HU-14, HU-15, ADR-08, ADR-10)."""

from django.db import models

from apps.core.choices import Canal, EstadoConversacion, EstadoEnvio, TipoMensaje


class Conversacion(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="conversaciones"
    )
    clienta = models.ForeignKey(
        "clients.Cliente", on_delete=models.PROTECT, related_name="conversaciones"
    )
    canal = models.CharField(
        max_length=20, choices=Canal.choices, default=Canal.WHATSAPP
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoConversacion.choices,
        default=EstadoConversacion.ESPERANDO_NOMBRE,
    )
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_ultima_actividad = models.DateTimeField(null=True, blank=True)
    contexto = models.JSONField(default=dict, blank=True)
    expira_contexto = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "conversación"
        verbose_name_plural = "conversaciones"


class Mensaje(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="mensajes"
    )
    conversacion = models.ForeignKey(
        Conversacion, on_delete=models.PROTECT, related_name="mensajes"
    )
    contenido = models.TextField()
    tipo = models.CharField(max_length=15, choices=TipoMensaje.choices)
    identificador_externo = models.CharField(
        max_length=150, null=True, blank=True, unique=True
    )
    estado_envio = models.CharField(
        max_length=20, choices=EstadoEnvio.choices, null=True, blank=True
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "mensaje"
        verbose_name_plural = "mensajes"
