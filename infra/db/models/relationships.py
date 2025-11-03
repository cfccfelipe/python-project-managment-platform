"""Define relationships between database schema models."""

from sqlalchemy.orm import relationship

from infra.db.models.users import SessionModel, UserModel

# User -> Session relationship
UserModel.sessions = relationship("SessionModel", back_populates="user")
SessionModel.user = relationship("UserModel", back_populates="sessions")
