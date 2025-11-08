"""Collaboration DTO."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


# 🔹 Input DTO for POST /projects/<id>/collaborators
class InviteRequest(BaseModel):
    """Invite collaborator."""

    user_id: int = Field(..., description="User to invite")
    role: str = Field(..., description="Role to assign: 'viewer' or 'editor'")

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        """Check right role."""
        allowed = {"viewer", "editor"}
        if value not in allowed:
            raise ValueError(f"Role must be one of {allowed}")
        return value


class CollaboratorResponseDTO(BaseModel):
    """DTO for exposing collaborator metadata."""

    user_id: int = Field(..., description="User ID of the collaborator")
    role: str = Field(..., description="Assigned role: 'viewer' or 'editor'")
    invited_by: int = Field(..., description="User ID who sent the invitation")
    invited_at: datetime = Field(..., description="Timestamp of the invitation")


class ListCollaborator(BaseModel):
    """DTO for list."""

    collaborators: list[CollaboratorResponseDTO]
