# Beauty Assistant

Plataforma para profesionales independientes de belleza: panel administrativo web y asistente conversacional por WhatsApp.

## Estado del proyecto

- **Fase actual:** M0 — Fundación y contrato (scaffold).
- **Documentación completa:** [`docs/README.md`](docs/README.md).
- **Decisiones:** [`docs/04-decisiones.md`](docs/04-decisiones.md).
- **Reglas de negocio:** [`docs/03-reglas-de-negocio.md`](docs/03-reglas-de-negocio.md).

## Estructura

```text
.
├── docs/          Documentación del proyecto (fuente de verdad)
├── backend/       Django 6.1 + DRF + Celery
├── frontend/      React + TypeScript + Tailwind
├── openapi.yaml   Contrato de API generado por drf-spectacular
├── docker-compose.yml
└── Makefile
```

## Inicio rápido

```bash
cp .env.example .env
make up
make migrate
docker compose exec backend python manage.py apply_rls   # políticas RLS (ADR-02)
make bootstrap     # crea negocio y profesional de prueba
make schema        # genera openapi.yaml
make types         # genera tipos TS en el frontend
```

- Panel: <http://localhost:5173>
- API: <http://localhost:8000/api/v1/>
- OpenAPI (esquema): <http://localhost:8000/api/schema/>
- Credenciales de prueba: `admin@beautty.test` / `admin123`

## Versiones base

Python 3.14 · Django 6.1 · DRF · PostgreSQL 17 · Redis 7 · Node 24 · React 19 · Vite 7 · Tailwind 4.

## Convivencia del equipo

1. El backend es dueño de la base de datos y de las reglas de negocio; el frontend solo consume la API.
2. Ningún cambio de contrato sin actualizar `openapi.yaml` y regenerar tipos.
3. Toda decisión nueva se escribe como ADR en `docs/04-decisiones.md`.
4. Cada historia de usuario se cierra solo cuando sus criterios backend y frontend están cubiertos.

Ver [`docs/08-plan-de-desarrollo.md`](docs/08-plan-de-desarrollo.md) para el detalle de hitos y reglas de equipo.
