"""SQLAlchemy adapter for ProjectCollaboratorRepository."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from core.domain.project_collaborator import ProjectCollaborator
from core.ports.collaborator_repo import ProjectCollaboratorRepository
from infra.db.models.project_collaborator import ProjectCollaboratorModel


class SqlAlchemyProjectCollaboratorPort(ProjectCollaboratorRepository):
    """SQLAlchemy implementation of ProjectCollaboratorRepository."""

    def __init__(self, db: Session) -> None:
        """Initialize with a SQLAlchemy session."""
        self.db = db

    def add_collaborator(
        self,
        project_id: UUID,
        user_id: int,
        role: str,
        invited_by: int,
        invited_at: datetime | None = None,
    ) -> ProjectCollaborator:
        """Add or update a collaborator for a project."""
        record = (
            self.db.query(ProjectCollaboratorModel)
            .filter_by(project_id=project_id, user_id=user_id)
            .first()
        )

        if record:
            record.role = role
            record.invited_by = invited_by
            record.invited_at = invited_at or datetime.now(UTC)
        else:
            record = ProjectCollaboratorModel(
                project_id=project_id,
                user_id=user_id,
                role=role,
                invited_by=invited_by,
                invited_at=invited_at or datetime.now(UTC),
            )
            self.db.add(record)

        self.db.flush()
        self.db.refresh(record)
        return self._to_domain(record)

    def get_role(self, user_id: int, project_id: UUID) -> str | None:
        """Retrieve the role of a user on a specific project."""
        record = (
            self.db.query(ProjectCollaboratorModel)
            .filter_by(project_id=project_id, user_id=user_id)
            .first()
        )
        return record.role if record else None

    def get_collaborators(self, project_id: UUID) -> list[ProjectCollaborator]:
        """List all collaborators for a given project."""
        records = (
            self.db.query(ProjectCollaboratorModel)
            .filter_by(project_id=project_id)
            .all()
        )
        return [self._to_domain(record) for record in records]

    def list_project_ids_for_user(self, user_id: int) -> list[UUID]:
        """Return all project IDs where the user is a collaborator."""
        records = (
            self.db.query(ProjectCollaboratorModel.project_id)
            .filter_by(user_id=user_id)
            .distinct()
            .all()
        )
        return [r.project_id for r in records]

    def _to_domain(self, model: ProjectCollaboratorModel) -> ProjectCollaborator:
        """Convert ORM model to domain entity."""
        return ProjectCollaborator(
            project_id=model.project_id,
            user_id=model.user_id,
            role=model.role,
            invited_by=model.invited_by,
            invited_at=model.invited_at,
        )
