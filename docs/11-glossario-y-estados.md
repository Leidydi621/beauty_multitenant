# 11 — Glosario y estados

## 1. Glosario

| Término | Definición |
|---|---|
| Negocio | Profesional independiente que usa la plataforma. Unidad de aislamiento de datos (tenant). |
| Usuario | Credencial de la profesional que administra un negocio. Relación 1:1 con NEGOCIO. |
| Clienta | Persona identificada por su número de WhatsApp, registrada de forma independiente por negocio. |
| Servicio | Item activo del catálogo con nombre, duración y precio. |
| Servicio especial | Solicitud «Otros servicios» evaluada por la profesional; tiene duración y precio propios, no entra al catálogo. |
| Solicitud de reserva | Intención de cita. Puede estar pendiente, aprobada, rechazada o expirada. **No bloquea la agenda.** |
| Cita | Reserva confirmada. **Sí bloquea** el intervalo `[inicio, fin)`. |
| Bloqueo | Intervalo que la profesional marca como no disponible. |
| Modalidad | Manual (aprobación en panel) o automática (confirma si cumple reglas). Se guarda como foto en la solicitud. |
| Antelación | Tiempo entre el momento actual y el inicio de la cita. Umbral: 2 h para cancelación y reprogramación. |
| Tenant | Sinónimo de negocio a efectos de aislamiento. |
| RLS | Row Level Security de PostgreSQL; filtra filas por `app.tenant_id`. |
| Tool | Función autorizada que la IA puede invocar. Solo lectura y creación de solicitud pendiente. |
| Handoff | Derivación de la conversación a intervención humana (`CONVERSACION.estado = DERIVADA`). |
| `precio_acordado` | Precio guardado en la cita al confirmar; inmune a cambios posteriores del catálogo. |

## 2. Máquinas de estado

### Solicitud de reserva

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE: creación (manual)
    [*] --> APROBADA: creación (automática con disponibilidad)
    PENDIENTE --> APROBADA: aprobación en panel (RN-06)
    PENDIENTE --> RECHAZADA: rechazo o bloqueo RN-47
    PENDIENTE --> EXPIRADA: 12 h sin resolución (RN-03)
    APROBADA --> [*]: genera CITA (1:0..1)
    RECHAZADA --> [*]
    EXPIRADA --> [*]
```

### Cita

```mermaid
stateDiagram-v2
    [*] --> CONFIRMADA: backend valida y confirma
    CONFIRMADA --> CONFIRMADA: reprogramación (cambian fecha/hora)
    CONFIRMADA --> CANCELADA: cancelación directa o liberación tardía
    CANCELADA --> [*]
```

### Solicitud de cancelación tardía

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE_REVISION: antelación < 2 h
    PENDIENTE_REVISION --> LIBERADA: profesional libera (RN-24)
    PENDIENTE_REVISION --> NO_LIBERADA: profesional no libera (RN-25)
    LIBERADA --> [*]
    NO_LIBERADA --> [*]
```

### Solicitud de reprogramación

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE: creación
    PENDIENTE --> COMPLETADA: disponible y aprobada si aplica
    PENDIENTE --> RECHAZADA: decisión de la profesional
    PENDIENTE --> NO_DISPONIBLE: sin disponibilidad (no consume intento)
    COMPLETADA --> [*]
    RECHAZADA --> [*]
    NO_DISPONIBLE --> [*]
```

### Solicitud de servicio especial

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE_DE_REVISION: clienta solicita «Otros servicios»
    PENDIENTE_DE_REVISION --> SERVICIO_APROBADO: duración + precio (RN-39)
    PENDIENTE_DE_REVISION --> SERVICIO_RECHAZADO: mensaje obligatorio (RN-40)
    SERVICIO_APROBADO --> EXPIRADA: 72 h (RN-48)
    SERVICIO_APROBADO --> [*]: reserva posterior independiente
    SERVICIO_RECHAZADO --> [*]
    EXPIRADA --> [*]
```

### Conversación

```mermaid
stateDiagram-v2
    [*] --> ESPERANDO_NOMBRE: primer contacto
    ESPERANDO_NOMBRE --> BOT: nombre confirmado (ADR-08)
    BOT --> BOT: intención en curso con contexto
    BOT --> DERIVADA: requiere intervención humana
    BOT --> CERRADA: fin de la atención
    DERIVADA --> CERRADA: resuelta por la profesional
```

### Notificación

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE: evento o recordatorio programado
    PENDIENTE --> ENVIADA: entrega confirmada
    PENDIENTE --> FALLIDA: error de Meta
    FALLIDA --> PENDIENTE: reintento controlado (RN-37, HU-21)
    ENVIADA --> [*]
```

## 3. Convención de nombres de estados

Los estados se almacenan en `UPPER_SNAKE_CASE` mediante `TextChoices` de Django. La UI los muestra en español legible («Pendiente de revisión»), pero la API expone siempre el valor canónico. No se introducen estados nuevos sin actualizar este documento y el ADR correspondiente.
