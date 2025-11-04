"""Infrastructure implementation of RoleChecker for project-level RBAC."""

from uuid import UUID

from sqlalchemy.orm import Session

from core.ports.role_checker import RoleChecker as RoleCheckerPort
from infra.db.models.projects import ProjectModel


class SqlAlchemyRoleChecker(RoleCheckerPort):
    """SQLAlchemy-based role checker enforcing project-level access rules."""

    def __init__(self, db: Session) -> None:
        """Initialize with a SQLAlchemy session."""
        self.db = db

    def assert_owner(self, user_id: int) -> None:
        """Ensure the user owns at least one project."""
        exists = (
            self.db.query(ProjectModel)
            .filter(ProjectModel.owner_id == user_id)
            .limit(1)
            .first()
        )
        if not exists:
            raise PermissionError(f"User {user_id} is not an owner of any project.")

    def assert_can_view(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can view the project (owner-only for now)."""
        project = self.db.get(ProjectModel, project_id)
        if not project or project.owner_id != user_id:
            raise PermissionError(f"User {user_id} cannot view project {project_id}.")

    def assert_can_edit(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can edit the project (owner-only for now)."""
        project = self.db.get(ProjectModel, project_id)
        if not project or project.owner_id != user_id:
            raise PermissionError(f"User {user_id} cannot edit project {project_id}.")
