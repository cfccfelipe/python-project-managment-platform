import os
from infra.config.auth import AuthSettings
from infra.config.types import PasswordAlgorithm, JwtAlgorithm


def test_auth_settings_loads_env(monkeypatch):
    # Simula variables de entorno
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("JWT_ALGORITHM", "HS256")
    monkeypatch.setenv("JWT_EXPIRES_MINUTES", "30")
    monkeypatch.setenv("REFRESH_TOKEN_EXPIRES_MIN", "1440")
    monkeypatch.setenv("PASSWORD_ALGORITHM", "sha256")
    monkeypatch.setenv("PASSWORD_SALT_ROUNDS", "10")
    monkeypatch.setenv("PASSWORD_SALT", "pepper123")

    settings = AuthSettings()

    assert settings.jwt_secret == "test-secret"
    assert settings.jwt_alg == JwtAlgorithm.HS256
    assert settings.token_expires_min == 30
    assert settings.refresh_token_expires_min == 1440
    assert settings.password_algorithm == PasswordAlgorithm.SHA256
    assert settings.password_salt_rounds == 10
    assert settings.password_salt == "pepper123"
