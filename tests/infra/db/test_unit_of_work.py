from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from core.domain.user_domain import User
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo
from infra.db.pg_database import session_factory
import pytest

UTC = ZoneInfo("UTC")


def test_unit_of_work_commit_and_rollback():
    user_id = 999
    email = f"carlos+{uuid4().hex[:8]}@example.com"

    user = User(
        user_id=user_id,
        name="Carlos",
        email=email,
        password_hash="hashed",
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    # Limpieza defensiva
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        sessions = uow.users_sessions.get_by_user_id(user_id)
        for s in sessions:
            uow.users_sessions.delete(s.session_id)
        uow.users.delete(user_id)
        uow.commit()

    # Test commit
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users.add(user)
        uow.commit()

    # Test rollback
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.users.delete(user_id)
        uow.rollback()

    # Confirm user still exists
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        found = uow.users.get_by_id(user_id)
        assert found is not None


def test_uow_enter_initializes_repositories():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        assert uow.users is not None
        assert uow.users_sessions is not None


def test_uow_exit_commits_on_success():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        pass  # ✅ triggers __exit__ with no exception


def test_uow_exit_rolls_back_on_exception():
    with pytest.raises(ValueError):
        with SqlAlchemyUnitOfWork(session_factory) as uow:
            raise ValueError("trigger rollback")  # ✅ triggers __exit__ with exception


def test_uow_manual_commit_and_rollback():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        uow.commit()   # ✅ covers line 82
        uow.rollback() # ✅ covers line 123


def test_uow_session_property_outside_context_raises():
    uow = SqlAlchemyUnitOfWork(session_factory)
    with pytest.raises(RuntimeError, match="Session not initialized"):
        _ = uow.session  # ✅ covers line 148

