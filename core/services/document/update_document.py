"""Use case: Update document metadata."""

from io import BytesIO

from core.domain.document_domain import Document
from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker
from core.ports.storage_adapter import StorageAdapter


class UpdateDocument:
    """Update document metadata."""

    def __init__(
        self, repo: DocumentRepository, roles: RoleChecker, storage: StorageAdapter
    ) -> None:
        """Initialize with document repository."""
        self.repo = repo
        self.roles = roles
        self.storage = storage

    def execute(
        self, document_id: int, updates: dict, file_bytes: BytesIO, editor_id: int
    ) -> Document:
        """Replace the document file and update metadata."""
        # ✅ Retrieve and validate document
        doc = self.repo.get_by_id(document_id)
        if not doc or doc.is_deleted():
            raise ValueError("Document not found or deleted.")

        self.roles.assert_can_edit(editor_id, doc.project_id)

        # ✅ Delete existing file from storage
        self.storage.delete(doc.project_id, doc.filename)

        # ✅ Update metadata
        doc.update_metadata(
            filename=updates.get("filename"),
            description=updates.get("description"),
            phase_id=updates.get("phase_id"),
            priority_id=updates.get("priority_id"),
            editor_id=editor_id,
        )

        # ✅ Upload new file and assign URL
        url = self.storage.upload(doc.project_id, doc.filename, file_bytes)
        doc.image_url = url

        # ✅ Persist changes
        return self.repo.update(doc)
