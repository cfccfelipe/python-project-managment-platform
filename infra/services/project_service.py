"""Service layer for project operations using core use cases."""

from uuid import UUID

from sqlalchemy.orm import Session

from core.domain.project_collaborator import ProjectCollaborator
from core.domain.project_domain import Project
from core.services.invite_collaborator import CollaborationService
from core.services.project.create_project_core import CreateProject
from core.services.project.delete_project_core import DeleteProject
from core.services.project.get_project_info_core import GetProjectInfo
from core.services.project.list_projects_core import ListProjects
from core.services.project.update_project_core import UpdateProject
from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from infra.db.ports.project_repo import SqlAlchemyProjectPort
from infra.db.ports.user_repo import SqlAlchemyUserPort


class ProjectService:
    """Application-facing service that wires project use cases with infrastructure.

    This service coordinates core project operations with database and access control.
    It exposes high-level methods for creating, updating, and collaborating on projects.
    """

    def __init__(self, db: Session) -> None:
        """Initialize the ProjectService with a SQLAlchemy  and wire dependencies.

        Args:
            db: Active SQLAlchemy session.

        """
        repo = SqlAlchemyProjectPort(db)
        collab_repo = SqlAlchemyProjectCollaboratorPort(db)
        roles = SqlAlchemyRoleChecker(db)
        user_repo = SqlAlchemyUserPort(db)

        self._create = CreateProject(repo, roles)
        self._delete = DeleteProject(repo, roles)
        self._get = GetProjectInfo(repo, roles)
        self._list = ListProjects(repo)
        self._update = UpdateProject(repo, roles)
        self._invite = CollaborationService(collab_repo, roles, repo, user_repo)

    def create(
        self,
        project_id: UUID,
        title: str,
        owner_id: int,
        description: str | None = None,
        phase_id: int | None = None,
        license_id: int | None = None,
        priority_id: int | None = None,
    ) -> Project:
        """Create a new project and persist it.

        Args:
            self: Instance of ProjectService.
            project_id: Unique identifier for the project.
            title: Project title.
            owner_id: User ID of the project owner.
            description: Optional project description.
            phase_id: Optional phase reference.
            license_id: Optional license reference.
            priority_id: Optional priority reference.

        Returns:
            Project: The newly created project domain object.

        """
        return self._create.execute(
            project_id=project_id,
            title=title,
            owner_id=owner_id,
            description=description,
            phase_id=phase_id,
            license_id=license_id,
            priority_id=priority_id,
        )

    def delete(self, project_id: UUID, editor_id: int) -> Project:
        """Soft-delete a project if the editor is the owner.

        Args:
            self: Instance of ProjectService.
            project_id: ID of the project to delete.
            editor_id: User ID attempting the deletion.

        Returns:
            Project: The updated project with deleted_at and updated_by set.

        Raises:
            PermissionError: If the user is not the owner.
            ValueError: If the project does not exist.

        """
        return self._delete.execute(project_id, editor_id)

    def get(self, project_id: UUID, viewer_id: int) -> Project:
        """Retrieve project details if the viewer has access.

        Args:
            self: Instance of ProjectService.
            project_id: ID of the project to retrieve.
            viewer_id: User ID requesting access.

        Returns:
            Project: The project domain object.

        Raises:
            PermissionError: If the user lacks view access.
            ValueError: If the project does not exist.

        """
        return self._get.execute(project_id, viewer_id)

    def list_projects(self, user_id: int) -> list[Project]:
        """List all projects accessible to the user.

        Args:
            self: Instance of ProjectService.
            user_id: User ID whose accessible projects are listed.

        Returns:
            list[Project]: All projects owned or collaborated on by the user.

        """
        return self._list.execute(user_id)

    def update(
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
        """Update project metadata and configuration.

        Args:
            self: Instance of ProjectService.
            project_id: ID of the project to update.
            editor_id: User ID attempting the update.
            title: Optional new title.
            description: Optional new description.
            endpoints: Optional endpoint dictionary.
            settings: Optional settings dictionary.
            image_url: Optional image URL.
            phase_id: Optional phase reference.
            license_id: Optional license reference.
            priority_id: Optional priority reference.

        Returns:
            Project: The updated project domain object.

        Raises:
            PermissionError: If the user lacks edit access.
            ValueError: If the project does not exist.

        """
        return self._update.execute(
            project_id=project_id,
            editor_id=editor_id,
            title=title,
            description=description,
            endpoints=endpoints,
            settings=settings,
            image_url=image_url,
            phase_id=phase_id,
            license_id=license_id,
            priority_id=priority_id,
        )

    def invite(
        self, project_id: UUID, invited_by: int, user_id: int, role: str
    ) -> None:
        """Invite a user to collaborate on a project.

        Args:
            self: Instance of ProjectService.
            project_id: Target project ID.
            invited_by: Owner initiating the invitation.
            user_id: User to be invited.
            role: Role to assign ('viewer' or 'editor').

        Raises:
            PermissionError: If inviter is not the owner.
            ValueError: If role is invalid or user/project not found.

        """
        self._invite.invite(
            project_id=project_id,
            user_id=user_id,
            role=role,
            invited_by=invited_by,
        )

    def list_collaborators(
        self, project_id: UUID, requester_id: int
    ) -> list[ProjectCollaborator]:
        """Retrieve all collaborators associated with a , if requester has view access.

        Args:
            self: Instance of ProjectService.
            project_id: Unique identifier of the target project.
            requester_id: User ID attempting to view collaborator list.

        Returns:
            list[ProjectCollaborator]: Collaborators with roles and invitation metadata.

        Raises:
            PermissionError: If the requester does not have view access to the project.

        """
        return self._invite.list_collaborators(project_id, requester_id)


def get_project_service(db: Session) -> ProjectService:
    """Instantiate ProjectService with a SQLAlchemy session.

    Args:
        db: Active SQLAlchemy session.

    Returns:
        ProjectService: A fully wired service instance.

    """
    return ProjectService(db)
