"""Use case for soft-deleting a project."""

from uuid import UUID

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository
from core.ports.role_checker import RoleChecker


class DeleteProject:
    """Use case for soft-deleting a project."""

    def __init__(self, repo: ProjectRepository, role_checker: RoleChecker) -> None:
        """Initialize the DeleteProject use case."""
        self.repo = repo
        self.role_checker = role_checker

    def execute(self, project_id: UUID, editor_id: int) -> Project:
        """Soft-delete a project after verifying edit permissions."""
        self.role_checker.assert_owner(editor_id, project_id)  # ✅ Correcto

        project = self.repo.get_by_id(project_id)
        if not project:
            raise ValueError("Project not found.")

        project.soft_delete(editor_id)
        return self.repo.update(project)
