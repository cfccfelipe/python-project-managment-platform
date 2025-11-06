import pytest
from uuid import uuid4
from zoneinfo import ZoneInfo
from datetime import datetime

from core.domain.project_collaborator import ProjectCollaborator
from infra.db.ports.project_collaborator_repo import SqlAlchemyProjectCollaboratorPort
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory

UTC = ZoneInfo("UTC")


def test_add_and_get_collaborator_role(sample_user, sample_project):
    project_id = sample_project.project_id
    user_id = sample_user.user_id

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectCollaboratorPort(uow.session)
        collaborator = repo.add_collaborator(
            project_id=project_id,
            user_id=user_id,
            role="viewer",
            invited_by=user_id,
        )
        uow.commit()

        assert isinstance(collaborator, ProjectCollaborator)
        assert collaborator.role == "viewer"
        assert collaborator.project_id == project_id
        assert collaborator.user_id == user_id
        assert collaborator.invited_by == user_id
        assert isinstance(collaborator.invited_at, datetime)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectCollaboratorPort(uow.session)
        role = repo.get_role(user_id=user_id, project_id=project_id)

    assert role == "viewer"


def test_update_collaborator_role(sample_user, sample_project):
    project_id = sample_project.project_id
    user_id = sample_user.user_id

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectCollaboratorPort(uow.session)
        repo.add_collaborator(
            project_id=project_id,
            user_id=user_id,
            role="viewer",
            invited_by=user_id,
        )
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectCollaboratorPort(uow.session)
        updated = repo.add_collaborator(
            project_id=project_id,
            user_id=user_id,
            role="editor",
            invited_by=user_id,
        )
        uow.commit()

        assert updated.role == "editor"
        assert repo.get_role(user_id=user_id, project_id=project_id) == "editor"
