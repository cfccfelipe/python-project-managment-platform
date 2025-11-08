import pytest
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

from infra.auth.tokens import JwtTokenProvider
from infra.auth.password import Sha256PasswordHasher
from infra.auth.password import BcryptPasswordHasher

UTC = ZoneInfo("UTC")


def test_jwt_token_provider_generate_and_decode():
    provider = JwtTokenProvider(secret="super-secret")
    user_id = 101
    session_id = uuid4()

    token = provider.generate(user_id=user_id, session_id=session_id)
    decoded = provider.decode(token)

    assert decoded["sub"] == str(user_id)
    assert decoded["sid"] == str(session_id)
    assert "exp" in decoded


def test_sha256_password_hasher_hash_and_verify():
    hasher = Sha256PasswordHasher(salt="pepper")
    raw = "my-password"
    hashed = hasher.hash(raw)

    assert hashed.startswith("hashed:")
    assert hasher.verify(raw, hashed)
    assert not hasher.verify("wrong-password", hashed)


def test_sha256_password_hasher_is_deterministic():
    hasher = Sha256PasswordHasher(salt="pepper")
    raw = "my-password"
    h1 = hasher.hash(raw)
    h2 = hasher.hash(raw)

    assert h1 == h2


def test_bcrypt_password_hasher_hash_and_verify():
    hasher = BcryptPasswordHasher(rounds=4)
    raw = "secure-pass"
    hashed = hasher.hash(raw)

    assert not hashed.startswith("hashed:")
    assert hasher.verify(raw, hashed)
    assert not hasher.verify("wrong-pass", hashed)


def test_bcrypt_password_hasher_is_not_deterministic():
    hasher = BcryptPasswordHasher(rounds=4)
    raw = "secure-pass"
    h1 = hasher.hash(raw)
    h2 = hasher.hash(raw)

    assert h1 != h2  # bcrypt includes random salt
