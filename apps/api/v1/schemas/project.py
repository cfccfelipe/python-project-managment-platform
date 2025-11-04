"""Projects DTO."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl


# 🔹 Input DTO for POST /projects
class ProjectCreateDTO(BaseModel):
    """Create Project."""

    title: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)
    endpoints: dict[str, str] | None = None  # ✅ HttpUrl → str
    settings: dict[str, Any] | None = None
    image_url: str | None = None  # ✅ HttpUrl → str
    phase_id: int
    license_id: int
    priority_id: int


# 🔹 Input DTO for PUT /project/<id>/info
class ProjectUpdateDTO(BaseModel):
    """Update project."""

    title: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)
    endpoints: dict[str, Any] | None = None
    settings: dict[str, Any] | None = None
    image_url: str | None = None
    phase_id: int | None = None
    license_id: int | None = None
    priority_id: int | None = None


# 🔹 Output DTO for GET /project/<id>/info and all responses
class ProjectResponseDTO(BaseModel):
    """Get response."""

    project_id: UUID
    title: str
    description: str | None
    endpoints: dict[str, HttpUrl] | None
    settings: dict[str, Any] | None
    image_url: str | None
    owner_id: int
    phase_id: int
    license_id: int
    priority_id: int
    created_at: datetime
    updated_at: datetime | None
    updated_by: int | None
    deleted_at: datetime | None


# 🔹 Output DTO for GET /projects (list)
class ProjectListResponseDTO(BaseModel):
    """Get projects."""

    projects: list[ProjectResponseDTO]
