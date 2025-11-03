"""Domain entity for system users."""

from datetime import UTC, datetime


class User:
    """Domain entity representing a system user."""

    def __init__(
        self,
        user_id: int,
        name: str,
        email: str,
        password_hash: str,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> None:
        """Initialize a User entity.

        Args:
            user_id (int): Internal user identifier.
            name (str): Display name.
            email (str): Unique login identifier.
            password_hash (str): Hashed password.
            created_at (datetime | None): Creation timestamp.
            updated_at (datetime | None): Last update timestamp.

        """
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at or datetime.now(UTC)
        self.updated_at = updated_at or datetime.now(UTC)

    def change_password(self, new_hash: str) -> None:
        """Domain rule: update password hash and timestamp."""
        self.password_hash = new_hash
        self.updated_at = datetime.now(UTC)

    def rename(self, new_name: str) -> None:
        """Domain rule: update display name and timestamp."""
        self.name = new_name
        self.updated_at = datetime.now(UTC)

    def change_email(self, new_email: str) -> None:
        """Domain rule: update email and timestamp."""
        self.email = new_email
        self.updated_at = datetime.now(UTC)

    def verify_password(self, input_hash: str) -> bool:
        """Domain rule: verify password hash."""
        return self.password_hash == input_hash

    def to_dict(self) -> dict:
        """Serialize User to a dictionary."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
