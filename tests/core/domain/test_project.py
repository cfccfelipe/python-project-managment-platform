"""Unit tests for Project domain entity."""

from uuid import uuid4
from datetime import datetime, UTC
import pytest
from core.domain.project_domain import Project


def test_project_initialization_sets_defaults():
    project = Project(
        project_id=uuid4(),
        title="My Project",
        owner_id=123,
    )

    assert project.title == "My Project"
    assert project.version == 0.1
    assert project.created_at.tzinfo == UTC
    assert project.updated_at.tzinfo == UTC
    assert project.deleted_at is None
    assert isinstance(project.to_dict(), dict)


def test_project_title_validation():
    with pytest.raises(ValueError):
        Project(project_id=uuid4(), title="   ", owner_id=123)


def test_update_metadata_changes_title_and_description():
    project = Project(project_id=uuid4(), title="Old", owner_id=123)
    project.update_metadata(title="New", description="Updated", editor_id=456)

    assert project.title == "New"
    assert project.description == "Updated"
    assert project.updated_by == 456
    assert project.updated_at.tzinfo == UTC


def test_soft_delete_sets_deleted_at_and_updated_by():
    project = Project(project_id=uuid4(), title="Test", owner_id=123)
    project.soft_delete(editor_id=999)

    assert project.deleted_at.tzinfo == UTC
    assert project.updated_by == 999
    assert project.updated_at.tzinfo == UTC
