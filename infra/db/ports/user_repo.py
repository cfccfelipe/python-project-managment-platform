"""SQLAlchemy implementation of the UserRepository port."""

from typing import cast

from sqlalchemy import func
from sqlalchemy.orm import Session

from core.domain.user_domain import User
from core.ports.user_repo import UserRepository
from infra.db.models.users import UserModel


class SqlAlchemyUserPort(UserRepository):
    """SQLAlchemy-based implementation of the UserRepository port for PostgreSQL.

    This repository provides persistence logic for the User domain entity,
    operating within the 'users' schema and supporting full lifecycle operations:
    create, read, update, delete, and list.

    All operations are scoped to a SQLAlchemy session, which is managed externally
    via a Unit of Work or test fixture.

    Attributes:
        session (Session): Active SQLAlchemy session scoped to a transaction.

    """

    def __init__(self, session: Session) -> None:
        """Initialize the repository with a SQLAlchemy session.

        Args:
            session (Session): SQLAlchemy session for executing queries.

        """
        self.session = session

    def add(self, user: User) -> User:
        """Persist a new user to the database.

        Args:
            user (User): Domain user entity to persist.

        """
        model = UserModel(
            user_id=user.user_id,
            name=user.name,
            email=user.email,
            password_hash=user.password_hash,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )
        self.session.add(model)
        return user

    def get_by_email(self, email: str) -> User | None:
        """Retrieve a user by their unique email address.

        Args:
            email (str): Email address to search.

        Returns:
            User | None: Matching user or None if not found.

        """
        model = self.session.query(UserModel).filter_by(email=email).first()
        return self._to_domain(model) if model else None

    def get_by_id(self, user_id: int) -> User | None:
        """Retrieve a user by their internal user ID.

        Args:
            user_id (int): Unique user identifier.

        Returns:
            User | None: Matching user or None if not found.

        """
        model = self.session.get(UserModel, user_id)
        return self._to_domain(model) if model else None

    def update(self, user: User) -> User:
        """Update an existing user record.

        Args:
            user (User): Updated domain user entity.

        """
        model = self.session.get(UserModel, user.user_id)
        if model:
            model.name = user.name
            model.email = user.email
            model.password_hash = user.password_hash
            model.updated_at = user.updated_at
        return user

    def list_all(self) -> list[User]:
        """List all users in the system.

        Returns:
            list[User]: All persisted user entities.

        """
        models = self.session.query(UserModel).all()
        return [self._to_domain(m) for m in models]

    def get_max_user_id(self) -> int | None:
        """Get the maximum user ID currently in use."""
        return cast(
            int | None, self.session.query(func.max(UserModel.user_id)).scalar()
        )

    def delete(self, user_id: int) -> None:
        """Delete a user by ID.

        Args:
            user_id (int): Unique user identifier to delete.

        """
        self.session.query(UserModel).filter_by(user_id=user_id).delete()

    def _to_domain(self, model: UserModel) -> User:
        """Convert ORM model to domain entity.

        Args:
            model (UserModel): SQLAlchemy model instance.

        Returns:
            User: Domain user entity.

        """
        return User(
            user_id=model.user_id,
            name=model.name,
            email=model.email,
            password_hash=model.password_hash,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
