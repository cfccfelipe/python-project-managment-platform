from types import SimpleNamespace
from uuid import UUID
from typing import Generator
from uuid import uuid4
import pytest
from sqlalchemy.orm import Session

from infra.services.auth_service import get_auth_service
from core.services.auth_services_core import AuthService
from core.domain.user_domain import User
from infra.db.pg_database import session_factory
from infra.db.models.users import UserModel
from infra.db.models.users import SessionModel  # ✅ Correct model for deletion
from infra.auth.password import BcryptPasswordHasher

@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Creates a rollback-safe SQLAlchemy session per test."""
    session = session_factory()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def auth_settings():
    """Simulated settings object with attribute access."""
    return SimpleNamespace(
        jwt_secret="test-secret",
        password_algorithm="sha256",
        password_salt="pepper",
        password_salt_rounds=4,
    )


def ensure_user(service: AuthService, db: Session, name: str, email: str, password: str) -> User:
    """Ensures user is cleanly recreated, removing sessions first to avoid FK violations."""
    existing_user = db.query(UserModel).filter_by(email=email).first()

    if existing_user:
        # Eliminar sesiones primero
        db.query(SessionModel).filter_by(user_id=existing_user.user_id).delete()
        db.commit()

        # Luego eliminar el usuario
        db.query(UserModel).filter_by(user_id=existing_user.user_id).delete()
        db.commit()

    # Registrar el nuevo usuario
    return service.register(name, email, password)


def test_get_auth_service_returns_valid_instance(db, auth_settings):
    service = get_auth_service(db, settings=auth_settings)
    assert isinstance(service, AuthService)


from uuid import uuid4

def test_auth_service_register_and_login():
    db: Session = session_factory()

    # ✅ Email único por ejecución
    email = f"carlos+{uuid4().hex[:8]}@example.com"

    settings = SimpleNamespace(
        jwt_secret="test-secret",
        password_algorithm="sha256",
        password_salt="pepper",
        password_salt_rounds=4,
    )

    service = get_auth_service(db, settings=settings)

    user = service.register("Carlos", email, "secure123")
    db.commit()

    assert isinstance(user, User)
    assert user.email == email

    token = service.login(email, "secure123")
    assert isinstance(token, str)
    assert token.count(".") == 2  # JWT format


def test_auth_service_logout_revokes_session(db, auth_settings):
    service = get_auth_service(db, settings=auth_settings)

    ensure_user(service, db, "Carlos", "carlos@example.com", "secure123")
    db.commit()

    token = service.login("carlos@example.com", "secure123")
    db.commit()

    decoded = service.token_provider.decode(token)
    session_id = UUID(decoded["sid"])

    service.logout(session_id)
    db.commit()

    session = db.query(SessionModel).filter_by(session_id=session_id).first()
    assert session is not None
    assert session.revoked_at is not None


def test_register_raises_if_email_exists(db, auth_settings):
    service = get_auth_service(db, settings=auth_settings)

    # Registrar usuario por primera vez
    ensure_user(service, db, "Carlos", "carlos@example.com", "secure123")
    db.commit()

    # Intentar registrar el mismo email nuevamente
    with pytest.raises(ValueError, match="Email already exists"):
        service.register("Carlos", "carlos@example.com", "secure123")



@pytest.fixture
def bcrypt_settings():
    return SimpleNamespace(
        jwt_secret="test-secret",
        password_algorithm="bcrypt",
        password_salt_rounds=4,
        password_salt=None,
    )


def test_auth_service_uses_bcrypt_hasher(bcrypt_settings):
    db: Session = session_factory()

    # ✅ Email único por ejecución
    email = f"bcrypt+{uuid4().hex[:8]}@example.com"

    service = get_auth_service(db, settings=bcrypt_settings)

    assert isinstance(service, AuthService)
    assert isinstance(service.password_hasher, BcryptPasswordHasher)

    user = service.register("Carlos", email, "secure123")
    db.commit()

    assert isinstance(user, User)
    assert user.email == email

