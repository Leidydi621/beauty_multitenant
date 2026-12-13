"""NEGOCIO: unidad de aislamiento (tenant). docs/05-modelo-de-datos.md."""

from django.db import models

from apps.core.choices import ModalidadConfirmacion


class Negocio(models.Model):
    nombre = models.CharField(max_length=150)
    telefono_whatsapp = models.CharField(max_length=20)
    email = models.EmailField(max_length=150)
    modalidad_confirmacion = models.CharField(
        max_length=15,
        choices=ModalidadConfirmacion.choices,
        default=ModalidadConfirmacion.MANUAL,
    )
    zona_horaria = models.CharField(max_length=50, default="America/Bogota")
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "negocio"
        verbose_name_plural = "negocios"

    def __str__(self) -> str:
        return self.nombre
