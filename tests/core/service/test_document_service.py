from uuid import uuid4
from io import BytesIO
import pytest

from core.domain.document_domain import Document
from core.services.document.factory import DocumentUseCaseFactory
from core.ports.role_checker import RoleChecker


@pytest.fixture
def factory(mocker):
    repo = mocker.Mock()
    storage = mocker.Mock()
    roles = mocker.Mock(spec=RoleChecker)
    return DocumentUseCaseFactory(repo=repo, storage=storage, roles=roles)


def test_upload_document(factory):
    doc = Document(
        project_id=uuid4(),
        filename="upload.pdf",
        filetype_id=1,
        storage_id=2,
        uploaded_by=101,
    )
    file_bytes = b"dummy"
    user_id = 101

    factory.storage.upload.return_value = "https://s3.com/upload.pdf"
    factory.repo.save.return_value = doc

    result = factory.upload.execute(doc, file_bytes, user_id)

    assert isinstance(result, Document)
    assert result.image_url == "https://s3.com/upload.pdf"
    factory.roles.assert_can_edit.assert_called_once_with(user_id, doc.project_id)
    factory.repo.save.assert_called_once_with(doc)


def test_list_documents(factory):
    project_id = uuid4()
    user_id = 42
    factory.repo.list_by_project.return_value = ["doc1", "doc2"]

    result = factory.list.execute(project_id, user_id)

    assert result == ["doc1", "doc2"]
    factory.roles.assert_can_view.assert_called_once_with(user_id, project_id)
    factory.repo.list_by_project.assert_called_once_with(project_id)


def test_download_document(factory, mocker):
    doc = mocker.Mock(spec=Document)
    doc.is_deleted.return_value = False
    doc.project_id = uuid4()
    doc.filename = "download.pdf"

    factory.repo.get_by_id.return_value = doc
    factory.storage.download.return_value = b"file-bytes"

    user_id = 99
    result = factory.download.execute(document_id=1, user_id=user_id)

    assert result == b"file-bytes"
    factory.roles.assert_can_view.assert_called_once_with(user_id, doc.project_id)
    factory.storage.download.assert_called_once_with(doc.project_id, doc.filename)

def test_update_document(factory, mocker):
    doc = mocker.Mock(spec=Document)
    doc.is_deleted.return_value = False
    doc.project_id = uuid4()
    doc.filename = "old.pdf"

    factory.repo.get_by_id.return_value = doc
    factory.repo.update.return_value = doc  # ✅ clave para que el assert funcione

    updates = {
        "filename": "updated.pdf",
        "description": "Updated",
        "phase_id": 2,
        "priority_id": 3,
    }

    editor_id = 42
    dummy_file = BytesIO(b"updated content")

    result = factory.update.execute(
        document_id=1,
        updates=updates,
        file_bytes=dummy_file,
        editor_id=editor_id,
    )

    factory.roles.assert_can_edit.assert_called_once_with(editor_id, doc.project_id)
    doc.update_metadata.assert_called_once_with(
        filename="updated.pdf",
        description="Updated",
        phase_id=2,
        priority_id=3,
        editor_id=editor_id,
    )
    factory.repo.update.assert_called_once_with(doc)
    assert result == doc  # ✅ ahora sí son el mismo objeto

def test_delete_document(factory, mocker):
    doc = mocker.Mock(spec=Document)
    doc.is_deleted.return_value = False
    doc.project_id = uuid4()
    doc.filename = "delete.pdf"

    factory.repo.get_by_id.return_value = doc

    editor_id = 77
    result = factory.delete.execute(document_id=1, editor_id=editor_id)

    factory.roles.assert_can_edit.assert_called_once_with(editor_id, doc.project_id)
    factory.storage.delete.assert_called_once_with(doc.project_id, doc.filename)
    doc.soft_delete.assert_called_once_with(editor_id)
    factory.repo.update.assert_called_once_with(doc)
    assert result == doc
