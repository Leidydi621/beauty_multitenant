"""Gestión de la variable de sesión ``app.tenant_id`` para RLS (ADR-02).

En peticiones HTTP la fija TenantMiddleware. En tareas de Celery debe
usarse ``tenant_context`` para garantizar el mismo aislamiento.
"""

from contextlib import contextmanager

from django.db import connection

TENANT_SETTING = "app.tenant_id"


def set_tenant(negocio_id: int) -> None:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT set_config(%s, %s, false)",
            [TENANT_SETTING, str(negocio_id)],
        )


def clear_tenant() -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT set_config(%s, %s, false)", [TENANT_SETTING, ""])


@contextmanager
def tenant_context(negocio_id: int):
    """Contexto para tareas asíncronas: fija y limpia el tenant."""
    set_tenant(negocio_id)
    try:
        yield
    finally:
        clear_tenant()
