# 09 — API y contratos

## 1. Convenciones generales

- Base: `/api/v1/`. Versión en la URL; un cambio rompiente implica `/api/v2/`.
- Estilo REST, recursos en plural, JSON.
- Autenticación: token (JWT o sesión de Django) en `Authorization`.
- **El negocio se resuelve desde la profesional autenticada**, nunca se envía `negocio_id` en la URL ni en el cuerpo. RLS aplica la restricción (ADR-02).
- Métodos: `GET` (leer), `POST` (crear/acciones), `PATCH` (editar parcial), `DELETE` (desactivar/borrar según recurso).
- Las acciones de negocio se modelan como subrecursos: `POST /booking-requests/{id}/approve`.
- El backend **nunca** acepta un campo `estado` desde el frontend/IA para confirmar citas (RN-44).

## 2. Formato de errores

```json
{
  "error": {
    "code": "SLOT_NOT_AVAILABLE",
    "message": "El horario solicitado ya no está disponible.",
    "details": { "fecha_hora_solicitada": "2026-12-18T10:00:00-05:00" },
    "request_id": "b1f2c3d4-..."
  }
}
```

| Código HTTP | Uso |
|---|---|
| 200 | Lectura o acción correcta |
| 201 | Recurso creado |
| 204 | Sin contenido |
| 400 | Entrada inválida |
| 401 | Sin autenticar |
| 403 | Sin permiso sobre el negocio |
| 404 | No encontrado (o no visible para el tenant) |
| 409 | Conflicto de negocio: horario ocupado, límite de solicitudes, intento agotado |
| 422 | Error de validación de reglas de negocio |
| 429 | Demasiadas solicitudes |
| 500 | Error interno (con `request_id`) |

Códigos de error relevantes: `SLOT_NOT_AVAILABLE`, `OVERLAPPING_APPOINTMENT`, `MAX_PENDING_REQUESTS`, `REQUEST_EXPIRED`, `RESCHEDULE_ATTEMPT_USED`, `SPECIAL_SERVICE_NOT_APPROVED`, `SPECIAL_SERVICE_EXPIRED`, `LATE_CANCELLATION_REQUIRES_REVIEW`, `DUPLICATE_SERVICE_NAME`, `TENANT_MISMATCH`.

## 3. Paginación y filtros

`GET ...?page=1&page_size=20&estado=PENDIENTE&fecha_desde=...&fecha_hasta=...`

```json
{ "count": 42, "next": "...", "previous": null, "results": [] }
```

Los filtros por fecha se interpretan en `America/Bogota` y se devuelven en ISO 8601 con offset.

## 4. Idempotencia

- Las `POST` que mutan estado aceptan `Idempotency-Key`; repetir la misma clave devuelve el resultado original.
- El webhook de WhatsApp usa `MENSAJE.identificador_externo` como clave natural de idempotencia.
- Las respuestas de error 409/422 no se consideran exitosas y pueden repetirse sin efecto.

## 5. Catálogo de endpoints

### Autenticación y negocio

| Método | Ruta | HU / propósito |
|---|---|---|
| POST | `/auth/login` | Inicio de sesión |
| POST | `/auth/logout` | Cierre de sesión |
| GET | `/auth/me` | Profesional autenticada y negocio |
| GET | `/business/settings` | Modalidad y zona horaria |
| PATCH | `/business/settings` | Cambiar modalidad (ADR-03, HU-19) |

### Servicios

| Método | Ruta | HU |
|---|---|---|
| GET / POST | `/services` | HU-01, catálogo |
| GET / PATCH | `/services/{id}` | HU-02 |
| POST | `/services/{id}/activate` · `/deactivate` | HU-03 |

### Horarios y bloqueos

| Método | Ruta | HU |
|---|---|---|
| GET / POST | `/schedule/hours` | HU-04 |
| GET / PATCH / DELETE | `/schedule/hours/{id}` | HU-04 |
| GET / POST | `/schedule/blocks` | HU-05, RN-47 |
| GET / DELETE | `/schedule/blocks/{id}` | HU-05 |

### Disponibilidad y reservas

| Método | Ruta | HU |
|---|---|---|
| GET | `/availability?service_id=&date=` | HU-06 |
| GET / POST | `/booking-requests` | HU-09 |
| GET | `/booking-requests/{id}` | Detalle |
| POST | `/booking-requests/{id}/approve` | HU-10, RN-06 |
| POST | `/booking-requests/{id}/reject` | HU-10 |

### Citas

| Método | Ruta | HU |
|---|---|---|
| GET | `/appointments?fecha_desde=&fecha_hasta=` | HU-13, HU-16, HU-17 |
| GET | `/appointments/{id}` | HU-18 |
| POST | `/appointments/{id}/cancel` | HU-11, RN-18…20 |
| POST | `/appointments/{id}/reschedule-request` | HU-12, ADR-04 |

### Cancelaciones y reprogramaciones tardías

| Método | Ruta | HU |
|---|---|---|
| GET | `/late-cancellation-requests` | HU-26 |
| POST | `/late-cancellation-requests/{id}/release` | RN-24 |
| POST | `/late-cancellation-requests/{id}/keep` | RN-25 |
| GET | `/reschedule-requests` | ADR-04 |
| POST | `/reschedule-requests/{id}/approve` · `/reject` | RN-49 |

### Clientas

| Método | Ruta | HU |
|---|---|---|
| GET | `/clients` | HU-08 |
| GET / PATCH | `/clients/{id}` | HU-08, ADR-08 |
| POST | `/clients/{id}/restrict` | RN-09 |

### Servicios especiales

| Método | Ruta | HU |
|---|---|---|
| GET / POST | `/special-service-requests` | HU-22 |
| GET | `/special-service-requests/{id}` | HU-23 |
| POST | `/special-service-requests/{id}/approve` | HU-23, ADR-06 |
| POST | `/special-service-requests/{id}/reject` | HU-24 |

### Panel, conversaciones, notificaciones y auditoría

| Método | Ruta | HU |
|---|---|---|
| GET | `/dashboard/summary` | HU-16 |
| GET | `/conversations` · `/conversations/{id}/messages` | HU-15 |
| POST | `/conversations/{id}/handoff` | Derivación a profesional |
| GET | `/notifications` | HU-20, HU-21 |
| GET | `/audit-log` | RT-13 |

### Webhook

| Método | Ruta | Propósito |
|---|---|---|
| GET | `/webhooks/whatsapp` | Verificación de Meta |
| POST | `/webhooks/whatsapp` | Mensajes entrantes; firma + idempotencia + ack inmediato (ADR-10) |

## 6. Generación y sincronización del contrato

```bash
# Backend: generar OpenAPI
python manage.py spectacular --file openapi.yaml --validate

# Frontend: generar tipos TypeScript
npx openapi-typescript ../openapi.yaml -o src/lib/api/schema.d.ts
```

El frontend **no define interfaces duplicadas** de los modelos del backend: las importa de `schema.d.ts`.

## 7. Convenciones para la IA

La IA no consume estos endpoints directamente con privilegios de profesional. Solo puede invocar tools autorizados que el backend expone internamente:

| Tool | Efecto |
|---|---|
| `list_services` | Solo lectura |
| `get_availability` | Solo lectura, calculado en backend |
| `list_upcoming_appointments` | Solo lectura, de la clienta autenticada por número |
| `create_booking_request` | Crea solicitud PENDIENTE; **no confirma** |

Cualquier intento de confirmar, cancelar o reprogramar desde la IA se rechaza y se deriva a la profesional (RT-14, RN-46).
