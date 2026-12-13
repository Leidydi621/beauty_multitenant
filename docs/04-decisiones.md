# 04 — Decisiones de arquitectura y producto (ADR)

Registro de decisiones. Cada ADR es definitivo salvo que se escriba uno nuevo que lo reemplace (nunca se edita el histórico). Toda decisión nueva debe reflejarse en [03-reglas-de-negocio.md](03-reglas-de-negocio.md), [05-modelo-de-datos.md](05-modelo-de-datos.md) y [09-api-y-contratos.md](09-api-y-contratos.md) cuando corresponda.

---

## ADR-01 — Stack tecnológico

**Contexto.** Se necesita una arquitectura cliente-servidor con API REST, lógica de negocio centralizada, tareas programadas y un panel web.

**Decisión.**

| Capa | Tecnología |
|---|---|
| Backend | Python + Django + Django REST Framework |
| Datos | PostgreSQL |
| Tareas | Celery + Redis |
| Frontend | React + TypeScript + Tailwind CSS |
| Mensajería | WhatsApp Business Cloud API |
| IA | API de LLM con tool-calling, detrás de un puerto |

**Consecuencias.** El backend concentra reglas y validaciones; el frontend es un consumidor de API. Se usa `DecimalField` para dinero y `DateTimeField` con zona horaria. Resulta fácil incorporar proveedores de IA o canales alternativos sin tocar el dominio.

---

## ADR-02 — Aislamiento por negocio con RLS desde el MVP

**Contexto.** El MER original solo tenía `negocio_id` en 7 de 15 entidades. El proyecto es mono-negocio en el MVP pero pretende evolucionar a SaaS; RT-12 exige que los datos de una clienta no se expongan a otra.

**Decisión.** Todas las tablas con datos de un negocio llevan `negocio_id` (incluye citas, solicitudes, conversaciones, mensajes y notificaciones). Se activa **Row Level Security en PostgreSQL desde el MVP** mediante la variable de sesión `app.tenant_id`.

**Consecuencias.**

- Middleware HTTP fija `SET LOCAL app.tenant_id` desde la profesional autenticada.
- Las tareas de Celery deben fijar el mismo contexto antes de consultar.
- El rol de base de datos usado por la aplicación no tiene `BYPASSRLS`.
- Se mantiene además un manager/queryset de Django que filtra por negocio como segunda línea.
- Las *exclusion constraints* por intervalo se definen por negocio, lo cual exige la columna en la tabla.
- Coste: algo más de configuración, pero evita una migración peligrosa al pasar a SaaS.

---

## ADR-03 — Modalidad de confirmación por defecto y fotografía de la configuración

**Contexto.** Había que decidir la modalidad inicial y cómo reaccionar ante cambios de configuración.

**Decisión.** Todo negocio nace en modalidad **manual**. Cada `SOLICITUD_RESERVA` guarda `modalidad_confirmacion` como foto del momento de creación. Un cambio de modalidad afecta solo a solicitudes nuevas.

**Consecuencias.** No se puede alterar el flujo de una solicitud ya abierta; el panel debe mostrar la modalidad vigente; las pruebas deben cubrir el cambio con solicitudes pendientes preexistentes.

---

## ADR-04 — Reprogramación híbrida según antelación

**Contexto.** RN-28 a RN-32, HU-12 y el ejemplo del MER se contradecían: unas describían reprogramación automática, otras aprobación por la profesional. Existía además la decisión pendiente sobre reprogramaciones con menos de dos horas.

**Decisión.**

- Si faltan **≥ 2 horas**: la reprogramación se aplica automáticamente si el nuevo intervalo está disponible.
- Si faltan **< 2 horas**: se crea una solicitud de reprogramación que requiere aprobación de la profesional desde el panel (RN-49).
- En ambos casos la cita conserva su horario original y sigue bloqueada hasta completarse.
- El «intento» se consume solo al completar con éxito; los fallos no lo consumen.

**Consecuencias.** `SOLICITUD_REPROGRAMACION.requiere_aprobacion` se calcula por antelación. Se reescribe RN-28, se agrega RN-49 y se ajusta HU-12. El panel necesita una bandeja de reprogramaciones tardías.

**Descartado.** Aprobación para todas las reprogramaciones (añade fricción innecesaria) y reprogramación siempre automática (deja a la profesional sin control en el último momento).

---

## ADR-05 — Bloqueos que se cruzan con solicitudes pendientes

**Contexto.** HU-05 protegía las citas confirmadas ante bloqueos, pero no definía qué hacer con solicitudes PENDIENTES. Era la decisión pendiente #3 del documento de HUs.

**Decisión.** Al crear un bloqueo, el backend encuentra las solicitudes PENDIENTES cuyo intervalo `[fecha_hora_solicitada, + duración del servicio)` se cruza con el bloqueo y, en la misma transacción, las marca RECHAZADAS con motivo «horario no disponible», registra `fecha_resolución`, escribe auditoría y notifica a la clienta. La decisión es irreversible: eliminar el bloqueo no reactiva la solicitud.

**Consecuencias.** RN-47 nueva y criterio 7 en HU-05. Las notificaciones y la auditoría forman parte de la transacción del bloqueo. Se libera el cupo de tres solicitudes por clienta.

**Descartado.** Dejarlas pendientes hasta que fallen al aprobar (la clienta espera hasta 12 h para un «no») e impedir el bloqueo (la profesional pierde la capacidad de bloquear su agenda, que es justo el propósito de HU-05).

---

## ADR-06 — Vigencia de 72 horas para servicios especiales aprobados

**Contexto.** El MER fijaba 72 h, pero el documento de HUs lo dejaba pendiente.

**Decisión.** Al aprobar un servicio especial se registra `fecha_expiracion = fecha_aprobacion + 72 h`. Al vencer, pasa a EXPIRADA, se notifica a la clienta y no se puede iniciar la reserva. Solo se puede reservar en estado SERVICIO_APROBADO y vigente.

**Consecuencias.** RN-48 nueva; HU-23 y HU-25 ajustadas; tarea de Celery que expira solicitudes; el estado EXPIRADA se agrega a la máquina de estados.

---

## ADR-07 — IA detrás de un puerto, con mock primero

**Contexto.** El proveedor de LLM no estaba definido y su integración no debía bloquear backend ni frontend.

**Decisión.** Definir un puerto (`IntentClassifier`, `SlotExtractor`, generador de respuestas) con un adaptador simulado para desarrollo y pruebas. El proveedor real se elige en M4. La IA solo tiene tools de **lectura** y una de **crear solicitud pendiente**; nunca escribe en tablas de citas ni confirma.

**Consecuencias.** Se desarrolla con mock y se cambia el adaptador sin tocar el dominio. Se documentan los tools permitidos y se prueban instrucciones adversarias (prompt injection). Toda respuesta se construye con datos verificados por el backend (RT-14).

---

## ADR-08 — Identidad de clienta y nombre provisional

**Contexto.** HU-07 registra clientas desde el número de WhatsApp, pero el MER exige `nombre NOT NULL` y no estaba claro el origen del nombre.

**Decisión.** El número de WhatsApp se normaliza a formato E.164 y es la identidad de contacto (`UNIQUE (negocio_id, telefono_whatsapp)`). Al primer mensaje se crea la clienta con un **nombre provisional** (el propio teléfono) y `nombre_confirmado = false`. El asistente pregunta el nombre al inicio; al recibirlo se actualiza y se marca `nombre_confirmado = true`. No se vuelve a preguntar en conversaciones futuras.

**Consecuencias.** `CLIENTA.nombre_confirmado` nuevo. `CONVERSACION.estado` incluye `ESPERANDO_NOMBRE`. El panel puede mostrar clientas con nombre pendiente. Se descarta usar el nombre del perfil de WhatsApp como fuente principal, porque la decisión fue preguntarlo.

---

## ADR-09 — Nombre de servicio único por negocio

**Contexto.** HU-01 hablaba de «reglas definidas para el catálogo» que no existían; el MER lo dejaba opcional.

**Decisión.** `UNIQUE (negocio_id, lower(nombre))`, incluyendo servicios inactivos.

**Consecuencias.** Se implementa con `UniqueConstraint(Lower("nombre"), "negocio_id")` en Django. Se valida también en el formulario del panel para mostrar el error antes de enviar. No se permite revivir un nombre duplicado desactivando el otro servicio.

---

## ADR-10 — Plantillas de WhatsApp configurables y ack asíncrono

**Contexto.** WhatsApp solo permite texto libre durante 24 h desde el último mensaje de la clienta. Los recordatorios y resultados suelen caer fuera de esa ventana. Además, los planes gratuitos de Render pueden tener arranques en frío que retrasen la respuesta al webhook.

**Decisión.**

- El webhook responde `200` de inmediato y encola el procesamiento en Celery.
- Los mensajes entrantes se deduplican por `MENSAJE.identificador_externo` (único).
- Los mensajes fuera de la ventana de 24 h se envían mediante **plantillas**, cuyos nombres y locale se guardan en configuración (variables de entorno o tabla de configuración) y se completan cuando se tenga acceso a Meta.
- Se define un mapa evento → plantilla: `solicitud_pendiente`, `reserva_aprobada`, `reserva_rechazada`, `cancelacion_confirmada`, `recordatorio_cita`, `cita_reprogramada`, `especial_aprobado`, `especial_rechazado`.
- La firma `X-Hub-Signature-256` se verifica antes de encolar.

**Consecuencias.** No se bloquea el desarrollo por falta de acceso a Meta; la etapa M4 conecta los nombres reales. Se registran intentos y resultados de envío en `NOTIFICACION`.

---

## ADR-11 — Zona horaria

**Contexto.** Era una decisión pendiente en el documento de HUs.

**Decisión.** Zona horaria del negocio: **`America/Bogota`**. Almacenamiento en UTC con `DateTimeField` timezone-aware; conversión a la zona del negocio para mostrar y calcular disponibilidad, vencimientos de 12 h y 72 h, recordatorios de 3 h y umbral de cancelación/reprogramación de 2 h.

**Consecuencias.** Bogotá no tiene horario de verano, lo que simplifica los cálculos. Los tests de tiempo usan reloj falso (`freezegun`).

---

## ADR-12 — Precios ficticios señalizados por entorno

**Contexto.** Durante desarrollo y pruebas se usan precios ficticios que no deben mostrarse como tarifas reales.

**Decisión.** Los datos de prueba llevan una marca y el sistema tiene una configuración por entorno que impide mostrar precios ficticios en producción.

**Consecuencias.** Antes del piloto se cargan los precios reales y se desactiva la marca; el checklist de despliegue incluye este paso.
