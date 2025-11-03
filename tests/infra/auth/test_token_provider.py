from uuid import uuid4
from infra.auth.tokens import JwtTokenProvider


def test_jwt_token_provider_roundtrip():
    provider = JwtTokenProvider(secret="test-secret")
    token = provider.generate(user_id=42, session_id=uuid4(), expiry_hours=1)
    claims = provider.decode(token)
    assert claims["sub"] == "42"
    assert "sid" in claims
    assert "exp" in claims
    assert "iat" in claims


def test_jwt_token_provider_expired_token_raises():
    import jwt
    from datetime import datetime, timedelta, UTC

    provider = JwtTokenProvider(secret="test-secret")
    expired_payload = {
        "sub": "42",
        "sid": str(uuid4()),
        "iat": datetime.now(UTC) - timedelta(hours=2),
        "exp": datetime.now(UTC) - timedelta(hours=1),
    }
    token = jwt.encode(expired_payload, "test-secret", algorithm="HS256")

    try:
        provider.decode(token)
        assert False, "Expected jwt.ExpiredSignatureError"
    except jwt.ExpiredSignatureError:
        pass
