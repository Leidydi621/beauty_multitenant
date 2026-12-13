"""Adaptador simulado para desarrollo y pruebas (ADR-07)."""

from typing import Any

from apps.integrations.ai.ports import Intencion, Interpretacion


class MockIntentClassifier:
    """Clasificador determinista: reconoce palabras clave en español."""

    PALABRAS = {
        Intencion.CONSULTAR_SERVICIOS: ("servicio", "precio", "catálogo", "tarifa"),
        Intencion.CONSULTAR_DISPONIBILIDAD: ("disponible", "horario", "cuándo"),
        Intencion.RESERVAR: ("reservar", "cita", "agendar", "quiero"),
        Intencion.CANCELAR: ("cancelar", "anular"),
        Intencion.REPROGRAMAR: ("reprogramar", "cambiar", "mover"),
        Intencion.CONSULTAR_CITAS: ("próximas", "mis citas", "tengo"),
        Intencion.OTROS_SERVICIOS: ("otros servicios", "otro servicio"),
    }

    def interpretar(
        self, mensaje: str, contexto: dict[str, Any] | None = None
    ) -> Interpretacion:
        texto = mensaje.lower()
        for intencion, palabras in self.PALABRAS.items():
            if any(palabra in texto for palabra in palabras):
                return Interpretacion(intencion=intencion, datos={"texto": mensaje})
        return Interpretacion(
            intencion=Intencion.NO_COMPRENDIDO, requiere_aclaracion=True
        )
