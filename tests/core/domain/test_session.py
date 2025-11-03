import uuid
from datetime import datetime, timedelta, UTC
from core.domain.session_domain import Session


def test_session_initialization_defaults():
    session = Session(user_id=1)
    assert isinstance(session.session_id, uuid.UUID)
    assert session.user_id == 1
    assert session.created_at.tzinfo == UTC
    assert session.last_active_at is None
    assert session.expires_at is None
    assert session.revoked_at is None
    assert session.meta_data == {}


def test_session_revoke_sets_timestamp():
    session = Session(user_id=1)
    session.revoke()
    assert session.revoked_at is not None
    assert session.revoked_at.tzinfo == UTC


def test_session_was_revoked_returns_true():
    session = Session(user_id=1)
    assert session.was_revoked() is False
    session.revoke()
    assert session.was_revoked() is True


def test_session_touch_updates_last_active():
    session = Session(user_id=1)
    session.touch()
    assert session.last_active_at is not None
    assert session.last_active_at.tzinfo == UTC


def test_session_is_active_true_when_valid():
    session = Session(user_id=1, expires_at=datetime.now(UTC) + timedelta(hours=1))
    assert session.is_active() is True


def test_session_is_active_false_when_expired():
    session = Session(user_id=1, expires_at=datetime.now(UTC) - timedelta(seconds=1))
    assert session.is_active() is False


def test_session_is_active_false_when_revoked():
    session = Session(user_id=1)
    session.revoke()
    assert session.is_active() is False


def test_extend_expiry_adds_duration():
    now = datetime.now(UTC)
    session = Session(user_id=1, expires_at=now)
    session.extend_expiry(timedelta(hours=1))
    assert session.expires_at == now + timedelta(hours=1)


def test_extend_expiry_sets_new_expiry_if_none():
    session = Session(user_id=1)
    session.extend_expiry(timedelta(hours=1))
    assert session.expires_at is not None
    assert session.expires_at > datetime.now(UTC)


def test_is_expired_true_when_expiry_passed():
    session = Session(user_id=1, expires_at=datetime.now(UTC) - timedelta(seconds=1))
    assert session.is_expired() is True


def test_is_expired_false_when_expiry_future():
    session = Session(user_id=1, expires_at=datetime.now(UTC) + timedelta(hours=1))
    assert session.is_expired() is False


def test_attach_user_email_sets_metadata():
    session = Session(user_id=1)
    session.attach_user_email("carlos@example.com")
    assert session.meta_data["user_email"] == "carlos@example.com"


def test_to_dict_serialization():
    session = Session(user_id=1)
    session.touch()
    session.revoke()
    session.attach_user_email("carlos@example.com")
    result = session.to_dict()

    assert result["user_id"] == 1
    assert isinstance(result["session_id"], str)
    assert result["created_at"].endswith("+00:00")
    assert result["last_active_at"].endswith("+00:00")
    assert result["revoked_at"].endswith("+00:00")
    assert result["meta_data"]["user_email"] == "carlos@example.com"
