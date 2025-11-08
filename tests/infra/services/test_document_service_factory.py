import pytest
from io import BytesIO
from core.domain.document_domain import Document
from infra.services.document_service import get_document_service
from infra.db.pg_database import session_factory
from sqlalchemy.orm import Session
from typing import Generator


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Creates a rollback-safe SQLAlchemy session per test."""
    session = session_factory()
    yield session
    session.rollback()
    session.close()


def test_document_service_smoke(
    db,
    sample_user,
    sample_project,
    seed_reference_ids,
):
    service = get_document_service(db)

    # Verifica que todos los casos de uso estén presentes y tengan .execute()
    for use_case_name in ["upload", "download", "list", "update", "delete"]:
        use_case = getattr(service, use_case_name)
        assert hasattr(use_case, "execute")
        assert callable(use_case.execute)

    # Construir Document para upload
    doc = Document(
        project_id=sample_project.project_id,
        filename="smoke-test.pdf",
        filetype_id=seed_reference_ids["filetype_id"],
        storage_id=seed_reference_ids["storage_id"],
        uploaded_by=sample_user.user_id,
        description="Smoke Test",
        phase_id=seed_reference_ids["phase_id"],
        priority_id=seed_reference_ids["priority_id"],
    )

    file_obj = BytesIO(b"dummy content")

    # ✅ Upload
    persisted = service.upload.execute(doc, file_obj, sample_user.user_id)
    assert isinstance(persisted, Document)
    assert persisted.image_url is not None
    assert doc.filename in persisted.image_url
    assert persisted.document_id is not None

    # ✅ List
    result = service.list.execute(sample_project.project_id, sample_user.user_id)
    assert isinstance(result, list)
    assert any(d.document_id == persisted.document_id for d in result)

    # ✅ Update (requiere file_bytes como BytesIO)
    updated_file = BytesIO(b"dummy content")
    updated = service.update.execute(
        persisted.document_id,
        {"description": "Updated Title"},
        updated_file,
        sample_user.user_id,
    )
    assert updated.description == "Updated Title"

    # ✅ Download
    file_bytes = service.download.execute(
        document_id=persisted.document_id,
        user_id=sample_user.user_id,
    )
    raw_bytes = file_bytes.read() if hasattr(file_bytes, "read") else file_bytes
    assert isinstance(raw_bytes, bytes)
    assert b"dummy" in raw_bytes

    # ✅ Delete
    deleted = service.delete.execute(
        document_id=persisted.document_id,
        editor_id=sample_user.user_id,
    )
    assert deleted.document_id == persisted.document_id
    assert deleted.deleted_at is not None
