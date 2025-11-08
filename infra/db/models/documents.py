"""ORM model for project documents and metadata."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from infra.db.models.base import BaseModel


class DocumentModel(BaseModel):
    """ORM model for documents linked to a project."""

    __tablename__ = "documents"
    __table_args__ = {  # noqa: RUF012
        "schema": "documents",
        "comment": "Stores uploaded documents and metadata for projects",
    }

    document_id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.projects.project_id"),
        nullable=False,
    )

    filename: Mapped[str] = mapped_column(Text, nullable=False)
    filetype_id: Mapped[int] = mapped_column(
        ForeignKey("reference.filetype_reference.filetype_id"),
        nullable=False,
    )
    storage_id: Mapped[int] = mapped_column(
        ForeignKey("reference.storage_reference.storage_id"),
        nullable=False,
    )

    uploaded_by: Mapped[int] = mapped_column(
        ForeignKey("users.users.user_id"),
        nullable=False,
    )
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )

    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[float] = mapped_column(Numeric, default=0.1)

    priority_id: Mapped[int | None] = mapped_column(
        ForeignKey("reference.priority_reference.priority_id"),
        nullable=True,
    )
    phase_id: Mapped[int | None] = mapped_column(
        ForeignKey("reference.phase_reference.phase_id"),
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    checksum: Mapped[str | None] = mapped_column(Text, nullable=True, unique=True)
    custom_properties: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    updated_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.users.user_id"),
        nullable=True,
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
