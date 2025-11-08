"""Interface for role-based access control on projects."""

from abc import ABC, abstractmethod
from uuid import UUID


class RoleChecker(ABC):
    """Contract for verifying user roles and access capabilities."""

    @abstractmethod
    def assert_owner(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user is a project owner.

        Args:
            user_id (int): The user's UUID.
            project_id (UUID): The projec's UUID.

        Raises:
            PermissionError: If the user is not an owner.

        """
        ...

    @abstractmethod
    def assert_can_view(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can view the project.

        Args:
            user_id (UUID): The user's UUID.
            project_id (UUID): The project's UUID.

        Raises:
            PermissionError: If the user lacks view access.

        """
        ...

    @abstractmethod
    def assert_can_edit(self, user_id: int, project_id: UUID) -> None:
        """Ensure the user can edit the project.

        Args:
            user_id (UUID): The user's UUID.
            project_id (UUID): The project's UUID.

        Raises:
            PermissionError: If the user lacks edit access.

        """
        ...

    @abstractmethod
    def assert_collaborator(
        self, user_id: int, project_id: UUID, required_role: str
    ) -> None:
        """Ensure the user is a collaborator with sufficient role.

        Args:
            user_id (int): The user's ID.
            project_id (UUID): The project's ID.
            required_role (str): Minimum required role ('viewer' or 'editor').

        Raises:
            PermissionError: If the user lacks sufficient collaboration access.

        """
        ...
