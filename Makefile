# ===========================
# 📦 ProjectPulse Makefile
# ===========================

.PHONY: setup hooks dev up down build lint fmt typecheck test migrate seed

# ---------------------------
# 🔧 Setup & Environment
# ---------------------------
setup: ## Install dependencies with Poetry
	@poetry install

hooks: ## Install pre-commit hooks
	@poetry run pre-commit install

# ---------------------------
# 🚀 Development
# ---------------------------
dev: ## Run API locally with uvicorn
	@poetry run uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

up: ## Start stack with Docker Compose
	@docker compose -f deployments/compose/docker-compose.yml up -d

down: ## Stop stack
	@docker compose -f deployments/compose/docker-compose.yml down

build: ## Build Docker image for API
	@docker build -f deployments/docker/api.Dockerfile -t projectpulse-api .

# ---------------------------
# 🧹 Code Quality
# ---------------------------
lint: ## Run Ruff in lint mode
	@poetry run ruff check .

fmt: ## Auto-format code with Ruff
	@poetry run ruff check . --fix
	@poetry run ruff format .

typecheck: ## Run Mypy type checks
	@poetry run mypy apps core infra

precommit: ## Run all pre-commit checks
	@poetry run ruff check .
	@poetry run mypy apps core infra
	@poetry run pytest --cov --cov-report=term-missing --disable-warnings --maxfail=1 -vvv
# ---------------------------
# 🧪 Testing
# ---------------------------
test:
	@poetry run pytest -q --disable-warnings --maxfail=1 --cov --vvv

coverage:
	@poetry run pytest --cov --cov-report=term-missing --disable-warnings --maxfail=1 -vvv

# ---------------------------
# 🗄️ Database
# ---------------------------
migrate: ## Run Alembic migrations
	@poetry run alembic upgrade head

seed: ## Seed DB with sample data
	@poetry run python scripts/seed.py
