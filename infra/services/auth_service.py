"""Factory for assembling the AuthService with infrastructure dependencies."""

from sqlalchemy.orm import Session

from core.ports.password_hasher import PasswordHasher
from core.ports.session_repo import SessionRepository
from core.ports.token_provider import TokenProvider
from core.ports.user_repo import UserRepository
from core.services.auth_services_core import AuthService
from infra.auth.password import BcryptPasswordHasher, Sha256PasswordHasher
from infra.auth.tokens import JwtTokenProvider
from infra.config.auth import AuthSettings
from infra.config.bunddle import settings
from infra.config.types import PasswordAlgorithm
from infra.db.ports.session_repo import SqlAlchemySessionPort
from infra.db.ports.user_repo import SqlAlchemyUserPort


def get_auth_service(
    db: Session, settings: AuthSettings = settings.auth
) -> AuthService:
    """Assemble AuthService with configured infrastructure components.

    Args:
        db (Session): SQLAlchemy session.
        settings (AuthSettings): Loaded authentication settings.

    Returns:
        AuthService: Fully wired authentication service.

    """
    # Token provider
    token_provider: TokenProvider = JwtTokenProvider(secret=settings.jwt_secret)

    # Password hasher
    if settings.password_algorithm == PasswordAlgorithm.BCRYPT:
        password_hasher: PasswordHasher = BcryptPasswordHasher(
            rounds=settings.password_salt_rounds
        )
    else:
        password_hasher = Sha256PasswordHasher(salt=settings.password_salt)

    # Repositories
    user_repo: UserRepository = SqlAlchemyUserPort(db)
    session_repo: SessionRepository = SqlAlchemySessionPort(db)

    # Assemble service
    return AuthService(
        user_repo=user_repo,
        session_repo=session_repo,
        password_hasher=password_hasher,
        token_provider=token_provider,
    )
