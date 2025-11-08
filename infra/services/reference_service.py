"""Service layer for accessing and creating reference entries."""

from typing import TypeVar

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from infra.db.models.references import (
    AccessRoleReferenceModel,
    FeatureReferenceModel,
    FiletypeReferenceModel,
    LicenseReferenceModel,
    PhaseReferenceModel,
    PriorityReferenceModel,
    StorageReferenceModel,
    TagReferenceModel,
    TechStackReferenceModel,
)

T = TypeVar("T")


class ReferenceService:
    """Provides access and creation for reference tables."""

    def __init__(self, db: Session) -> None:
        """Initialize the ReferenceService with a SQLAlchemy session."""
        self.db = db

    def _get_or_create(self, model_cls: type[T], **kwargs: object) -> T | None:
        """Robust get-or-create logic for reference models with unique constraints."""
        existing = self.db.query(model_cls).filter_by(**kwargs).first()
        if existing:
            return existing

        model = model_cls(**kwargs)
        self.db.add(model)

        try:
            self.db.flush()
            self.db.refresh(model)
            return model
        except IntegrityError as exc:
            self.db.rollback()

            if "duplicate key value violates unique constraint" not in str(exc):
                raise exc from None  # ✅ Ruff B904 compliant

            unique_keys = self._get_unique_keys(model_cls)
            if not unique_keys:
                raise ValueError(
                    f"No unique keys defined for {model_cls.__name__}"
                ) from exc

            lookup = {key: kwargs[key] for key in unique_keys if key in kwargs}
            if not lookup:
                raise ValueError(
                    f"Missing required unique keys in kwargs for {model_cls.__name__}"
                ) from exc

            return self.db.query(model_cls).filter_by(**lookup).first()

    def _get_unique_keys(self, model_cls: type[T]) -> list[str]:
        """Return list of unique keys for a given model class."""
        return {
            "LicenseReferenceModel": ["license_name"],
            "FeatureReferenceModel": ["feature"],
            "TechStackReferenceModel": ["technology"],
            "AccessRoleReferenceModel": ["role"],
            "PhaseReferenceModel": ["phase_name"],
            "TagReferenceModel": ["tag"],
            "FiletypeReferenceModel": ["extension"],
            "StorageReferenceModel": ["provider"],
            "PriorityReferenceModel": ["priority_name"],
        }.get(model_cls.__name__, [])

    # 🔍 List methods
    def list_features(self) -> list[FeatureReferenceModel]:
        """List all feature reference entries."""
        return (
            self.db.query(FeatureReferenceModel)
            .order_by(FeatureReferenceModel.feature)
            .all()
        )

    def list_tech_stack(self) -> list[TechStackReferenceModel]:
        """List all tech stack reference entries."""
        return (
            self.db.query(TechStackReferenceModel)
            .order_by(TechStackReferenceModel.technology)
            .all()
        )

    def list_access_roles(self) -> list[AccessRoleReferenceModel]:
        """List all access role reference entries."""
        return (
            self.db.query(AccessRoleReferenceModel)
            .order_by(AccessRoleReferenceModel.role)
            .all()
        )

    def list_licenses(self) -> list[LicenseReferenceModel]:
        """List all license reference entries."""
        return (
            self.db.query(LicenseReferenceModel)
            .order_by(LicenseReferenceModel.license_name)
            .all()
        )

    def list_phases(self) -> list[PhaseReferenceModel]:
        """List all phase reference entries."""
        return (
            self.db.query(PhaseReferenceModel)
            .order_by(PhaseReferenceModel.phase_name)
            .all()
        )

    def list_tags(self) -> list[TagReferenceModel]:
        """List all tag reference entries."""
        return self.db.query(TagReferenceModel).order_by(TagReferenceModel.tag).all()

    def list_filetypes(self) -> list[FiletypeReferenceModel]:
        """List all filetype reference entries."""
        return (
            self.db.query(FiletypeReferenceModel)
            .order_by(FiletypeReferenceModel.extension)
            .all()
        )

    def list_storage_options(self) -> list[StorageReferenceModel]:
        """List all storage reference entries."""
        return (
            self.db.query(StorageReferenceModel)
            .order_by(StorageReferenceModel.provider)
            .all()
        )

    def list_priorities(self) -> list[PriorityReferenceModel]:
        """List all priority reference entries."""
        return (
            self.db.query(PriorityReferenceModel)
            .order_by(PriorityReferenceModel.priority_name)
            .all()
        )

    # 🆕 Create methods (refactored)
    def create_feature(self, feature: str) -> FeatureReferenceModel | None:
        """Create or get a feature reference entry."""
        return self._get_or_create(FeatureReferenceModel, feature=feature)

    def create_tech_stack(self, technology: str) -> TechStackReferenceModel | None:
        """Create or get a tech stack reference entry."""
        return self._get_or_create(TechStackReferenceModel, technology=technology)

    def create_access_role(
        self, role: str, capabilities: str
    ) -> AccessRoleReferenceModel | None:
        """Create or get an access role reference entry."""
        return self._get_or_create(
            AccessRoleReferenceModel, role=role, capabilities=capabilities
        )

    def create_license(
        self, license_name: str, description: str | None = None
    ) -> LicenseReferenceModel | None:
        """Create or get a license reference entry."""
        return self._get_or_create(
            LicenseReferenceModel, license_name=license_name, description=description
        )

    def create_phase(
        self, phase_name: str, description: str | None = None
    ) -> PhaseReferenceModel | None:
        """Create or get a phase reference entry."""
        return self._get_or_create(
            PhaseReferenceModel, phase_name=phase_name, description=description
        )

    def create_tag(
        self, tag: str, category: str | None = None
    ) -> TagReferenceModel | None:
        """Create or get a tag reference entry."""
        return self._get_or_create(TagReferenceModel, tag=tag, category=category)

    def create_filetype(
        self, extension: str, mime_type: str, description: str | None = None
    ) -> FiletypeReferenceModel | None:
        """Create or get a filetype reference entry."""
        return self._get_or_create(
            FiletypeReferenceModel,
            extension=extension,
            mime_type=mime_type,
            description=description,
        )

    def create_storage(
        self, provider: str, location: str, retention_policy: str | None = None
    ) -> StorageReferenceModel | None:
        """Create or get a storage reference entry."""
        return self._get_or_create(
            StorageReferenceModel,
            provider=provider,
            location=location,
            retention_policy=retention_policy,
        )

    def create_priority(self, priority_name: str) -> PriorityReferenceModel | None:
        """Create or get a priority reference entry."""
        return self._get_or_create(PriorityReferenceModel, priority_name=priority_name)


def get_reference_service(db: Session) -> ReferenceService | None:
    """Assemble ReferenceService with infrastructure adapters."""
    return ReferenceService(db)
