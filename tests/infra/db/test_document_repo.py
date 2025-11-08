import pytest
from uuid import uuid4
from datetime import datetime
from zoneinfo import ZoneInfo

from core.domain.document_domain import Document
from infra.db.ports.document_repo import SqlAlchemyDocumentPort
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory

UTC = ZoneInfo("UTC")


def make_document(project_id, uploaded_by, filetype_id, storage_id, **overrides) -> Document:
    return Document(
        project_id=project_id,
        filename=overrides.get("filename", "test.pdf"),
        filetype_id=filetype_id,
        storage_id=storage_id,
        uploaded_by=uploaded_by,
        image_url=overrides.get("image_url"),
        version=overrides.get("version", 0.1),
        priority_id=overrides.get("priority_id"),
        phase_id=overrides.get("phase_id"),
        description=overrides.get("description"),
        checksum=overrides.get("checksum"),
        custom_properties=overrides.get("custom_properties"),
        uploaded_at=datetime.now(UTC),
        updated_at=None,
        updated_by=None,
        deleted_at=None,
    )


def test_save_and_get_by_id(sample_user, sample_project, seed_reference_ids):
    doc = make_document(
        project_id=sample_project.project_id,
        uploaded_by=sample_user.user_id,
        **seed_reference_ids,
        filename="integration.pdf",
        description="Integration test",
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        repo.save(doc)
        uow.commit()
        assert doc.document_id is not None

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        result = repo.get_by_id(doc.document_id)

    assert result is not None
    assert result.filename == "integration.pdf"
    assert result.description == "Integration test"


def test_update_document(sample_user, sample_project, seed_reference_ids):
    doc = make_document(
        project_id=sample_project.project_id,
        uploaded_by=sample_user.user_id,
        **seed_reference_ids,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        repo.save(doc)
        uow.commit()
        assert doc.document_id is not None

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        saved = repo.get_by_id(doc.document_id)
        assert saved is not None

    updated = Document(
        document_id=saved.document_id,
        project_id=saved.project_id,
        filename="updated.pdf",
        filetype_id=saved.filetype_id,
        storage_id=saved.storage_id,
        uploaded_by=saved.uploaded_by,
        uploaded_at=saved.uploaded_at,
        image_url=saved.image_url,
        version=saved.version,
        priority_id=saved.priority_id,
        phase_id=saved.phase_id,
        description="Updated",
        checksum=saved.checksum,
        custom_properties=saved.custom_properties,
        updated_at=datetime.now(UTC),
        updated_by=sample_user.user_id,
        deleted_at=None,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        repo.update(updated)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        result = repo.get_by_id(saved.document_id)

    assert result is not None
    assert result.filename == "updated.pdf"
    assert result.description == "Updated"
    assert result.updated_by == sample_user.user_id


def test_soft_delete_document(sample_user, sample_project, seed_reference_ids):
    doc = make_document(
        project_id=sample_project.project_id,
        uploaded_by=sample_user.user_id,
        **seed_reference_ids,
    )

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        repo.save(doc)
        uow.commit()
        assert doc.document_id is not None

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        repo.delete(document_id=doc.document_id, editor_id=sample_user.user_id)
        uow.commit()

    with SqlAlchemyUnitOfWork(session_factory) as uow:
        repo = SqlAlchemyDocumentPort(uow.session)
        result = repo.get_by_id(doc.document_id)

    assert result is not None
    assert result.deleted_at is not None
    assert result.updated_by == sample_user.user_id
