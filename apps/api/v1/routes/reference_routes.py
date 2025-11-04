"""Reference endpoints for listing and creating reference data.

This module defines GET and POST routes for managing reference used across the platform,
including phases, tech stack, tags, filetypes, storage options, and access roles.
All endpoints are typed for static and use a shared ReferenceService for business logic.
"""

from collections.abc import Generator
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from apps.api.v1.schemas.reference import (
    AccessRoleCreateDTO,
    AccessRoleResponseDTO,
    FeatureCreateDTO,
    FeatureResponseDTO,
    FiletypeCreateDTO,
    FiletypeResponseDTO,
    LicenseCreateDTO,
    LicenseResponseDTO,
    PhaseCreateDTO,
    PhaseResponseDTO,
    PriorityCreateDTO,
    PriorityResponseDTO,
    StorageCreateDTO,
    StorageResponseDTO,
    TagCreateDTO,
    TagResponseDTO,
    TechStackCreateDTO,
    TechStackResponseDTO,
)
from infra.db.pg_database import session_factory
from infra.services.reference_service import ReferenceService, get_reference_service

router = APIRouter(prefix="/reference", tags=["Reference"])


def get_db() -> Generator[Session, None, None]:
    """Yield a SQLAlchemy session and ensure it's closed after use."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def get_reference(db: Annotated[Session, Depends(get_db)]) -> ReferenceService | None:
    """Provide a ReferenceService instance using the current database session."""
    return get_reference_service(db)


# -------- GET endpoints --------


@router.get("/phases", response_model=list[PhaseResponseDTO])
def list_phases(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[PhaseResponseDTO]:
    """Return all available project phases for classification and planning."""
    return [PhaseResponseDTO.model_validate(p) for p in service.list_phases()]


@router.get("/licenses", response_model=list[LicenseResponseDTO])
def list_licenses(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[LicenseResponseDTO]:
    """Return all available license types for project compliance and attribution."""
    return [LicenseResponseDTO.model_validate(load) for load in service.list_licenses()]


@router.get("/priorities", response_model=list[PriorityResponseDTO])
def list_priorities(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[PriorityResponseDTO]:
    """Return all available priority levels for project triage and urgency."""
    return [PriorityResponseDTO.model_validate(p) for p in service.list_priorities()]


@router.get("/features", response_model=list[FeatureResponseDTO])
def list_features(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[FeatureResponseDTO]:
    """Return all available feature tags for project capability tracking."""
    return [FeatureResponseDTO.model_validate(f) for f in service.list_features()]


@router.get("/techstack", response_model=list[TechStackResponseDTO])
def list_tech_stack(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[TechStackResponseDTO]:
    """Return all available technologies used across projects."""
    return [TechStackResponseDTO.model_validate(t) for t in service.list_tech_stack()]


@router.get("/tags", response_model=list[TagResponseDTO])
def list_tags(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[TagResponseDTO]:
    """Return all available tags for project categorization and filtering."""
    return [TagResponseDTO.model_validate(t) for t in service.list_tags()]


@router.get("/filetypes", response_model=list[FiletypeResponseDTO])
def list_filetypes(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[FiletypeResponseDTO]:
    """Return all supported file types for project assets and uploads."""
    return [FiletypeResponseDTO.model_validate(f) for f in service.list_filetypes()]


@router.get("/storageoptions", response_model=list[StorageResponseDTO])
def list_storage_options(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[StorageResponseDTO]:
    """Return all available storage providers and retention configurations."""
    return [
        StorageResponseDTO.model_validate(s) for s in service.list_storage_options()
    ]


@router.get("/accessroles", response_model=list[AccessRoleResponseDTO])
def list_access_roles(
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> list[AccessRoleResponseDTO]:
    """Return all defined access roles and their associated capabilities."""
    return [
        AccessRoleResponseDTO.model_validate(r) for r in service.list_access_roles()
    ]


# -------- POST endpoints --------


@router.post(
    "/features", response_model=FeatureResponseDTO, status_code=status.HTTP_201_CREATED
)
def create_feature(
    payload: FeatureCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> FeatureResponseDTO:
    """Create or retrieve a feature tag for project capability tracking."""
    obj = service.create_feature(feature=payload.feature)
    db.commit()
    return FeatureResponseDTO.model_validate(obj)


@router.post(
    "/techstack",
    response_model=TechStackResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
def create_tech_stack(
    payload: TechStackCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> TechStackResponseDTO:
    """Create or retrieve a technology entry in the tech stack."""
    obj = service.create_tech_stack(technology=payload.technology)
    db.commit()
    return TechStackResponseDTO.model_validate(obj)


@router.post(
    "/accessroles",
    response_model=AccessRoleResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
def create_access_role(
    payload: AccessRoleCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> AccessRoleResponseDTO:
    """Create or retrieve an access role and its capabilities."""
    obj = service.create_access_role(
        role=payload.role, capabilities=payload.capabilities
    )
    db.commit()
    return AccessRoleResponseDTO.model_validate(obj)


@router.post(
    "/licenses", response_model=LicenseResponseDTO, status_code=status.HTTP_201_CREATED
)
def create_license(
    payload: LicenseCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> LicenseResponseDTO:
    """Create or retrieve a license type for project compliance."""
    obj = service.create_license(
        license_name=payload.license_name, description=payload.description
    )
    db.commit()
    return LicenseResponseDTO.model_validate(obj)


@router.post(
    "/phases", response_model=PhaseResponseDTO, status_code=status.HTTP_201_CREATED
)
def create_phase(
    payload: PhaseCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> PhaseResponseDTO:
    """Create or retrieve a project phase for lifecycle classification."""
    obj = service.create_phase(
        phase_name=payload.phase_name, description=payload.description
    )
    db.commit()
    return PhaseResponseDTO.model_validate(obj)


@router.post(
    "/tags", response_model=TagResponseDTO, status_code=status.HTTP_201_CREATED
)
def create_tag(
    payload: TagCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> TagResponseDTO:
    """Create or retrieve a tag for project categorization."""
    obj = service.create_tag(tag=payload.tag, category=payload.category)
    db.commit()
    return TagResponseDTO.model_validate(obj)


@router.post(
    "/filetypes",
    response_model=FiletypeResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
def create_filetype(
    payload: FiletypeCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> FiletypeResponseDTO:
    """Create or retrieve a filetype entry for asset validation."""
    obj = service.create_filetype(
        extension=payload.extension,
        mime_type=payload.mime_type,
        description=payload.description,
    )
    db.commit()
    return FiletypeResponseDTO.model_validate(obj)


@router.post(
    "/storageoptions",
    response_model=StorageResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
def create_storage(
    payload: StorageCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> StorageResponseDTO:
    """Create or retrieve a storage provider configuration."""
    obj = service.create_storage(
        provider=payload.provider,
        location=payload.location,
        retention_policy=payload.retention_policy,
    )
    db.commit()
    return StorageResponseDTO.model_validate(obj)


@router.post(
    "/priorities",
    response_model=PriorityResponseDTO,
    status_code=status.HTTP_201_CREATED,
)
def create_priority(
    payload: PriorityCreateDTO,
    db: Annotated[Session, Depends(get_db)],
    service: Annotated[ReferenceService, Depends(get_reference)],
) -> PriorityResponseDTO:
    """Create or retrieve a priority level for project triage."""
    obj = service.create_priority(priority_name=payload.priority_name)
    db.commit()
    return PriorityResponseDTO.model_validate(obj)
