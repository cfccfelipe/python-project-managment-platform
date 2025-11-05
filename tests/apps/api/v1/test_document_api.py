"""End-to-end tests for Document API."""

import json
import pytest
from uuid import UUID
from fastapi.testclient import TestClient
from apps.api.v1.main import app

client = TestClient(app)


@pytest.fixture
def document_payload(seed_reference_ids):
    return {
        "filename": "e2e-test.pdf",
        "description": "E2E Document",
        "phase_id": seed_reference_ids["phase_id"],
        "priority_id": seed_reference_ids["priority_id"],
        "filetype_id": seed_reference_ids["filetype_id"],
        "storage_id": seed_reference_ids["storage_id"],
        "custom_properties": json.dumps({"source": "e2e"}),
    }


@pytest.fixture
def sample_project(auth_header, project_payload):
    """Create a project via API using the authenticated user."""
    response = client.post(
        "/projects",
        headers=auth_header,
        json=project_payload,
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture

def uploaded_document(auth_header, sample_project, document_payload):
    response = client.post(
        f"/project/{sample_project['project_id']}/documents",
        headers=auth_header,
        files={"file": ("e2e-test.pdf", b"dummy content", "application/pdf")},
        data=document_payload,
    )
    assert response.status_code == 201
    return response.json()



def test_upload_document(auth_header, sample_project, document_payload):
    response = client.post(
        f"/project/{sample_project['project_id']}/documents",
        headers=auth_header,
        files={"file": ("e2e-test.pdf", b"dummy content", "application/pdf")},
        data=document_payload,
    )
    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == document_payload["filename"]
    assert body["description"] == document_payload["description"]
    assert isinstance(body["document_id"], int)
    assert body["custom_properties"]["source"] == "e2e"


def test_list_documents(auth_header, sample_project):
    response = client.get(
        f"/project/{sample_project['project_id']}/documents",
        headers=auth_header,
    )
    assert response.status_code == 200
    body = response.json()
    assert "documents" in body
    assert isinstance(body["documents"], list)


def test_download_document(auth_header, uploaded_document):
    response = client.get(
        f"/document/{uploaded_document['document_id']}",
        headers=auth_header,
    )
    assert response.status_code == 200
    assert response.content.startswith(b"dummy content")


def test_update_document(auth_header, uploaded_document):
    # FastAPI espera todos los campos como texto plano en multipart/form-data
    update_data = {
        "filename": uploaded_document["filename"],
        "description": "Updated E2E Title",
        "phase_id": str(uploaded_document["phase_id"]),
        "priority_id": str(uploaded_document["priority_id"]),
    }

    # Simulación de archivo actualizado
    updated_file = ("e2e-test.pdf", b"updated content", "application/pdf")

    response = client.put(
        f"/document/{uploaded_document['document_id']}",
        headers=auth_header,
        files={"file": updated_file},
        data=update_data,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["description"] == update_data["description"]
    assert body["filename"] == update_data["filename"]
    assert body["phase_id"] == int(update_data["phase_id"])
    assert body["priority_id"] == int(update_data["priority_id"])


def test_delete_document(auth_header, uploaded_document):
    response = client.delete(
        f"/document/{uploaded_document['document_id']}",
        headers=auth_header,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["deleted_at"] is not None
