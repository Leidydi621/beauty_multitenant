# 08 — Plan de desarrollo

Dos personas trabajando en paralelo: **backend** y **frontend**. Principio rector: **contrato primero, slices verticales y demo al final de cada hito**.

## 1. Artefactos compartidos desde el día 1

| Artefacto | Dueño | Uso |
|---|---|---|
| `openapi.yaml` | Backend (`drf-spectacular`) | Contrato de API; fuente de los tipos TS |
| Tipos TypeScript generados | Frontend (`openapi-typescript`) | Evita desincronización de modelos |
| `docs/04-decisiones.md` | Ambos | Cada decisión nueva se escribe aquí |
| Tablero de 26 HUs | Ambos | Cada HU tiene criterios backend y frontend |
| Mocks MSW | Frontend | Desarrollar sin esperar al backend |
| `Makefile` / scripts | Backend | Comandos únicos de arranque y tests |

## 2. Hitos

| Hito | Backend | Frontend | Demo conjunta |
|---|---|---|---|
| **M0 — Fundación y contrato** | Proyecto Django, settings, auth, `/me`, health check, CI, OpenAPI publicado | Proyecto React + TS + Tailwind, login, layout, manejo de sesión | Login funcionando de extremo a extremo |
| **M1 — Catálogo y horarios** | Modelos y migraciones, CRUD de servicios (`ADR-09`), horarios y bloqueos, RN-47 | Pantallas de servicios, horarios y bloqueos; validaciones de formulario | Configurar el negocio desde el panel |
| **M2 — Disponibilidad y reservas** | Motor de disponibilidad, solicitudes, aprobación/rechazo → cita, expiración 12 h | Bandeja de solicitudes pendientes y agenda | Reserva manual completa (WhatsApp simulado) |
| **M3 — Cancelación y reprogramación** | RN-18…33, RN-49, transacciones y bloqueo por negocio | Acciones sobre la agenda y bandeja de reprogramaciones tardías | Reglas de cancelación y reprogramación |
| **M4 — WhatsApp e IA** | Webhook firmado e idempotente, RLS activo, puerto IA + mock, flujo de nombre provisional | Pantalla de conversaciones y estado de clientas | Clienta reserva por WhatsApp real o simulado |
| **M5 — Servicios especiales** | HU-22…25, vigencia 72 h, precio y duración definidos por la profesional | Bandeja de servicios especiales y su reserva | Flujo «Otros servicios» completo |
| **M6 — Notificaciones y recordatorios** | Celery/Beat, plantillas configurables, reintentos, logs de envío | Visualización de notificaciones y resultados | Recordatorios y resultados de envío |
| **M7 — Hardening y piloto** | *Exclusion constraints*, auditoría, tests de concurrencia, despliegue | Ajustes responsive y UX, correcciones del piloto | Piloto real con la profesional |

## 3. Reglas de convivencia

1. **Backend es dueño** de base de datos, reglas de negocio, webhooks, Celery y adaptador de IA. **Frontend consume solo API**.
2. Ningún cambio de contrato sin PR que actualice `openapi.yaml` (y el ADR si cambia una decisión).
3. El frontend usa MSW mientras el endpoint no exista; no espera al backend para avanzar.
4. Rama por HU (`hu-09-solicitar-cita`), PR con al menos un review, CI en verde antes de merge.
5. `main` siempre desplegable; los hitos se etiquetan (`M0`, `M1`, …).
6. Demo al final de cada hito con los criterios de aceptación en la mano.
7. Un HU no se marca terminado hasta que sus criterios backend **y** frontend estén cubiertos.
8. Las decisiones se escriben, no se acuerdan de palabra: ADR nuevo si cambia algo de [04-decisiones.md](04-decisiones.md).
9. La IA nunca escribe en tablas de citas; solo tools de lectura y creación de solicitud pendiente.
10. Los datos de prueba nunca se muestran como precios reales en producción (ADR-12).

## 4. Definition of Ready (antes de empezar un HU)

- [ ] Criterios de aceptación claros en [02-historias-de-usuario.md](02-historias-de-usuario.md).
- [ ] Reglas RN/RT que aplican, identificadas.
- [ ] Contrato de API definido o actualizado.
- [ ] Decisión de diseño pendiente → ADR escrito.
- [ ] Datos de prueba disponibles.

## 5. Definition of Done (para cada HU)

- [ ] Criterios de aceptación verificados en backend y frontend.
- [ ] Tests unitarios y de integración en verde.
- [ ] Operación relevante registrada en `REGISTRO_AUDITORIA`.
- [ ] `openapi.yaml` actualizado si el contrato cambió.
- [ ] Documentación actualizada si cambió una regla o un modelo.
- [ ] Sin secretos ni datos reales en el repositorio.
- [ ] Demo mostrada y aceptada.

## 6. CI/CD

Pipeline por PR:

1. Lint (ruff + mypy en backend; ESLint + `tsc --noEmit` en frontend).
2. Tests unitarios e integración (pytest + pytest-django; Vitest + Testing Library).
3. Verificación de migraciones pendientes (`makemigrations --check`).
4. Chequeo de contrato: el OpenAPI generado coincide con el versionado.
5. Build del frontend.
6. Deploy automático a `staging` al merge en `main`; a `production` al etiquetar un hito.

## 7. Cadencia recomendada

| Frecuencia | Actividad |
|---|---|
| Diaria | Sincronización breve de 15 min: qué se terminó, qué se bloquea, decisiones nuevas |
| Por HU | Revisión de criterios antes de empezar y demo al terminar |
| Por hito | Revisión de reglas de negocio y actualización de documentación |
| Antes del piloto | Checklist de seguridad, precios reales y plantillas de WhatsApp |
