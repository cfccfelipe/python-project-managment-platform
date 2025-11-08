"""Infrastructure implementation of RoleChecker for project-level RBAC."""

from uuid import UUID

from sqlalchemy.orm import Session

from core.domain.project_collaborator import CollaboratorRole
from core.ports.role_checker import RoleChecker as RoleCheckerPort
from infra.db.models.project_collaborator import ProjectCollaboratorModel
from infra.db.models.projects import ProjectModel
from infra.db.ports.user_repo import SqlAlchemyUserPort


class SqlAlchemyRoleChecker(RoleCheckerPort):
    """SQLAlchemy-based role checker enforcing project-level access rules.

    Supports:
    - Ownership validation
    - Role-based access for viewers and editors
    - Collaboration checks via project_collaborators table
    - User existence validation
    """

    def __init__(self, db: Session) -> None:
        """Initialize with a SQLAlchemy session."""
        self.db = db
        self.user_repo = SqlAlchemyUserPort(db)  # ✅ Expuesto para validación externa

    def assert_owner(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user is the owner of the specific project."""
        project = self.db.get(ProjectModel, project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        if project.owner_id != user_id:
            raise PermissionError(
                f"User {user_id} is not the owner of project {project_id}"
            )

    def assert_can_view(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can view the project (owner or viewer/editor)."""
        project = self.db.get(ProjectModel, project_id)
        if not project:
            raise PermissionError(f"Project {project_id} not found.")

        if project.owner_id == user_id:
            return

        self.assert_collaborator(user_id, project_id, required_role="viewer")

    def assert_can_edit(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can edit the project (owner or editor)."""
        project = self.db.get(ProjectModel, project_id)
        if not project:
            raise PermissionError(f"Project {project_id} not found.")

        if project.owner_id == user_id:
            return

        self.assert_collaborator(user_id, project_id, required_role="editor")

    def assert_collaborator(
        self, user_id: int, project_id: UUID, required_role: str
    ) -> None:
        """Ensure the user is a collaborator with sufficient role."""
        record = (
            self.db.query(ProjectCollaboratorModel)
            .filter_by(project_id=project_id, user_id=user_id)
            .first()
        )

        if not record:
            raise PermissionError(
                f"User {user_id} is not a collaborator on project {project_id}."
            )

        if (
            required_role == CollaboratorRole.EDITOR
            and record.role != CollaboratorRole.EDITOR.value
        ):
            raise PermissionError(
                f"User {user_id} lacks editor access on project {project_id}."
            )
