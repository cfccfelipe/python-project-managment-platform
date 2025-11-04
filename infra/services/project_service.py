"""Service layer for project operations using core use cases."""

from uuid import UUID

from sqlalchemy.orm import Session

from core.domain.project_domain import Project
from core.services.project.create_project_core import CreateProject
from core.services.project.delete_project_core import DeleteProject
from core.services.project.get_project_info_core import GetProjectInfo
from core.services.project.list_projects_core import ListProjects
from core.services.project.update_project_core import UpdateProject
from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.db.ports.project_repo import SqlAlchemyProjectPort


class ProjectService:
    """Application-facing service that wires project use cases with infrastructure."""

    def __init__(self, db: Session) -> None:
        """Initialize the ProjectService with a SQLAlchemy session."""
        repo = SqlAlchemyProjectPort(db)
        roles = SqlAlchemyRoleChecker(db)

        self._create = CreateProject(repo, roles)
        self._delete = DeleteProject(repo, roles)
        self._get = GetProjectInfo(repo, roles)
        self._list = ListProjects(repo)
        self._update = UpdateProject(repo, roles)

    def create(
        self,
        project_id: UUID,
        title: str,
        owner_id: int,
        description: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
    ) -> Project:
        """Create a new project."""
        return self._create.execute(
            project_id=project_id,
            title=title,
            owner_id=owner_id,
            description=description,
            phase_id=phase_id,
            license_id=license_id,
            priority_id=priority_id,
        )

    def delete(self, project_id: UUID, editor_id: int) -> Project:
        """Soft-delete a project."""
        return self._delete.execute(project_id, editor_id)

    def get(self, project_id: UUID, viewer_id: int) -> Project:
        """Get project information."""
        return self._get.execute(project_id, viewer_id)

    def list(self, user_id: int) -> list[Project]:
        """List projects accessible to the user."""
        return self._list.execute(user_id)

    def update(
        self,
        project_id: UUID,
        editor_id: int,
        title: str | None = None,
        description: str | None = None,
        endpoints: dict | None = None,
        settings: dict | None = None,
        image_url: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
    ) -> Project:
        """Update project metadata and configuration."""
        return self._update.execute(
            project_id=project_id,
            editor_id=editor_id,
            title=title,
            description=description,
            endpoints=endpoints,
            settings=settings,
            image_url=image_url,
            phase_id=phase_id,
            license_id=license_id,
            priority_id=priority_id,
        )


def get_project_service(db: Session) -> ProjectService:
    """Create factory function to create a ProjectService instance."""
    return ProjectService(db)
