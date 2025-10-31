# ADR 0001: Adopt Hexagonal Architecture for ProjectPulse API

## Status
Accepted

## Context
We are building **ProjectPulse API**, a scalable backend for project and document management.
The system must support:
- Clear separation of concerns between domain logic, infrastructure, and delivery layers.
- Easy onboarding for new developers through modular, auditable code.
- Flexibility to integrate with multiple adapters (REST API, workers, cloud services).
- Strong alignment with enterprise governance and audit requirements.

Traditional layered architectures (MVC, 3-tier) often lead to tight coupling between frameworks, infrastructure, and business logic. This makes testing, scaling, and replacing components harder over time.

## Decision
We will adopt a **Hexagonal Architecture (Ports and Adapters)** for ProjectPulse API:
- **Core (Domain + Application)**: business rules, entities, and use cases.
- **Apps (Adapters)**: FastAPI for HTTP delivery, background workers, CLI utilities.
- **Infra (Infrastructure)**: database (PostgreSQL/SQLAlchemy), cloud services (AWS S3, Lambda), external APIs.
- **Deployments**: Docker, Compose, Terraform for reproducible environments.

This structure is reflected in the repository layout:


## Consequences
### Positive
- ✅ Business logic is isolated from frameworks and infrastructure.
- ✅ Easier testing: domain can be tested without DB or HTTP.
- ✅ Supports multiple delivery mechanisms (API, workers, CLI).
- ✅ Improves onboarding: clear boundaries and modularity.
- ✅ Aligns with audit/governance: decisions and structure are explicit.

### Negative
- ⚠️ Slightly higher upfront complexity for new developers unfamiliar with hexagonal patterns.
- ⚠️ Requires discipline to maintain boundaries (avoid leaking infra concerns into core).
- ⚠️ More boilerplate compared to a monolithic MVC approach.

## Alternatives Considered
- **Layered (MVC)**: simpler but risks coupling domain with frameworks.
- **Clean Architecture (Onion)**: similar benefits, but hexagonal was chosen for its clearer adapter/port semantics and better fit with our modular goals.

