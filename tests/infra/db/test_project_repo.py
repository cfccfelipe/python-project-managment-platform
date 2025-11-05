"""Integration tests for SqlAlchemyProjectPort using PostgreSQL."""

import pytest
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

from core.domain.project_domain import Project
from core.domain.user_domain import User
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.ports.project_repo import SqlAlchemyProjectPort
from infra.db.pg_database import session_factory

UTC = ZoneInfo("UTC")


def make_project(owner_id: int, phase_id: int, license_id: int, priority_id: int, **overrides) -> Project:
    project_id = overrides.pop("project_id", uuid4())
    return Project(
        project_id=project_id,
        title="Integration Project",
        description="Test project",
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
        **overrides,
    )




def test_add_and_get_by_id(sample_user, seed_reference_ids):
    project_seeds = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }

    project = make_project(owner_id=sample_user.user_id, **project_seeds)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        retrieved = repo.get_by_id(project.project_id)

    assert retrieved is not None
    assert retrieved.title == project.title
    assert retrieved.owner_id == sample_user.user_id


def test_update_project(sample_user, seed_reference_ids):
    project_seeds = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }

    project = make_project(owner_id=sample_user.user_id, **project_seeds)


    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    updated = Project(
        project_id=project.project_id,
        title="Updated Title",
        description=project.description,
        endpoints=project.endpoints,
        settings=project.settings,
        owner_id=project.owner_id,
        image_url=project.image_url,
        phase_id=project.phase_id,
        license_id=project.license_id,
        priority_id=project.priority_id,
        version=project.version,
        created_at=project.created_at,
        updated_at=datetime.now(UTC),
        updated_by=None,
        deleted_at=project.deleted_at,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        result = repo.update(updated)
        uow.commit()

    assert result.title == "Updated Title"


def test_soft_delete_project(sample_user, seed_reference_ids):
    project_seeds = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }

    project = make_project(owner_id=sample_user.user_id, **project_seeds)
    editor_id = sample_user.user_id

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        deleted = repo.soft_delete(project.project_id, editor_id)
        uow.commit()

    assert deleted.deleted_at is not None
    assert deleted.updated_by == editor_id


def test_list_by_user(sample_user, seed_reference_ids):
    seed_reference_ids = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }


    project_ids = []

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        for _ in range(2):
            project = make_project(owner_id=sample_user.user_id, **seed_reference_ids)
            repo.add(project)
            project_ids.append(project.project_id)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        results = repo.list_by_user(sample_user.user_id)

    filtered = [p for p in results if p.project_id in project_ids]

    assert len(filtered) == 2
    assert all(p.owner_id == sample_user.user_id for p in filtered)


def test_list_recent(sample_user, seed_reference_ids):
    seed_reference_ids = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        for _ in range(3):
            repo.add(make_project(owner_id=sample_user.user_id, **seed_reference_ids))
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        results = repo.list_recent(limit=2)

    assert len(results) == 2


def test_exists(sample_user, seed_reference_ids):
    seed_reference_ids = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }
    project = make_project(owner_id=sample_user.user_id, **seed_reference_ids)

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        assert repo.exists(project.project_id)
        assert not repo.exists(uuid4())

def test_add_creates_missing_reference_entries(sample_user):
    project = make_project(
        owner_id=sample_user.user_id,
        phase_id=999,
        license_id=888,
        priority_id=777,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    # Optional: assert that the reference entries now exist
def test_update_nonexistent_project_raises():
    fake_project = make_project(
        owner_id=99,
        phase_id=1,
        license_id=1,
        priority_id=1,
        project_id=uuid4(),
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        with pytest.raises(ValueError, match="Project not found."):
            repo.update(fake_project)
def test_soft_delete_nonexistent_project_raises():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        with pytest.raises(ValueError, match="Project not found."):
            repo.soft_delete(uuid4(), editor_id=99)
def test_to_domain_handles_null_updated_by(sample_user, seed_reference_ids):
    seed_reference_ids = {
        k: v for k, v in seed_reference_ids.items()
        if k in {"phase_id", "license_id", "priority_id"}
    }
    project = make_project(owner_id=sample_user.user_id, **seed_reference_ids)


    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        repo.add(project)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyProjectPort(uow.session)
        retrieved = repo.get_by_id(project.project_id)

    assert retrieved.updated_by is None
