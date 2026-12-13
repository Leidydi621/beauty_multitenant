"""Puerto de IA (ADR-07). El proveedor real se conecta en M4.

La IA solo interpreta y extrae datos. No existen tools de confirmación,
cancelación ni reprogramación: esas operaciones son exclusivas del backend.
"""

from typing import Any, Protocol


class Intencion:
    CONSULTAR_SERVICIOS = "CONSULTAR_SERVICIOS"
    CONSULTAR_DISPONIBILIDAD = "CONSULTAR_DISPONIBILIDAD"
    RESERVAR = "RESERVAR"
    CANCELAR = "CANCELAR"
    REPROGRAMAR = "REPROGRAMAR"
    CONSULTAR_CITAS = "CONSULTAR_CITAS"
    OTROS_SERVICIOS = "OTROS_SERVICIOS"
    NO_COMPRENDIDO = "NO_COMPRENDIDO"


class Interpretacion:
    """Resultado de interpretar un mensaje."""

    def __init__(
        self,
        intencion: str,
        datos: dict[str, Any] | None = None,
        requiere_aclaracion: bool = False,
    ) -> None:
        self.intencion = intencion
        self.datos = datos or {}
        self.requiere_aclaracion = requiere_aclaracion


class IntentClassifier(Protocol):
    def interpretar(self, mensaje: str, contexto: dict[str, Any]) -> Interpretacion: ...


class SlotExtractor(Protocol):
    def extraer(self, mensaje: str, contexto: dict[str, Any]) -> dict[str, Any]: ...


TOOLS_PERMITIDOS = (
    "list_services",
    "get_availability",
    "list_upcoming_appointments",
    "create_booking_request",
)
