"""SERVICIO: catálogo del negocio (ADR-09: nombre único por negocio)."""

from django.db import models
from django.db.models.functions import Lower


class Servicio(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="servicios"
    )
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    duracion_minutos = models.PositiveIntegerField()
    precio = models.DecimalField(max_digits=12, decimal_places=2)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "servicio"
        verbose_name_plural = "servicios"
        constraints = [
            models.UniqueConstraint(
                Lower("nombre"),
                "negocio",
                name="servicio_nombre_unico_por_negocio",
            ),
            models.CheckConstraint(
                condition=models.Q(duracion_minutos__gt=0),
                name="servicio_duracion_positiva",
            ),
            models.CheckConstraint(
                condition=models.Q(precio__gte=0),
                name="servicio_precio_no_negativo",
            ),
        ]

    def __str__(self) -> str:
        return self.nombre
