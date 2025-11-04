import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

from core.domain.user_domain import User

from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.ports.user_repo import SqlAlchemyUserPort
from infra.db.pg_database import session_factory

UTC = ZoneInfo("UTC")

def test_add_and_get_by_id():
    now = datetime.now(UTC)
    user = User(
        user_id=199,
        name="Sample User",
        email="sample@example.com",
        password_hash="hashed",
        created_at=now,
        updated_at=now,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users
        # ✅ Eliminar sesiones si existen
        sessions = uow.users_sessions.get_by_user_id(user.user_id)
        for s in sessions:
            uow.users_sessions.delete(s.session_id)
        # ✅ Eliminar si ya existe
        existing = repo.get_by_id(user.user_id)
        if existing:
            repo.delete(user.user_id)

        # ✅ Insertar limpio
        repo.add(user)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users
        retrieved = repo.get_by_id(user.user_id)

    assert retrieved is not None
    assert retrieved.name == "Sample User"
    assert retrieved.email == "sample@example.com"


def test_get_by_email(sample_user):

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        retrieved = repo.get_by_email(sample_user.email)
        assert retrieved is not None
        assert retrieved.user_id == 199


def test_update_user(sample_user):

    updated_user = User(
        user_id=sample_user.user_id,
        name="Updated Name",
        email="updated@example.com",
        password_hash="newhash",
        created_at=sample_user.created_at,
        updated_at=datetime.now(UTC),
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        repo.update(updated_user)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        retrieved = repo.get_by_id(sample_user.user_id)
        assert retrieved.name == "Updated Name"
        assert retrieved.email == "updated@example.com"
        assert retrieved.password_hash == "newhash"


def test_list_all(sample_user):

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        users = repo.list_all()
        assert any(u.user_id == sample_user.user_id for u in users)


def test_delete_user():

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        repo.delete(199)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyUserPort(uow.session)
        assert repo.get_by_id(199) is None
