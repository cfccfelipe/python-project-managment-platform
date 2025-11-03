from infra.config.auth import AuthSettings
from infra.config.db import DatabaseSettings


class SettingsBundle:
    def __init__(self) -> None:
        """Bundle all configuration settings."""
        self.db: DatabaseSettings = DatabaseSettings()  # type: ignore[call-arg]
        self.auth: AuthSettings = AuthSettings()  # type: ignore[call-arg]


settings = SettingsBundle()
