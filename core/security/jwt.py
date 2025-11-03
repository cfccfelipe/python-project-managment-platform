"""JWT generation and validation utilities."""

from datetime import UTC, datetime, timedelta
from typing import Any, cast
from uuid import UUID

import jwt


def generate_jwt(
    user_id: int,
    session_id: UUID,
    secret: str,
    algorithm: str = "HS256",
    expiry_hours: int = 1,
) -> str:
    """Generate a JWT for a given user and session.

    Args:
        user_id (int): Internal user identifier.
        session_id (UUID): Unique session identifier.
        secret (str): Secret key for signing.
        algorithm (str): JWT algorithm.
        expiry_hours (int): Token expiry in hours.

    Returns:
        str: Encoded JWT token with session binding.

    """
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),  # user ID as string
        "sid": str(session_id),  # session ID for revocation/audit
        "iat": now,
        "exp": now + timedelta(hours=expiry_hours),
    }
    return jwt.encode(payload, secret, algorithm=algorithm)


def decode_jwt(token: str, secret: str, algorithm: str = "HS256") -> dict[str, Any]:
    """Decode and validate a JWT.

    Args:
        token (str): Encoded JWT token.
        secret (str): Secret key for decoding.
        algorithm (str): JWT algorithm.

    Returns:
        dict[str, Any]: Decoded payload with claims.

    Raises:
        jwt.ExpiredSignatureError: If token is expired.
        jwt.InvalidTokenError: If token is malformed or invalid.

    """
    return cast(dict[str, Any], jwt.decode(token, secret, algorithms=[algorithm]))
