"""test."""

from io import BytesIO
from pathlib import Path
from uuid import UUID

from core.ports.storage_adapter import StorageAdapter


class LocalAdapter(StorageAdapter):
    """LocalAdapter implements oject-scoped files in the local filesystem."""

    def __init__(self, base_path: str = "/tmp/storage") -> None:
        """Initialize the local adapter with a base directory.

        Args:
            base_path (str): Root directory for storing files.

        """
        self.base_path: Path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _path(self, project_id: UUID, filename: str) -> Path:
        """Generate full file path from project ID and filename.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.

        Returns:
            Path: Full path to the file.

        """
        return self.base_path / str(project_id) / filename

    def upload(self, project_id: UUID, filename: str, file: BytesIO) -> str:
        """Save file to local filesystem.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.
            file (BytesIO): File content.

        Returns:
            str: Full path to the stored file.

        """
        dir_path: Path = self.base_path / str(project_id)
        dir_path.mkdir(parents=True, exist_ok=True)

        path: Path = self._path(project_id, filename)
        with path.open("wb") as f:
            f.write(file.getvalue())
        return str(path)

    def download(self, project_id: UUID, filename: str) -> BytesIO:
        """Read file from local filesystem.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.

        Returns:
            BytesIO: File content.

        """
        path: Path = self._path(project_id, filename)
        with path.open("rb") as f:
            return BytesIO(f.read())

    def delete(self, project_id: UUID, filename: str) -> None:
        """Remove file from local filesystem.

        Args:
            project_id (UUID): Project identifier.
            filename (str): File name.

        """
        path: Path = self._path(project_id, filename)
        if path.exists():
            path.unlink()
