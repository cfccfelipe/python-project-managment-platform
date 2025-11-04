"""Use case for retrieving project details."""

from uuid import UUID

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository
from core.ports.role_checker import RoleChecker


class GetProjectInfo:
    """Use case for retrieving project details."""

    def __init__(self, repo: ProjectRepository, role_checker: RoleChecker) -> None:
        """Initialize the GetProjectInfo use case."""
        self.repo = repo
        self.role_checker = role_checker

    def execute(self, project_id: UUID, viewer_id: int) -> Project:
        """Retrieve project details if viewer has access."""
        self.role_checker.assert_can_view(viewer_id, project_id)

        project = self.repo.get_by_id(project_id)
        if not project:
            raise ValueError("Project not found.")

        return project
