# 13 — Scaffold M0 (arquitectura creada)

Registro de lo construido en el hito **M0 — Fundación y contrato**. No incluye lógica de negocio: esa llega en M1 y M2.

## 1. Decisiones aplicadas

| Decisión | Aplicación en el código |
|---|---|
| Monorepo | `/backend`, `/frontend`, `/docs`, `openapi.yaml` en la misma raíz |
| Stack (ADR-01) | Django 6.1 + DRF + Celery/Redis + PostgreSQL 17; React 19 + TS + Tailwind 4 + Vite 7 |
| Aislamiento (ADR-02) | `negocio_id` en las 14 tablas tenant + `TenantMiddleware` + `tenant_context` para Celery + `sql/001_rls_policies.sql` |
| Login por email (pendiente D) | `Usuario` con `USERNAME_FIELD = "email"` y manager propio |
| Modalidad por defecto (ADR-03) | `Negocio.modalidad_confirmacion = MANUAL` |
| Zona horaria (ADR-11) | `USE_TZ=True`, `TIME_ZONE=America/Bogota` |
| IA con puerto (ADR-07) | `apps/integrations/ai/ports.py` y `mock.py`; sin tools de confirmación |
| Plantillas configurables (ADR-10) | Variables `WHATSAPP_TEMPLATE_*` en `.env.example` |
| Precios ficticios (ADR-12) | `SHOW_FAKE_PRICES` y aviso en el comando `bootstrap` |

## 2. Estructura creada

```text
backend/
  config/            settings, urls, celery, middleware de tenant
  apps/
    core/            choices (TextChoices), tenant, middleware de apoyo
    accounts/        Usuario, login/logout/me, comandos bootstrap y apply_rls
    businesses/      Negocio
    clients/         Cliente (único por negocio + teléfono)
    catalog/         Servicio (único por negocio, duración y precio válidos)
    scheduling/      HorarioAtencion, BloqueoAgenda
    bookings/        SolicitudReserva, Cita, SolicitudCancelacion,
                     SolicitudReprogramacion + ExclusionConstraint
    special_services/ SolicitudServicioEspecial
    conversations/   Conversacion, Mensaje (identificador_externo único)
    notifications/   Notificacion
    audit/           RegistroAuditoria
    integrations/    whatsapp/, ai/ (puerto + mock)
  sql/001_rls_policies.sql
  tests/test_smoke.py
frontend/
  src/app, features/auth, features/dashboard, lib/api, mocks, test
.github/workflows/ci.yml
docker-compose.yml · Makefile · .env.example · README.md
```

## 3. Puesta en marcha

```bash
cp .env.example .env
make up
make migrate
docker compose exec backend python manage.py apply_rls
make bootstrap
make schema
make types
```

URLs: panel `http://localhost:5173`, API `http://localhost:8000/api/v1/`, Swagger `http://localhost:8000/api/v1/docs/`.
Credenciales: `admin@beautty.test` / `admin123`.

## 4. Verificación ejecutada

Todo se ejecutó con Django 6.1.4, Python 3.14, Node 24 y PostgreSQL 15 (instancia temporal aislada en el puerto 55432, porque el daemon de Docker no estaba disponible en la sesión).

| Comando | Resultado |
|---|---|
| `python -m compileall backend` | Sintaxis Python correcta |
| `python manage.py check` | `System check identified no issues` |
| `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| `python manage.py migrate` | 15 apps migradas, incluida `bookings.0000_btree_gist` y la `ExclusionConstraint` |
| `python manage.py apply_rls` | Políticas RLS aplicadas en las 15 tablas tenant |
| `python manage.py bootstrap` | Negocio, profesional y 6 servicios de prueba creados |
| `python -m pytest -q` | **3 passed** (health, login válido, login inválido) |
| `python manage.py spectacular --file ../openapi.yaml --validate` | Sin errores; expone `/auth/login/`, `/auth/logout/`, `/auth/me/` |
| `npm run lint` | 0 errores (1 advertencia de fast-refresh en `useAuth.tsx`) |
| `npx tsc --noEmit` | Correcto |
| `npm run test` | 1 test pasado |
| `npm run build` | Build de producción correcto |
| `npm run generate:types` | `schema.d.ts` generado desde `openapi.yaml` y compila |

### Verificación con Docker Compose

Con el engine de Docker en marcha se levantó el stack real: `docker compose up -d --build` dejó **6 contenedores activos** (`db`, `redis`, `backend`, `worker`, `beat`, `frontend`), con `db` y `redis` en `healthy`.

- `docker compose exec backend python manage.py migrate` → 15 apps migradas dentro del contenedor.
- `apply_rls` y `bootstrap` dentro del contenedor → políticas y datos de prueba creados.
- `docker compose exec backend python -m pytest -q` → **3 passed**.
- Prueba HTTP real: `GET /api/v1/health/` → `ok`; `POST /auth/login/` → token y negocio correctos; `GET /auth/me/` → profesional autenticada; `GET http://localhost:5173/` → HTTP 200.
- `npm audit` detectó 3 vulnerabilidades **solo de desarrollo** (Vitest/tinypool). Se actualizó Vitest a `^5.0.0` (5.1.2) y quedó en **0 vulnerabilidades**; `npm run test` y `tsc` siguen en verde.
- Se agregaron `.dockerignore` en `backend/` y `frontend/` para no copiar `__pycache__`, `.venv`, `node_modules` ni `dist` al contexto de build.

> Los contenedores ejecutan Celery como `root` (aviso en logs). Aceptable en desarrollo; antes de producción hay que usar un usuario no root y secretos gestionados por la plataforma.

### Correcciones encontradas durante la validación

1. `ExclusionConstraint` exigía pares `(expresión, operador)`: se definió `TsTzRange` con `TSTZRANGE`, `RangeBoundary()` y `RangeOperators.OVERLAPS`, más `BtreeGistExtension` en `bookings.0000_btree_gist`.
2. Los apps sin paquete `migrations` se trataban como no migrados y rompían el orden de `auth_group`: se creó `migrations/__init__.py` en los 9 apps con modelos y se generaron sus migraciones iniciales.
3. El middleware estaba en `config/middleware.py` pero se referenciaba como `apps.core.middleware`: se corrigió `MIDDLEWARE`.
4. El SQL de RLS usaba `clients_clienta`; Django genera `clients_cliente` desde la clase `Cliente`: se corrigió el nombre.
5. Se agregaron `@extend_schema` a los `APIView` de auth para que el OpenAPI no perdiera esos endpoints.
6. Se añadió `backend/ruff.toml` con reglas aptas para Django (se ignoran `DJ001`/`DJ008` y se excluyen las migraciones de formato).

## 5. Notas de implementación

1. Las políticas RLS se aplican **después** de las migraciones con `apply_rls`; no se montan en `initdb` porque las tablas aún no existen.
2. `DATABASES.default.ATOMIC_REQUESTS = True` y `CONN_MAX_AGE = 0` para evitar fugas de `app.tenant_id` entre peticiones.
3. `ExclusionConstraint` de `Cita` usa `btree_gist` (creado por el SQL de RLS) e índice parcial sobre citas `CONFIRMADA`.
4. El nombre de servicio único usa `Lower("nombre")` a nivel de base de datos (ADR-09).
5. Los mensajes se deduplican por `MENSAJE.identificador_externo` (único).
6. El frontend usa MSW para desarrollar sin backend y tipa la API desde `openapi.yaml`.

## 7. Siguiente hito (M1)

CRUD de servicios, horarios y bloqueos; validación de duplicados; RN-47; pantallas del panel. Antes de empezar, cerrar la decisión abierta **A** (granularidad de disponibilidad) de [12-pendientes-y-riesgos.md](12-pendientes-y-riesgos.md).
