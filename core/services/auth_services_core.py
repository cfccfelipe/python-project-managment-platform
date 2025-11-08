"""Authentication service for user registration and login."""

from uuid import UUID

from core.domain.session_domain import Session
from core.domain.user_domain import User
from core.ports.password_hasher import PasswordHasher
from core.ports.session_repo import SessionRepository
from core.ports.token_provider import TokenProvider
from core.ports.user_repo import UserRepository


class AuthService:
    """Authentication service for user registration, login, and logout.

    This service encapsulates core authentication use cases:
    - Registering new users with hashed passwords
    - Authenticating users and issuing session-bound JWT tokens
    - Revoking sessions on logout

    Dependencies:
        - UserRepository: for user persistence and lookup
        - SessionRepository: for session lifecycle management
        - PasswordHasher: for password hashing and verification
        - TokenProvider: for JWT generation and decoding
    """

    def __init__(
        self,
        user_repo: UserRepository,
        session_repo: SessionRepository,
        password_hasher: PasswordHasher,
        token_provider: TokenProvider,
    ) -> None:
        """Initialize AuthService with required dependencies."""
        self.user_repo = user_repo
        self.session_repo = session_repo
        self.password_hasher = password_hasher
        self.token_provider = token_provider

    def register(self, name: str, email: str, password: str) -> User:
        """Register a new user with hashed password.

        Args:
            name (str): Display name.
            email (str): Unique login identifier.
            password (str): Plaintext password.

        Returns:
            User: Persisted user entity.

        Raises:
            ValueError: If email already exists.

        """
        if self.user_repo.get_by_email(email):
            raise ValueError("Email already exists")

        max_id = self.user_repo.get_max_user_id() or 0
        next_id = max_id + 1

        hashed = self.password_hasher.hash(password)
        user = User(user_id=next_id, name=name, email=email, password_hash=hashed)
        return self.user_repo.add(user)

    def login(self, email: str, password: str) -> str:
        """Authenticate user and issue JWT token.

        Args:
            email (str): Login identifier.
            password (str): Plaintext password.

        Returns:
            str: JWT access token.

        Raises:
            ValueError: If credentials are invalid.

        """
        user = self.user_repo.get_by_email(email)
        if not user or not self.password_hasher.verify(password, user.password_hash):
            raise ValueError("Invalid credentials")

        session = Session(user_id=user.user_id)
        session.attach_user_email(user.email)
        self.session_repo.add(session)

        return self.token_provider.generate(user.user_id, session.session_id)

    def logout(self, session_id: UUID) -> None:
        """Revoke a session by its ID.

        Args:
            session_id (UUID): Session identifier to revoke.

        """
        self.session_repo.revoke(session_id)
