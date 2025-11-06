"""Domain entity representing a user collaborating on a project."""

from datetime import UTC, datetime
from enum import Enum
from uuid import UUID


class CollaboratorRole(str, Enum):
    """Valid roles for project collaborators."""

    VIEWER = "viewer"
    EDITOR = "editor"

    @classmethod
    def is_valid(cls, value: str) -> bool:
        """Validate enum."""
        return value in cls._value2member_map_


class ProjectCollaborator:
    """Domain entity for managing project collaboration."""

    def __init__(
        self,
        project_id: UUID,
        user_id: int,
        role: str,
        invited_by: int,
        invited_at: datetime | None = None,
    ) -> None:
        """Initialize a ProjectCollaborator entity."""
        self.project_id = project_id
        self.user_id = user_id
        self.role = self._validate_role(role)
        self.invited_by = invited_by
        self.invited_at = invited_at or datetime.now(UTC)

    def _validate_role(self, role: str) -> CollaboratorRole:
        """Domain rule: validate collaborator role."""
        if not CollaboratorRole.is_valid(role):
            raise ValueError(f"Invalid collaborator role: {role}")
        return CollaboratorRole(role)

    def to_dict(self) -> dict:
        """Create collaborator dict."""
        return {
            "project_id": self.project_id,
            "user_id": self.user_id,
            "role": self.role.value,
            "invited_by": self.invited_by,
            "invited_at": self.invited_at.isoformat(),
        }
