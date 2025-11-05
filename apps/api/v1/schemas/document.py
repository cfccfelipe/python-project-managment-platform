"""Schemas for document-related operations in the Project Management Platform API."""

from datetime import datetime
from typing import Annotated, Any
from uuid import UUID

from pydantic import BaseModel, Field

# -------- Input Schemas --------


class DocumentUploadDTO(BaseModel):
    """Schema for uploading a new document."""

    filename: Annotated[str, Field(..., min_length=1, max_length=255)]
    description: Annotated[str | None, Field(None, max_length=500)]
    image_url: Annotated[str | None, Field(None, max_length=500)]
    phase_id: Annotated[int | None, Field(None)]
    priority_id: Annotated[int | None, Field(None)]
    filetype_id: Annotated[int | None, Field(None)]
    storage_id: Annotated[int | None, Field(None)]
    custom_properties: Annotated[dict[str, Any], Field(default_factory=dict)]


class DocumentUpdateDTO(BaseModel):
    """Schema for updating document metadata."""

    filename: Annotated[str | None, Field(None, min_length=1, max_length=255)]
    description: Annotated[str | None, Field(None, max_length=500)]
    phase_id: Annotated[int | None, Field(None)]
    priority_id: Annotated[int | None, Field(None)]
    custom_properties: Annotated[dict[str, Any], Field(default_factory=dict)]


# -------- Output Schemas --------


class DocumentResponseDTO(BaseModel):
    """Schema for reading document information."""

    document_id: int | None = None
    project_id: UUID | None = None
    filename: str | None = None
    uploaded_at: datetime | None = None
    uploaded_by: int | None = None
    filetype_id: int | None = None
    storage_id: int | None = None
    image_url: str | None = None
    version: float | None = None
    priority_id: int | None = None
    phase_id: int | None = None
    description: str | None = None
    checksum: str | None = None
    custom_properties: dict[str, Any] | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None

    model_config = {"from_attributes": True}


class DocumentListResponseDTO(BaseModel):
    """Schema for listing documents."""

    documents: list[DocumentResponseDTO]
