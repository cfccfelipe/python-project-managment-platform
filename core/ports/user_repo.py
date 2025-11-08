"""Repository interface for User persistence."""

from abc import ABC, abstractmethod

from core.domain.user_domain import User


class UserRepository(ABC):
    """Repository interface for User persistence and identity management."""

    @abstractmethod
    def add(self, user: User) -> User:
        """Persist a new user to the data store.

        Args:
            user (User): The user entity to persist.

        Returns:
            User: The persisted user with any generated fields (e.g. ID).

        """
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        """Retrieve a user by their email login identifier.

        Args:
            email (str): The user's email address.

        Returns:
            User | None: The matching user, or None if not found.

        """
        ...

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None:
        """Retrieve a user by their unique ID.

        Args:
            user_id (int): The user's internal ID.

        Returns:
            User | None: The matching user, or None if not found.

        """
        ...

    @abstractmethod
    def update(self, user: User) -> User:
        """Update an existing user in the data store.

        Args:
            user (User): The user entity with updated fields.

        Returns:
            User: The updated user.

        """
        ...

    @abstractmethod
    def list_all(self) -> list[User]:
        """List all users in the system.

        Returns:
            list[User]: All persisted users.

        """
        ...

    @abstractmethod
    def delete(self, user_id: int) -> None:
        """Permanently delete a user from the data store.

        Args:
            user_id (int): The user's internal ID.

        Returns:
            None

        """
        ...

    @abstractmethod
    def get_max_user_id(self) -> int | None:
        """Retrieve the maximum user ID currently in use."""
        ...
