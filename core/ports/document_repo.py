"""Port interface for document persistence."""

from abc import ABC, abstractmethod
from uuid import UUID

from core.domain.document_domain import Document


class DocumentRepository(ABC):
    """Contract for document persistence."""

    @abstractmethod
    def save(self, document: Document) -> Document:
        """Persist a new document."""
        ...

    @abstractmethod
    def get_by_id(self, document_id: int) -> Document | None:
        """Retrieve a document by its ID."""
        ...

    @abstractmethod
    def list_by_project(self, project_id: UUID) -> list[Document]:
        """List all documents linked to a project."""
        ...

    @abstractmethod
    def update(self, document: Document) -> Document:
        """Update document metadata."""
        ...

    @abstractmethod
    def delete(self, document_id: int, editor_id: int) -> None:
        """Soft-delete a document."""
        ...
