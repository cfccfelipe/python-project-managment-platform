"""Use case: Upload a document to storage and persist its metadata."""

from io import BytesIO

from core.domain.document_domain import Document
from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker
from core.ports.storage_adapter import StorageAdapter


class UploadDocument:
    """Upload a document to storage, replace file, and persist its metadata."""

    def __init__(
        self,
        repo: DocumentRepository,
        storage: StorageAdapter,
        roles: RoleChecker,
    ) -> None:
        """Initialize repo."""
        self.repo = repo
        self.storage = storage
        self.roles = roles

    def execute(
        self, document: Document, file_bytes: BytesIO, user_id: int
    ) -> Document:
        """Replace existing file in storage, upload new one, and persist metadata."""
        # ✅ Permission check
        self.roles.assert_can_edit(user_id, document.project_id)

        # ✅ Delete existing file if present
        if document.image_url and document.filename:
            self.storage.delete(document.project_id, document.filename)

        # ✅ Upload new file and assign URL
        url = self.storage.upload(document.project_id, document.filename, file_bytes)
        document.image_url = url

        # ✅ Persist document
        return self.repo.save(document)
