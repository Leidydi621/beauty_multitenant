# 05 — Modelo de datos

> 15 entidades del MER lógico. Los campos marcados con **➕** son agregados derivados de las decisiones de [04-decisiones.md](04-decisiones.md). Todos los `id` son `BIGINT PK`. Las fechas se almacenan en UTC (ADR-11).

## A. Negocio y usuarios

### 1. NEGOCIO

Representa cada profesional independiente que usa la plataforma.

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| nombre | VARCHAR(150) | NOT NULL |
| telefono_whatsapp | VARCHAR(20) | NOT NULL |
| email | VARCHAR(150) | NOT NULL |
| modalidad_confirmacion | VARCHAR(15) | NOT NULL, DEFAULT `MANUAL` |
| zona_horaria | VARCHAR(50) | NOT NULL, DEFAULT `America/Bogota` |
| activo | BOOLEAN | DEFAULT TRUE |
| fecha_creacion | DATETIME | NOT NULL |

### 2. USUARIO

Profesional que administra el negocio.

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, UNIQUE, NOT NULL |
| nombre | VARCHAR(150) | NOT NULL |
| email | VARCHAR(150) | UNIQUE, NOT NULL |
| password | VARCHAR | NOT NULL |
| activo | BOOLEAN | DEFAULT TRUE |
| fecha_creacion | DATETIME | NOT NULL |

Relación `NEGOCIO 1:1 USUARIO`. `UNIQUE (negocio_id)` garantiza una profesional por negocio.

---

## B. Catálogo y disponibilidad

### 3. CLIENTA

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, NOT NULL |
| nombre | VARCHAR(150) | NOT NULL (inicialmente provisional) |
| nombre_confirmado | BOOLEAN | **➕** DEFAULT FALSE |
| telefono_whatsapp | VARCHAR(20) | NOT NULL, formato E.164 |
| activo | BOOLEAN | DEFAULT TRUE |
| fecha_registro | DATETIME | NOT NULL |

`UNIQUE (negocio_id, telefono_whatsapp)`: la misma persona puede tener registros independientes en dos negocios. Ver ADR-08.

### 4. SERVICIO

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, NOT NULL |
| nombre | VARCHAR(150) | NOT NULL |
| descripcion | TEXT | NULL |
| duracion_minutos | INTEGER | NOT NULL, `> 0` |
| precio | DECIMAL(12,2) | NOT NULL, `>= 0` |
| activo | BOOLEAN | DEFAULT TRUE |
| fecha_creacion | DATETIME | NOT NULL |

`UNIQUE (negocio_id, lower(nombre))` según ADR-09, incluyendo inactivos.

### 5. HORARIO_ATENCION

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, NOT NULL |
| dia_semana | SMALLINT | NOT NULL |
| hora_inicio | TIME | NOT NULL |
| hora_fin | TIME | NOT NULL |
| activo | BOOLEAN | DEFAULT TRUE |

Varios intervalos por día (p. ej. lunes 08:00–12:00 y 14:00–18:00). `hora_fin > hora_inicio`.

### 6. BLOQUEO_AGENDA

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, NOT NULL |
| creado_por_id | BIGINT | FK a USUARIO, NOT NULL |
| fecha_hora_inicio | DATETIME | NOT NULL |
| fecha_hora_fin | DATETIME | NOT NULL |
| motivo | VARCHAR(255) | NULL |
| fecha_creacion | DATETIME | NOT NULL |

`fecha_hora_fin > fecha_hora_inicio`. Al crear, aplicar RN-47.

---

## C. Solicitudes y citas

### 7. SOLICITUD_RESERVA

Intención de reserva, todavía no confirmada.

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| clienta_id | BIGINT | FK, NOT NULL |
| servicio_id | BIGINT | FK, NULL |
| solicitud_servicio_especial_id | BIGINT | FK, NULL |
| fecha_hora_solicitada | DATETIME | NOT NULL |
| modalidad_confirmacion | VARCHAR(15) | NOT NULL (foto, ADR-03) |
| estado | VARCHAR(20) | NOT NULL |
| fecha_expiracion | DATETIME | NOT NULL (12 h) |
| fecha_creacion | DATETIME | NOT NULL |
| fecha_resolucion | DATETIME | NULL |

**Restricción de exclusividad:** debe existir exactamente una referencia entre `servicio_id` y `solicitud_servicio_especial_id` (XOR). Implementar con `CheckConstraint`.

### 8. CITA

Reserva confirmada.

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| clienta_id | BIGINT | FK, NOT NULL |
| servicio_id | BIGINT | FK, NULL |
| solicitud_servicio_especial_id | BIGINT | FK, NULL |
| solicitud_reserva_id | BIGINT | FK, UNIQUE, NOT NULL |
| fecha_hora_inicio | DATETIME | NOT NULL |
| fecha_hora_fin | DATETIME | NOT NULL |
| duracion_minutos | INTEGER | NOT NULL, `> 0` |
| precio_acordado | DECIMAL(12,2) | NOT NULL, `>= 0` |
| estado | VARCHAR(15) | NOT NULL |
| reprogramaciones_realizadas | SMALLINT | DEFAULT 0, solo 0 o 1 |
| fecha_creacion | DATETIME | NOT NULL |

`fecha_hora_fin > fecha_hora_inicio`. Una solicitud genera como máximo una cita. Se guardan precio y duración acordados para no alterar el historial cuando cambie el catálogo (HU-02/HU-03).

### 9. SOLICITUD_CANCELACION

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| cita_id | BIGINT | FK, NOT NULL |
| estado | VARCHAR(20) | NOT NULL |
| motivo | TEXT | NULL |
| decision_profesional | VARCHAR(20) | NULL |
| fecha_solicitud | DATETIME | NOT NULL |
| fecha_resolucion | DATETIME | NULL |
| resuelto_por_id | BIGINT | FK a USUARIO, NULL |

Estados: `PENDIENTE_REVISION`, `LIBERADA`, `NO_LIBERADA`.

### 10. SOLICITUD_REPROGRAMACION

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| cita_id | BIGINT | FK, NOT NULL |
| fecha_hora_anterior | DATETIME | NOT NULL |
| fecha_hora_solicitada | DATETIME | NOT NULL |
| estado | VARCHAR(20) | NOT NULL |
| requiere_aprobacion | BOOLEAN | NOT NULL (ADR-04) |
| fecha_solicitud | DATETIME | NOT NULL |
| fecha_resolucion | DATETIME | NULL |
| resuelto_por_id | BIGINT | FK a USUARIO, NULL |

Estados: `PENDIENTE`, `COMPLETADA`, `RECHAZADA`, `NO_DISPONIBLE`. Permite varios intentos fallidos, pero solo una `COMPLETADA` por cita (RN-28/RN-31/RN-32).

---

## D. Servicios especiales y comunicaciones

### 11. SOLICITUD_SERVICIO_ESPECIAL

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| clienta_id | BIGINT | FK, NOT NULL |
| descripcion | TEXT | NOT NULL |
| detalles | TEXT | NULL |
| estado | VARCHAR(25) | NOT NULL |
| duracion_aprobada_minutos | INTEGER | NULL |
| precio_aprobado | DECIMAL(12,2) | NULL |
| mensaje_rechazo | TEXT | NULL |
| fecha_solicitud | DATETIME | NOT NULL |
| fecha_aprobacion | DATETIME | NULL |
| fecha_expiracion | DATETIME | NULL (obligatoria si aprobado) |
| revisado_por_id | BIGINT | FK a USUARIO, NULL |

`duracion` y `precio` obligatorios si estado = `SERVICIO_APROBADO`; `mensaje_rechazo` obligatorio si `SERVICIO_RECHAZADO`. Vigencia de 72 h (RN-48).

### 12. CONVERSACION

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| clienta_id | BIGINT | FK, NOT NULL |
| canal | VARCHAR(20) | NOT NULL (`WHATSAPP`) |
| estado | VARCHAR(20) | NOT NULL (`BOT`, `ESPERANDO_NOMBRE`, `DERIVADA`, `CERRADA`) |
| fecha_inicio | DATETIME | NOT NULL |
| fecha_ultima_actividad | DATETIME | NULL |
| contexto | JSON | **➕** NULL (datos de la intención en curso) |
| expira_contexto | DATETIME | **➕** NULL (TTL, HU-15) |

### 13. MENSAJE

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| conversacion_id | BIGINT | FK, NOT NULL |
| contenido | TEXT | NOT NULL |
| tipo | VARCHAR(15) | NOT NULL |
| identificador_externo | VARCHAR(150) | NULL → **➕ UNIQUE** (idempotencia) |
| estado_envio | VARCHAR(20) | NULL |
| fecha_creacion | DATETIME | NOT NULL |

### 14. NOTIFICACION

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | **➕** FK, NOT NULL |
| clienta_id | BIGINT | FK, NOT NULL |
| cita_id | BIGINT | FK, NULL |
| tipo | VARCHAR(30) | NOT NULL |
| contenido | TEXT | NOT NULL |
| plantilla | VARCHAR(100) | **➕** NULL (ADR-10) |
| fecha_programada | DATETIME | NULL |
| fecha_envio | DATETIME | NULL |
| estado | VARCHAR(20) | NOT NULL |
| intentos_envio | SMALLINT | DEFAULT 0 |

Fuente de verdad del resultado de envíos (RN-20, RN-37, HU-20). `MENSAJE.estado_envio` se usa solo para mensajes de la conversación.

### 15. REGISTRO_AUDITORIA

| Atributo | Tipo | Restricción |
|---|---|---|
| id | BIGINT | PK |
| negocio_id | BIGINT | FK, NOT NULL |
| usuario_id | BIGINT | FK, NULL (acciones del sistema) |
| tipo_entidad | VARCHAR(50) | NOT NULL |
| entidad_id | BIGINT | NOT NULL |
| accion | VARCHAR(50) | NOT NULL |
| detalle | JSON | NULL |
| fecha_creacion | DATETIME | NOT NULL |

---

## Cardinalidades definitivas

| Origen | Relación | Destino |
|---|---|---|
| NEGOCIO | 1:1 | USUARIO |
| NEGOCIO | 1:N | CLIENTA |
| NEGOCIO | 1:N | SERVICIO |
| NEGOCIO | 1:N | HORARIO_ATENCION |
| NEGOCIO | 1:N | BLOQUEO_AGENDA |
| NEGOCIO | 1:N | REGISTRO_AUDITORIA |
| NEGOCIO | 1:N | SOLICITUD_RESERVA, CITA, SOLICITUD_CANCELACION, SOLICITUD_REPROGRAMACION, SOLICITUD_SERVICIO_ESPECIAL, CONVERSACION, MENSAJE, NOTIFICACION (**➕**) |
| USUARIO | 1:N | REGISTRO_AUDITORIA, BLOQUEO_AGENDA, SOLICITUD_CANCELACION, SOLICITUD_REPROGRAMACION, SOLICITUD_SERVICIO_ESPECIAL |
| CLIENTA | 1:N | SOLICITUD_RESERVA, CITA, SOLICITUD_SERVICIO_ESPECIAL, CONVERSACION, NOTIFICACION |
| SERVICIO | 1:N | SOLICITUD_RESERVA, CITA |
| SOLICITUD_RESERVA | 1:0..1 | CITA |
| CITA | 1:N | SOLICITUD_CANCELACION |
| CITA | 1:N | SOLICITUD_REPROGRAMACION |
| SOLICITUD_SERVICIO_ESPECIAL | 1:N | SOLICITUD_RESERVA |
| SOLICITUD_SERVICIO_ESPECIAL | 1:N | CITA |
| CONVERSACION | 1:N | MENSAJE |
| CITA | 1:N | NOTIFICACION |

---

## Restricciones técnicas

1. **Aislamiento por negocio:** todas las consultas se limitan al negocio mediante `negocio_id` + RLS (ADR-02).
2. **Número de WhatsApp:** `UNIQUE (negocio_id, telefono_whatsapp)`.
3. **Solicitudes pendientes:** máximo tres por clienta, validado de forma transaccional.
4. **Expiración:** solicitudes de reserva vencen a las 12 h.
5. **Servicios especiales:** aprobación vigente 72 h.
6. **Reprogramaciones:** solo una completada por cita.
7. **Concurrencia:** confirmación protegida con transacciones, bloqueo por negocio y *exclusion constraints* sobre intervalos de citas activas y bloqueos.
8. **Fechas:** almacenamiento UTC, conversión a `America/Bogota`.
9. **Historial:** las citas conservan precio y duración acordados al confirmar.
10. **Integridad:** actualizaciones de cita, solicitud y disponibilidad dentro de transacciones.
11. **Idempotencia:** `MENSAJE.identificador_externo` único; los webhooks repetidos no generan nuevas solicitudes.
12. **Bloqueos:** RN-47 aplica en la misma transacción que crea el bloqueo.
13. **Plantillas:** nombre y locale configurables por entorno (ADR-10).

## Traducción a Django

- `DecimalField(max_digits=12, decimal_places=2)` para precios. **Nunca** `FloatField`.
- `DateTimeField` con `USE_TZ=True`.
- `TextChoices` centralizados para todos los estados y la modalidad.
- `UniqueConstraint`, `CheckConstraint` y `ExclusionConstraint` de `django.contrib.postgres.constraints`.
- `UniqueConstraint(Lower("nombre"), "negocio_id", name="servicio_nombre_unico_por_negocio")`.
- RLS: middleware que ejecuta `SET LOCAL app.tenant_id` y tareas Celery que fijan el mismo valor; rol de BD sin `BYPASSRLS`.
- No se escriben los 15 modelos de una vez: se valida primero normalización y los casos especiales de reservas, y luego se generan migraciones.
