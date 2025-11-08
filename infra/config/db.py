"""Database configuration settings."""

from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Database connection settings."""

    db_host: Annotated[str, Field(..., alias="DB_HOST", description="Database host")]
    db_port: Annotated[int, Field(..., alias="DB_PORT", description="Database port")]
    db_name: Annotated[str, Field(..., alias="DB_NAME", description="Database name")]
    db_user: Annotated[str, Field(..., alias="DB_USER", description="Database user")]
    db_password: Annotated[
        str, Field(..., alias="DB_PASSWORD", description="Database password")
    ]
    db_url: Annotated[
        str | None,
        Field(alias="DATABASE_URL", description="Full database connection URL"),
    ] = None

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def resolved_url(self) -> str:
        """Get the resolved database URL."""
        return f"postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
