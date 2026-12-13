# 07 — Flujos críticos

Diagramas de secuencia de los flujos principales. Las decisiones y reglas que aplican están en [03-reglas-de-negocio.md](03-reglas-de-negocio.md).

## 1. Primera interacción y registro de nombre (ADR-08)

```mermaid
sequenceDiagram
    participant C as Clienta
    participant W as WhatsApp
    participant B as Backend
    participant IA as Puerto IA
    participant DB as Base de datos
    C->>W: Hola, quiero una cita
    W->>B: webhook (firma verificada)
    B->>B: idempotencia por identificador_externo
    B->>DB: crear CLIENTA con nombre provisional, nombre_confirmado=false
    B->>DB: crear CONVERSACION estado=ESPERANDO_NOMBRE
    B->>C: ¿Cuál es tu nombre?
    C->>W: Sofía
    W->>B: webhook
    B->>DB: nombre=Sofía, nombre_confirmado=true, estado=BOT
    B->>IA: interpretar intención pendiente
    IA-->>B: intención=reservar + datos
    B->>B: continuar flujo de reserva
```

## 2. Solicitud de cita en modalidad manual

```mermaid
sequenceDiagram
    participant C as Clienta
    participant W as WhatsApp
    participant B as Backend
    participant DB as Base de datos
    participant P as Profesional
    C->>W: Quiero blower el viernes a las 10
    W->>B: webhook
    B->>DB: consultar disponibilidad (duración, horarios, bloqueos, citas)
    B->>DB: crear SOLICITUD_RESERVA PENDIENTE + modalidad foto + expiración 12h
    B->>C: Recibimos tu solicitud; aún no es una cita confirmada
    P->>B: Panel: aprobar solicitud
    B->>DB: revalidar disponibilidad (RN-06)
    alt disponible
        B->>DB: crear CITA CONFIRMADA + auditar
        B->>C: notificación de aprobación
    else no disponible
        B->>DB: solicitud RECHAZADA + auditar
        B->>C: pedir otro horario
    end
```

## 3. Confirmación automática

```mermaid
sequenceDiagram
    participant C as Clienta
    participant W as WhatsApp
    participant B as Backend
    participant DB as Base de datos
    C->>W: Quiero mechas el lunes a las 9
    W->>B: webhook
    B->>DB: validar datos y disponibilidad
    alt datos completos y horario libre
        B->>DB: crear SOLICITUD_RESERVA APROBADA + CITA CONFIRMADA (transacción)
        B->>C: cita confirmada con fecha, hora y datos
    else faltan datos u horario ocupado
        B->>C: pedir información faltante u otra opción
    end
```

## 4. Cancelación ordinaria (≥ 2 h)

```mermaid
sequenceDiagram
    participant C as Clienta
    participant W as WhatsApp
    participant B as Backend
    participant DB as Base de datos
    C->>W: Quiero cancelar mi cita
    W->>B: webhook
    B->>DB: consultar próximas citas
    B->>C: ¿Cuál cita y confirmas la cancelación?
    C->>W: Sí, confirmo
    B->>DB: comprobar antelación ≥ 2h
    B->>DB: CITA CANCELADA, liberar intervalo, auditar
    B->>C: notificación de cancelación
```

## 5. Cancelación tardía (< 2 h)

```mermaid
sequenceDiagram
    participant C as Clienta
    participant B as Backend
    participant DB as Base de datos
    participant P as Profesional
    C->>B: solicitar cancelación
    B->>DB: detectar antelación < 2h
    B->>DB: SOLICITUD_CANCELACION PENDIENTE_REVISION
    Note over DB: La cita sigue CONFIRMADA y el intervalo sigue bloqueado
    B->>C: Enviamos tu solicitud a la profesional
    P->>B: Panel: decidir
    alt libera el horario
        B->>DB: CITA CANCELADA, liberar intervalo, decisión=LIBERADA, auditar
        B->>C: notificación de cancelación
    else no libera
        B->>DB: decisión=NO_LIBERADA, cita sigue CONFIRMADA, auditar
        B->>C: notificación del resultado
    end
```

## 6. Reprogramación híbrida (ADR-04)

```mermaid
sequenceDiagram
    participant C as Clienta
    participant B as Backend
    participant DB as Base de datos
    participant P as Profesional
    C->>B: Quiero cambiar mi cita al sábado a las 11
    B->>DB: comprobar reprogramaciones_realizadas < 1
    B->>DB: comprobar antelación y disponibilidad del nuevo intervalo
    alt faltan ≥ 2h y hay disponibilidad
        B->>DB: actualizar CITA, reprogramaciones_realizadas=1, SOLICITUD_REPROGRAMACION COMPLETADA
        B->>DB: cancelar task de recordatorio anterior y reprogramarlo
        B->>C: notificación con datos actualizados
    else faltan < 2h
        B->>DB: SOLICITUD_REPROGRAMACION PENDIENTE, requiere_aprobacion=true
        Note over DB: Cita original y su intervalo se conservan
        P->>B: Panel: aprobar o rechazar
        B->>DB: completar o rechazar; solo COMPLETADA consume el intento
        B->>C: notificación del resultado
    else sin disponibilidad
        B->>DB: SOLICITUD_REPROGRAMACION NO_DISPONIBLE (no consume intento)
        B->>C: conservar cita original y pedir otra opción
    end
```

## 7. Servicio especial: evaluación y reserva

```mermaid
sequenceDiagram
    participant C as Clienta
    participant B as Backend
    participant DB as Base de datos
    participant P as Profesional
    C->>B: Otros servicios: necesito X
    B->>DB: SOLICITUD_SERVICIO_ESPECIAL PENDIENTE_DE_REVISION
    Note over DB: Sin duración, sin precio, sin disponibilidad, sin bloqueo
    B->>C: Recibimos tu solicitud
    P->>B: Panel: revisar
    alt aprueba
        P->>B: duración + precio obligatorios
        B->>DB: SERVICIO_APROBADO, fecha_aprobacion, fecha_expiracion=+72h
        B->>C: notificación de aprobación
        C->>B: Quiero reservar el martes a las 10
        B->>DB: validar vigencia 72h y disponibilidad con la duración aprobada
        B->>DB: solicitud de reserva + cita según modalidad
    else rechaza
        P->>B: mensaje personalizado obligatorio
        B->>DB: SERVICIO_RECHAZADO + mensaje + auditar
        B->>C: notificación con el mensaje
    end
```

## 8. Recordatorio automático

```mermaid
sequenceDiagram
    participant S as Celery Beat
    participant W as Worker
    participant DB as Base de datos
    participant WA as WhatsApp
    S->>W: send_appointment_reminder(cita_id)
    W->>DB: leer cita con tenant_id y comprobar estado CONFIRMADA
    alt sigue confirmada y no reprogramada
        W->>WA: enviar plantilla recordatorio_cita (hora actualizada)
        W->>DB: NOTIFICACION con resultado e intentos
    else cancelada o reprogramada
        W->>DB: registrar omitido, no enviar
    end
```

## 9. Bloqueo que se cruza con solicitudes pendientes (RN-47)

```mermaid
sequenceDiagram
    participant P as Profesional
    participant B as Backend
    participant DB as Base de datos
    participant C as Clienta
    P->>B: Crear bloqueo viernes 09:00-12:00
    B->>DB: buscar citas CONFIRMADAS en el intervalo
    alt existe cita confirmada
        B->>P: advertencia: no se puede modificar de forma inconsistente
    else solo solicitudes PENDIENTES
        B->>DB: transacción: crear bloqueo + rechazar pendientes + auditar
        B->>C: notificación: horario no disponible
        Note over DB: Irreversible: borrar el bloqueo no reactiva la solicitud
    end
```
