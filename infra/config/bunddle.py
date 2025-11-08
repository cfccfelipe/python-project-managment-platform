"""Configuration bundle for the application."""

from infra.config.auth import AuthSettings
from infra.config.db import DatabaseSettings
from infra.config.storage import StorageSettings


class SettingsBundle:
    """Configuration bundle for the application."""

    def __init__(self) -> None:
        """Bundle all configuration settings."""
        self.db: DatabaseSettings = DatabaseSettings()  # type: ignore[call-arg]
        self.auth: AuthSettings = AuthSettings()  # type: ignore[call-arg]
        self.storage: StorageSettings = StorageSettings()  # type: ignore[call-arg]


settings = SettingsBundle()
