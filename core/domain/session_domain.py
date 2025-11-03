"""Domain entity for user sessions."""

import uuid
from datetime import UTC, datetime, timedelta


class Session:
    """Domain entity representing a user session."""

    def __init__(
        self,
        user_id: int,
        session_id: uuid.UUID | None = None,
        created_at: datetime | None = None,
        last_active_at: datetime | None = None,
        expires_at: datetime | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        revoked_at: datetime | None = None,
        meta_data: dict | None = None,
    ) -> None:
        """Initialize a Session entity.

        Args:
            user_id (int): ID of the user owning the session.
            session_id (UUID | None): Unique session identifier.
            created_at (datetime | None): Timestamp of session creation.
            last_active_at (datetime | None): Timestamp of last activity.
            expires_at (datetime | None): Expiry timestamp.
            ip_address (str | None): Optional IP address.
            user_agent (str | None): Optional user agent string.
            revoked_at (datetime | None): Timestamp of revocation.
            meta_data (dict | None): Optional metadata dictionary.

        """
        self.session_id = session_id or uuid.uuid4()
        self.user_id = user_id
        self.created_at = created_at or datetime.now(UTC)
        self.last_active_at = last_active_at
        self.expires_at = expires_at
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.revoked_at = revoked_at
        self.meta_data = meta_data or {}

    def revoke(self) -> None:
        """Domain rule: revoke the session."""
        self.revoked_at = datetime.now(UTC)

    def was_revoked(self) -> bool:
        """Check if the session was explicitly revoked."""
        return self.revoked_at is not None

    def touch(self) -> None:
        """Domain rule: update last active timestamp."""
        self.last_active_at = datetime.now(UTC)

    def is_active(self) -> bool:
        """Check if the session is still valid."""
        if self.revoked_at:
            return False
        return not (self.expires_at and datetime.now(UTC) > self.expires_at)

    def is_expired(self) -> bool:
        """Check if session has expired."""
        return bool(self.expires_at and datetime.now(UTC) > self.expires_at)

    def extend_expiry(self, duration: timedelta) -> None:
        """Domain rule: extend session expiry."""
        if self.expires_at:
            self.expires_at += duration
        else:
            self.expires_at = datetime.now(UTC) + duration

    def attach_user_email(self, email: str) -> None:
        """Attach user email to metadata for audit and observability."""
        self.meta_data["user_email"] = email

    def to_dict(self) -> dict:
        """Serialize Session to a dictionary."""
        return {
            "session_id": str(self.session_id),
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "last_active_at": self.last_active_at.isoformat()
            if self.last_active_at
            else None,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "revoked_at": self.revoked_at.isoformat() if self.revoked_at else None,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "meta_data": self.meta_data,
        }
