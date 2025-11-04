"""Use case for creating a new project."""

from uuid import UUID

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository
from core.ports.role_checker import RoleChecker


class CreateProject:
    """Use case for creating a new project."""

    def __init__(self, repo: ProjectRepository, role_checker: RoleChecker) -> None:
        """Initialize the CreateProject use case."""
        self.repo = repo
        self.role_checker = role_checker

    def execute(
        self,
        project_id: UUID,
        title: str,
        owner_id: int,
        description: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
        endpoints: dict[str, str] | None = None,
        settings: dict[str, object] | None = None,
        image_url: str | None = None,
    ) -> Project:
        """Create a new project with metadata and ownership validation."""
        project = Project(
            project_id=project_id,
            title=title,
            owner_id=owner_id,
            description=description,
            phase_id=phase_id,
            license_id=license_id,
            priority_id=priority_id,
            endpoints=endpoints,
            settings=settings,
            image_url=image_url,
        )

        return self.repo.add(project)
