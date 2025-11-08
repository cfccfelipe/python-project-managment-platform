"""Factory for assembling document use cases with injected dependencies."""

from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker
from core.ports.storage_adapter import StorageAdapter
from core.services.document.delete_document import DeleteDocument
from core.services.document.download_document import DownloadDocument
from core.services.document.list_documents import ListDocuments
from core.services.document.update_document import UpdateDocument
from core.services.document.upload_document import UploadDocument


class DocumentUseCaseFactory:
    """Factory for assembling document use cases."""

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

    @property
    def upload(self) -> UploadDocument:
        """Upload a new document to storage and persist metadata."""
        return UploadDocument(self.repo, self.storage, self.roles)

    @property
    def list(self) -> ListDocuments:
        """List all documents for a project."""
        return ListDocuments(self.repo, self.roles)

    @property
    def download(self) -> DownloadDocument:
        """Download a document from storage."""
        return DownloadDocument(self.repo, self.storage, self.roles)

    @property
    def update(self) -> UpdateDocument:
        """Replace document file and update metadata."""
        return UpdateDocument(self.repo, self.roles, self.storage)

    @property
    def delete(self) -> DeleteDocument:
        """Soft-delete a document and remove its file."""
        return DeleteDocument(self.repo, self.storage, self.roles)
