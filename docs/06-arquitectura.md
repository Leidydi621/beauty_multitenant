# 06 — Arquitectura

## 1. Visión general

Arquitectura cliente-servidor basada en API REST. El **backend posee el dominio**: reglas de negocio, disponibilidad, estados y operaciones. El frontend y la IA son consumidores; ninguno puede confirmar una cita.

```mermaid
flowchart TB
    C[Clienta] --> W[WhatsApp Cloud API]
    W -->|webhook firmado| WH[Webhook Django]
    P[Profesional] --> FE[Frontend React + TS + Tailwind]
    FE -->|HTTPS /api/v1| API[Backend Django + DRF]
    WH --> API
    API --> DB[(PostgreSQL + RLS)]
    API --> R[(Redis / Upstash)]
    WH --> R
    R --> WK[Celery Worker + Beat]
    WK --> DB
    WK --> W
    API --> PORT[Puerto de IA]
    PORT --> LLM[Proveedor LLM]
    API --> W
```

## 2. Capas y responsabilidades

| Capa | Responsabilidad | No hace |
|---|---|---|
| Frontend (React + TS + Tailwind) | Panel administrativo, formularios, agenda, bandejas | Validar reglas de negocio definitivas, acceder a BD, confirmar citas |
| API (Django REST Framework) | Autenticación, autorización, validación de entradas, serialización | Contener lógica de dominio compleja (va en `services/`) |
| Dominio (`services/`) | Reglas de negocio, disponibilidad, transiciones de estado, auditoría | Depender de HTTP o de la IA |
| Persistencia (Django ORM + PostgreSQL + RLS) | Modelos, migraciones, constraints, aislamiento | Decidir reglas |
| Integraciones | WhatsApp, LLM, Celery | Modificar el estado de citas por su cuenta |
| Tareas asíncronas (Celery) | Recordatorios, expiraciones, reintentos de envío | Confirmar reservas sin pasar por el dominio |

### Estructura sugerida del backend

```text
backend/
  config/            # settings, urls, celery, middleware de tenant
  apps/
    accounts/        # USUARIO, auth, login/logout/me
    businesses/      # NEGOCIO, modalidad, zona horaria
    clients/         # CLIENTA, historial, restricción de números
    catalog/         # SERVICIO
    scheduling/      # HORARIO_ATENCION, BLOQUEO_AGENDA, disponibilidad
    bookings/        # SOLICITUD_RESERVA, CITA, cancelaciones, reprogramaciones
    special_services/# SOLICITUD_SERVICIO_ESPECIAL
    conversations/   # CONVERSACION, MENSAJE, intenciones, handoff
    notifications/   # NOTIFICACION, plantillas, envíos
    audit/           # REGISTRO_AUDITORIA
    integrations/
      whatsapp/      # webhook, firma, idempotencia, cliente de envío
      ai/            # puerto, adaptador mock, adaptador real
  domain/            # servicios puros de negocio (sin framework)
  tests/
```

### Estructura sugerida del frontend

```text
frontend/src/
  app/               # router, providers, layout
  features/
    auth/
    dashboard/
    services/
    schedule/
    clients/
    booking-requests/
    appointments/
    special-services/
    late-cancellations/
    settings/
  components/        # componentes compartidos
  hooks/
  lib/api/           # cliente HTTP + tipos generados desde OpenAPI
  mocks/             # MSW para desarrollo sin backend
```

## 3. Flujo de una petición

1. El frontend envía `Authorization` (JWT o sesión) a `/api/v1/...`.
2. El middleware autentica, resuelve el negocio y ejecuta `SET LOCAL app.tenant_id = <negocio_id>`; RLS filtra todas las consultas.
3. El serializador valida la entrada.
4. La vista delega en un servicio de dominio.
5. El servicio valida reglas, usa transacciones y bloqueos, y escribe auditoría.
6. La respuesta se serializa; las operaciones que impactan a la clienta encolan notificaciones.

## 4. Aislamiento (ADR-02)

```sql
-- política RLS por tabla tenant
CREATE POLICY tenant_isolation ON cita
  USING (negocio_id = current_setting('app.tenant_id')::bigint)
  WITH CHECK (negocio_id = current_setting('app.tenant_id')::bigint);
```

- Aplicación: middleware HTTP + contexto explícito en cada tarea Celery.
- El rol de BD de la aplicación **no** tiene `BYPASSRLS`.
- Manager de Django que filtra por negocio como defensa adicional.
- Tests que intenten acceder al negocio A autenticados como negocio B deben fallar.

## 5. Integración con WhatsApp

- **Recepción:** `POST/GET /api/v1/webhooks/whatsapp`. El `GET` responde al reto de verificación con el token configurado; el `POST` verifica `X-Hub-Signature-256` antes de encolar.
- **Ack inmediato:** responder `200` sin esperar al procesamiento (evita timeouts por arranques en frío de Render).
- **Idempotencia:** `MENSAJE.identificador_externo` único; un webhook repetido no crea segunda solicitud ni respuesta duplicada.
- **Envío:** texto libre dentro de la ventana de 24 h; fuera de ella, plantilla configurable (ADR-10).
- **Registro:** `NOTIFICACION` guarda tipo, contenido, plantilla, fecha programada, fecha de envío, estado e intentos.

Plantillas previstas (nombres reales se completan al obtener acceso a Meta):

| Evento | Plantilla |
|---|---|
| Solicitud recibida | `solicitud_pendiente` |
| Reserva aprobada | `reserva_aprobada` |
| Reserva rechazada | `reserva_rechazada` |
| Cancelación confirmada | `cancelacion_confirmada` |
| Recordatorio 3 h | `recordatorio_cita` |
| Cita reprogramada | `cita_reprogramada` |
| Servicio especial aprobado | `especial_aprobado` |
| Servicio especial rechazado | `especial_rechazado` |

## 6. Integración con IA (ADR-07)

- La IA queda detrás de un puerto: `IntentClassifier`, `SlotExtractor`, `ResponseComposer`.
- Tools disponibles: **consultar servicios**, **consultar disponibilidad**, **consultar próximas citas**, **crear solicitud pendiente**. No existen tools de confirmación, cancelación ni reprogramación directa.
- El adaptador mock se usa en desarrollo y tests; el proveedor real se conecta en M4.
- Los datos que devuelve la IA se tratan como **no confiables** y se revalidan en el backend antes de ejecutar cualquier operación.
- Se prueban instrucciones adversarias para evitar que la IA afirme una cita confirmada sin respuesta del backend (RT-14).
- Para el handoff a la profesional, `CONVERSACION.estado = DERIVADA`.

## 7. Tareas asíncronas (Celery + Redis)

| Tarea | Programación | Regla |
|---|---|---|
| `expire_booking_requests` | Beat, cada minuto | RN-03 (12 h) |
| `expire_special_services` | Beat, cada hora | RN-48 (72 h) |
| `send_appointment_reminder` | `eta` = cita − 3 h | RN-34 a RN-37 |
| `send_notification` | Encola por evento | HU-20 |
| `process_whatsapp_webhook` | Encola al recibir | ADR-10 |

Al reprogramar, se cancela el task de recordatorio anterior y se programa uno nuevo con la fecha actualizada (RN-36). Los reintentos son controlados y no generan notificaciones duplicadas.

## 8. Infraestructura y entornos

| Componente | Plataforma | Uso |
|---|---|---|
| Frontend | Vercel o Cloudflare Pages | Deploy automático desde GitHub, CDN |
| Backend + Worker | Render | API y Celery |
| Base de datos | Neon (PostgreSQL) | 1 GB gratuito, multitenancy |
| Broker | Upstash Redis | `rediss://` con TLS |

Entornos: `local`, `test`, `staging`, `production`. Cada uno con sus variables y su propiotenant de prueba. Nunca se comparten credenciales entre entornos.

Variables de entorno principales:

```text
DATABASE_URL
REDIS_URL
SECRET_KEY
WHATSAPP_ACCESS_TOKEN
WHATSAPP_PHONE_NUMBER_ID
WHATSAPP_WEBHOOK_VERIFY_TOKEN
WHATSAPP_APP_SECRET
AI_PROVIDER
AI_API_KEY
AI_MODEL
WHATSAPP_TEMPLATE_<EVENTO>
TIME_ZONE=America/Bogota
SHOW_FAKE_PRICES=false
```

## 9. Seguridad

- [x] Autenticación y autorización en rutas administrativas.
- [x] Verificación de firma del webhook (`X-Hub-Signature-256`).
- [x] Validación de entradas en serializadores.
- [x] RLS por negocio + manager de Django.
- [x] Idempotencia de webhooks.
- [x] Operaciones críticas dentro de transacciones con bloqueo por negocio.
- [x] Contraseñas hasheadas (Django) y secretos fuera del repositorio.
- [x] Logs estructurados sin datos sensibles (números enmascarados).
- [ ] Política de retención y consentimiento de datos de WhatsApp (ver [12-pendientes-y-riesgos.md](12-pendientes-y-riesgos.md)).

## 10. Observabilidad

- Logs estructurados con `request_id`, `negocio_id`, `clienta_id` y tipo de evento.
- Registro de auditoría para toda operación relevante (RT-13).
- Métricas: latencia de webhook, tasa de fallos de envío, solicitudes expiradas, citas confirmadas por modalidad.
- Alertas: fallos repetidos de Meta, tasks de Celery fallidos, crecimiento de solicitudes pendientes.
