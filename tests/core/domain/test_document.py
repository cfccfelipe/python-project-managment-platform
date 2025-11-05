from datetime import datetime, UTC
from uuid import uuid4

import pytest
from core.domain.document_domain import Document


def test_document_creation_minimal():
    doc = Document(
        project_id=uuid4(),
        filename="report.pdf",
        filetype_id=1,
        storage_id=2,
        uploaded_by=101,
    )
    assert doc.filename == "report.pdf"
    assert doc.uploaded_by == 101
    assert doc.uploaded_at <= datetime.now(UTC)
    assert doc.deleted_at is None
    assert doc.custom_properties == {}
    assert not doc.is_deleted()


def test_document_creation_full():
    doc = Document(
        project_id=uuid4(),
        filename="design.docx",
        filetype_id=2,
        storage_id=3,
        uploaded_by=202,
        image_url="https://example.com/image.png",
        version=1.2,
        priority_id=5,
        phase_id=7,
        description="Architecture diagram",
        checksum="abc123",
        custom_properties={"confidential": True},
        uploaded_at=datetime(2023, 1, 1),
        updated_at=datetime(2023, 1, 2),
        updated_by=999,
        deleted_at=datetime(2023, 1, 3),
    )
    assert doc.filename == "design.docx"
    assert doc.version == 1.2
    assert doc.custom_properties["confidential"] is True
    assert doc.is_deleted()


def test_invalid_filename_empty():
    with pytest.raises(ValueError):
        Document(
            project_id=uuid4(),
            filename="   ",
            filetype_id=1,
            storage_id=2,
            uploaded_by=101,
        )


def test_update_metadata():
    doc = Document(
        project_id=uuid4(),
        filename="initial.pdf",
        filetype_id=1,
        storage_id=2,
        uploaded_by=101,
    )
    doc.update_metadata(
        filename="updated.pdf",
        description="Updated file",
        phase_id=3,
        priority_id=4,
        editor_id=888,
    )
    assert doc.filename == "updated.pdf"
    assert doc.description == "Updated file"
    assert doc.phase_id == 3
    assert doc.priority_id == 4
    assert doc.updated_by == 888
    assert doc.updated_at <= datetime.now(UTC)


def test_soft_delete():
    doc = Document(
        project_id=uuid4(),
        filename="to-delete.pdf",
        filetype_id=1,
        storage_id=2,
        uploaded_by=101,
    )
    doc.soft_delete(editor_id=777)
    assert doc.is_deleted()
    assert doc.updated_by == 777
    assert doc.deleted_at <= datetime.now(UTC)

def test_to_dict_serialization():
    doc = Document(
        project_id=uuid4(),
        filename="serialize.pdf",
        filetype_id=1,
        storage_id=2,
        uploaded_by=101,
        description="Test file",
        checksum="xyz789",
    )
    result = doc.to_dict()
    assert result["filename"] == "serialize.pdf"
    assert result["filetype_id"] == 1
    assert result["storage_id"] == 2
    assert result["uploaded_by"] == 101
    assert result["description"] == "Test file"
    assert result["checksum"] == "xyz789"
    assert result["deleted_at"] is None
