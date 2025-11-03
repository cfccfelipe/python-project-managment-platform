import pytest
from datetime import UTC
from core.domain.user_domain import User


def test_user_initialization_defaults():
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="hashed:abc123")
    assert user.user_id == 1
    assert user.name == "Carlos"
    assert user.email == "carlos@example.com"
    assert user.password_hash == "hashed:abc123"
    assert user.created_at.tzinfo == UTC
    assert user.updated_at.tzinfo == UTC


def test_user_change_password_updates_hash_and_timestamp():
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="oldhash")
    before = user.updated_at
    user.change_password("newhash")
    assert user.password_hash == "newhash"
    assert user.updated_at > before


def test_user_verify_password_matches_hash():
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="secure123")
    assert user.verify_password("secure123") is True
    assert user.verify_password("wrong") is False


def test_user_rename_updates_name_and_timestamp():
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="secure123")
    before = user.updated_at
    user.rename("Charlie")
    assert user.name == "Charlie"
    assert user.updated_at > before


def test_user_change_email_updates_email_and_timestamp():
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="secure123")
    before = user.updated_at
    user.change_email("charlie@example.com")
    assert user.email == "charlie@example.com"
    assert user.updated_at > before


def test_user_to_dict_serialization():
    user = User(user_id=42, name="Carlos", email="carlos@example.com", password_hash="hashed:abc123")
    result = user.to_dict()

    assert result["user_id"] == 42
    assert result["name"] == "Carlos"
    assert result["email"] == "carlos@example.com"
    assert isinstance(result["created_at"], str)
    assert isinstance(result["updated_at"], str)
    assert result["created_at"].endswith("+00:00")
    assert result["updated_at"].endswith("+00:00")
