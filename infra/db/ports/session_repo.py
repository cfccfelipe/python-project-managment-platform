"""SQLAlchemy implementation of the SessionRepository port."""

from datetime import datetime
from uuid import UUID
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session as SQLASession

from core.domain.session_domain import Session
from core.ports.session_repo import SessionRepository
from infra.db.models.users import SessionModel

UTC = ZoneInfo("UTC")


class SqlAlchemySessionPort(SessionRepository):
    """SQLAlchemy-based implementation of SessionRepository.

    This repository manages persistence and lifecycle operations for session entities.
    It supports creation, revocation, lookup, update, and audit of user sessions.

    Revocation is modeled via `revoked_at: | None`, enabling temporal reasoning.
    Active sessions are defined as those with `revoked_at IS NULL`.

    Attributes:
        session (SQLASession): Active SQLAlchemy session scoped to a transaction.

    """

    def __init__(self, session: SQLASession) -> None:
        """Initialize the session repository with a SQLAlchemy session.

        Args:
            session (SQLASession): SQLAlchemy session for executing queries.

        """
        self.session = session

    def add(self, session: Session) -> Session:
        """Persist a new session to the database.

        The session is stored with `revoked_at = None`, indicating it is active.

        Args:
            session (Session): Domain session entity to persist.

        """
        model = SessionModel(
            session_id=session.session_id,
            user_id=session.user_id,
            created_at=session.created_at,
            revoked_at=None,
        )
        self.session.add(model)
        return session

    def revoke(self, session_id: UUID) -> Session:
        """Mark a session as revoked by setting its `revoked_at` timestamp.

        Args:
            session_id (UUID): Unique session identifier to revoke.

        """
        model = self.session.get(SessionModel, session_id)
        if model is None:
            raise ValueError(f"Session {session_id} not found")
        model.revoked_at = datetime.now(UTC)
        return self._to_domain(model)

    def delete(self, session_id: UUID) -> None:
        """Permanently delete a session from the database.

        Args:
            session_id (UUID): Unique session identifier to delete.

        """
        self.session.query(SessionModel).filter_by(session_id=session_id).delete()

    def get_by_id(self, session_id: UUID) -> Session | None:
        """Retrieve a session by its unique identifier.

        Args:
            session_id (UUID): Unique session identifier.

        Returns:
            Session | None: Matching session or None if not found.

        """
        model = self.session.get(SessionModel, session_id)
        return self._to_domain(model) if model else None

    def get_by_user_id(self, user_id: int) -> list[Session]:
        """Retrieve all sessions associated with a given user.

        Args:
            user_id (int): Unique user identifier.

        Returns:
            list[Session]: All sessions linked to the user.

        """
        models = self.session.query(SessionModel).filter_by(user_id=user_id).all()
        return [self._to_domain(m) for m in models]

    def get_active_by_user_id(self, user_id: int) -> list[Session]:
        """Retrieve active (non-revoked) sessions for a user.

        Active sessions are defined as those with `revoked_at IS NULL`.

        Args:
            user_id (int): Unique user identifier.

        Returns:
            list[Session]: Active sessions linked to the user.

        """
        models = (
            self.session.query(SessionModel)
            .filter_by(user_id=user_id)
            .filter(SessionModel.revoked_at.is_(None))
            .all()
        )
        return [self._to_domain(m) for m in models]

    def list_recent(self, limit: int = 10) -> list[Session]:
        """List the most recently created sessions across all users.

        Args:
            limit (int): Maximum number of sessions to return.

        Returns:
            list[Session]: Recent session entities ordered by creation time descending.

        """
        models = (
            self.session.query(SessionModel)
            .order_by(SessionModel.created_at.desc())
            .limit(limit)
            .all()
        )
        return [self._to_domain(m) for m in models]

    def update(self, session: Session) -> Session:
        """Update an existing session's `user_id`.

        This method does not modify revocation or timestamps.

        Args:
            session (Session): Updated domain session entity.

        Returns:
            Session | None: Updated session if found, otherwise None.

        """
        model = self.session.get(SessionModel, session.session_id)
        if model is None:
            raise ValueError(f"Session {session.session_id} not found")
        model.user_id = session.user_id
        return self._to_domain(model)

    def touch(self, session_id: UUID) -> None:
        """Update the `last_active_at` timestamp to reflect recent activity.

        Args:
            session_id (UUID): Unique session identifier.

        """
        model = self.session.get(SessionModel, session_id)
        if model:
            model.last_active_at = datetime.now(UTC)

    def _to_domain(self, model: SessionModel) -> Session:
        """Convert a SQLAlchemy ORM model to a domain session entity.

        Args:
            model (SessionModel): SQLAlchemy model instance.

        Returns:
            Session: Domain session entity.

        """
        return Session(
            session_id=UUID(str(model.session_id)),
            user_id=model.user_id,
            created_at=model.created_at,
        )
