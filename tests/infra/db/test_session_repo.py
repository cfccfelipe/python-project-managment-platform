import pytest
from datetime import datetime
from zoneinfo import ZoneInfo

from core.domain.session_domain import Session
from infra.db.ports.session_repo import SqlAlchemySessionPort
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory
from core.domain.user_domain import User

UTC = ZoneInfo("UTC")


def test_add_and_get_by_id(sample_session):
    user, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        retrieved = repo.get_by_id(session.session_id)
        assert retrieved is not None
        assert retrieved.user_id == user.user_id


def test_get_by_user_id(sample_session):
    user, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        sessions = repo.get_by_user_id(user.user_id)
        assert any(s.session_id == session.session_id for s in sessions)


def test_get_active_by_user_id(sample_session):
    user, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        active_sessions = repo.get_active_by_user_id(user.user_id)
        assert any(s.session_id == session.session_id for s in active_sessions)


def test_list_recent(sample_session):
    _, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        recent = repo.list_recent(limit=5)
        assert any(s.session_id == session.session_id for s in recent)


def test_update_session_user_id(sample_session):
    _, session = sample_session
    new_user_id = 123

    new_user = User(
        user_id=new_user_id,
        name="New User",
        email="new@example.com",
        password_hash="newhash",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        # ✅ Verificar si el usuario ya existe antes de insertarlo
        if uow.users.get_by_id(new_user_id) is None:
            uow.users.add(new_user)

        uow.users_sessions.add(session)
        uow.commit()

    updated = Session(
        session_id=session.session_id,
        user_id=new_user_id,
        created_at=session.created_at,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users_sessions.update(updated)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        retrieved = uow.users_sessions.get_by_id(session.session_id)
        assert retrieved.user_id == new_user_id




def test_revoke_session(sample_session):
    user, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.revoke(session.session_id)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        active = repo.get_active_by_user_id(user.user_id)
        assert all(s.session_id != session.session_id for s in active)


def test_touch_session(sample_session):
    _, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.touch(session.session_id)
        uow.commit()

    # No assertion unless last_active_at is exposed in domain model


def test_delete_session(sample_session):
    _, session = sample_session

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.add(session)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        repo.delete(session.session_id)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = uow.users_sessions
        assert repo.get_by_id(session.session_id) is None
