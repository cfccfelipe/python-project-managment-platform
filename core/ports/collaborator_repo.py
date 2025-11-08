"""Port for persisting and retrieving project collaborator relationships."""

from abc import ABC, abstractmethod
from uuid import UUID

from core.domain.project_collaborator import ProjectCollaborator


class ProjectCollaboratorRepository(ABC):
    """Contract for managing project collaborators."""

    @abstractmethod
    def add_collaborator(
        self,
        project_id: UUID,
        user_id: int,
        role: str,
        invited_by: int,
    ) -> ProjectCollaborator:
        """Persist a new collaborator or update role if already invited."""
        ...

    @abstractmethod
    def get_role(
        self,
        user_id: int,
        project_id: UUID,
    ) -> str | None:
        """Return the collaborator role for a given user and project, if any."""
        ...

    @abstractmethod
    def get_collaborators(
        self,
        project_id: UUID,
    ) -> list[ProjectCollaborator]:
        """Return all collaborators for a given project."""
        ...
