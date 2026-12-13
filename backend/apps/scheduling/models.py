"""Horarios de atención y bloqueos de agenda (RN-14 a RN-17, RN-47)."""

from django.db import models
from django.db.models import F, Q


class HorarioAtencion(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="horarios"
    )
    dia_semana = models.PositiveSmallIntegerField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "horario de atención"
        verbose_name_plural = "horarios de atención"
        constraints = [
            models.CheckConstraint(
                condition=Q(hora_fin__gt=F("hora_inicio")),
                name="horario_fin_posterior_inicio",
            )
        ]

    def __str__(self) -> str:
        return f"Día {self.dia_semana}: {self.hora_inicio}–{self.hora_fin}"


class BloqueoAgenda(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="bloqueos"
    )
    creado_por = models.ForeignKey(
        "accounts.Usuario", on_delete=models.PROTECT, related_name="bloqueos_creados"
    )
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    motivo = models.CharField(max_length=255, blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "bloqueo de agenda"
        verbose_name_plural = "bloqueos de agenda"
        constraints = [
            models.CheckConstraint(
                condition=Q(fecha_hora_fin__gt=F("fecha_hora_inicio")),
                name="bloqueo_fin_posterior_inicio",
            )
        ]

    def __str__(self) -> str:
        return f"Bloqueo {self.fecha_hora_inicio}–{self.fecha_hora_fin}"
