"""Solicitudes de reserva, citas y solicitudes de cancelación/reprogramación.

Toda transición de estado se ejecuta en el dominio, nunca desde el frontend
ni desde la IA (RN-44 a RN-46).
"""

from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import (
    DateTimeRangeField,
    RangeBoundary,
    RangeOperators,
)
from django.db import models
from django.db.models import Func, Q

from apps.core.choices import (
    EstadoCita,
    EstadoSolicitudCancelacion,
    EstadoSolicitudReprogramacion,
    EstadoSolicitudReserva,
    ModalidadConfirmacion,
)


class SolicitudReserva(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="solicitudes_reserva"
    )
    clienta = models.ForeignKey(
        "clients.Cliente", on_delete=models.PROTECT, related_name="solicitudes_reserva"
    )
    servicio = models.ForeignKey(
        "catalog.Servicio",
        on_delete=models.PROTECT,
        related_name="solicitudes_reserva",
        null=True,
        blank=True,
    )
    solicitud_servicio_especial = models.ForeignKey(
        "special_services.SolicitudServicioEspecial",
        on_delete=models.PROTECT,
        related_name="solicitudes_reserva",
        null=True,
        blank=True,
    )
    fecha_hora_solicitada = models.DateTimeField()
    modalidad_confirmacion = models.CharField(
        max_length=15,
        choices=ModalidadConfirmacion.choices,
        default=ModalidadConfirmacion.MANUAL,
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoSolicitudReserva.choices,
        default=EstadoSolicitudReserva.PENDIENTE,
    )
    fecha_expiracion = models.DateTimeField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "solicitud de reserva"
        verbose_name_plural = "solicitudes de reserva"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(servicio__isnull=False, solicitud_servicio_especial__isnull=True)
                    | Q(servicio__isnull=True, solicitud_servicio_especial__isnull=False)
                ),
                name="solicitud_reserva_origen_unico",
            )
        ]

    def __str__(self) -> str:
        return f"Solicitud #{self.pk} — {self.estado}"


class TsTzRange(Func):
    """Rango de PostgreSQL construido desde dos DateTimeField."""

    function = "TSTZRANGE"
    output_field = DateTimeRangeField()


class Cita(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="citas"
    )
    clienta = models.ForeignKey(
        "clients.Cliente", on_delete=models.PROTECT, related_name="citas"
    )
    servicio = models.ForeignKey(
        "catalog.Servicio",
        on_delete=models.PROTECT,
        related_name="citas",
        null=True,
        blank=True,
    )
    solicitud_servicio_especial = models.ForeignKey(
        "special_services.SolicitudServicioEspecial",
        on_delete=models.PROTECT,
        related_name="citas",
        null=True,
        blank=True,
    )
    solicitud_reserva = models.OneToOneField(
        SolicitudReserva, on_delete=models.PROTECT, related_name="cita"
    )
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    duracion_minutos = models.PositiveIntegerField()
    precio_acordado = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(
        max_length=15,
        choices=EstadoCita.choices,
        default=EstadoCita.CONFIRMADA,
    )
    reprogramaciones_realizadas = models.PositiveSmallIntegerField(default=0)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "cita"
        verbose_name_plural = "citas"
        constraints = [
            models.CheckConstraint(
                condition=Q(fecha_hora_fin__gt=models.F("fecha_hora_inicio")),
                name="cita_fin_posterior_inicio",
            ),
            models.CheckConstraint(
                condition=Q(duracion_minutos__gt=0),
                name="cita_duracion_positiva",
            ),
            models.CheckConstraint(
                condition=Q(precio_acordado__gte=0),
                name="cita_precio_no_negativo",
            ),
            models.CheckConstraint(
                condition=Q(reprogramaciones_realizadas__lte=1),
                name="cita_maximo_una_reprogramacion",
            ),
            ExclusionConstraint(
                name="cita_no_superpuesta_por_negocio",
                expressions=[
                    (
                        TsTzRange(
                            "fecha_hora_inicio", "fecha_hora_fin", RangeBoundary()
                        ),
                        RangeOperators.OVERLAPS,
                    ),
                    ("negocio_id", RangeOperators.EQUAL),
                ],
                condition=Q(estado=EstadoCita.CONFIRMADA),
            ),
        ]

    def __str__(self) -> str:
        return f"Cita #{self.pk} — {self.estado}"


class SolicitudCancelacion(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="solicitudes_cancelacion"
    )
    cita = models.ForeignKey(
        Cita, on_delete=models.PROTECT, related_name="solicitudes_cancelacion"
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoSolicitudCancelacion.choices,
        default=EstadoSolicitudCancelacion.PENDIENTE_REVISION,
    )
    motivo = models.TextField(blank=True, null=True)
    decision_profesional = models.CharField(max_length=20, blank=True, null=True)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)
    resuelto_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.PROTECT,
        related_name="cancelaciones_resueltas",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "solicitud de cancelación"
        verbose_name_plural = "solicitudes de cancelación"


class SolicitudReprogramacion(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio",
        on_delete=models.PROTECT,
        related_name="solicitudes_reprogramacion",
    )
    cita = models.ForeignKey(
        Cita, on_delete=models.PROTECT, related_name="solicitudes_reprogramacion"
    )
    fecha_hora_anterior = models.DateTimeField()
    fecha_hora_solicitada = models.DateTimeField()
    estado = models.CharField(
        max_length=20,
        choices=EstadoSolicitudReprogramacion.choices,
        default=EstadoSolicitudReprogramacion.PENDIENTE,
    )
    requiere_aprobacion = models.BooleanField(default=False)
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(null=True, blank=True)
    resuelto_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.PROTECT,
        related_name="reprogramaciones_resueltas",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "solicitud de reprogramación"
        verbose_name_plural = "solicitudes de reprogramación"
