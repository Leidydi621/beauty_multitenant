"""USUARIO: profesional administradora. Relación 1:1 con NEGOCIO."""

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.accounts.managers import UsuarioManager


class Usuario(AbstractUser):
    username = None
    email = models.EmailField("email", unique=True)
    nombre = models.CharField(max_length=150)
    negocio = models.OneToOneField(
        "businesses.Negocio",
        on_delete=models.PROTECT,
        related_name="usuario",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nombre"]

    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self) -> str:
        return self.email
