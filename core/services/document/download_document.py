"""Use case: Download a document from storage."""

from io import BytesIO

from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker
from core.ports.storage_adapter import StorageAdapter


class DownloadDocument:
    """Download a document from storage."""

    def __init__(
        self, repo: DocumentRepository, storage: StorageAdapter, roles: RoleChecker
    ) -> None:
        """Initialize with repository and storage adapter."""
        self.repo = repo
        self.storage = storage
        self.roles = roles

    def execute(self, document_id: int, user_id: int) -> BytesIO:
        """Retrieve document metadata and download its file from storage."""
        doc = self.repo.get_by_id(document_id)
        if not doc or doc.is_deleted():
            raise ValueError("Document not found or deleted.")
        self.roles.assert_can_view(user_id, doc.project_id)
        return self.storage.download(doc.project_id, doc.filename)
