"""Initiate collaboration service."""

from uuid import UUID

from core.domain.project_collaborator import CollaboratorRole, ProjectCollaborator
from core.ports.collaborator_repo import ProjectCollaboratorRepository
from core.ports.project_repo import ProjectRepository
from core.ports.role_checker import RoleChecker
from core.ports.user_repo import UserRepository


class CollaborationService:
    """Service for managing project collaboration."""

    def __init__(
        self,
        collaborator_repo: ProjectCollaboratorRepository,
        role_checker: RoleChecker,
        project_repo: ProjectRepository,
        user_repo: UserRepository,  # ✅ Inject directly
    ) -> None:
        """Initiate collaboration service."""
        self.collaborator_repo = collaborator_repo
        self.role_checker = role_checker
        self.project_repo = project_repo
        self.user_repo = user_repo  # ✅ Store reference

    def invite(
        self,
        project_id: UUID,
        user_id: int,
        role: str,
        invited_by: int,
    ) -> ProjectCollaborator:
        """Invite a user to collaborate on a project."""
        project = self.project_repo.get_by_id(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")

        if project.owner_id != invited_by:
            raise PermissionError(
                f"User {invited_by} is not the owner of project {project_id}"
            )

        if not CollaboratorRole.is_valid(role):
            raise ValueError(f"Invalid role: {role}")

        user = self.user_repo.get_by_id(user_id)  # ✅ Use injected repo
        if not user:
            raise ValueError(f"User {user_id} not found")

        return self.collaborator_repo.add_collaborator(
            project_id=project_id,
            user_id=user_id,
            role=role,
            invited_by=invited_by,  # ✅ Remove invited_at if not supported
        )

    def list_collaborators(
        self,
        project_id: UUID,
        requester_id: int,
    ) -> list[ProjectCollaborator]:
        """List all collaborators for a project, if requester has view access."""
        self.role_checker.assert_can_view(requester_id, project_id)
        return self.collaborator_repo.get_collaborators(
            project_id
        )  # ✅ Must be defined in repo
