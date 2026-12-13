"""Aplica las políticas de Row Level Security después de las migraciones."""

from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Aplica sql/001_rls_policies.sql (ADR-02)."

    def handle(self, *args, **options):
        sql_path = Path(settings.BASE_DIR) / "sql" / "001_rls_policies.sql"
        sql = sql_path.read_text(encoding="utf-8")
        with connection.cursor() as cursor:
            cursor.execute(sql)
        self.stdout.write(self.style.SUCCESS("Políticas RLS aplicadas correctamente."))
