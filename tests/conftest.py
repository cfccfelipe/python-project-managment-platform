# tests/conftest.py
import pytest
from alembic.config import Config
from alembic import command
import pytest
from infra.services.auth_service import get_auth_service
from sqlalchemy.orm import Session
from infra.db.pg_database import session_factory
from core.domain.user_domain import User
from datetime import datetime
from zoneinfo import ZoneInfo
import pytest
from datetime import datetime
from zoneinfo import ZoneInfo
from core.domain.user_domain import User
from infra.db.ports.user_repo import SqlAlchemyUserPort
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from uuid import uuid4
from infra.db.ports.session_repo import SqlAlchemySessionPort
from core.domain.session_domain import Session as SessionDomain
UTC = ZoneInfo("UTC")
from core.services.auth_services_core import AuthService
from infra.auth.tokens import JwtTokenProvider
from infra.auth.password import Sha256PasswordHasher

from core.domain.project_domain import Project
from core.domain.user_domain import User
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.ports.project_repo import SqlAlchemyProjectPort

import pytest
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory
from infra.db.models.references import (
    PhaseReferenceModel,
    LicenseReferenceModel,
    PriorityReferenceModel,
    FiletypeReferenceModel,
    StorageReferenceModel,
)


@pytest.fixture
def session() -> Session:
    """Provides a session factory for database sessions."""
    return session_factory()

@pytest.fixture
def sample_user() -> User:
    """Creates and inserts a sample User domain entity for testing using repository methods only."""
    now = datetime.now(UTC)
    user = User(
        user_id=99,
        name="Sample User",
        email="sample@example.com",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        # ✅ Eliminar sesiones si existen
        sessions = uow.users_sessions.get_by_user_id(user.user_id)
        for s in sessions:
            uow.users_sessions.delete(s.session_id)

        # ✅ Verificar si el usuario ya existe
        existing = uow.users.get_by_id(user.user_id)

        if not existing:
            # ✅ Insertar usando el repositorio
            uow.users.add(user)

        uow.commit()

    return user


@pytest.fixture
def collaborator_user() -> User:
    user = User(
        user_id=88,
        name="Collaborator",
        email="collab@example.com",
        password_hash="hashed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        if not uow.users.get_by_id(user.user_id):
            uow.users.add(user)
        uow.commit()
    return user


@pytest.fixture(scope="function")
def seed_reference_ids():
    phase_name = "Planning"
    license_name = "MIT"
    priority_name = "High"
    filetype_name = "PDF"
    storage_name = "S3"

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        # Phase
        phase = (
            uow.session.query(PhaseReferenceModel)
            .filter_by(phase_name=phase_name)
            .first()
        )
        if not phase:
            phase = PhaseReferenceModel(phase_name=phase_name)
            uow.session.add(phase)
            uow.session.flush()
        phase_id = phase.phase_id

        # License
        license = (
            uow.session.query(LicenseReferenceModel)
            .filter_by(license_name=license_name)
            .first()
        )
        if not license:
            license = LicenseReferenceModel(license_name=license_name)
            uow.session.add(license)
            uow.session.flush()
        license_id = license.license_id

        # Priority
        priority = (
            uow.session.query(PriorityReferenceModel)
            .filter_by(priority_name=priority_name)
            .first()
        )
        if not priority:
            priority = PriorityReferenceModel(priority_name=priority_name)
            uow.session.add(priority)
            uow.session.flush()
        priority_id = priority.priority_id

        # Filetype
        filetype = (
            uow.session.query(FiletypeReferenceModel)
            .filter_by(extension="pdf")
            .first()
        )
        if not filetype:
            filetype = FiletypeReferenceModel(
                extension="pdf",
                mime_type="application/pdf",
                description="PDF document"
            )
            uow.session.add(filetype)
            uow.session.flush()

        filetype_id = filetype.filetype_id

        # Storage
        storage = (
            uow.session.query(StorageReferenceModel)
            .filter_by(provider="S3")
            .first()
        )
        if not storage:
            storage = StorageReferenceModel(
                provider="S3",
                location="us-east-1",
                retention_policy="30d"
            )
            uow.session.add(storage)
            uow.session.flush()

        storage_id = storage.storage_id

        uow.commit()

    return {
        "phase_id": phase_id,
        "license_id": license_id,
        "priority_id": priority_id,
        "filetype_id": filetype_id,
        "storage_id": storage_id,
    }


@pytest.fixture
def sample_session() -> tuple[User, SessionDomain]:
    """Creates and persists a user and session pair for testing."""
    now = datetime.now(UTC)

    user = User(
        user_id=99,
        name="Sample User",
        email="sample@example.com",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    session = SessionDomain(
        session_id=uuid4(),
        user_id=user.user_id,
        created_at=now,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        # Verificar si el usuario ya existe
        if uow.users.get_by_id(user.user_id) is None:
            uow.users.add(user)

        # Eliminar la sesión si ya existe
        uow.users_sessions.delete(session.session_id)
        uow.commit()

    return user, session
@pytest.fixture
def auth_service(db_session) -> AuthService:
    return AuthService(
        user_repo=SqlAlchemyUserPort(db_session),
        session_repo=SqlAlchemySessionPort(db_session),
        password_hasher=Sha256PasswordHasher(salt="pepper"),
        token_provider=JwtTokenProvider(secret="test-secret"),
    )
@pytest.fixture(scope="session", autouse=True)
def apply_migrations():
    config = Config("alembic.ini")
    command.upgrade(config, "head")

@pytest.fixture
def owner_token():
    db = session_factory()
    service = get_auth_service(db)

    email = "felipe@example.com"
    password = "secure123"

    # Check if user already exists
    user = service.user_repo.get_by_email(email)
    if not user:
        service.register("Felipe", email, password)
        db.commit()

    token = service.login(email, password)
    db.commit()
    return token

@pytest.fixture
def auth_header(owner_token):
    return {"Authorization": f"Bearer {owner_token}"}


@pytest.fixture
def project_payload(seed_reference_ids):
    return {
        "title": "E2E Project",
        "description": "Created via TestClient",
        "endpoints": {"api": "https://example.com"},  # ✅ HttpUrl
        "settings": {"theme": "dark"},
        "image_url": "https://cdn.example.com/image.png",  # ✅ HttpUrl
        "phase_id": seed_reference_ids["phase_id"],        # ✅ int
        "license_id": seed_reference_ids["license_id"],    # ✅ int
        "priority_id": seed_reference_ids["priority_id"],  # ✅ int
    }
def make_project(owner_id: int, phase_id: int, license_id: int, priority_id: int) -> Project:
    return Project(
        project_id=uuid4(),
        title="Fixture Project",
        description="Created for testing",
        endpoints={"api": "https://example.com"},
        settings={"theme": "light"},
        owner_id=owner_id,
        image_url=None,
        phase_id=phase_id,
        license_id=license_id,
        priority_id=priority_id,
        version=0.1,
        created_at=datetime.now(UTC),
        updated_at=None,
        updated_by=None,
        deleted_at=None,
    )


@pytest.fixture
def sample_project(sample_user, seed_reference_ids) -> Project:
    """Create and persist a sample project for integration tests."""
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    return project

