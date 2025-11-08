# 🚀 Python Q4 2025 – ProjectPulse API

**ProjectPulse** is a scalable, cloud-native backend API for collaborative project and document management.
It enables users to create, update, share, and audit project profiles with secure access control, file attachments, and automated workflows.

---
For local change seed and .env host for "localhost" and for ci use "db"
## 🌟 Key Features

- 🔐 **Secure JWT Authentication** with role-based access (Owner vs Participant)
- 📁 **Project Management**: create, update, delete, and share projects
- 📄 **Document Handling**: upload, download, update, and delete documents (PDF, DOCX)
- 📤 **Cloud Storage**: AWS S3 integration with Lambda for image resizing and file size aggregation
- ⚙️ **CI/CD Ready**: GitHub Actions / GitLab CI pipelines for testing, packaging, and deployment

---

## 🧱 Tech Stack

- **Language**: Python 3.12
- **Framework**: FastAPI
- **Database**: PostgreSQL + SQLAlchemy ORM + Alembic
- **Storage**: AWS S3
- **Event Processing**: AWS Lambda
- **Containerization**: Docker & Docker Compose
- **Infra as Code**: Terraform (AWS ECS/ECR, RDS, S3, IAM)
- **Validation**: Pydantic v2 - Mypy
- **Environment**: Poetry for deps, Make for automation, Gitlabs

---

## 🧩 Hexagonal Architecture
```plaintext
projectpulse/
├─ apps/                      # Adapters (FastAPI, workers, frontend)
│  ├─ api/                    # Routers, schemas, dependencies
│  └─ frontend/               # Optional UI or Swagger
├─ core/                      # Domain + application layer
│  ├─ domain/                 # Entities, value objects
│  ├─ use_cases/              # Application services
│  └─ ports/                  # Interfaces for repos/services
├─ infra/                     # Infrastructure adapters
│  ├─ db/                     # SQLAlchemy models, repos, migrations
│  ├─ storage/                # S3 adapter
│  ├─ auth/                   # JWT, password hashing
│  └─ config/                 # Settings (Pydantic v2)
├─ deployments/
│  ├─ docker/                 # Dockerfiles
│  ├─ compose/                # docker-compose.yml
│  └─ terraform/              # AWS infra modules
├─ tests/                     # Unit/integration tests
├─ scripts/                   # Utilities (db seed, smoke tests)
├─ pyproject.toml             # Poetry config
├─ Makefile                   # Automation targets
└─ .env.example               # Env vars template
```

## 📦 Installation and Usage

### 1. Clone the repo
git clone git@git.epam.com:felipe_cortes/python-q4-2025-project-managment-platform.git
cd python-q4-2025-project-managment-platform

## 2. Makefile targets

setup       # Install deps
dev         # Run API locally
up          # Start stack with Docker Compose
down        # Stop stack
lint        # Run linters and type checks
fmt         # Format code
test        # Run tests
migrate     # Run Alembic migrations
seed        # Seed DB

---

## 🔐 Access model

| Role           | Capabilities                                                                 |
|----------------|-------------------------------------------------------------------------------|
| **Owner**      | Full access: create, update, delete, share, manage documents                 |
| **Participant**| Limited access: view and update project info and documents, no delete rights |

JWT tokens are issued via `/login` and expire after **1 hour**.
All endpoints require authorization.

---

## 📡 API endpoints (sample)

### 👤 Auth
- POST /auth — Register new user
- POST /login — Authenticate and receive JWT
- POST /logout - Revoke tokens

### 📂 Projects
- POST /projects — Create project
- GET /projects — List accessible projects
- GET /project/<id>/info — View project details
- PUT /project/<id>/info — Update project details
- DELETE /project/<id> — Delete project (owner only)

### 📄 Documents
- GET /project/<id>/documents — List project documents
- POST /project/<>/documents — Upload documents
- GET /document/<id> — Download document
- PUT /document/<id> — Update document
- DELETE /document/<id> — Delete document

---

## ☁️ AWS deployment (Terraform)

- ECR: container registry
- ECS Fargate: API + workers
- RDS PostgreSQL: managed DB
- S3: document storage
- IAM: least-privilege roles

cd deployments/terraform/envs/dev
terraform init
terraform plan
terraform apply

---

## 🛣️ Roadmap

- 🗄️ Assign tasks
- 👥 Assign responsibilities by tasks
- 📅 Task calendar
- 🔔 Notifications
- 📊 Metrics and dashboards

---

## 🤝 Contributing

We welcome contributions to ProjectPulse! Please follow the workflow below to keep the repository consistent and auditable:

1. **Create an Issue**
   - Open a GitLab issue using the appropriate template (`User_Story`, `Bug_Report`, or `Task`).

2. **Create a Branch**
   - Branch from `develop` (or `main` for hotfixes).
   - Use the naming convention:
     - `feature/US-XX-short-description`
     - `bugfix/BUG-XX-short-description`
     - `task/TASK-XX-short-description`
     - `hotfix/HF-XX-short-description`

3. **Commit with Conventional Commits**
   - Format: `<type>(<scope>): <short description>`
   - Example: `feat(auth): add JWT login endpoint`

4. **Run Local Checks Before Submitting**
   - Run `make precommit` (Ruff + Mypy + Pytest + coverage)
   - Ensure all checks pass locally.

5. **Open a Merge Request**
   - Target `develop` (or `main` if hotfix).
   - Link the MR to the issue (`Closes #<issue_id>`).
   - Use the MR template for consistency.

6. **Pipeline Must Pass**
   - The GitLab CI/CD pipeline will re-run linting, type checks, and tests.
   - Only green pipelines will be merged.

7. **Merge Strategy**
   - Features and tasks → `develop`
   - Releases → `release/*` → merged into `main` and tagged with SemVer (`vX.Y.Z`)
   - Hotfixes → `hotfix/*` → merged into `main` and back into `develop`

---

## 👨‍💻 Authors

- **Carlos Felipe Cortés** – Initial architecture & development
- **Ivan Herrera** - Reviewer & Mentor

---

## 📜 License

This project is licensed under the MIT License – see the LICENSE file for details.

---

## 📌 Project status

Active development for Q4 2025.
Future iterations will expand collaboration features and analytics.
