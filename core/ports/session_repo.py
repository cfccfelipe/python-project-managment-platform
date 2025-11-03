"""Repository interface for Session persistence."""

from abc import ABC, abstractmethod
from uuid import UUID

from core.domain.session_domain import Session


class SessionRepository(ABC):
    """Repository interface for Session persistence and lifecycle management."""

    @abstractmethod
    def add(self, session: Session) -> Session:
        """Persist a new session to the data store.

        Args:
            session (Session): The session entity to persist.

        Returns:
            Session: The persisted session with any generated fields (e.g. ID).

        """
        ...

    @abstractmethod
    def get_by_id(self, session_id: UUID) -> Session | None:
        """Retrieve a session by its unique identifier.

        Args:
            session_id (UUID): The session's UUID.

        Returns:
            Session | None: The matching session, or None if not found.

        """
        ...

    @abstractmethod
    def get_by_user_id(self, user_id: int) -> list[Session]:
        """Retrieve all sessions associated with a given user.

        Args:
            user_id (int): The user's ID.

        Returns:
            list[Session]: All sessions for the user.

        """
        ...

    @abstractmethod
    def update(self, session: Session) -> Session:
        """Update an existing session in the data store.

        Args:
            session (Session): The session entity with updated fields.

        Returns:
            Session: The updated session.

        """
        ...

    @abstractmethod
    def revoke(self, session_id: UUID) -> Session:
        """Revoke a session by setting its revoked timestamp.

        Args:
            session_id (UUID): The session's UUID.

        Returns:
            Session: The revoked session.

        """
        ...

    @abstractmethod
    def list_recent(self, limit: int = 50) -> list[Session]:
        """List the most recently created sessions.

        Args:
            limit (int): Maximum number of sessions to return.

        Returns:
            list[Session]: Recent sessions ordered by creation time.

        """
        ...

    @abstractmethod
    def delete(self, session_id: UUID) -> None:
        """Permanently delete a session from the data store.

        Args:
            session_id (UUID): The session's UUID.

        Returns:
            None

        """
        ...

    @abstractmethod
    def get_active_by_user_id(self, user_id: int) -> list[Session]:
        """Retrieve all active (non-revoked, non-expired) sessions for a user.

        Args:
            user_id (int): The user's ID.

        Returns:
            list[Session]: Active sessions for the user.

        """
        ...

    @abstractmethod
    def touch(self, session_id: UUID) -> None:
        """Update the last active timestamp for a session.

        Args:
            session_id (UUID): The session's UUID.

        Returns:
            None

        """
        ...
