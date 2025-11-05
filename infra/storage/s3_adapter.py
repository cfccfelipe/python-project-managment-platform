"""Test."""

from io import BytesIO
from uuid import UUID

import boto3
from botocore.client import BaseClient

from core.ports.storage_adapter import StorageAdapter
from infra.config.bunddle import settings


class S3Adapter(StorageAdapter):
    """S3-backed implementation of StorageAdapter for project-scoped file operations."""

    def __init__(self, bucket_name: str) -> None:
        """Initialize the S3 adapter.

        Args:
            bucket_name (str): Target S3 bucket.
            region (str): AWS region.

        """
        self.bucket: str = bucket_name
        self.client: BaseClient = boto3.client(
            "s3",
            region_name=settings.storage.s3_region,
            aws_access_key_id=settings.storage.aws_access_key_id,
            aws_secret_access_key=settings.storage.aws_secret_access_key,
        )

    def _key(self, project_id: UUID, filename: str) -> str:
        """Generate S3 object key from project and filename."""
        return f"{project_id}/{filename}"

    def upload(self, project_id: UUID, filename: str, file: BytesIO) -> str:
        """Upload file to S3.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.
            file (BytesIO): File content.

        Returns:
            str: Public URL of uploaded file.

        """
        key = self._key(project_id, filename)
        self.client.put_object(Bucket=self.bucket, Key=key, Body=file.getvalue())
        return f"https://{self.bucket}.s3.amazonaws.com/{key}"

    def download(self, project_id: UUID, filename: str) -> BytesIO:
        """Download file from S3.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.

        Returns:
            BytesIO: File content.

        """
        key = self._key(project_id, filename)
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        return BytesIO(response["Body"].read())

    def delete(self, project_id: UUID, filename: str) -> None:
        """Delete file from S3.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.

        """
        key = self._key(project_id, filename)
        self.client.delete_object(Bucket=self.bucket, Key=key)
