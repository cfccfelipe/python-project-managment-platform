# ===========================
# 📦 ProjectPulse Makefile
# ===========================

.PHONY: setup hooks dev up down build lint fmt typecheck test migrate seed

# ---------------------------
# 🔧 Setup & Environment
# ---------------------------
setup: ## Install dependencies with Poetry
	@poetry install

precommit: ## Install pre-commit hooks
	@poetry run ruff check .
	@poetry run mypy apps core infra
	@poetry run pytest

# ---------------------------
# 🚀 Development
# ---------------------------
back: ## Run API locally with uvicorn
	@poetry run uvicorn apps.api.v1.main:app --reload --host 0.0.0.0 --port 8000

front: ## Run Frontend locally
	@cd apps/frontend && npm run dev

terraform: ## Up AWS services
	@cd deployments/terraform && terraform init
	@cd deployments/terraform && terraform apply
	@cd deployments/terraform && terraform plan -var="bucket_name=my-agent-storage"
	@cd deployments/terraform && terraform apply -var="bucket_name=my-agent-storage"
clean: ## Clean up all resources
	@cd deployments/terraform && terraform destroy

up: ## Start stack with Docker Compose
	@docker compose -f deployments/compose/docker-compose.yml up -d
	@export $(grep -v '^#' .env | xargs)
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

# ---------------------------
# 🧪 Testing
# ---------------------------
test:
	@poetry run pytest

# ---------------------------
# 🗄️ Database
# ---------------------------
migrate: ## Run Alembic migrations
	@poetry run alembic upgrade head

seed: ## Seed DB with sample data
	@poetry run python scripts/seed.py
