"""Factory for assembling the DocumentService with infrastructure dependencies."""

from sqlalchemy.orm import Session

from core.services.document.factory import DocumentUseCaseFactory
from infra.auth.role_checker import SqlAlchemyRoleChecker
from infra.config.bunddle import settings
from infra.db.ports.document_repo import SqlAlchemyDocumentPort
from infra.storage.storage_factory import get_storage_adapter


def get_document_service(
    db: Session, storage_env: str = settings.storage.storage_env
) -> DocumentUseCaseFactory:
    """Assemble DocumentService with configured infrastructure components.

    Args:
        db (Session): SQLAlchemy session.
        storage_env (str): Selected storage adapter environment (local, s3).

    Returns:
        DocumentUseCaseFactory: Fully wired document case factory with access control.

    """
    document_repo = SqlAlchemyDocumentPort(db)
    storage_adapter = get_storage_adapter(env=storage_env)
    role_checker = SqlAlchemyRoleChecker(db)

    return DocumentUseCaseFactory(
        repo=document_repo,
        storage=storage_adapter,
        roles=role_checker,
    )
