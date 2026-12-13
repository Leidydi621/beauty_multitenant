# 02 — Historias de usuario y criterios de aceptación

> Consolidado del documento original v0.2 (11/11/2026). Las HUs marcadas con **🔄** fueron ajustadas por decisiones posteriores (ver [04-decisiones.md](04-decisiones.md)). Las reglas transversales están en [03-reglas-de-negocio.md](03-reglas-de-negocio.md).

## Convención y prioridades

Formato: *Como [tipo de usuario], quiero [funcionalidad], para [beneficio esperado].*

- **Alta** — indispensable para el MVP.
- **Media** — importante, complementa el producto.
- **Baja** — puede desarrollarse después de lo esencial.

## Resumen

| Épica | Historias | Cantidad |
|---|---|---|
| Gestión de servicios | HU-01 a HU-03 | 3 |
| Horarios y disponibilidad | HU-04 a HU-06 | 3 |
| Gestión de clientas | HU-07 a HU-08 | 2 |
| Gestión de reservas | HU-09 a HU-13 | 5 |
| Asistente conversacional e IA | HU-14 a HU-15 | 2 |
| Panel y notificaciones | HU-16 a HU-21 | 6 |
| Servicios especiales | HU-22 a HU-25 | 4 |
| Cancelaciones tardías | HU-26 | 1 |
| **Total** | **HU-01 a HU-26** | **26** |

---

## Épica 1 — Gestión de servicios

### HU-01. Registrar servicios · Alta

Como profesional, quiero registrar servicios de belleza con su nombre, descripción, duración y precio, para ofrecer información clara sobre los servicios disponibles.

1. Registrar un servicio desde el panel administrativo.
2. El formulario solicita nombre, descripción, duración y precio.
3. Nombre, duración y precio son obligatorios.
4. La duración debe ser un valor positivo.
5. El precio no puede ser negativo.
6. Validar duplicados según las reglas definidas para el catálogo. **🔄 ADR-09:** nombre único por negocio, case-insensitive, incluyendo inactivos.
7. Al guardar, el servicio queda disponible en el catálogo.
8. Los precios de desarrollo/pruebas se identifican como ficticios y no se presentan como tarifas reales en producción (ADR-12).

### HU-02. Editar servicios · Alta

Como profesional, quiero modificar la información de los servicios registrados, para mantener actualizado mi catálogo.

1. Seleccionar un servicio registrado.
2. Modificar nombre, descripción, duración y precio.
3. Los campos cumplen las mismas validaciones que en el registro.
4. Los cambios se reflejan en consultas posteriores al catálogo.
5. Las modificaciones no alteran retroactivamente los datos históricos de citas confirmadas.

### HU-03. Activar y desactivar servicios · Alta

Como profesional, quiero activar o desactivar los servicios de mi catálogo, para controlar cuáles pueden solicitar mis clientas.

1. Cambiar el estado de un servicio.
2. Los servicios activos se consultan y solicitan por WhatsApp.
3. Los inactivos no se ofrecen en nuevas solicitudes.
4. La desactivación no elimina información histórica.
5. Las citas existentes asociadas conservan sus datos.

---

## Épica 2 — Gestión de horarios y disponibilidad

### HU-04. Configurar horarios de atención · Alta

Como profesional, quiero definir mis días y horarios de atención, para establecer los periodos en los que puedo recibir citas.

1. Configurar los días de atención.
2. Establecer una o varias franjas horarias por día.
3. Validar que la hora de finalización sea posterior a la de inicio.
4. Los horarios guardados se usan para calcular disponibilidad.
5. Los días no configurados no ofrecen disponibilidad.

### HU-05. Registrar excepciones y bloqueos de agenda · Alta · 🔄 ADR-05

Como profesional, quiero registrar días u horarios en los que no estaré disponible, para evitar que se generen reservas durante esos periodos.

1. Registrar bloqueos por fecha y rango horario.
2. Registrar días completos o intervalos específicos.
3. Validar que el intervalo sea válido.
4. Los periodos bloqueados no aparecen como disponibles.
5. Los bloqueos no eliminan ni modifican automáticamente citas confirmadas que coincidan con ellos.
6. Si existe una cita confirmada en el intervalo, advertir y evitar una modificación inconsistente.
7. **🔄 Nuevo:** si existen solicitudes PENDIENTES cuyo intervalo se cruza con el bloqueo, se rechazan automáticamente, se notifica a la clienta y se registra en auditoría, dentro de la misma transacción. La decisión es irreversible: eliminar el bloqueo después no reactiva la solicitud.

### HU-06. Consultar disponibilidad · Alta

Como clienta, quiero consultar los horarios disponibles para un servicio, para seleccionar una fecha y hora que se ajuste a mis necesidades.

1. Consultar disponibilidad según el servicio seleccionado.
2. El cálculo considera la duración del servicio.
3. Respeta horarios de atención, excepciones, bloqueos y citas confirmadas.
4. No ofrece intervalos superpuestos con citas confirmadas.
5. La disponibilidad mostrada proviene del backend.
6. La IA no inventa ni supone horarios disponibles.

---

## Épica 3 — Gestión de clientas

### HU-07. Registrar clientas automáticamente · Alta · 🔄 ADR-08

Como sistema, quiero identificar y registrar a las clientas a partir de su número de WhatsApp, para mantener un registro centralizado.

1. Identificar a la clienta mediante el número recibido.
2. Si el número no existe, crear un registro de clienta.
3. Si existe, recuperar su información sin duplicados.
4. Solicitar información adicional cuando sea necesaria.
5. Conservar el número como identificador de contacto.
6. **🔄 Nuevo:** al primer contacto se crea el registro con un nombre provisional y `nombre_confirmado = false`. El asistente pregunta el nombre al inicio; al recibirlo se actualiza y se marca `nombre_confirmado = true`. La clienta no continúa hasta completarlo. En conversaciones posteriores no se vuelve a preguntar.

### HU-08. Consultar información e historial de clientas · Media

Como profesional, quiero consultar la información y el historial de citas de mis clientas, para conocer sus reservas anteriores y actuales.

1. Consultar el listado de clientas en el panel.
2. Consultar los datos básicos de cada clienta.
3. Mostrar las citas asociadas.
4. Distinguir citas confirmadas y canceladas.
5. La información está asociada exclusivamente al negocio correspondiente (ADR-02).

---

## Épica 4 — Gestión de reservas

### HU-09. Solicitar una cita mediante WhatsApp · Alta

Como clienta, quiero solicitar una cita mediante WhatsApp, para reservar sin comunicarme directamente con la profesional.

1. El asistente permite seleccionar un servicio activo.
2. Solicita la fecha y hora deseadas.
3. Si faltan datos, los pide antes de registrar la solicitud.
4. El sistema consulta disponibilidad.
5. La solicitud se registra como PENDIENTE cuando requiere aprobación.
6. Informa a la clienta que su solicitud está pendiente y **no constituye una cita confirmada**.
7. La solicitud queda asociada a la clienta, el servicio y la modalidad vigente al momento de su creación (ADR-03).

### HU-10. Gestionar solicitudes de reserva pendientes · Alta

Como profesional, quiero consultar las solicitudes pendientes, para decidir cuáles aceptar o rechazar.

1. El panel muestra las solicitudes pendientes.
2. Cada solicitud muestra clienta, servicio, fecha y hora solicitadas.
3. La profesional aprueba o rechaza.
4. Al aprobar, el backend valida nuevamente la disponibilidad.
5. Si continúa disponible, la solicitud se convierte en cita confirmada.
6. Si dejó de estar disponible, no se confirma y se informa a la clienta.
7. Las rechazadas actualizan su estado y notifican a la clienta.
8. Las resueltas dejan de aparecer como pendientes.

### HU-11. Cancelar una cita · Alta

Como clienta, quiero cancelar una cita confirmada cuando falten al menos dos horas, para liberar el horario si no puedo asistir.

1. Consultar mis próximas citas.
2. Seleccionar la cita a cancelar.
3. Comprobar cuánto falta para el inicio.
4. Si faltan dos horas o más, permitir cancelación directa.
5. Pedir confirmación antes de cancelar.
6. La cita pasa a CANCELADA.
7. El intervalo se libera.
8. La clienta recibe notificación.
9. La operación queda registrada.

### HU-12. Reprogramar una cita · Alta · 🔄 ADR-04

Como clienta, quiero solicitar un cambio de fecha u hora para una cita confirmada, para adaptar mi reserva a una nueva disponibilidad.

1. Consultar mis próximas citas.
2. Seleccionar una cita confirmada para reprogramar.
3. Comprobar si ya utilizó su único intento de reprogramación (solo se consume al completar con éxito).
4. Si ya se consumió, informar que debe comunicarse directamente con la profesional.
5. Si está disponible, permitir seleccionar nueva fecha y hora.
6. Validar el nuevo intervalo considerando duración, horarios, bloqueos y otras citas.
7. Comprobar disponibilidad antes de modificar.
8. Si es válido, actualizar los datos de la cita.
9. Registrar el intento de reprogramación.
10. Una cita no puede superar una reprogramación completada por la clienta.
11. Notificar a la clienta con los datos actualizados.
12. Si el nuevo horario no está disponible, la cita original se conserva sin cambios.
13. **🔄 Nuevo:** si faltan **menos de dos horas**, la solicitud requiere aprobación de la profesional en el panel; la cita mantiene su horario original y sigue bloqueada hasta la resolución (RN-49).

### HU-13. Consultar próximas citas · Alta

Como clienta, quiero consultar mis próximas citas por WhatsApp, para recordar los servicios programados.

1. Identificar a la clienta por su número.
2. Consultar sus citas futuras.
3. Mostrar nombre del servicio, fecha y hora.
4. Las canceladas no aparecen como reservas activas.
5. Si no hay próximas citas, comunicarlo claramente.

---

## Épica 5 — Asistente conversacional e IA

### HU-14. Interpretar solicitudes en lenguaje natural · Alta

Como clienta, quiero comunicarme con el asistente usando mensajes naturales, para gestionar mis citas sin comandos específicos.

1. Interpretar mensajes sobre servicios y citas.
2. Identificar intenciones: consultar servicios, disponibilidad, reservar, cancelar, reprogramar, consultar próximas citas.
3. Extraer los datos relevantes.
4. Si falta información, pedirla.
5. Si no comprende, pedir aclaración.
6. No inventar información sobre servicios, precios, horarios o disponibilidad.
7. Ejecutar operaciones mediante las funcionalidades autorizadas del backend.

### HU-15. Mantener el contexto de la conversación · Media

Como clienta, quiero que el asistente conserve el contexto, para no repetir información.

1. Conservar el contexto necesario durante la atención.
2. Reconocer respuestas relacionadas con preguntas anteriores.
3. No volver a pedir información ya proporcionada y válida.
4. Si hay ambigüedad, pedir aclaración.
5. El contexto no sustituye las validaciones del backend.
6. La información de una clienta no se mezcla con la de otra.

---

## Épica 6 — Panel administrativo y notificaciones

### HU-16. Visualizar resumen de gestión · Media

Como profesional, quiero visualizar un resumen de mis citas y solicitudes, para conocer el estado general de mi agenda.

1. Mostrar las citas del periodo consultado.
2. Diferenciar confirmadas y canceladas.
3. Mostrar solicitudes pendientes de reserva.
4. Facilitar acceso a la agenda y a las solicitudes que requieren atención.
5. La información se actualiza según los datos del backend.

### HU-17. Consultar y administrar agenda · Alta

Como profesional, quiero consultar mi agenda desde el panel, para conocer citas programadas y espacios disponibles.

1. Mostrar citas organizadas por fecha.
2. Consultar los datos de cada cita.
3. Distinguir visualmente los estados.
4. Reflejar cancelaciones y reprogramaciones.
5. Diferenciar horarios ocupados por citas confirmadas de espacios disponibles.
6. Respetar las reglas de disponibilidad definidas.

### HU-18. Administrar citas desde el panel · Alta

Como profesional, quiero gestionar las citas desde el panel, para resolver situaciones que requieran mi intervención.

1. Consultar el detalle de una cita.
2. Realizar las operaciones administrativas permitidas.
3. Validar las reglas antes de cualquier modificación.
4. Actualizar correctamente estado y disponibilidad.
5. Registrar los cambios.
6. Generar la notificación correspondiente cuando la modificación afecte a la clienta.

### HU-19. Configurar modalidad de confirmación de reservas · Alta

Como profesional, quiero seleccionar la modalidad de confirmación, para decidir si apruebo manualmente o permito confirmación automática.

1. Todo negocio nuevo se crea con modalidad manual por defecto.
2. El panel muestra la modalidad actual.
3. Cambiar entre manual y automática.
4. En manual, las nuevas solicitudes permanecen pendientes.
5. En automática, las nuevas solicitudes se confirman si cumplen reglas y hay disponibilidad.
6. El backend valida disponibilidad antes de confirmar, siempre.
7. Los cambios aplican solo a nuevas solicitudes.
8. Las pendientes conservan la modalidad con la que fueron creadas.
9. Consultar la configuración vigente desde el panel.

### HU-20. Recibir notificaciones de eventos importantes · Alta · 🔄 ADR-10

Como clienta, quiero recibir notificaciones sobre el resultado de mis solicitudes y cambios en mis citas, para mantenerme informada.

1. Notificar aprobación o rechazo de solicitudes.
2. Notificar cancelaciones confirmadas.
3. Comunicar cambios en una cita reprogramada.
4. Los mensajes contienen información clara sobre el evento.
5. Enviar al número de WhatsApp de la clienta.
6. Registrar el resultado de cada envío.
7. Manejar errores sin alterar incorrectamente el estado de la cita.
8. **🔄 Los mensajes fuera de la ventana de 24 h se envían mediante plantillas configurables** (meta de configuración en M4).

### HU-21. Enviar recordatorios automáticos · Alta · 🔄 ADR-10

Como clienta, quiero recibir un recordatorio antes de mi cita, para recordar la fecha y hora.

1. Programar recordatorio 3 horas antes de cada cita confirmada.
2. Enviarlo por WhatsApp (plantilla si está fuera de la ventana de 24 h).
3. No enviar para citas canceladas.
4. Si se reprograma antes del envío, usar la nueva fecha y hora.
5. Registrar el resultado del envío.
6. Errores manejados con reintentos controlados, sin notificaciones duplicadas.
7. **🔄 Definición operativa:** si la cita tiene menos de 3 h de anticipación al crearse, no se programa un recordatorio con fecha pasada; se omite o se envía inmediatamente según configuración. Al reprogramar, se cancela y reprograma el task existente.

---

## Épica 7 — Gestión de servicios especiales

### HU-22. Solicitar un servicio especial · Media

Como clienta, quiero solicitar un servicio que no está en el catálogo mediante «Otros servicios», para consultar si la profesional puede realizarlo.

1. El asistente ofrece la opción «Otros servicios».
2. La clienta describe el servicio.
3. Puede proporcionar detalles adicionales.
4. La solicitud se registra como PENDIENTE DE REVISIÓN.
5. Se envía a la profesional.
6. No se asigna automáticamente duración ni precio.
7. No se consulta disponibilidad ni se bloquea agenda en esta etapa.
8. La clienta recibe confirmación de recepción.

### HU-23. Aprobar un servicio especial · Media · 🔄 ADR-06

Como profesional, quiero aprobar una solicitud especial estableciendo duración y precio, para permitir que la clienta solicite cita.

1. El panel muestra las solicitudes pendientes de revisión.
2. Consultar descripción y detalles.
3. Aprobar la solicitud.
4. Establecer obligatoriamente duración estimada y precio.
5. Duración positiva, precio no negativo.
6. Estado pasa a SERVICIO_APROBADO.
7. Notificar la aprobación a la clienta.
8. El servicio queda asociado exclusivamente a la solicitud que lo originó.
9. No se incorpora automáticamente al catálogo general.
10. La aprobación no crea cita ni bloquea agenda.
11. **🔄 Se registra `fecha_expiracion = aprobación + 72 h` (RN-48).**

### HU-24. Rechazar un servicio especial · Media

Como profesional, quiero rechazar una solicitud especial indicando el motivo con un mensaje personalizado, para comunicar que no puedo realizarlo.

1. Rechazar una solicitud pendiente.
2. Redactar mensaje personalizado obligatorio.
3. No permitir rechazo con mensaje vacío.
4. Estado pasa a SERVICIO_RECHAZADO.
5. Enviar el mensaje por WhatsApp.
6. Registrar decisión y mensaje enviado.
7. La solicitud rechazada no permite continuar al proceso de reserva.

### HU-25. Reservar un servicio especial aprobado · Media · 🔄 ADR-06

Como clienta, quiero solicitar una cita para un servicio especial aprobado, para reservar un horario.

1. Continuar solo si el estado es SERVICIO_APROBADO **y no ha expirado** (72 h).
2. Solicitar fecha y hora.
3. Consultar disponibilidad con la duración definida por la profesional.
4. Seguir la modalidad de confirmación configurada.
5. Si es manual, queda pendiente de aprobación.
6. Si es automática, se confirma tras validar disponibilidad.
7. El intervalo se bloquea solo cuando la cita queda confirmada.
8. Precio y duración corresponden a los definidos para esa solicitud.
9. El servicio no se agrega al catálogo general.

---

## Épica 8 — Gestión de cancelaciones tardías

### HU-26. Solicitar cancelación con menos de dos horas · Alta

Como clienta, quiero solicitar la cancelación cuando falten menos de dos horas, para comunicar que no podré asistir y permitir que la profesional decida si libera el horario.

1. Detectar que faltan menos de dos horas.
2. No permitir cancelación directa.
3. Ofrecer envío de solicitud de cancelación a la profesional.
4. Registrar como PENDIENTE DE REVISIÓN.
5. La cita conserva estado CONFIRMADA mientras no se resuelva.
6. El intervalo permanece bloqueado.
7. La profesional recibe la solicitud en el panel.
8. Puede decidir si libera o no el horario.

**Cuando libera el horario:**

9. La cita pasa a CANCELADA.
10. Se libera el intervalo.
11. Se notifica a la clienta.
12. Se registra la decisión.

**Cuando no libera el horario:**

13. La cita permanece CONFIRMADA.
14. El intervalo sigue bloqueado.
15. Se registra la decisión.
16. La clienta recibe notificación con el resultado.

---

## Decisiones cerradas en las HUs (pendientes originales)

El documento original dejaba cuatro puntos abiertos. Quedaron resueltos así:

| Pendiente original | Resolución |
|---|---|
| Reprogramaciones con menos de dos horas | Aprobación desde el panel (ADR-04 / RN-49) |
| Vigencia de servicios especiales aprobados | 72 horas (ADR-06 / RN-48) |
| Solicitudes pendientes al modificar disponibilidad | Rechazar, notificar y auditar (ADR-05 / RN-47) |
| Zona horaria del negocio | `America/Bogota`, almacenamiento UTC (ADR-11) |
