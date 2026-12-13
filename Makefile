.PHONY: help up down logs migrate makemigrations check test lint schema types bootstrap

help:
	@echo "Comandos disponibles:"
	@echo "  make up              Levanta todo con Docker Compose"
	@echo "  make down            Baja los contenedores"
	@echo "  make logs            Sigue los logs de backend y frontend"
	@echo "  make makemigrations  Genera migraciones de Django"
	@echo "  make migrate         Aplica migraciones"
	@echo "  make bootstrap       Crea negocio y profesional de prueba"
	@echo "  make check           django check + makemigrations --check"
	@echo "  make test            Pruebas del backend"
	@echo "  make lint            Ruff + ESLint"
	@echo "  make schema          Genera openapi.yaml"
	@echo "  make types           Genera tipos TS desde OpenAPI"

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f backend frontend worker

migrate:
	docker compose exec backend python manage.py migrate

makemigrations:
	docker compose exec backend python manage.py makemigrations

bootstrap:
	docker compose exec backend python manage.py bootstrap

check:
	docker compose exec backend python manage.py check
	docker compose exec backend python manage.py makemigrations --check --dry-run

test:
	docker compose exec backend pytest

lint:
	docker compose exec backend ruff check .
	docker compose exec frontend npm run lint

schema:
	docker compose exec backend python manage.py spectacular --file openapi.yaml --validate

types:
	cd frontend && npm run generate:types
