"""Crea el negocio, la profesional y el catálogo de prueba del MVP."""

from django.core.management.base import BaseCommand

from apps.accounts.models import Usuario
from apps.businesses.models import Negocio
from apps.catalog.models import Servicio

SERVICIOS_PRUEBA = (
    ("Blower", 40, "35000.00"),
    ("Mechas", 180, "120000.00"),
    ("Tinte de base", 120, "85000.00"),
    ("Keratina", 180, "150000.00"),
    ("Aminoácido", 180, "140000.00"),
    ("Maquillaje", 60, "60000.00"),
)


class Command(BaseCommand):
    help = "Crea datos base de desarrollo (negocio, usuario y servicios)."

    def handle(self, *args, **options):
        negocio, creado = Negocio.objects.get_or_create(
            email="contacto@beautty.test",
            defaults={
                "nombre": "Beauty Studio (prueba)",
                "telefono_whatsapp": "+573000000000",
            },
        )
        if creado:
            self.stdout.write(self.style.SUCCESS(f"Negocio creado: {negocio.nombre}"))

        usuario, creado = Usuario.objects.get_or_create(
            email="admin@beautty.test",
            defaults={
                "nombre": "Profesional de prueba",
                "negocio": negocio,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if creado:
            usuario.set_password("admin123")
            usuario.save()
            self.stdout.write(self.style.SUCCESS("Usuario creado: admin@beautty.test"))

        for nombre, duracion, precio in SERVICIOS_PRUEBA:
            _, creado = Servicio.objects.get_or_create(
                negocio=negocio,
                nombre=nombre,
                defaults={"duracion_minutos": duracion, "precio": precio},
            )
            if creado:
                self.stdout.write(f"  Servicio creado: {nombre} ({duracion} min)")

        self.stdout.write(
            self.style.WARNING(
                "Los precios son ficticios (ADR-12). No usar en producción."
            )
        )
