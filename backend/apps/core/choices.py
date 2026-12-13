"""Estados canónicos del sistema (docs/11-glossario-y-estados.md).

Se almacenan en UPPER_SNAKE_CASE. La API expone siempre el valor canónico.
"""

from django.db import models


class ModalidadConfirmacion(models.TextChoices):
    MANUAL = "MANUAL", "Manual"
    AUTOMATICA = "AUTOMATICA", "Automática"


class EstadoSolicitudReserva(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    APROBADA = "APROBADA", "Aprobada"
    RECHAZADA = "RECHAZADA", "Rechazada"
    EXPIRADA = "EXPIRADA", "Expirada"


class EstadoCita(models.TextChoices):
    CONFIRMADA = "CONFIRMADA", "Confirmada"
    CANCELADA = "CANCELADA", "Cancelada"


class EstadoSolicitudCancelacion(models.TextChoices):
    PENDIENTE_REVISION = "PENDIENTE_REVISION", "Pendiente de revisión"
    LIBERADA = "LIBERADA", "Liberada"
    NO_LIBERADA = "NO_LIBERADA", "No liberada"


class EstadoSolicitudReprogramacion(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    COMPLETADA = "COMPLETADA", "Completada"
    RECHAZADA = "RECHAZADA", "Rechazada"
    NO_DISPONIBLE = "NO_DISPONIBLE", "No disponible"


class EstadoServicioEspecial(models.TextChoices):
    PENDIENTE_REVISION = "PENDIENTE_DE_REVISION", "Pendiente de revisión"
    SERVICIO_APROBADO = "SERVICIO_APROBADO", "Servicio aprobado"
    SERVICIO_RECHAZADO = "SERVICIO_RECHAZADO", "Servicio rechazado"
    EXPIRADA = "EXPIRADA", "Expirada"


class EstadoConversacion(models.TextChoices):
    ESPERANDO_NOMBRE = "ESPERANDO_NOMBRE", "Esperando nombre"
    BOT = "BOT", "Atendida por el asistente"
    DERIVADA = "DERIVADA", "Derivada a la profesional"
    CERRADA = "CERRADA", "Cerrada"


class TipoMensaje(models.TextChoices):
    ENTRADA = "ENTRADA", "Entrada"
    SALIDA = "SALIDA", "Salida"


class EstadoEnvio(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    ENVIADA = "ENVIADA", "Enviada"
    FALLIDA = "FALLIDA", "Fallida"


class EstadoNotificacion(models.TextChoices):
    PENDIENTE = "PENDIENTE", "Pendiente"
    ENVIADA = "ENVIADA", "Enviada"
    FALLIDA = "FALLIDA", "Fallida"


class Canal(models.TextChoices):
    WHATSAPP = "WHATSAPP", "WhatsApp"


class DecisionProfesional(models.TextChoices):
    LIBERADA = "LIBERADA", "Liberó el horario"
    NO_LIBERADA = "NO_LIBERADA", "No liberó el horario"
