"""JWT-based implementation of TokenProvider using core utilities."""

from uuid import UUID

from core.ports.token_provider import TokenProvider
from core.security.jwt import decode_jwt, generate_jwt


class JwtTokenProvider(TokenProvider):
    """Implements TokenProvider using core.security.jwt utilities."""

    def __init__(self, secret: str) -> None:
        """Initialize JwtTokenProvider with secret key."""
        self.secret = secret

    def generate(
        self,
        user_id: int,
        session_id: UUID,
        expiry_hours: int = 1,
        algorithm: str = "HS256",
    ) -> str:
        """Generate a JWT for a given user and session."""
        return generate_jwt(
            user_id=user_id,
            session_id=session_id,
            secret=self.secret,
            algorithm=algorithm,
            expiry_hours=expiry_hours,
        )

    def decode(self, token: str) -> dict:
        """Decode and validate a JWT."""
        return decode_jwt(token, secret=self.secret)
