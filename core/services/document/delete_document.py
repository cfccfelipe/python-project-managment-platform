"""Use case: Soft-delete a document."""

from core.domain.document_domain import Document
from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker
from core.ports.storage_adapter import StorageAdapter


class DeleteDocument:
    """Soft-delete a document."""

    def __init__(
        self,
        repo: DocumentRepository,
        storage: StorageAdapter,
        roles: RoleChecker,
    ) -> None:
        """Initialize with document repository."""
        self.repo = repo
        self.storage = storage
        self.roles = roles

    def execute(self, document_id: int, editor_id: int) -> Document:
        """Mark document as deleted and persist the change,  the updated document."""
        doc = self.repo.get_by_id(document_id)
        if not doc or doc.is_deleted():
            raise ValueError("Document not found or already deleted.")

        self.roles.assert_can_edit(editor_id, doc.project_id)

        # ✅ Delete from storage first
        self.storage.delete(doc.project_id, doc.filename)

        # ✅ Mark as deleted in metadata
        doc.soft_delete(editor_id)

        # ✅ Persist changes
        self.repo.update(doc)

        # ✅ Return updated document for response DTO
        return doc
