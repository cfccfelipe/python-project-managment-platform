import pytest
from uuid import uuid4
from core.services.invite_collaborator import CollaborationService
from core.domain.project_collaborator import ProjectCollaborator, CollaboratorRole
from core.domain.project_domain import Project


class FakeRepo:
    def __init__(self):
        self.saved = []

    def add_collaborator(self, project_id, user_id, role, invited_by, invited_at=None):
        collaborator = ProjectCollaborator(
            project_id=project_id,
            user_id=user_id,
            role=role,
            invited_by=invited_by,
            invited_at=invited_at,
        )
        self.saved.append(collaborator)
        return collaborator



class FakeRoleChecker:
    def assert_owner(self, user_id, project_id):
        if user_id != 1:
            raise PermissionError("Not owner")

    def assert_can_view(self, user_id, project_id):
        pass  # for completeness


class FakeProjectRepo:
    def get_by_id(self, project_id):
        return Project(project_id=project_id, owner_id=1, title="Demo")


class FakeUserRepo:
    def get_by_id(self, user_id):
        return {"user_id": user_id} if user_id != 9999 else None


def test_invite_valid_collaborator():
    repo = FakeRepo()
    roles = FakeRoleChecker()
    project_repo = FakeProjectRepo()
    user_repo = FakeUserRepo()
    service = CollaborationService(repo, roles, project_repo, user_repo)

    result = service.invite(
        project_id=uuid4(),
        user_id=42,
        role="viewer",
        invited_by=1,
    )

    assert isinstance(result, ProjectCollaborator)
    assert result.role == CollaboratorRole.VIEWER


def test_invite_with_invalid_role_raises():
    repo = FakeRepo()
    roles = FakeRoleChecker()
    project_repo = FakeProjectRepo()
    user_repo = FakeUserRepo()
    service = CollaborationService(repo, roles, project_repo, user_repo)

    with pytest.raises(ValueError):
        service.invite(
            project_id=uuid4(),
            user_id=42,
            role="admin",  # ❌ invalid
            invited_by=1,
        )


def test_invite_by_non_owner_raises():
    repo = FakeRepo()
    roles = FakeRoleChecker()
    project_repo = FakeProjectRepo()
    user_repo = FakeUserRepo()
    service = CollaborationService(repo, roles, project_repo, user_repo)

    with pytest.raises(PermissionError):
        service.invite(
            project_id=uuid4(),
            user_id=42,
            role="editor",
            invited_by=999,  # ❌ not owner
        )
