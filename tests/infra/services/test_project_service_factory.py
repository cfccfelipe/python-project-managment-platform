import pytest
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

from infra.services.project_service import get_project_service
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory
from core.domain.project_domain import Project
from core.domain.user_domain import User
from core.domain.project_collaborator import CollaboratorRole

UTC = ZoneInfo("UTC")


def make_project(user_id, seed_reference_ids):
    return Project(
        project_id=uuid4(),
        title="Service Test",
        description="Testing project service",
        endpoints={"api": "https://example.com"},
        settings={"theme": "dark"},
        owner_id=user_id,
        image_url="https://cdn.example.com/image.png",
        phase_id=seed_reference_ids["phase_id"],
        license_id=seed_reference_ids["license_id"],
        priority_id=seed_reference_ids["priority_id"],
        created_at=datetime.now(UTC),
        updated_at=None,
        updated_by=None,
        deleted_at=None,
    )


def unpack_project(project: Project) -> dict:
    return {
        "project_id": project.project_id,
        "title": project.title,
        "owner_id": project.owner_id,
        "description": project.description,
        "phase_id": project.phase_id,
        "license_id": project.license_id,
        "priority_id": project.priority_id,
    }





def test_create_and_get_project(sample_user, seed_reference_ids):
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_project_service(uow.session)
        project = make_project(sample_user.user_id, seed_reference_ids)
        created = service.create(**unpack_project(project))
        uow.commit()
        fetched = service.get(created.project_id, sample_user.user_id)

    assert fetched.project_id == created.project_id
    assert fetched.title == "Service Test"


def test_list_projects(sample_user, seed_reference_ids):
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_project_service(uow.session)
        for _ in range(2):
            project = make_project(sample_user.user_id, seed_reference_ids)
            service.create(**unpack_project(project))
        uow.commit()
        results = service.list_projects(sample_user.user_id)

    assert len(results) >= 2
    assert all(p.owner_id == sample_user.user_id for p in results)


def test_update_project(sample_user, seed_reference_ids):
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_project_service(uow.session)
        project = make_project(sample_user.user_id, seed_reference_ids)
        created = service.create(**unpack_project(project))
        uow.commit()
        updated = service.update(
            project_id=created.project_id,
            editor_id=sample_user.user_id,
            title="Updated Title"
        )
        uow.commit()

    assert updated.title == "Updated Title"


def test_delete_project(sample_user, seed_reference_ids):
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_project_service(uow.session)
        project = make_project(sample_user.user_id, seed_reference_ids)
        created = service.create(**unpack_project(project))
        uow.commit()
        deleted = service.delete(created.project_id, sample_user.user_id)
        uow.commit()

    assert deleted.deleted_at is not None
    assert deleted.updated_by == sample_user.user_id


def test_invite_collaborator(sample_user, collaborator_user, seed_reference_ids):
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_project_service(uow.session)

        # ✅ Crear proyecto con sample_user como owner
        project = make_project(sample_user.user_id, seed_reference_ids)
        created = service.create(**unpack_project(project))
        uow.commit()

        # ✅ Invitar collaborator_user como editor
        service.invite(
            project_id=created.project_id,
            invited_by=sample_user.user_id,
            user_id=collaborator_user.user_id,
            role=CollaboratorRole.EDITOR.value,
        )
        uow.commit()

        # ✅ Validar que el rol fue asignado correctamente
        role = uow.project_collaborators.get_role(
            user_id=collaborator_user.user_id,
            project_id=created.project_id,
        )
        assert role == CollaboratorRole.EDITOR.value
