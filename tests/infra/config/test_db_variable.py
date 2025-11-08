from infra.config.db import DatabaseSettings


def test_database_settings_loads_env(monkeypatch):
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "5432")
    monkeypatch.setenv("DB_NAME", "test_db")
    monkeypatch.setenv("DB_USER", "test_user")
    monkeypatch.setenv("DB_PASSWORD", "test_pass")
    monkeypatch.setenv("DATABASE_URL", "postgresql://custom_url")

    settings = DatabaseSettings()

    assert settings.db_host == "localhost"
    assert settings.db_port == 5432
    assert settings.db_name == "test_db"
    assert settings.db_user == "test_user"
    assert settings.db_password == "test_pass"
    assert settings.db_url == "postgresql://custom_url"

    expected_url = "postgresql+psycopg2://test_user:test_pass@localhost:5432/test_db"
    assert settings.resolved_url == expected_url
