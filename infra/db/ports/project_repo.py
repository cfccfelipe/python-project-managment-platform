"""SQLAlchemy adapter for ProjectRepository."""

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.orm import Session

from core.domain.project_domain import Project
from core.ports.project_repo import ProjectRepository
from infra.db.models.projects import (
    ProjectFeatureModel,
    ProjectModel,
    ProjectTagModel,
    ProjectTechStackModel,
)


class SqlAlchemyProjectPort(ProjectRepository):
    """SQLAlchemy implementation of ProjectRepository."""

    def __init__(self, db: Session) -> None:
        """Initialize with a SQLAlchemy session."""
        self.db = db

    def add(self, project: Project) -> Project:
        """Add a new project to the database."""
        self._ensure_phase(project.phase_id)
        self._ensure_license(project.license_id)
        self._ensure_priority(project.priority_id)

        model = ProjectModel(
            project_id=project.project_id,
            title=project.title,
            description=project.description,
            endpoints=project.endpoints,
            settings=project.settings,
            owner_id=project.owner_id,
            image_url=project.image_url,
            phase_id=project.phase_id,
            license_id=project.license_id,
            priority_id=project.priority_id,
            created_at=project.created_at or datetime.now(UTC),
            updated_at=project.updated_at,
            updated_by=project.updated_by,
            deleted_at=project.deleted_at,
        )
        self.db.add(model)
        self.db.flush()
        self.db.refresh(model)
        return self._to_domain(model)

    def attach_tag(self, project_id: UUID, tag_id: int) -> None:
        """Attach a tag to a project."""
        self.db.add(ProjectTagModel(project_id=project_id, tag_id=tag_id))

    def attach_tech(self, project_id: UUID, tech_id: int) -> None:
        """Attach a tech stack entry to a project."""
        self.db.add(ProjectTechStackModel(project_id=project_id, tech_id=tech_id))

    def attach_feature(self, project_id: UUID, feature_id: int) -> None:
        """Attach a feature to a project."""
        self.db.add(ProjectFeatureModel(project_id=project_id, feature_id=feature_id))

    def _ensure_phase(self, phase_id: int | None) -> None:
        exists = self.db.execute(
            text("SELECT 1 FROM reference.phase_reference WHERE phase_id = :id"),
            {"id": phase_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.phase_reference \
                        (phase_id, phase_name) VALUES (:id, :name)"
                ),
                {"id": phase_id, "name": f"Phase {phase_id}"},
            )

    def _ensure_license(self, license_id: int | None) -> None:
        exists = self.db.execute(
            text("SELECT 1 FROM reference.license_reference WHERE license_id = :id"),
            {"id": license_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.license_reference \
                        (license_id, license_name) VALUES (:id, :name)"
                ),
                {"id": license_id, "name": f"License {license_id}"},
            )

    def _ensure_priority(self, priority_id: int | None) -> None:
        exists = self.db.execute(
            text("SELECT 1 FROM reference.priority_reference WHERE priority_id = :id"),
            {"id": priority_id},
        ).scalar()
        if not exists:
            self.db.execute(
                text(
                    "INSERT INTO reference.priority_reference \
                        (priority_id, priority_name) VALUES (:id, :name)"
                ),
                {"id": priority_id, "name": f"Priority {priority_id}"},
            )

    def get_by_id(self, project_id: UUID) -> Project | None:
        """Retrieve a project by its ID."""
        model = self.db.get(ProjectModel, project_id)
        return self._to_domain(model) if model else None

    def list_by_user(self, user_id: int) -> list[Project]:
        """List active (non-deleted) projects owned by a specific user."""
        models = (
            self.db.query(ProjectModel)
            .filter(
                ProjectModel.owner_id == user_id,
                ProjectModel.deleted_at.is_(None),  # ✅ excluye soft-deleted
            )
            .order_by(ProjectModel.created_at.desc())
            .all()
        )
        return [self._to_domain(m) for m in models]

    def update(self, project: Project) -> Project:
        """Update an existing project."""
        model = self.db.get(ProjectModel, project.project_id)
        if not model:
            raise ValueError("Project not found.")

        model.title = project.title
        model.description = project.description
        model.endpoints = project.endpoints
        model.settings = project.settings
        model.image_url = project.image_url
        model.phase_id = project.phase_id
        model.license_id = project.license_id
        model.priority_id = project.priority_id
        model.updated_at = datetime.now(UTC)
        model.updated_by = project.updated_by
        model.deleted_at = project.deleted_at
        model.updated_by = project.updated_by  # ya está, pero se mantiene

        self.db.flush()
        self.db.refresh(model)
        return self._to_domain(model)

    def soft_delete(self, project_id: UUID, editor_id: int) -> Project:
        """Soft delete a project by setting its deleted_at timestamp."""
        model = self.db.get(ProjectModel, project_id)
        if not model:
            raise ValueError("Project not found.")

        model.deleted_at = datetime.now(UTC)
        model.updated_at = datetime.now(UTC)
        model.updated_by = editor_id

        self.db.flush()
        self.db.refresh(model)
        return self._to_domain(model)

    def list_recent(self, limit: int = 50) -> list[Project]:
        """List the most recently created projects."""
        models = (
            self.db.query(ProjectModel)
            .order_by(ProjectModel.created_at.desc())
            .limit(limit)
            .all()
        )
        return [self._to_domain(m) for m in models]

    def exists(self, project_id: UUID) -> bool:
        """Check if a project exists by its ID."""
        return (
            self.db.query(ProjectModel).filter_by(project_id=project_id).first()
            is not None
        )

    def get_many_by_ids(self, ids: list[UUID]) -> list[Project]:
        """Return multiple projects by their IDs."""
        records = (
            self.db.query(ProjectModel).filter(ProjectModel.project_id.in_(ids)).all()
        )
        return [self._to_domain(r) for r in records]

    def _to_domain(self, model: ProjectModel) -> Project:
        """Convert ORM model to domain entity."""
        return Project(
            project_id=model.project_id,
            title=model.title,
            description=model.description,
            endpoints=model.endpoints,
            settings=model.settings,
            owner_id=model.owner_id,
            image_url=model.image_url,
            phase_id=model.phase_id,
            license_id=model.license_id,
            priority_id=model.priority_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
            updated_by=model.updated_by if model.updated_by else None,
            deleted_at=model.deleted_at,
        )
