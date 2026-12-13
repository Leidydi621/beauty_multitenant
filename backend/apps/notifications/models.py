"""Notificaciones y resultados de envío (HU-20, HU-21, RN-37)."""

from django.db import models

from apps.core.choices import EstadoNotificacion


class Notificacion(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="notificaciones"
    )
    clienta = models.ForeignKey(
        "clients.Cliente", on_delete=models.PROTECT, related_name="notificaciones"
    )
    cita = models.ForeignKey(
        "bookings.Cita",
        on_delete=models.PROTECT,
        related_name="notificaciones",
        null=True,
        blank=True,
    )
    tipo = models.CharField(max_length=30)
    contenido = models.TextField()
    plantilla = models.CharField(max_length=100, blank=True, null=True)
    fecha_programada = models.DateTimeField(null=True, blank=True)
    fecha_envio = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(
        max_length=20,
        choices=EstadoNotificacion.choices,
        default=EstadoNotificacion.PENDIENTE,
    )
    intentos_envio = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "notificación"
        verbose_name_plural = "notificaciones"
