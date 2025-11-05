"""Use case: List all documents linked to a project."""

from uuid import UUID

from core.domain.document_domain import Document
from core.ports.document_repo import DocumentRepository
from core.ports.role_checker import RoleChecker


class ListDocuments:
    """List all documents linked to a project."""

    def __init__(self, repo: DocumentRepository, roles: RoleChecker) -> None:
        """Initialize repo."""
        self.repo = repo
        self.roles = roles

    def execute(self, project_id: UUID, user_id: int) -> list[Document]:
        """Return all documents associated with the given  ID if user has access."""
        self.roles.assert_can_view(user_id, project_id)
        return self.repo.list_by_project(project_id)
