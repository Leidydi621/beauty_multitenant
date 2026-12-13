"""Registro de auditoría de operaciones relevantes (RT-13)."""

from django.db import models


class RegistroAuditoria(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="auditoria"
    )
    usuario = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.PROTECT,
        related_name="auditoria",
        null=True,
        blank=True,
    )
    tipo_entidad = models.CharField(max_length=50)
    entidad_id = models.BigIntegerField()
    accion = models.CharField(max_length=50)
    detalle = models.JSONField(default=dict, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "registro de auditoría"
        verbose_name_plural = "registros de auditoría"
        ordering = ["-fecha_creacion"]
