"""Storage adapter configuration settings."""

from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class StorageSettings(BaseSettings):
    """Configuration for storage adapter selection and credentials."""

    # 🧭 Adapter selection
    storage_env: Annotated[
        str,
        Field(
            "local",
            alias="STORAGE_ENV",
            description="Storage adapter environment (local, s3)",
        ),
    ]

    # 🗂️ Local adapter
    local_base_path: Annotated[
        str,
        Field(
            "/tmp/storage",
            alias="LOCAL_STORAGE_PATH",
            description="Base path for local file storage",
        ),
    ]

    # ☁️ S3 adapter
    s3_bucket_name: Annotated[
        str,
        Field(..., alias="AWS_BUCKET_NAME", description="Target S3 bucket name"),
    ]
    s3_region: Annotated[
        str,
        Field("us-east-1", alias="AWS_REGION", description="AWS region for S3 bucket"),
    ]
    aws_access_key_id: Annotated[
        str,
        Field(..., alias="AWS_ACCESS_KEY_ID", description="AWS access key"),
    ]
    aws_secret_access_key: Annotated[
        str,
        Field(..., alias="AWS_SECRET_ACCESS_KEY", description="AWS secret key"),
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )
