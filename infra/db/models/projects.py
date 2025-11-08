"""ORM models for project metadata and relationships."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from infra.db.models.base import BaseModel


class ProjectModel(BaseModel):
    """ORM model for core project metadata."""

    __tablename__ = "projects"
    __table_args__ = {  # noqa: RUF012
        "schema": "projects",
        "comment": "Stores core project metadata and configuration",
    }

    project_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    endpoints: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    settings: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.users.user_id"), nullable=False
    )
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    phase_id: Mapped[int | None] = mapped_column(
        ForeignKey("reference.phase_reference.phase_id"), nullable=True
    )
    license_id: Mapped[int | None] = mapped_column(
        ForeignKey("reference.license_reference.license_id"), nullable=True
    )
    priority_id: Mapped[int | None] = mapped_column(
        ForeignKey("reference.priority_reference.priority_id"), nullable=True
    )

    version: Mapped[float] = mapped_column(Numeric, default=0.1)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.users.user_id"), nullable=True
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class ProjectFeatureModel(BaseModel):
    """ORM model for linking projects to features."""

    __tablename__ = "project_feature"
    __table_args__ = {  # noqa: RUF012
        "schema": "projects",
        "comment": "Links projects to feature_reference entries",
    }

    project_feature_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.projects.project_id", ondelete="CASCADE"),
        nullable=False,
    )
    feature_id: Mapped[int] = mapped_column(
        ForeignKey("reference.feature_reference.feature_id"), nullable=False
    )


class ProjectTechStackModel(BaseModel):
    """ORM model for linking projects to tech stack entries."""

    __tablename__ = "project_tech_stack"
    __table_args__ = {  # noqa: RUF012
        "schema": "projects",
        "comment": "Links projects to tech_stack_reference entries",
    }

    project_tech_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.projects.project_id", ondelete="CASCADE"),
        nullable=False,
    )
    tech_id: Mapped[int] = mapped_column(
        ForeignKey("reference.tech_stack_reference.tech_id"), nullable=False
    )


class ProjectTagModel(BaseModel):
    """ORM model for linking projects to tags."""

    __tablename__ = "project_tag"
    __table_args__ = {  # noqa: RUF012
        "schema": "projects",
        "comment": "Links projects to tag_reference entries",
    }

    project_tag_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.projects.project_id", ondelete="CASCADE"),
        nullable=False,
    )
    tag_id: Mapped[int] = mapped_column(
        ForeignKey("reference.tag_reference.tag_id"), nullable=False
    )
