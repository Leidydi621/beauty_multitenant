# 12 — Pendientes y riesgos

## 1. Datos y accesos que faltan

| # | Pendiente | Dueño | Impacto | Mitigación / decisión |
|---|---|---|---|---|
| 1 | Nombres reales de las plantillas de WhatsApp y locale (p. ej. `es_CO`) | Producto / acceso a Meta | M4, M6 | ADR-10: nombres en configuración; se completan cuando haya acceso |
| 2 | Acceso a Meta Business Manager (app, token, verificación del negocio, número de teléfono) | Producto | M4 | ADR-10: webhook y envío se implementan con mocks hasta tenerlo |
| 3 | Proveedor de LLM y credenciales | Producto / Technical lead | M4 | ADR-07: puerto + adaptador mock; decidir sin bloquear |
| 4 | Precios reales de la profesional | Profesional | Antes del piloto | ADR-12: datos marcados como ficticios y flag por entorno |
| 5 | Datos reales del negocio (nombre, teléfono, email) para crear NEGOCIO y USUARIO | Profesional | M0 | Datos de prueba hasta el piloto |
| 6 | URL pública para el webhook y dominio verificado | DevOps | M4 | Configuración por entorno |
| 7 | Cuentas de Neon, Upstash, Render y Vercel/Cloudflare + repositorio GitHub | DevOps | M0 | Configurar en paralelo al hito M0 |
| 8 | Política de retención y consentimiento de datos de WhatsApp (Habeas Data en Colombia) | Producto / Legal | Antes del piloto | Diseñada con retención mínima; pendiente de aprobación |
| 9 | Número de WhatsApp de prueba para conversaciones reales | Profesional | M4 | Usar número de prueba de Meta mientras tanto |

## 2. Decisiones de diseño aún abiertas

| # | Decisión abierta | Recomendación provisional |
|---|---|---|
| A | Granularidad de los huecos de disponibilidad y horizonte de consulta | Huecos cada **30 minutos**, horizonte de **30 días**; confirmar en M2 |
| B | Recordatorio cuando la cita se crea con menos de 3 h de antelación | **Omitirlo** (RN-34 permite omitir o enviar de inmediato); confirmar en M6 |
| C | Notificar o no la expiración de solicitudes pendientes (12 h) y de servicios especiales (72 h) | Notificar ambas; RN-08 solo exige registrar, pero mejora la experiencia |
| D | Credencial de login: `USUARIO.email` o `NEGOCIO.email` | Usar `USUARIO.email`; `NEGOCIO.email` queda como dato de contacto del negocio |
| E | Modelar la restricción de números abusivos (RN-09) con flag/motivo separado | Flag `restrictivo` y motivo en auditoría; no reutilizar `CLIENTA.activo` |

Estas decisiones **no bloquean** M0 ni M1, pero deben cerrarse antes del hito indicado y registrarse como un ADR nuevo.

## 3. Riesgos y mitigación

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Arranques en frío de Render retrasan el webhook | Meta reintenta y puede duplicar mensajes | Ack HTTP inmediato + procesamiento en Celery + idempotencia (ADR-10) |
| No hay plantillas aprobadas al llegar a M4 | Recordatorios y resultados no se entregan | Nombres configurables y adaptador con modo texto para pruebas |
| Reservas simultáneas sobre el mismo horario | Doble cita confirmada | Transacciones, `SELECT FOR UPDATE`/advisory lock por negocio y *exclusion constraint* (RN-45) |
| RLS mal configurado fuga datos entre negocios | Incidente de privacidad | Columna `negocio_id` en todas las tablas, rol sin `BYPASSRLS`, tests de aislamiento con dos tenants |
| La IA inventa disponibilidad o afirma una cita confirmada | Clienta mal informada | Tools de solo lectura, revalidación en backend, tests de prompt adversario (RT-14) |
| Webhooks duplicados o fuera de orden | Solicitudes duplicadas | `MENSAJE.identificador_externo` único y manejo de versiones |
| Cambio de precio del catálogo altera el histórico | Facturación incorrecta | `precio_acordado` y `duracion_minutos` guardados en CITA |
| Fallos de envío de Meta dejan notificaciones inconsistentes | Clienta sin aviso | Reintentos controlados, `NOTIFICACION.estado` e `intentos_envio`, sin alterar el estado de la cita |
| Evolución a SaaS obliga a rehacer el aislamiento | Migración costosa | RLS y `negocio_id` activos desde el MVP (ADR-02) |
| Datos personales sin política de retención | Riesgo legal | Retención mínima y registro de auditoría; pendiente de aprobación legal |
| Contenedores ejecutando Celery como `root` | Superficie de ataque en producción | Aceptable en desarrollo; usar usuario no root y secretos de plataforma antes del despliegue |

## 4. Supuestos confirmados (no reabrir sin ADR)

1. **Una profesional por negocio** (relación 1:1 NEGOCIO–USUARIO).
2. **Clientas registradas de forma independiente por negocio**, aunque compartan número.
3. **Confirmación manual por defecto**, con foto de la modalidad en cada solicitud.
4. **Zona horaria `America/Bogota`**, almacenamiento UTC.
5. **Reprogramación híbrida por antelación** y servicios especiales vigentes 72 h.
6. **El backend es la única autoridad** para cambiar estados de citas.

Cuando uno de estos supuestos cambie, se escribe un ADR nuevo y se actualizan los documentos 01, 03, 05 y 07.
