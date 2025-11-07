# ===========================
# 📦 ProjectPulse Makefile
# ===========================

.PHONY: setup hooks dev up down build lint fmt typecheck test migrate seed
ENV_FILE := .env
COMPOSE_FILE := deployments/compose/docker-compose.yml
include $(ENV_FILE)
export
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
# 🚀 CI/CD
# ---------------------------
clean:
	@echo "🧹 Limpiando cachés locales..."
	@rm -rf __pycache__ */__pycache__ .pytest_cache .mypy_cache .coverage htmlcov
	@find . -name '*.pyc' -delete

build:
	@echo "🧨 Reset completo de la pila..."
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) down -v --remove-orphans
	@make clean
	@docker volume rm projectpulse_pgdata || true
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) build
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) up -d
	@echo "⏳ Esperando que la base de datos esté lista..."
	@sleep 5
	@make seed

back: ## Run API locally with uvicorn
	@poetry run uvicorn apps.api.v1.main:app --reload --host 0.0.0.0 --port 8000

front: ## Run Frontend locally
	@cd apps/frontend && npm run dev

db-up: ## Start stack with Docker Compose
	@echo "🔧 Rebuilding and starting Database after fail..."
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) up -d db

db-down: ## Stop stack
	@echo "🧹 Stopping Docker stack..."
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) down -d db

api-up:
	@echo "🔧 Rebuilding and starting API after fail..."
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) up --build -d api

api-down:
	@echo "🛑 Deteniendo y eliminando solo el contenedor de API..."
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) stop api
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) rm -f api

down:
	@docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE) down -v --remove-orphans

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

db: ## CLI Access to the db
	@echo "🧠 Connecting to PostgreSQL container..."
	@docker exec -it projectpulse_db psql -U $$(grep DB_USER $(ENV_FILE) | cut -d '=' -f2) -d $$(grep DB_NAME $(ENV_FILE) | cut -d '=' -f2)

seed: ## Apply schema and populate DB with test data
	@echo "🌱 Seeding database from host using Poetry..."
	@poetry run python deployments/compose/postgres-custom/seed.py

# ---------------------------
# 🗄️ Terraform
# ---------------------------
terraform-init:
	@cd deployments/terraform && terraform init

terraform-plan:
	@cd deployments/terraform && terraform plan -var="aws_region=$(AWS_REGION)" -var="bucket_name=$(AWS_BUCKET_NAME)" -var="environment=$(ENVIRONMENT)"

terraform-apply:
	@cd deployments/terraform && terraform apply -auto-approve -var="aws_region=$(AWS_REGION)" -var="bucket_name=$(AWS_BUCKET_NAME)" -var="environment=$(ENVIRONMENT)"

terraform-destroy: ## 🧹 Clean up all resources
	@if [ -z "$(AWS_BUCKET_NAME)" ]; then echo "❌ AWS_BUCKET_NAME is not set"; exit 1; fi
	@echo "🔍 Checking bucket: $(AWS_BUCKET_NAME)"
	@aws s3api head-bucket --bucket $(AWS_BUCKET_NAME) 2>/dev/null || echo "⚠️ Bucket does not exist or is inaccessible"
	@echo "🧹 Removing all objects from bucket: $(AWS_BUCKET_NAME)"
	@aws s3 rm s3://$(AWS_BUCKET_NAME) --recursive || echo "⚠️ Could not delete objects (bucket may not exist)"
	@echo "💣 Destroying Terraform infrastructure"
	@cd deployments/terraform && terraform destroy -auto-approve -var="aws_region=$(AWS_REGION)" -var="bucket_name=$(AWS_BUCKET_NAME)" -var="environment=$(ENVIRONMENT)"


lambda-zip:
	@rm -f deployments/terraform/lambda/image_processor.zip
	@cd deployments/terraform/lambda && zip image_processor.zip lambda_function.py








