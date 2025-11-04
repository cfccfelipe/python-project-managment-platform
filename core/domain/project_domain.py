"""Domain entity representing a system project."""

from datetime import UTC, datetime
from uuid import UUID


class Project:
    """Domain entity for managing technical projects."""

    def __init__(
        self,
        project_id: UUID,
        title: str,
        owner_id: int,
        description: str | None = None,
        endpoints: dict | None = None,
        settings: dict | None = None,
        image_url: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
        version: float = 0.1,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        updated_by: int | None = None,
        deleted_at: datetime | None = None,
    ) -> None:
        """Initialize a Project entity.

        Args:
            project_id (int): Internal project identifier.
            title (str): Project title.
            owner_id (int): User ID of the project owner.
            description (str | None): Optional description.
            endpoints (dict | None): Optional API endpoints.
            settings (dict | None): Optional configuration.
            image_url (str | None): Optional image reference.
            phase_id (int | None): Reference to phase.
            license_id (int | None): Reference to license.
            priority_id (int | None): Reference to priority.
            version (float): Initial version.
            created_at (datetime | None): Creation timestamp.
            updated_at (datetime | None): Last update timestamp.
            updated_by (int | None): Last editor user ID.
            deleted_at (datetime | None): Soft deletion timestamp.

        """
        self.project_id = project_id
        self.title = self._validate_title(title)
        self.owner_id = owner_id
        self.description = description
        self.endpoints = endpoints or {}
        self.settings = settings or {}
        self.image_url = image_url
        self.phase_id = phase_id
        self.license_id = license_id
        self.priority_id = priority_id
        self.version = version
        self.created_at = created_at or datetime.now(UTC)
        self.updated_at = updated_at or datetime.now(UTC)
        self.updated_by = updated_by
        self.deleted_at = deleted_at

    def _validate_title(self, title: str) -> str:
        """Domain rule: validate project title."""
        if not title or not title.strip():
            raise ValueError("Project title cannot be empty.")
        return title.strip()

    def update_metadata(
        self, title: str | None, description: str | None, editor_id: int
    ) -> None:
        """Domain rule: update title/description and audit fields."""
        if title:
            self.title = self._validate_title(title)
        if description is not None:
            self.description = description
        self.updated_at = datetime.now(UTC)
        self.updated_by = editor_id

    def soft_delete(self, editor_id: int) -> None:
        """Domain rule: mark project as deleted."""
        self.deleted_at = datetime.now(UTC)
        self.updated_at = datetime.now(UTC)
        self.updated_by = editor_id

    def to_dict(self) -> dict:
        """Serialize Project to a dictionary."""
        return {
            "project_id": self.project_id,
            "title": self.title,
            "owner_id": self.owner_id,
            "description": self.description,
            "endpoints": self.endpoints,
            "settings": self.settings,
            "image_url": self.image_url,
            "phase_id": self.phase_id,
            "license_id": self.license_id,
            "priority_id": self.priority_id,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "updated_by": self.updated_by,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }
