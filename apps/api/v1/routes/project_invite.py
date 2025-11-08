"""Routes for project collaboration."""

from collections.abc import Generator
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.v1.dependencies import get_current_user
from apps.api.v1.schemas.invite_request import (
    CollaboratorResponseDTO,
    InviteRequest,
)
from core.domain.user_domain import User
from core.services.invite_collaborator import CollaborationService
from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.db.pg_database import session_factory
from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from infra.db.ports.project_repo import SqlAlchemyProjectPort
from infra.db.ports.user_repo import SqlAlchemyUserPort  # ✅ Importado

router = APIRouter()


# 🔹 Shared dependencies
def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure it's closed after use."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def get_collab_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyProjectCollaboratorPort:
    """Provide the project collaborator repository."""
    return SqlAlchemyProjectCollaboratorPort(db)


def get_role_checker(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyRoleChecker:
    """Provide the role checker for access control."""
    return SqlAlchemyRoleChecker(db)


def get_project_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyProjectPort:
    """Provide the project repository."""
    return SqlAlchemyProjectPort(db)


def get_user_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyUserPort:
    """Provide the user repository."""
    return SqlAlchemyUserPort(db)


def get_collaboration_service(
    repo: Annotated[SqlAlchemyProjectCollaboratorPort, Depends(get_collab_repo)],
    checker: Annotated[SqlAlchemyRoleChecker, Depends(get_role_checker)],
    project_repo: Annotated[SqlAlchemyProjectPort, Depends(get_project_repo)],
    user_repo: Annotated[SqlAlchemyUserPort, Depends(get_user_repo)],  # ✅ Agregado
) -> CollaborationService:
    """Wire the collaboration service for inviting and listing collaborators."""
    return CollaborationService(repo, checker, project_repo, user_repo)


# 🔹 Invite collaborator
@router.post(
    "/project/{project_id}/invite",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Invite collaborator to project",
)
def invite_collaborator(
    project_id: UUID,
    payload: InviteRequest,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CollaborationService, Depends(get_collaboration_service)],
) -> None:
    """Invite a user to collaborate on a project."""
    try:
        service.invite(
            project_id=project_id,
            user_id=payload.user_id,
            role=payload.role,
            invited_by=user.user_id,
        )
        db.commit()
    except PermissionError as err:
        raise HTTPException(status_code=403, detail=str(err)) from err
    except ValueError as err:
        if "not found" in str(err).lower():
            raise HTTPException(status_code=404, detail=str(err)) from err
        raise HTTPException(status_code=400, detail=str(err)) from err


# 🔹 List collaborators
@router.get(
    "/project/{project_id}/collaborators",
    response_model=list[CollaboratorResponseDTO],
    summary="List collaborators for a project",
)
def list_collaborators(
    project_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CollaborationService, Depends(get_collaboration_service)],
) -> list[CollaboratorResponseDTO]:
    """List all collaborators for a given project."""
    try:
        collaborators = service.list_collaborators(project_id, user.user_id)
        return [
            CollaboratorResponseDTO.model_validate(c.__dict__) for c in collaborators
        ]
    except PermissionError as err:
        raise HTTPException(status_code=403, detail=str(err)) from err
