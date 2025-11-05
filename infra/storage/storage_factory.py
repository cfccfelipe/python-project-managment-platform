"""Test."""

from core.ports.storage_adapter import StorageAdapter
from infra.config.bunddle import settings
from infra.storage.local_adapter import LocalAdapter
from infra.storage.s3_adapter import S3Adapter


def get_storage_adapter(env: str = "local") -> StorageAdapter:
    """Return the appropriate storage adapter based on environment.

    Args:
        env (str): Environment name. Supported values: 'local', 's3'.

    Returns:
        StorageAdapter: Initialized adapter instance.

    """
    if env == "s3":
        # Replace with your actual config loader or env vars
        bucket_name = settings.storage.s3_bucket_name
        return S3Adapter(bucket_name=bucket_name)

    # Default to local adapter
    return LocalAdapter(base_path="/tmp/storage")
