"""Schemas for reference-related operations in the Project Management Platform API."""

from typing import Annotated

from pydantic import BaseModel, Field

# -------- Input Schemas --------


class FeatureCreateDTO(BaseModel):
    """Schema for creating a feature tag."""

    feature: Annotated[str, Field(..., min_length=1, max_length=100)]


class PriorityCreateDTO(BaseModel):
    """Schema for creating a priority level."""

    priority_name: Annotated[str, Field(..., min_length=1, max_length=100)]


class TechStackCreateDTO(BaseModel):
    """Schema for creating a tech stack technology."""

    technology: Annotated[str, Field(..., min_length=1, max_length=100)]


class AccessRoleCreateDTO(BaseModel):
    """Schema for creating an access role with capabilities."""

    role: Annotated[str, Field(..., min_length=1, max_length=50)]
    capabilities: Annotated[str, Field(..., min_length=1, max_length=500)]


class LicenseCreateDTO(BaseModel):
    """Schema for creating a license type."""

    license_name: Annotated[str, Field(..., min_length=1, max_length=100)]
    description: Annotated[str | None, Field(None, max_length=500)]


class PhaseCreateDTO(BaseModel):
    """Schema for creating a project phase."""

    phase_name: Annotated[str, Field(..., min_length=1, max_length=100)]
    description: Annotated[str | None, Field(None, max_length=500)]


class TagCreateDTO(BaseModel):
    """Schema for creating a tag for categorization."""

    tag: Annotated[str, Field(..., min_length=1, max_length=50)]
    category: Annotated[str | None, Field(None, max_length=100)]


class FiletypeCreateDTO(BaseModel):
    """Schema for creating a filetype entry."""

    extension: Annotated[str, Field(..., min_length=1, max_length=10)]
    mime_type: Annotated[str, Field(..., min_length=1, max_length=100)]
    description: Annotated[str | None, Field(None, max_length=500)]


class StorageCreateDTO(BaseModel):
    """Schema for creating a storage provider entry."""

    provider: Annotated[str, Field(..., min_length=1, max_length=100)]
    location: Annotated[str, Field(..., min_length=1, max_length=200)]
    retention_policy: Annotated[str | None, Field(None, max_length=500)]


# -------- Output Schemas --------


class FeatureResponseDTO(BaseModel):
    """Schema for reading feature tag reference."""

    feature_id: int
    feature: str

    model_config = {"from_attributes": True}


class TechStackResponseDTO(BaseModel):
    """Schema for reading tech stack reference."""

    tech_id: int
    technology: str

    model_config = {"from_attributes": True}


class AccessRoleResponseDTO(BaseModel):
    """Schema for reading access role reference."""

    role_id: int
    role: str
    capabilities: str

    model_config = {"from_attributes": True}


class LicenseResponseDTO(BaseModel):
    """Schema for reading license reference."""

    license_id: int
    license_name: str
    description: str | None

    model_config = {"from_attributes": True}


class PhaseResponseDTO(BaseModel):
    """Schema for reading project phase reference."""

    phase_id: int
    phase_name: str
    description: str | None

    model_config = {"from_attributes": True}


class TagResponseDTO(BaseModel):
    """Schema for reading tag reference."""

    tag_id: int
    tag: str
    category: str | None

    model_config = {"from_attributes": True}


class FiletypeResponseDTO(BaseModel):
    """Schema for reading filetype reference."""

    filetype_id: int
    extension: str
    mime_type: str
    description: str | None

    model_config = {"from_attributes": True}


class StorageResponseDTO(BaseModel):
    """Schema for reading storage provider reference."""

    storage_id: int
    provider: str
    location: str
    retention_policy: str | None

    model_config = {"from_attributes": True}


class PriorityResponseDTO(BaseModel):
    """Schema for reading priority level reference."""

    priority_id: int
    priority_name: str

    model_config = {"from_attributes": True}
