"""Authentication and security settings."""

from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from infra.config.types import JwtAlgorithm, PasswordAlgorithm


class AuthSettings(BaseSettings):
    """Authentication and security settings for token and password infrastructure."""

    # 🔐 JWT configuration
    jwt_secret: Annotated[
        str, Field(..., alias="JWT_SECRET", description="JWT signing secret")
    ]
    jwt_alg: Annotated[
        JwtAlgorithm,
        Field(JwtAlgorithm.HS256, alias="JWT_ALGORITHM", description="JWT algorithm"),
    ]
    token_expires_min: Annotated[
        int,
        Field(
            60, alias="JWT_EXPIRES_MINUTES", description="Access token TTL (minutes)"
        ),
    ]
    refresh_token_expires_min: Annotated[
        int,
        Field(
            60 * 24 * 7,
            alias="REFRESH_TOKEN_EXPIRES_MIN",
            description="Refresh token TTL (minutes)",
        ),
    ]

    # 🔑 Password hashing configuration
    password_algorithm: Annotated[
        PasswordAlgorithm,
        Field(
            PasswordAlgorithm.SHA256,
            alias="PASSWORD_ALGORITHM",
            description="Password hashing algorithm (sha256, bcrypt)",
        ),
    ]
    password_salt_rounds: Annotated[
        int,
        Field(12, alias="PASSWORD_SALT_ROUNDS", description="bcrypt salt rounds"),
    ]
    password_salt: Annotated[
        str | None,
        Field(
            None,
            alias="PASSWORD_SALT",
            description="Optional static salt for SHA-based hashing",
        ),
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )
