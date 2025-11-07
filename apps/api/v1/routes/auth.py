"""Authentication routes for the Project Management Platform API."""

from collections.abc import Generator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from apps.api.v1.dependencies import get_current_user
from apps.api.v1.schemas.user import (
    LoginRequest,
    LogoutRequest,
    LogOutResponse,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from core.services.auth_services_core import AuthService
from infra.db.pg_database import session_factory
from infra.services.auth_service import get_auth_service

router = APIRouter()


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure it's closed."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def get_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    """Dependency to get the AuthService."""
    return get_auth_service(db)


@router.post("/register", response_model=UserResponse)
def register_user(
    payload: UserCreate,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[AuthService, Depends(get_service)],
) -> UserResponse | JSONResponse:
    """Register a new user."""
    try:
        user = service.register(payload.name, payload.email, payload.password)
        db.commit()
        return UserResponse(user_id=user.user_id, name=user.name, email=user.email)
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"detail": str(e), "code": "EMAIL_ALREADY_REGISTERED"},
        )


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> UserResponse:
    """Return current authenticated user."""
    return current_user


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[AuthService, Depends(get_service)],
) -> TokenResponse:
    """Authenticate user and return access token."""
    try:
        token = service.login(payload.email, payload.password)
        db.commit()
        return TokenResponse(access_token=token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e


@router.post("/logout", response_model=LogOutResponse)
def logout(
    payload: LogoutRequest,
    service: Annotated[AuthService, Depends(get_service)],
    db: Annotated[Session, Depends(get_db)],
) -> LogOutResponse:
    """Logout user by invalidating the session."""
    decoded = service.token_provider.decode(payload.token)
    session_id = decoded.get("sid")
    if not session_id:
        raise HTTPException(status_code=400, detail="Invalid token")
    service.logout(session_id)
    db.commit()
    return LogOutResponse(detail=f"Logged out {session_id}")
