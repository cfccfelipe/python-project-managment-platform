"""Interface for token generation and decoding."""

from abc import ABC, abstractmethod
from uuid import UUID


class TokenProvider(ABC):
    """Interface for token generation and decoding.

    Supports stateless authentication session-aware claims and audit-ready payloads.
    """

    @abstractmethod
    def generate(
        self,
        user_id: int,
        session_id: UUID,
        expiry_hours: int = 1,
        algorithm: str = "HS256",
    ) -> str:
        """Generate a token for a given user and session.

        Args:
            user_id (int): Internal user identifier.
            session_id (UUID): Unique session identifier.
            expiry_hours (int): Token expiry in hours.
            algorithm (str): JWT algorithm.

        Returns:
            str: Encoded JWT token.

        """
        ...

    @abstractmethod
    def decode(self, token: str) -> dict:
        """Decode and validate a token, returning its payload.

        Args:
            token (str): Encoded JWT token.

        Returns:
            dict: Decoded claims including user and session identifiers.

        Raises:
            jwt.ExpiredSignatureError, jwt.InvalidTokenError

        """
        ...
