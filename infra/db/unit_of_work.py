"""Unit of Work implementation using SQLAlchemy.

Defines a transactional boundary for coordinating multiple repository operations
within a SQLAlchemy session. Encapsulates session lifecycle, commit/rollback logic,
and supports context-managed usage for clean resource handling.

Usage:
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users.add(...)
        uow.commit()

Design Notes:
- Uses `session_factory` from `pg_database.py` for consistent session creation.
- Intended for use in service orchestration, testing, and repository coordination.
- Compatible with dependency injection and mocking.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TypeVar

from sqlalchemy.orm import Session

from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from infra.db.ports.session_repo import SqlAlchemySessionPort
from infra.db.ports.user_repo import SqlAlchemyUserPort

TUnitOfWork = TypeVar("TUnitOfWork", bound="SqlAlchemyUnitOfWorkBase")


class SqlAlchemyUnitOfWorkBase(ABC):
    """Abstract base for coordinating transactional work across repositories."""

    users: SqlAlchemyUserPort
    users_sessions: SqlAlchemySessionPort

    @abstractmethod
    def __enter__(self: TUnitOfWork) -> TUnitOfWork:
        """Begin a new transactional session context.

        Returns:
            SqlAlchemyUnitOfWorkBase: The active unit of work instance.

        """
        raise NotImplementedError

    @abstractmethod
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: object | None,
    ) -> None:
        """Clean up the session context, handling rollback and closure.

        Args:
            exc_type: Exception type if raised.
            exc_val: Exception instance if raised.
            exc_tb: Traceback object if raised.

        """
        raise NotImplementedError

    @abstractmethod
    def commit(self) -> None:
        """Commit the current transaction."""
        raise NotImplementedError

    @abstractmethod
    def rollback(self) -> None:
        """Roll back the current transaction."""
        raise NotImplementedError

    @property
    @abstractmethod
    def session(self) -> Session:
        """Expose the active SQLAlchemy session.

        Returns:
            Session: The current SQLAlchemy session.

        """
        raise NotImplementedError


class SqlAlchemyUnitOfWork(SqlAlchemyUnitOfWorkBase):
    """Concrete SQLAlchemy Unit of Work implementation."""

    def __init__(self, session_factory: Callable[[], Session]) -> None:
        """Initialize the unit of work with a SQLAlchemy session factory.

        Args:
            session_factory: A callable that returns a new SQLAlchemy session.

        """
        self._session_factory: Callable[[], Session] = session_factory
        self._db_session: Session | None = None

    def __enter__(self) -> "SqlAlchemyUnitOfWork":
        """Create a new session and initialize repositories.

        Returns:
            SqlAlchemyUnitOfWork: The active unit of work instance.

        """
        self._db_session = self._session_factory()
        self.users = SqlAlchemyUserPort(self._db_session)
        self.users_sessions = SqlAlchemySessionPort(self._db_session)
        self.project_collaborators = SqlAlchemyProjectCollaboratorPort(self._db_session)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: object | None,
    ) -> None:
        """Handle session cleanup and rollback on exception.

        Commits if no exception occurred, otherwise rolls back.
        Always closes the session.
        """
        if self._db_session is not None:
            try:
                if exc_type:
                    self._db_session.rollback()
                else:
                    self._db_session.commit()
            finally:
                self._db_session.close()

    def commit(self) -> None:
        """Commit the current transaction."""
        if self._db_session:
            self._db_session.commit()

    def rollback(self) -> None:
        """Roll back the current transaction."""
        if self._db_session:
            self._db_session.rollback()

    @property
    def session(self) -> Session:
        """Expose the current SQLAlchemy session.

        Returns:
            Session: The active session.

        """
        if not self._db_session:
            raise RuntimeError("Session not initialized. Use within a context block.")

        return self._db_session
