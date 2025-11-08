import pytest
from uuid import UUID
from fastapi.testclient import TestClient
from apps.api.v1.main import app  # Adjust if your FastAPI app is mounted elsewhere

client = TestClient(app)

def test_create_project(auth_header, project_payload):
    response = client.post("/projects", json=project_payload, headers=auth_header)
    assert response.status_code == 201

    body = response.json()
    assert body["title"] == "E2E Project"
    assert UUID(body["project_id"])  # Valida que sea un UUID válido


def test_list_projects(auth_header):
    response = client.get("/projects", headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert "projects" in body
    assert isinstance(body["projects"], list)


def test_get_project_info(auth_header, project_payload):
    create = client.post("/projects", json=project_payload, headers=auth_header)
    project_id = create.json()["project_id"]

    response = client.get(f"/project/{project_id}/info", headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert body["project_id"] == project_id
    assert body["title"] == "E2E Project"


def test_update_project_info(auth_header, project_payload):
    create = client.post("/projects", json=project_payload, headers=auth_header)
    project_id = create.json()["project_id"]

    update = {"title": "Updated Title"}
    response = client.put(f"/project/{project_id}/info", json=update, headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Updated Title"


def test_delete_project(auth_header, project_payload):
    create = client.post("/projects", json=project_payload, headers=auth_header)
    project_id = create.json()["project_id"]

    response = client.delete(f"/project/{project_id}", headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert body["deleted_at"] is not None
