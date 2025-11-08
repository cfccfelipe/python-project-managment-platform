"""Port interface for file storage operations."""

from abc import ABC, abstractmethod
from io import BytesIO
from uuid import UUID


class StorageAdapter(ABC):
    """Contract for file storage (e.g. S3)."""

    @abstractmethod
    def upload(self, project_id: UUID, filename: str, file: BytesIO) -> str:
        """Upload a file and return its public URL."""
        ...

    @abstractmethod
    def download(self, project_id: UUID, filename: str) -> BytesIO:
        """Download a file from storage."""
        ...

    @abstractmethod
    def delete(self, project_id: UUID, filename: str) -> None:
        """Delete a file from storage."""
        ...
