"""CLIENTA: identificada por número de WhatsApp, independiente por negocio."""

from django.db import models


class Cliente(models.Model):
    negocio = models.ForeignKey(
        "businesses.Negocio", on_delete=models.PROTECT, related_name="clientes"
    )
    nombre = models.CharField(max_length=150)
    nombre_confirmado = models.BooleanField(default=False)
    telefono_whatsapp = models.CharField(max_length=20)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "clienta"
        verbose_name_plural = "clientas"
        constraints = [
            models.UniqueConstraint(
                fields=["negocio", "telefono_whatsapp"],
                name="clienta_telefono_unico_por_negocio",
            )
        ]

    def __str__(self) -> str:
        return f"{self.nombre} ({self.telefono_whatsapp})"
