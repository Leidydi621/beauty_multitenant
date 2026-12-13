# 03 — Reglas de negocio

> RN-01 a RN-46 provienen del documento de visión v0.4. RN-47 a RN-49 son reglas nuevas derivadas de las decisiones registradas en [04-decisiones.md](04-decisiones.md). Las reglas marcadas con **🔄** fueron reformuladas.
>
> Leyenda: **🔄** = ajustada por ADR · **NUEVA** = agregada después del documento original.

## 7.1 Solicitudes de reserva

| ID | Regla |
|---|---|
| RN-01 | Cada solicitud de reserva debe estar asociada a una clienta y a un servicio. |
| RN-02 | Para solicitar una reserva se debe contar con la información necesaria para identificar el servicio, la fecha y la hora deseadas. |
| RN-03 | Las solicitudes pendientes tienen una vigencia máxima de **12 horas**. Al superar ese tiempo sin resolución, expiran automáticamente. |
| RN-04 | Cada clienta puede tener como máximo **tres solicitudes pendientes** simultáneamente. El límite se valida de forma transaccional. |
| RN-05 | Las solicitudes pendientes **no bloquean** definitivamente el horario solicitado. |
| RN-06 | Al aprobar una solicitud, el backend debe validar nuevamente la disponibilidad antes de confirmar la cita. |
| RN-07 | Si el horario dejó de estar disponible antes de la aprobación, la cita no puede confirmarse y se solicita otra opción. |
| RN-08 | El sistema registra las solicitudes aprobadas, rechazadas y expiradas. |
| RN-09 | La profesional puede restringir números de WhatsApp con comportamientos abusivos. |
| RN-47 | **NUEVA · ADR-05.** Si la profesional registra un bloqueo cuyo intervalo se cruza con solicitudes PENDIENTES, esas solicitudes se rechazan automáticamente con motivo «horario no disponible», se notifica a la clienta y se registra en auditoría, todo en la misma transacción. La decisión es **irreversible**: eliminar el bloqueo no reactiva la solicitud. Las citas CONFIRMADAS se protegen según HU-05. |

## 7.2 Modalidad de confirmación

| ID | Regla |
|---|---|
| RN-10 | La modalidad predeterminada para nuevos negocios es **manual**. |
| RN-11 | La profesional puede cambiar entre confirmación manual y automática desde el panel. |
| RN-12 | Los cambios de modalidad se aplican solo a nuevas solicitudes y no modifican las que ya están pendientes. |
| RN-13 | La confirmación de una cita es responsabilidad exclusiva del backend, tras validar reglas y disponibilidad. |

## 7.3 Disponibilidad y agenda

| ID | Regla |
|---|---|
| RN-14 | La duración del servicio determina el intervalo necesario para la cita. |
| RN-15 | Una cita confirmada bloquea el intervalo correspondiente en la agenda. |
| RN-16 | El sistema no permite confirmar dos citas que se superpongan. |
| RN-17 | Los horarios de atención, excepciones y bloqueos se respetan en las consultas de disponibilidad. |

## 7.4 Cancelaciones

| ID | Regla |
|---|---|
| RN-18 | La clienta puede cancelar directamente una cita confirmada cuando falten **dos horas o más** para su inicio. |
| RN-19 | La cancelación debe pedir confirmación a la clienta antes de ejecutarse. |
| RN-20 | Una cancelación válida cambia la cita a CANCELADA, libera el intervalo y notifica a la clienta. |
| RN-21 | Cuando falten **menos de dos horas**, la clienta no puede cancelar directamente: genera una solicitud de cancelación para revisión de la profesional. |
| RN-22 | Mientras no se resuelva la solicitud de cancelación tardía, la cita sigue CONFIRMADA y el intervalo permanece bloqueado. |
| RN-23 | La profesional decide desde el panel si libera o no el horario. |
| RN-24 | Si libera el horario, la cita pasa a CANCELADA, se libera el intervalo y se notifica a la clienta. |
| RN-25 | Si no libera el horario, la cita permanece CONFIRMADA y sigue ocupando el intervalo. |
| RN-26 | El sistema registra las solicitudes de cancelación y las decisiones de la profesional. |

## 7.5 Reprogramaciones

| ID | Regla |
|---|---|
| RN-27 | La clienta puede solicitar la reprogramación de una cita confirmada. |
| RN-28 | **🔄 ADR-04.** Cada cita permite como máximo **una reprogramación completada** por la clienta. El concepto «intento» se cuenta solo cuando el backend completa exitosamente la actualización; no equivale a número de solicitudes. |
| RN-29 | El sistema registra cada solicitud de reprogramación y su resultado. |
| RN-30 | Cada cita permite como máximo una reprogramación completada por la clienta. |
| RN-31 | El intento se consume únicamente cuando el backend completa exitosamente la actualización de fecha y hora. |
| RN-32 | Las solicitudes rechazadas, pendientes o que no puedan completarse por falta de disponibilidad **no consumen** el intento. |
| RN-33 | Una vez consumido el intento, la clienta debe comunicarse directamente con la profesional para otro cambio. |
| RN-49 | **NUEVA · ADR-04.** Cuando falten menos de **dos horas** para el inicio, la reprogramación solicitada por la clienta requiere aprobación de la profesional desde el panel. La cita conserva su horario original y el intervalo sigue bloqueado hasta la resolución. |

## 7.6 Recordatorios

| ID | Regla |
|---|---|
| RN-34 | El sistema envía un recordatorio automático **tres horas antes** del inicio de cada cita confirmada. Si la cita se crea con menos de tres horas de anticipación, no se programa un recordatorio en el pasado: se omite o se envía de inmediato según configuración (ADR-10). |
| RN-35 | No se envían recordatorios para citas canceladas. |
| RN-36 | Si una cita se reprograma antes del envío, se cancela el task anterior y se usa la fecha y hora actualizadas. |
| RN-37 | El sistema registra el resultado del envío de cada recordatorio. |

## 7.7 Servicios especiales

| ID | Regla |
|---|---|
| RN-38 | Una solicitud de «Otros servicios» debe ser evaluada por la profesional antes de permitir una reserva. |
| RN-39 | Para aprobar, la profesional debe establecer obligatoriamente duración estimada y precio. |
| RN-40 | Para rechazar, debe proporcionar un mensaje personalizado obligatorio. |
| RN-41 | La aprobación del servicio no genera una cita ni bloquea la agenda. |
| RN-42 | El servicio aprobado permanece asociado a la solicitud que lo originó y no se incorpora automáticamente al catálogo general. |
| RN-43 | La reserva de un servicio especial aprobado sigue las mismas reglas de disponibilidad y modalidad de confirmación que las demás reservas. |
| RN-48 | **NUEVA · ADR-06.** La aprobación de un servicio especial es vigente durante **72 horas** desde `fecha_aprobacion`. Al vencer pasa a EXPIRADA, se notifica a la clienta y no permite iniciar una reserva. |

## 7.8 Integridad de las operaciones

| ID | Regla |
|---|---|
| RN-44 | El backend es la única capa autorizada para confirmar, cancelar, reprogramar y modificar el estado de las citas. |
| RN-45 | Las operaciones de confirmación protegen la integridad de la agenda frente a solicitudes simultáneas (transacciones, bloqueo por negocio y *exclusion constraint*). |
| RN-46 | La IA no puede ejecutar operaciones que omitan las validaciones del sistema. |

---

## Reglas transversales de aceptación

| ID | Regla |
|---|---|
| RT-01 | Todas las operaciones relacionadas con citas se validan en el backend. El frontend y la IA no pueden omitir estas validaciones. |
| RT-02 | El sistema impide que dos citas confirmadas ocupen intervalos superpuestos. |
| RT-03 | Una solicitud pendiente no equivale a una cita confirmada. El horario se bloquea solo al confirmar. |
| RT-04 | Las solicitudes pendientes expiran a las 12 horas sin resolución. |
| RT-05 | Una clienta no puede tener más de tres solicitudes pendientes simultáneamente. |
| RT-06 | La modalidad manual es la predeterminada; los cambios aplican solo a nuevas solicitudes. |
| RT-07 | Cancelación ordinaria: Clienta puede cancelar directamente si faltan dos horas o más, previa confirmación. |
| RT-08 | Cancelación tardía: con menos de dos horas requiere decisión de la profesional; la cita permanece confirmada y bloqueada. |
| RT-09 | Reprogramación: como máximo una completada por cita; se registra y valida antes de modificar. |
| RT-10 | Recordatorios: tres horas antes, siempre que la cita siga confirmada y no cancelada; fuera de la ventana de 24 h se usan plantillas (ADR-10). |
| RT-11 | Servicios especiales: la aprobación no equivale a reserva; duración y precio los define la profesional; vigencia de 72 h (ADR-06). |
| RT-12 | Protección de datos: la información de cada clienta está asociada al negocio correspondiente y no se expone a otras clientas. |
| RT-13 | Las acciones importantes quedan registradas para consultar cambios y resultados. |
| RT-14 | Las respuestas del asistente no afirman que una cita está confirmada, cancelada o reprogramada hasta que el backend haya completado la operación. |
