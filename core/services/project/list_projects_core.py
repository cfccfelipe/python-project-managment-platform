"""Use case for listing projects accessible to a user."""

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository


class ListProjects:
    """Use case for listing projects accessible to a user."""

    def __init__(self, repo: ProjectRepository) -> None:
        """Initialize the ListProjects use case."""
        self.repo = repo

    def execute(self, user_id: int) -> list[Project]:
        """Return all projects visible to the user."""
        return self.repo.list_by_user(user_id)
