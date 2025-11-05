"""Domain entity representing a document linked to a project."""

from datetime import UTC, datetime
from uuid import UUID


class Document:
    """Domain entity for managing project documents."""

    def __init__(
        self,
        project_id: UUID,
        filename: str,
        filetype_id: int | None,
        storage_id: int | None,
        uploaded_by: int,
        document_id: int | None = None,
        image_url: str | None = None,
        version: float = 0.1,
        priority_id: int | None = None,
        phase_id: int | None = None,
        description: str | None = None,
        checksum: str | None = None,
        custom_properties: dict | None = None,
        uploaded_at: datetime | None = None,
        updated_at: datetime | None = None,
        updated_by: int | None = None,
        deleted_at: datetime | None = None,
    ) -> None:
        """Initialize a Document entity."""
        self.document_id = document_id
        self.project_id = project_id
        self.filename = self._validate_filename(filename)
        self.filetype_id = filetype_id
        self.storage_id = storage_id
        self.uploaded_by = uploaded_by
        self.image_url = image_url
        self.version = version
        self.priority_id = priority_id
        self.phase_id = phase_id
        self.description = description
        self.checksum = checksum
        self.custom_properties = custom_properties or {}
        self.uploaded_at = uploaded_at or datetime.now(UTC)
        self.updated_at = updated_at or datetime.now(UTC)
        self.updated_by = updated_by
        self.deleted_at = deleted_at

    def _validate_filename(self, name: str) -> str:
        """Domain rule: validate filename."""
        if not name or not name.strip():
            raise ValueError("Filename cannot be empty.")
        if len(name) > 255:
            raise ValueError("Filename exceeds maximum length.")
        return name.strip()

    def update_metadata(
        self,
        filename: str | None = None,
        description: str | None = None,
        phase_id: int | None = None,
        priority_id: int | None = None,
        editor_id: int | None = None,
    ) -> None:
        """Domain rule: update document metadata and audit fields."""
        if filename:
            self.filename = self._validate_filename(filename)
        if description is not None:
            self.description = description
        if phase_id is not None:
            self.phase_id = phase_id
        if priority_id is not None:
            self.priority_id = priority_id
        self.updated_at = datetime.now(UTC)
        self.updated_by = editor_id

    def soft_delete(self, editor_id: int) -> None:
        """Domain rule: mark document as deleted."""
        self.deleted_at = datetime.now(UTC)
        self.updated_at = datetime.now(UTC)
        self.updated_by = editor_id

    def is_deleted(self) -> bool:
        """Check if document is soft-deleted."""
        return self.deleted_at is not None

    def to_dict(self) -> dict:
        """Create document dict."""
        data = {
            "project_id": self.project_id,
            "filename": self.filename,
            "filetype_id": self.filetype_id,
            "storage_id": self.storage_id,
            "uploaded_by": self.uploaded_by,
            "image_url": self.image_url,
            "version": self.version,
            "priority_id": self.priority_id,
            "phase_id": self.phase_id,
            "description": self.description,
            "checksum": self.checksum,
            "custom_properties": self.custom_properties,
            "uploaded_at": self.uploaded_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "updated_by": self.updated_by,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }
        if self.document_id is not None:
            data["document_id"] = self.document_id
        return data
