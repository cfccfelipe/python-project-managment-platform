"""Define relationships between database schema models."""

from sqlalchemy.orm import relationship

from infra.db.models.projects import (
    ProjectFeatureModel,
    ProjectModel,
    ProjectTagModel,
    ProjectTechStackModel,
)
from infra.db.models.users import SessionModel, UserModel

# User → Session relationship
UserModel.sessions = relationship(
    "SessionModel",
    back_populates="user",
    lazy="joined",
)
SessionModel.user = relationship(
    "UserModel",
    back_populates="sessions",
    lazy="joined",
)

# Project → Feature/Tech/Tag relationships
ProjectModel.features = relationship(
    "ProjectFeatureModel",
    back_populates="project",
    cascade="all, delete-orphan",
    passive_deletes=True,
    lazy="joined",
)
ProjectModel.tech_stack = relationship(
    "ProjectTechStackModel",
    back_populates="project",
    cascade="all, delete-orphan",
    passive_deletes=True,
    lazy="joined",
)
ProjectModel.tags = relationship(
    "ProjectTagModel",
    back_populates="project",
    cascade="all, delete-orphan",
    passive_deletes=True,
    lazy="joined",
)

ProjectFeatureModel.project = relationship(
    "ProjectModel",
    back_populates="features",
    lazy="joined",
)
ProjectTechStackModel.project = relationship(
    "ProjectModel",
    back_populates="tech_stack",
    lazy="joined",
)
ProjectTagModel.project = relationship(
    "ProjectModel",
    back_populates="tags",
    lazy="joined",
)

# Optional: hydrate reference metadata (viewonly)
ProjectModel.phase = relationship(
    "PhaseReferenceModel",
    lazy="joined",
    viewonly=True,
    primaryjoin="ProjectModel.phase_id == PhaseReferenceModel.phase_id",
)
ProjectModel.license = relationship(
    "LicenseReferenceModel",
    lazy="joined",
    viewonly=True,
    primaryjoin="ProjectModel.license_id == LicenseReferenceModel.license_id",
)
ProjectModel.priority = relationship(
    "PriorityReferenceModel",
    lazy="joined",
    viewonly=True,
    primaryjoin="ProjectModel.priority_id == PriorityReferenceModel.priority_id",
)
