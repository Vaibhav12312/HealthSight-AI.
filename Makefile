.PHONY: install dev test test-backend test-frontend lint format build docker-build docker-up docker-down migrate backup

install:
	python3 scripts/setup_dev.py

dev:
	@echo "Start backend in terminal 1: python3 scripts/run_backend.py"
	@echo "Start frontend in terminal 2: python3 scripts/run_frontend.py"

test:
	python3 scripts/run_tests.py

test-backend:
	cd backend && pytest --cov=apps --cov-report=term-missing

test-frontend:
	cd frontend && npm run test -- --run

lint:
	python3 scripts/run_quality_checks.py

format:
	cd backend && ruff format .
	cd frontend && npx prettier --write "src/**/*.{js,jsx,css}"

build:
	cd frontend && npm run build

docker-build:
	docker compose build

docker-up:
	docker compose up -d

docker-down:
	docker compose down

migrate:
	cd backend && python manage.py migrate

backup:
	bash scripts/backup_database.sh
