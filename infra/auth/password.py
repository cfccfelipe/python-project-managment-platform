"""SHA-256 implementation of PasswordHasher core.crypto utilities with salting."""

import hashlib

import bcrypt

from core.ports.password_hasher import PasswordHasher


class Sha256PasswordHasher(PasswordHasher):
    """Implements PasswordHasher using SHA-256 with optional salt concatenation."""

    def __init__(self, salt: str | None = None) -> None:
        """Initialize hasher with optional default salt."""
        self.default_salt = salt or ""

    def hash(self, raw: str, salt: str | None = None) -> str:
        """Hash the password with optional salt using SHA-256."""
        effective_salt = salt or self.default_salt
        salted = raw + effective_salt
        digest = hashlib.sha256(salted.encode("utf-8")).hexdigest()
        return f"hashed:{digest}"

    def verify(self, raw: str, hashed: str) -> bool:
        """Verify by rehashing using default salt."""
        return self.hash(raw) == hashed


class BcryptPasswordHasher(PasswordHasher):
    """Implements PasswordHasher using Bcrypt algorithm."""

    def __init__(self, rounds: int = 12) -> None:
        """Initialize Bcrypt hasher with specified rounds."""
        self.rounds = rounds

    def hash(self, raw: str, salt: str | None = None) -> str:
        """Hash the password using Bcrypt and optional salt prefix."""
        salted = (salt or "") + raw
        hashed = bcrypt.hashpw(salted.encode("utf-8"), bcrypt.gensalt(self.rounds))
        return hashed.decode("utf-8")

    def verify(self, raw: str, hashed: str) -> bool:
        """Verify the password using Bcrypt."""
        return bcrypt.checkpw(raw.encode(), hashed.encode())
