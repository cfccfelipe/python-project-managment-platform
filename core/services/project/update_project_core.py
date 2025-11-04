"""Use case for updating project metadata and configuration."""

from datetime import UTC, datetime
from uuid import UUID

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository
from core.ports.role_checker import RoleChecker


class UpdateProject:
    """Use case for updating project metadata and configuration."""

    def __init__(self, repo: ProjectRepository, role_checker: RoleChecker) -> None:
        """Initialize the UpdateProject use case."""
        self.repo = repo
        self.role_checker = role_checker

    def execute(
        self,
        project_id: UUID,
        editor_id: int,
        title: str | None = None,
        description: str | None = None,
        endpoints: dict | None = None,
        settings: dict | None = None,
        image_url: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
    ) -> Project:
        """Update project fields with audit tracking."""
        self.role_checker.assert_can_edit(editor_id, project_id)

        project = self.repo.get_by_id(project_id)
        if not project:
            raise ValueError("Project not found.")

        # Apply domain rules
        if title or description:
            project.update_metadata(
                title=title, description=description, editor_id=editor_id
            )

        if endpoints is not None:
            project.endpoints = endpoints
        if settings is not None:
            project.settings = settings
        if image_url is not None:
            project.image_url = image_url
        if phase_id is not None:
            project.phase_id = phase_id
        if license_id is not None:
            project.license_id = license_id
        if priority_id is not None:
            project.priority_id = priority_id

        project.updated_at = project.updated_at or datetime.now(UTC)
        project.updated_by = editor_id

        return self.repo.update(project)
