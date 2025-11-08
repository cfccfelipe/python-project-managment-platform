"""ORM model for project collaborators and access roles."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from infra.db.models.base import BaseModel


class ProjectCollaboratorModel(BaseModel):
    """ORM model for project-level collaborators and their roles."""

    __tablename__ = "project_collaborators"
    __table_args__ = {  # noqa: RUF012
        "schema": "projects",
        "comment": "Stores user access roles for shared projects",
    }

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.projects.project_id", ondelete="CASCADE"),
        primary_key=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.users.user_id", ondelete="CASCADE"),
        primary_key=True,
    )

    role: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Access role: viewer or editor",
    )

    invited_by: Mapped[int] = mapped_column(
        ForeignKey("users.users.user_id"),
        nullable=True,
    )

    invited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
