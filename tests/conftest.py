# tests/conftest.py
import pytest
from alembic.config import Config
from alembic import command
import pytest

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

@pytest.fixture
def session() -> Session:
    """Provides a session factory for database sessions."""
    return session_factory()

@pytest.fixture
def sample_user() -> User:
    """Creates and cleans a sample User domain entity for testing."""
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
        # ✅ Eliminar primero las sesiones que referencian al usuario
        sessions = uow.users_sessions.get_by_user_id(user.user_id)
        for s in sessions:
            uow.users_sessions.delete(s.session_id)

        # ✅ Luego eliminar el usuario
        uow.users.delete(user.user_id)
        uow.commit()

    return user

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


