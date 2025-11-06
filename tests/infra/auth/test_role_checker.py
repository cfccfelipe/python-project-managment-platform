import pytest
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.ports.project_repo import SqlAlchemyProjectPort
from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from core.domain.project_domain import Project
from core.domain.project_collaborator import CollaboratorRole
from infra.db.pg_database import session_factory
from core.domain.user_domain import User

UTC = ZoneInfo("UTC")


def make_project(owner_id: int, phase_id: int, license_id: int, priority_id: int) -> Project:
    return Project(
        project_id=uuid4(),
        title="Test Project",
        description="RBAC test",
        endpoints={"api": "https://example.com"},
        settings={"theme": "dark"},
        owner_id=owner_id,
        image_url="https://cdn.example.com/image.png",
        phase_id=phase_id,
        license_id=license_id,
        priority_id=priority_id,
        created_at=datetime.now(UTC),
        updated_at=None,
        updated_by=None,
        deleted_at=None,
    )


@pytest.fixture
def collaborator_user() -> User:
    user = User(
        user_id=88,
        name="Collaborator",
        email="collab@example.com",
        password_hash="hashed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        if not uow.users.get_by_id(user.user_id):
            uow.users.add(user)
        uow.commit()
    return user


def test_assert_owner_passes(sample_user, seed_reference_ids):
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

        checker = SqlAlchemyRoleChecker(uow.session)
        checker.assert_owner(sample_user.user_id, project.project_id)  # ✅ corregido



def test_assert_owner_raises():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        checker = SqlAlchemyRoleChecker(uow.session)
        fake_user_id = 99999
        fake_project_id = uuid4()
        with pytest.raises(ValueError):  # ✅ antes era PermissionError
            checker.assert_owner(fake_user_id, fake_project_id)




def test_assert_can_view_and_edit_as_owner(sample_user, seed_reference_ids):
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

        checker = SqlAlchemyRoleChecker(uow.session)
        checker.assert_can_view(sample_user.user_id, project.project_id)
        checker.assert_can_edit(sample_user.user_id, project.project_id)


def test_assert_can_view_and_edit_as_collaborator(sample_user, collaborator_user, seed_reference_ids):
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        project_repo = SqlAlchemyProjectPort(uow.session)
        collab_repo = SqlAlchemyProjectCollaboratorPort(uow.session)

        project_repo.add(project)
        collab_repo.add_collaborator(
            project_id=project.project_id,
            user_id=collaborator_user.user_id,
            role=CollaboratorRole.EDITOR.value,
            invited_by=sample_user.user_id,
        )
        uow.commit()

        checker = SqlAlchemyRoleChecker(uow.session)
        checker.assert_can_view(collaborator_user.user_id, project.project_id)
        checker.assert_can_edit(collaborator_user.user_id, project.project_id)


def test_assert_can_edit_fails_for_viewer(sample_user, collaborator_user, seed_reference_ids):
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        project_repo = SqlAlchemyProjectPort(uow.session)
        collab_repo = SqlAlchemyProjectCollaboratorPort(uow.session)

        project_repo.add(project)
        collab_repo.add_collaborator(
            project_id=project.project_id,
            user_id=collaborator_user.user_id,
            role=CollaboratorRole.VIEWER.value,
            invited_by=sample_user.user_id,
        )
        uow.commit()

        checker = SqlAlchemyRoleChecker(uow.session)
        checker.assert_can_view(collaborator_user.user_id, project.project_id)
        with pytest.raises(PermissionError):
            checker.assert_can_edit(collaborator_user.user_id, project.project_id)


def test_assert_can_view_edit_raises():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        checker = SqlAlchemyRoleChecker(uow.session)
        fake_user_id = 99999
        fake_project_id = uuid4()
        with pytest.raises(PermissionError):
            checker.assert_can_view(fake_user_id, fake_project_id)
        with pytest.raises(PermissionError):
            checker.assert_can_edit(fake_user_id, fake_project_id)
