"""Password hashing interface."""

from abc import ABC, abstractmethod


class PasswordHasher(ABC):
    """Interface for password hashing and verification.

    Supports one-way hashing and constant-time for authentication and audit.
    """

    @abstractmethod
    def hash(self, raw: str, salt: str | None = None) -> str:
        """Hash a raw password with optional salt.

        Args:
            raw (str): Plaintext password.
            salt (str | None): Optional salt value.

        Returns:
            str: Hashed password string.

        """
        ...

    @abstractmethod
    def verify(self, raw: str, hashed: str) -> bool:
        """Verify a raw password against a stored hash.

        Args:
            raw (str): Plaintext password.
            hashed (str): Stored hash to compare against.

        Returns:
            bool: True if match, False otherwise.

        """
        ...
