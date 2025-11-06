import pytest
from uuid import uuid4
from datetime import datetime
from core.domain.project_collaborator import ProjectCollaborator, CollaboratorRole


def test_valid_collaborator_creation():
    collaborator = ProjectCollaborator(
        project_id=uuid4(),
        user_id=101,
        role="editor",
        invited_by=1,
        invited_at=datetime(2025, 11, 5),
    )
    assert collaborator.role == CollaboratorRole.EDITOR
    assert collaborator.to_dict()["role"] == "editor"


def test_invalid_role_raises_error():
    with pytest.raises(ValueError) as exc:
        ProjectCollaborator(
            project_id=uuid4(),
            user_id=101,
            role="admin",  # ❌ invalid
            invited_by=1,
        )
    assert "Invalid collaborator role" in str(exc.value)
