"""Servicios especiales «Otros servicios» (RN-38 a RN-43, RN-48)."""

from django.db import models
from django.db.models import Q

from apps.core.choices import EstadoServicioEspecial


class SolicitudServicioEspecial(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="servicios_especiales"
    )
    clienta = models.ForeignKey(
        "clients.Cliente",
        on_delete=models.PROTECT,
        related_name="servicios_especiales",
    )
    descripcion = models.TextField()
    detalles = models.TextField(blank=True, null=True)
    estado = models.CharField(
        max_length=25,
        choices=EstadoServicioEspecial.choices,
        default=EstadoServicioEspecial.PENDIENTE_REVISION,
    )
    duracion_aprobada_minutos = models.PositiveIntegerField(null=True, blank=True)
    precio_aprobado = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )
    mensaje_rechazo = models.TextField(blank=True, null=True)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)
    fecha_expiracion = models.DateTimeField(null=True, blank=True)
    revisado_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.PROTECT,
        related_name="servicios_especiales_revisados",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "solicitud de servicio especial"
        verbose_name_plural = "solicitudes de servicios especiales"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        estado=EstadoServicioEspecial.SERVICIO_APROBADO,
                        duracion_aprobada_minutos__isnull=False,
                        precio_aprobado__isnull=False,
                    )
                    | ~Q(estado=EstadoServicioEspecial.SERVICIO_APROBADO)
                ),
                name="especial_aprobado_requiere_duracion_y_precio",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        estado=EstadoServicioEspecial.SERVICIO_RECHAZADO,
                        mensaje_rechazo__isnull=False,
                    )
                    | ~Q(estado=EstadoServicioEspecial.SERVICIO_RECHAZADO)
                ),
                name="especial_rechazado_requiere_mensaje",
            ),
        ]

    def __str__(self) -> str:
        return f"Servicio especial #{self.pk} — {self.estado}"
