from uuid import UUID
from core.services.auth_services_core import AuthService
from core.ports.password_hasher import PasswordHasher
from core.ports.token_provider import TokenProvider
from tests.core.ports.test_user_ports import InMemoryUserRepository
from tests.core.ports.test_session_ports import InMemorySessionRepository
from uuid import uuid4

class FakeHasher(PasswordHasher):
    def hash(self, raw: str, salt: str | None = None) -> str:
        return f"hashed:{raw}"

    def verify(self, raw: str, hashed: str) -> bool:
        return hashed == f"hashed:{raw}"


class FakeTokenProvider(TokenProvider):
    def generate(self, user_id: int, session_id: UUID, expiry_hours: int = 1, algorithm: str = "HS256") -> str:
        return f"token-for-{user_id}-sid-{session_id}"

    def decode(self, token: str) -> dict:
        return {"sub": "99", "sid": "fake-session-id", "exp": 9999999999, "iat": 9999990000}


def test_auth_service_register_and_login():
    user_repo = InMemoryUserRepository()
    session_repo = InMemorySessionRepository()
    service = AuthService(
        user_repo=user_repo,
        session_repo=session_repo,
        password_hasher=FakeHasher(),
        token_provider=FakeTokenProvider(),
    )

    # Email único por ejecución
    email = f"carlos+{uuid4().hex[:8]}@example.com"

    user = service.register(name="Carlos", email=email, password="secure123")
    assert user.name == "Carlos"
    assert user.email == email

    token = service.login(email=email, password="secure123")
    assert token.startswith("token-for-")



def test_register_raises_on_duplicate_email():
    user_repo = InMemoryUserRepository()
    session_repo = InMemorySessionRepository()
    service = AuthService(
        user_repo=user_repo,
        session_repo=session_repo,
        password_hasher=FakeHasher(),
        token_provider=FakeTokenProvider(),
    )

    service.register(name="Carlos", email="carlos@example.com", password="secure123")
    try:
        service.register(name="Another", email="carlos@example.com", password="another")
        assert False, "Expected ValueError for duplicate email"
    except ValueError as e:
        assert str(e) == "Email already exists"


def test_login_raises_on_invalid_credentials():
    user_repo = InMemoryUserRepository()
    session_repo = InMemorySessionRepository()
    service = AuthService(
        user_repo=user_repo,
        session_repo=session_repo,
        password_hasher=FakeHasher(),
        token_provider=FakeTokenProvider(),
    )

    service.register(name="Carlos", email="carlos@example.com", password="secure123")
    try:
        service.login(email="carlos@example.com", password="wrong-password")
        assert False, "Expected ValueError for invalid credentials"
    except ValueError as e:
        assert str(e) == "Invalid credentials"


def test_logout_revokes_session():
    user_repo = InMemoryUserRepository()
    session_repo = InMemorySessionRepository()
    service = AuthService(
        user_repo=user_repo,
        session_repo=session_repo,
        password_hasher=FakeHasher(),
        token_provider=FakeTokenProvider(),
    )

    # Register and log in the user
    user = service.register(name="Carlos", email="carlos@example.com", password="secure123")
    token = service.login(email="carlos@example.com", password="secure123")

    # Get the active session ID
    active_sessions = session_repo.get_active_by_user_id(user.user_id)
    assert len(active_sessions) == 1
    session_id = active_sessions[0].session_id

    # Perform logout
    service.logout(session_id)

    # Assert that the session was revoked
    remaining_sessions = session_repo.get_active_by_user_id(user.user_id)
    assert remaining_sessions == []
