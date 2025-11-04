"""Set dependencies."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from core.domain.user_domain import User
from infra.config.bunddle import settings
from infra.db.pg_database import session_factory
from infra.db.ports.session_repo import SqlAlchemySessionPort
from infra.db.ports.user_repo import SqlAlchemyUserPort
from infra.services.auth_service import JwtTokenProvider  # ✅ implementación concreta


def get_db() -> Session:
    """Provide a SQLAlchemy session."""
    return session_factory()


def get_token_provider() -> JwtTokenProvider:
    """Provide a token decoder."""
    return JwtTokenProvider(secret=settings.auth.jwt_secret)


def get_session_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemySessionPort:
    """Provide session repository."""
    return SqlAlchemySessionPort(db)


def get_user_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyUserPort:
    """Provide user repository."""
    return SqlAlchemyUserPort(db)


def get_current_user(
    authorization: Annotated[str | None, Header()],
    token_provider: Annotated[JwtTokenProvider, Depends(get_token_provider)],
    session_repo: Annotated[SqlAlchemySessionPort, Depends(get_session_repo)],
    user_repo: Annotated[SqlAlchemyUserPort, Depends(get_user_repo)],
) -> User:
    """Validate token and return the current user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401, detail="Missing or invalid Authorization header"
        )

    token = authorization.removeprefix("Bearer ").strip()
    try:
        decoded = token_provider.decode(token)
    except Exception as err:
        raise HTTPException(status_code=401, detail="Invalid token") from err

    sid = decoded.get("sid")
    if not sid:
        raise HTTPException(status_code=401, detail="Token missing session ID")

    session_id = UUID(sid)
    session = session_repo.get_by_id(session_id)
    if not session or session.revoked_at:
        raise HTTPException(status_code=401, detail="Session is revoked or invalid")

    user = user_repo.get_by_id(session.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user
