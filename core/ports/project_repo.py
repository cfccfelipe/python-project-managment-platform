"""Repository interface for Project persistence."""

from abc import ABC, abstractmethod
from uuid import UUID

from core.domain.project_domain import Project


class ProjectRepository(ABC):
    """Repository interface for Project lifecycle and metadata management."""

    @abstractmethod
    def add(self, project: Project) -> Project:
        """Persist a new project to the data store.

        Args:
            project (Project): The project entity to persist.

        Returns:
            Project: The persisted project with any generated fields ( ID, timestamps).

        """
        ...

    @abstractmethod
    def get_by_id(self, project_id: UUID) -> Project | None:
        """Retrieve a project by its unique identifier.

        Args:
            project_id (UUID): The project's UUID.

        Returns:
            Project | None: The matching project, or None if not found.

        """
        ...

    @abstractmethod
    def list_by_user(self, user_id: int) -> list[Project]:
        """Retrieve all projects accessible to a given user.

        Args:
            user_id (UUID): The user's UUID.

        Returns:
            list[Project]: All visible projects for the user.

        """
        ...

    @abstractmethod
    def update(self, project: Project) -> Project:
        """Update an existing project in the data store.

        Args:
            project (Project): The project entity with updated fields.

        Returns:
            Project: The updated project.

        """
        ...

    @abstractmethod
    def soft_delete(self, project_id: UUID, editor_id: int) -> Project:
        """Soft-delete a project by setting its deleted timestamp.

        Args:
            project_id (UUID): The project's UUID.
            editor_id (UUID): The user performing the deletion.

        Returns:
            Project: The soft-deleted project.

        """
        ...

    @abstractmethod
    def list_recent(self, limit: int = 50) -> list[Project]:
        """List the most recently created projects.

        Args:
            limit (int): Maximum number of projects to return.

        Returns:
            list[Project]: Recent projects ordered by creation time.

        """
        ...

    @abstractmethod
    def exists(self, project_id: UUID) -> bool:
        """Check if a project exists.

        Args:
            project_id (UUID): The project's UUID.

        Returns:
            bool: True if the project exists, False otherwise.

        """
        ...
