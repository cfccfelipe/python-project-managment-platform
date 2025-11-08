"""Project routes for the Project Management Platform API."""

from collections.abc import Generator
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from apps.api.v1.dependencies import get_current_user
from apps.api.v1.schemas.project import (
    ProjectCreateDTO,
    ProjectListResponseDTO,
    ProjectResponseDTO,
    ProjectUpdateDTO,
)
from core.domain.project_domain import Project
from core.domain.user_domain import User
from core.services.project.create_project_core import (
    CreateProject,
)
from core.services.project.delete_project_core import (
    DeleteProject,
)
from core.services.project.get_project_info_core import (
    GetProjectInfo,
)
from core.services.project.list_projects_core import (
    ListProjects,
)
from core.services.project.update_project_core import (
    UpdateProject,
)
from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.db.pg_database import session_factory
from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from infra.db.ports.project_repo import SqlAlchemyProjectPort

router = APIRouter()


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure it's closed."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def get_repo(db: Annotated[Session, Depends(get_db)]) -> SqlAlchemyProjectPort | None:
    """Get repo."""
    return SqlAlchemyProjectPort(db)


def get_role_checker(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyRoleChecker:
    """Check role."""
    return SqlAlchemyRoleChecker(db)


def get_collab_repo(
    db: Annotated[Session, Depends(get_db)],
) -> SqlAlchemyProjectCollaboratorPort:
    """Get projects where i colab."""
    return SqlAlchemyProjectCollaboratorPort(db)


@router.post(
    "/projects", response_model=ProjectResponseDTO, status_code=status.HTTP_201_CREATED
)
def create_project(
    payload: ProjectCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    repo: Annotated[SqlAlchemyProjectPort, Depends(get_repo)],
    checker: Annotated[SqlAlchemyRoleChecker, Depends(get_role_checker)],
    user: Annotated[User, Depends(get_current_user)],
) -> Project:
    """Create a new project for the current user."""
    use_case = CreateProject(repo, checker)

    try:
        project = use_case.execute(
            project_id=uuid4(),
            title=payload.title,
            owner_id=user.user_id,
            description=payload.description,
            phase_id=payload.phase_id,
            license_id=payload.license_id,
            priority_id=payload.priority_id,
            endpoints=payload.endpoints,
            settings=payload.settings,
            image_url=payload.image_url,
        )

        db.commit()
        return project
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(err)
        ) from err


@router.get("/projects", response_model=ProjectListResponseDTO)
def list_projects(
    repo: Annotated[SqlAlchemyProjectPort, Depends(get_repo)],
    collab_repo: Annotated[SqlAlchemyProjectCollaboratorPort, Depends(get_collab_repo)],
    user: Annotated[User, Depends(get_current_user)],
) -> ProjectListResponseDTO:
    """List projects owned or invited to."""
    use_case = ListProjects(repo)
    owned_projects = use_case.execute(user.user_id)

    # 🔹 Obtener proyectos donde el usuario es colaborador
    invited_project_ids = collab_repo.list_project_ids_for_user(user.user_id)
    invited_projects = repo.get_many_by_ids(invited_project_ids)

    # 🔹 Unificar y eliminar duplicados si aplica
    all_projects = {p.project_id: p for p in owned_projects + invited_projects}
    dto_projects = [
        ProjectResponseDTO.model_validate(p.__dict__) for p in all_projects.values()
    ]
    return ProjectListResponseDTO(projects=dto_projects)


@router.get("/project/{project_id}/info", response_model=ProjectResponseDTO)
def get_project_info(
    project_id: UUID,
    repo: Annotated[SqlAlchemyProjectPort, Depends(get_repo)],
    checker: Annotated[SqlAlchemyRoleChecker, Depends(get_role_checker)],
    user: Annotated[User, Depends(get_current_user)],
) -> Project:
    """Get project."""
    use_case = GetProjectInfo(repo, checker)
    try:
        return use_case.execute(project_id, user.user_id)
    except ValueError as err:
        raise HTTPException(status_code=404, detail=str(err)) from err


@router.put("/project/{project_id}/info", response_model=ProjectResponseDTO)
def update_project_info(
    project_id: UUID,
    payload: ProjectUpdateDTO,
    db: Annotated[Session, Depends(get_db)],
    repo: Annotated[SqlAlchemyProjectPort, Depends(get_repo)],
    checker: Annotated[SqlAlchemyRoleChecker, Depends(get_role_checker)],
    user: Annotated[User, Depends(get_current_user)],
) -> Project:
    """Update project."""
    use_case = UpdateProject(repo, checker)
    try:
        project = use_case.execute(
            project_id=project_id,
            editor_id=user.user_id,  # ✅ Este es el parámetro correcto
            title=payload.title,
            description=payload.description,
            phase_id=payload.phase_id,
            license_id=payload.license_id,
            priority_id=payload.priority_id,
            endpoints=payload.endpoints,
            settings=payload.settings,
            image_url=payload.image_url,
        )

        db.commit()
        return project
    except ValueError as err:
        raise HTTPException(status_code=404, detail=str(err)) from err


@router.delete("/project/{project_id}", response_model=ProjectResponseDTO)
def delete_project(
    project_id: UUID,
    db: Annotated[Session, Depends(get_db)],
    repo: Annotated[SqlAlchemyProjectPort, Depends(get_repo)],
    checker: Annotated[SqlAlchemyRoleChecker, Depends(get_role_checker)],
    user: Annotated[User, Depends(get_current_user)],
) -> Project:
    """Delete project."""
    use_case = DeleteProject(repo, checker)
    try:
        project = use_case.execute(project_id, user.user_id)
        db.commit()
        return project
    except ValueError as err:
        raise HTTPException(status_code=404, detail=str(err)) from err
