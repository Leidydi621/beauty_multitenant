# 10 — Pruebas y calidad

## 1. Pirámide de pruebas

| Nivel | Herramientas | Qué cubre |
|---|---|---|
| Unitarias | `pytest`, `pytest-django`, `freezegun` | Servicios de dominio: disponibilidad, transiciones de estado, reglas de tiempo y límites |
| Integración | `pytest-django`, `factory_boy`, `respx` | API + ORM + RLS + Celery en modo eager + webhooks simulados |
| Contrato | `drf-spectacular --validate`, `openapi-typescript` | El OpenAPI generado coincide con el versionado |
| Conversación | Scripts con adaptador IA mock | Intenciones, datos faltantes, aclaraciones, handoff, prompts adversarios |
| E2E | Playwright + MSW | Flujos del panel y experiencia de la profesional |
| Concurrencia | `pytest` con hilos / `transaction.atomic` + `SELECT FOR UPDATE` | Reservas simultáneas y límite de tres solicitudes |

## 2. Cobertura objetivo

- Dominio (`domain/`): **≥ 85 %**.
- Global backend: **≥ 70 %**.
- Flujos críticos del frontend (login, solicitudes, agenda): **100 %** de los escenarios principales.

## 3. Casos críticos obligatorios

| # | Caso | Regla |
|---|---|---|
| 1 | Dos solicitudes simultáneas para el mismo intervalo → solo una confirma | RN-45 |
| 2 | Solicitud pendiente no bloquea la agenda | RN-05, RT-03 |
| 3 | Aprobar solicitud cuyo horario fue ocupado → no confirma y pide otro | RN-06/07 |
| 4 | Expiración automática a las 12 h | RN-03 |
| 5 | Cuarta solicitud pendiente de la misma clienta → 409 | RN-04 |
| 6 | Servicio con duración que no cabe en la franja → no se ofrece | RN-14/17 |
| 7 | Cancelación con 2 h exactas → permitida; con 1 h 59 min → solicitud tardía | RN-18/21 |
| 8 | Cancelación tardía sin resolver mantiene cita CONFIRMADA y bloqueada | RN-22 |
| 9 | Reprogramación fallida por disponibilidad no consume el intento | RN-32 |
| 10 | Reprogramación < 2 h crea solicitud con `requiere_aprobacion=true` | RN-49 |
| 11 | Al reprogramar se cancela y reprograma el task de recordatorio | RN-36 |
| 12 | No se envía recordatorio para cita cancelada | RN-35 |
| 13 | Servicio especial aprobado sin duración/precio → rechazo de la API | RN-39 |
| 14 | Aprobar servicio especial no crea cita ni bloquea | RN-41 |
| 15 | Reserva de servicio especial a las 73 h → `SPECIAL_SERVICE_EXPIRED` | RN-48 |
| 16 | Bloqueo que cruza pendientes → rechazo + notificación + auditoría; borrar bloqueo no reactiva | RN-47 |
| 17 | Webhook duplicado → una sola solicitud y una sola respuesta | ADR-10 |
| 18 | Webhook con firma inválida → 401 y nada encolado | ADR-10 |
| 19 | Cliente del negocio A no puede leer datos del negocio B (RLS) | ADR-02, RT-12 |
| 20 | IA afirma «cita confirmada» sin respuesta del backend → se corrige antes de enviar | RT-14 |
| 21 | Nombre provisional se completa al responder y no se vuelve a preguntar | ADR-08 |
| 22 | Cambio de modalidad no altera solicitudes pendientes existentes | ADR-03 |
| 23 | Cambiar precio del catálogo no altera `precio_acordado` de citas pasadas | HU-02 |
| 24 | Nombres de servicios duplicados con distinta capitalización → 409 | ADR-09 |
| 25 | Precios ficticios no se muestran con entorno de producción | ADR-12 |

## 4. Buenas prácticas

- `freezegun` para todo lo que dependa de reloj (12 h, 72 h, 3 h, 2 h).
- `factory_boy` para construir negocios, clientas, servicios y citas en tests.
- Base de datos de test con RLS activo; los tests de integración usan el mismo rol que producción.
- Los adaptadores externos se inyectan: WhatsApp y LLM siempre se simulan en tests.
- Cada regla RN debe tener al menos un test que la nombre en el título.
- Los tests de concurrencia usan barreras para garantizar que las transacciones se solapen realmente.
- Ningún test depende del orden de ejecución ni de datos persistentes entre ejecuciones.

## 5. Checklist antes del piloto

- [ ] Todas las reglas RN-01…RN-49 tienen test.
- [ ] Pruebas de concurrencia en verde.
- [ ] RLS verificado con dos negocios reales de prueba.
- [ ] Plantillas de WhatsApp configuradas y probadas con el número real.
- [ ] Precios reales cargados y `SHOW_FAKE_PRICES=false`.
- [ ] Recordatorios probados con citas a 3 h, a 2 h y reprogramadas.
- [ ] Política de retención de datos revisada.
- [ ] Logs y auditoría consultables.
- [ ] Plan de reversión (rollback de migraciones y deploy anterior).
