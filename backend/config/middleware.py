"""Establece el tenant (negocio) activo para cada petición.

ADR-02: todas las consultas se filtran por RLS usando ``app.tenant_id``.
El valor se limpia al final de la petición para no contaminar conexiones
reutilizadas. La aplicación usa CONN_MAX_AGE=0 en local.
"""

from apps.core.tenant import clear_tenant, set_tenant


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        negocio_id = None
        if user is not None and getattr(user, "is_authenticated", False):
            negocio_id = getattr(user, "negocio_id", None)

        if negocio_id is not None:
            set_tenant(negocio_id)
        else:
            clear_tenant()

        try:
            return self.get_response(request)
        finally:
            clear_tenant()
