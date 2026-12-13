# 01 — Visión y alcance

> Consolidado del documento original v0.4 (11/11/2026) con las decisiones posteriores registradas en [04-decisiones.md](04-decisiones.md).

## 1. Descripción general

Beauty Assistant es una solución de software para profesionales independientes del sector de la belleza. Combina:

- un **panel administrativo web** para la profesional;
- un **asistente virtual conversacional por WhatsApp** para las clientas;
- **IA** para interpretar intenciones y extraer datos;
- un **backend** que posee las reglas de negocio, la disponibilidad y las operaciones de citas.

La IA interpreta mensajes en lenguaje natural, pero **no inventa** servicios, precios, duraciones, horarios ni disponibilidad, y **no confirma citas** sin la validación del backend.

El producto se plantea como MVP para una profesional independiente, con arquitectura preparada para evolucionar a SaaS multiempresa.

## 2. Problema identificado

Las profesionales independientes gestionan sus citas mediante conversaciones manuales de WhatsApp, llamadas o registros informales. Esto produce:

- interrupciones frecuentes durante la prestación del servicio;
- dificultad para controlar la disponibilidad y evitar cruces de horarios;
- pérdida de información de solicitudes y datos de las clientas;
- gestión manual de cancelaciones y cambios;
- ausencia de recordatorios automáticos;
- falta de un registro centralizado de servicios, clientas y reservas;
- dependencia de la profesional para responder consultas rutinarias.

## 3. Objetivos

### General

Automatizar y facilitar la gestión de citas de profesionales independientes de belleza mediante WhatsApp, integrando un panel administrativo web y un asistente conversacional basado en IA.

### Específicos

1. Panel administrativo para gestionar servicios, horarios, disponibilidad, clientes y citas.
2. Integrar WhatsApp como canal de comunicación.
3. Interpretar solicitudes en lenguaje natural.
4. Consultar y validar disponibilidad de forma confiable antes de confirmar.
5. Automatizar confirmación, cancelación, reprogramación y notificaciones según reglas.
6. Incorporar recordatorios automáticos.
7. Arquitectura escalable hacia múltiples negocios.

## 4. Usuarios del sistema

### 4.1 Profesional

Propietaria o administradora del negocio. Puede:

- iniciar y cerrar sesión en el panel;
- crear, editar, activar y desactivar servicios;
- configurar duración y precio;
- definir horarios de atención;
- registrar excepciones y bloqueos de agenda;
- consultar disponibilidad y citas;
- aprobar o rechazar solicitudes pendientes;
- administrar cancelaciones y reprogramaciones;
- revisar solicitudes de servicios especiales;
- consultar y administrar información de clientas;
- configurar la modalidad de confirmación;
- resolver cancelaciones tardías y evaluar solicitudes de reprogramación tardía.

### 4.2 Clienta

Persona que usa WhatsApp. Puede:

- consultar servicios disponibles, precios y duraciones;
- solicitar una cita y consultar disponibilidad;
- confirmar o responder a las preguntas del asistente;
- consultar sus próximas citas;
- solicitar cancelaciones y reprogramaciones según restricciones;
- solicitar servicios no incluidos en el catálogo mediante «Otros servicios».

### 4.3 Servicios externos

| Servicio | Rol | Límite de autoridad |
|---|---|---|
| WhatsApp Business Cloud API | Recepción y envío de mensajes | No modifica reglas ni confirma citas |
| Proveedor de IA | Interpretación y generación de respuestas | Sin acceso directo a BD ni autoridad para confirmar |
| Servicio de tareas asíncronas | Recordatorios y procesos programados | Ejecuta lo que el backend decide |

## 5. Alcance del MVP

### 5.1 Autenticación y acceso

Inicio y cierre de sesión, protección de rutas administrativas, gestión de sesión y autorización de operaciones.

### 5.2 Gestión de servicios

Registro, edición de nombre/descripción/precio/duración, activación y desactivación, consulta del catálogo.

Duraciones iniciales de prueba (modificables desde el panel):

| Servicio | Duración |
|---|---|
| Blower | 40 minutos |
| Mechas | 3 horas |
| Tinte de base | 2 horas |
| Keratina | 3 horas |
| Aminoácido | 3 horas |
| Maquillaje | 1 hora |

Los precios son ficticios durante desarrollo y pruebas. Deben sustituirse por los reales antes de producción y nunca presentarse como tarifas reales (ver ADR-12).

### 5.3 Gestión de horarios y disponibilidad

Configuración de días y horarios, intervalos de disponibilidad, excepciones, días no laborables y bloqueos. La disponibilidad considera la duración del servicio e impide superposiciones con citas confirmadas y bloqueos.

### 5.4 Gestión de clientas

Identificación por número de WhatsApp, registro de información básica, historial de citas y restricción de números con comportamientos abusivos. El registro es independiente por negocio (ADR-02, ADR-08).

### 5.5 Gestión de reservas

Recepción desde WhatsApp, consulta de disponibilidad, confirmación automática o manual, aprobación/rechazo de pendientes, cancelación y reprogramación, consulta de próximas citas y registro de cambios y resultados.

### 5.6 Asistente conversacional con IA

Interpretación de lenguaje natural; intenciones: consultar servicios, consultar disponibilidad, reservar, cancelar, reprogramar y consultar citas; extracción de datos; solicitud de información faltante; comunicación de resultados; derivación a la profesional cuando requiere intervención humana.

Restricciones: no puede inventar datos ni confirmar citas; todas las operaciones pasan por el backend.

### 5.7 Panel administrativo

Resumen de citas, agenda y disponibilidad, catálogo, clientas, solicitudes pendientes, solicitudes de cancelación, solicitudes de servicios especiales, configuración de horarios y modalidad.

### 5.8 Notificaciones y recordatorios

Notificación de resultado de reserva, cancelación y cambios; recordatorio automático **3 horas antes**; registro del resultado de envíos. Los recordatorios no se envían para citas canceladas; si hay reprogramación previa al envío, se usan los datos actualizados.

### 5.9 Servicios especiales: «Otros servicios»

Dos etapas independientes:

**Etapa 1 — Evaluación del servicio**

1. La clienta selecciona «Otros servicios».
2. Describe el servicio y proporciona detalles.
3. El sistema registra la solicitud y la envía a la profesional.
4. La profesional la revisa.
5. Si aprueba, establece **duración estimada y precio**, ambos obligatorios.
6. Si rechaza, redacta un **mensaje personalizado obligatorio** que se envía a la clienta.

**Etapa 2 — Reserva del servicio aprobado**

1. La clienta recibe la notificación de aprobación.
2. Puede solicitar fecha y hora.
3. El sistema consulta disponibilidad usando la duración definida por la profesional.
4. La solicitud sigue la modalidad de confirmación configurada.
5. El intervalo se bloquea solo cuando la cita queda confirmada.

Reglas particulares: aprobar no equivale a confirmar ni bloquea agenda; el servicio aprobado queda asociado exclusivamente a su solicitud; no entra al catálogo general; la IA no asigna precios, duraciones ni motivos de rechazo. La aprobación es vigente **72 horas** (ADR-06 / RN-48).

## 6. Modalidades de confirmación

### 6.1 Manual (predeterminada)

La solicitud se registra como PENDIENTE; la profesional la ve en el panel y aprueba o rechaza. Antes de aprobar, el backend vuelve a validar disponibilidad. Si el horario ya no está disponible, no se confirma y se pide otro.

### 6.2 Automática

El sistema valida datos y disponibilidad y confirma directamente. Si faltan datos o no hay disponibilidad, el asistente informa y solicita alternativa.

### 6.3 Configuración

Todo negocio nuevo nace en modalidad manual. El cambio afecta **solo a solicitudes nuevas**; las existentes conservan la modalidad con la que fueron creadas (se guarda como foto en la solicitud). El backend valida y confirma siempre, independientemente de la modalidad.

## 7. Reglas de negocio y estados

Las reglas están en [03-reglas-de-negocio.md](03-reglas-de-negocio.md) y los estados en [11-glossario-y-estados.md](11-glossario-y-estados.md).

Resumen de estados:

- **Solicitudes de reserva:** PENDIENTE, APROBADA, RECHAZADA, EXPIRADA.
- **Citas:** CONFIRMADA, CANCELADA. La reprogramación actualiza la cita y registra el intento; no crea un estado nuevo.
- **Cancelaciones tardías:** PENDIENTE_DE_REVISION, LIBERADA, NO_LIBERADA.
- **Servicios especiales:** PENDIENTE_DE_REVISION, SERVICIO_APROBADO, SERVICIO_RECHAZADO, EXPIRADA.

## 8. Requisitos no funcionales

### Seguridad

Autenticación y autorización para el panel; protección de credenciales y datos personales; validación de entradas de API; verificación de autenticidad de webhooks de WhatsApp; protección de operaciones críticas; aislamiento por negocio con RLS (ADR-02).

### Integridad y confiabilidad

Evitar reservas duplicadas y cruces; consistencia entre citas y disponibilidad; registro de operaciones relevantes; manejo de errores con servicios externos; evitar que una falla de IA modifique la agenda.

### Usabilidad

Panel intuitivo y adaptable; interacciones conversacionales claras; mensajes comprensibles; formularios sencillos.

### Mantenibilidad y escalabilidad

Arquitectura modular; separación frontend/backend/integraciones; API REST documentada; código organizado y susceptible de pruebas; diseño multiempresa.

### Rendimiento y disponibilidad

Respuestas oportunas; ejecución asíncrona de recordatorios; reintentos controlados en integraciones externas.

## 9. Arquitectura tecnológica

| Capa | Tecnología |
|---|---|
| Backend | Python, Django, Django REST Framework |
| Base de datos | PostgreSQL |
| Tareas asíncronas | Celery + Redis |
| Frontend | React, TypeScript, Tailwind CSS |
| Mensajería | WhatsApp Business Cloud API + webhooks |
| IA | API de modelo de lenguaje con tool-calling, detrás de un puerto |

Detalle en [06-arquitectura.md](06-arquitectura.md).

### Infraestructura prevista

| Componente | Plataforma | Observación |
|---|---|---|
| Frontend | Vercel o Cloudflare Pages | Despliegue automático desde GitHub, CDN global |
| Base de datos | Neon | 1 GB gratuito sin caducidad; apto para multitenancy |
| Broker de tareas | Upstash Redis | Serverless, conexión `rediss://` con TLS |
| Backend + Worker | Render | Lógica de negocio y procesos medianamente pesados |

## 10. Funcionalidades excluidas del MVP

- Gestión de pagos y anticipos.
- Inventario de productos e insumos.
- Nómina y gestión de empleados.
- Múltiples profesionales dentro de un mismo negocio.
- Aplicación móvil nativa.
- Campañas masivas de marketing.
- Analítica avanzada y reportes empresariales.
- Suscripciones, facturación y administración comercial del SaaS.
- Integraciones con plataformas de pago.

## 11. Estrategia de desarrollo

1. Análisis y diseño.
2. Desarrollo del backend.
3. Desarrollo del panel administrativo.
4. Integración con WhatsApp e IA.
5. Automatizaciones y notificaciones.
6. Pruebas y despliegue.

El plan operativo por hitos está en [08-plan-de-desarrollo.md](08-plan-de-desarrollo.md).

## 12. Criterios generales de éxito del MVP

1. La profesional administra servicios, horarios y agenda desde el panel.
2. Las clientas interactúan con el asistente por WhatsApp.
3. El asistente interpreta solicitudes habituales y obtiene los datos necesarios.
4. El sistema consulta disponibilidad real y evita citas superpuestas.
5. La profesional gestiona solicitudes en modalidad manual y puede cambiar a automática.
6. Cancelaciones y reprogramaciones respetan las reglas.
7. Los servicios especiales se evalúan y reservan con el flujo definido.
8. Los recordatorios se ejecutan según la programación.
9. Las operaciones importantes quedan registradas y son verificables.
10. La solución puede utilizarse en un piloto real con una profesional independiente.
