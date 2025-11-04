"""SQLAlchemy models for reference tables used in foreign key relationships."""

from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from infra.db.models.base import BaseModel


class FeatureReferenceModel(BaseModel):
    """Reference model for feature entries."""

    __tablename__ = "feature_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    feature_id: Mapped[int] = mapped_column(primary_key=True)
    feature: Mapped[str] = mapped_column(Text, unique=True, nullable=False)


class TechStackReferenceModel(BaseModel):
    """Reference model for technology stack entries."""

    __tablename__ = "tech_stack_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    tech_id: Mapped[int] = mapped_column(primary_key=True)
    technology: Mapped[str] = mapped_column(Text, unique=True, nullable=False)


class AccessRoleReferenceModel(BaseModel):
    """Reference model for access roles and their capabilities."""

    __tablename__ = "access_role_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    role_id: Mapped[int] = mapped_column(primary_key=True)
    role: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    capabilities: Mapped[str] = mapped_column(Text, nullable=False)


class LicenseReferenceModel(BaseModel):
    """Reference model for project licenses."""

    __tablename__ = "license_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    license_id: Mapped[int] = mapped_column(primary_key=True)
    license_name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)


class PhaseReferenceModel(BaseModel):
    """Reference model for project phases used in project lifecycle management."""

    __tablename__ = "phase_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    phase_id: Mapped[int] = mapped_column(primary_key=True)
    phase_name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)


class TagReferenceModel(BaseModel):
    """Reference model for tags used in project categorization."""

    __tablename__ = "tag_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    tag_id: Mapped[int] = mapped_column(primary_key=True)
    tag: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    category: Mapped[str] = mapped_column(Text, nullable=True)


class FiletypeReferenceModel(BaseModel):
    """Reference model for file types used in the platform."""

    __tablename__ = "filetype_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    filetype_id: Mapped[int] = mapped_column(primary_key=True)
    extension: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    mime_type: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)


class StorageReferenceModel(BaseModel):
    """Reference model for storage providers and configurations."""

    __tablename__ = "storage_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    storage_id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(Text, nullable=False)
    location: Mapped[str] = mapped_column(Text, nullable=False)
    retention_policy: Mapped[str] = mapped_column(Text, nullable=True)


class PriorityReferenceModel(BaseModel):
    """Reference model for project priority levels."""

    __tablename__ = "priority_reference"
    __table_args__ = {"schema": "reference"}  # noqa: RUF012

    priority_id: Mapped[int] = mapped_column(primary_key=True)
    priority_name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
