.PHONY: help bootstrap dev stop clean db-migrate db-reset db-seed test lint format

help:
	@echo "DevKit Python FastAPI - Development Commands"
	@echo ""
	@echo "  make bootstrap    - Initial setup (install deps, setup DB)"
	@echo "  make dev          - Start development environment"
	@echo "  make stop         - Stop all services"
	@echo "  make clean        - Clean up containers and volumes"
	@echo "  make db-migrate   - Run database migrations"
	@echo "  make db-reset     - Reset database"
	@echo "  make db-seed      - Seed database with test data"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"

bootstrap:
	@echo "🚀 Setting up DevKit Python FastAPI..."
	docker-compose up -d postgres redis
	@echo "⏳ Waiting for services..."
	sleep 5
	cd backend && poetry install
	cd backend && poetry run alembic upgrade head
	@echo "✅ Bootstrap complete!"

dev:
	@echo "🚀 Starting development environment..."
	docker-compose up

stop:
	@echo "🛑 Stopping services..."
	docker-compose stop

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

db-migrate:
	@echo "🔄 Running migrations..."
	cd backend && poetry run alembic upgrade head

db-reset:
	@echo "⚠️  Resetting database..."
	docker-compose down postgres
	docker volume rm devkit-python-fastapi_postgres_data || true
	docker-compose up -d postgres
	sleep 5
	cd backend && poetry run alembic upgrade head

db-seed:
	@echo "🌱 Seeding database..."
	cd backend && poetry run python -m app.scripts.seed

test:
	@echo "🧪 Running tests..."
	cd backend && poetry run pytest

lint:
	@echo "🔍 Running linters..."
	cd backend && poetry run flake8 app
	cd backend && poetry run mypy app

format:
	@echo "✨ Formatting code..."
	cd backend && poetry run black app
	cd backend && poetry run isort app

