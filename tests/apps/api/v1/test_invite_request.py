"""End-to-end tests for inviting collaborators using real registration and JWT decoding."""

import pytest
import jwt
from uuid import uuid4
from fastapi.testclient import TestClient
from apps.api.v1.main import app
from infra.config.bunddle import settings
from uuid import UUID
client = TestClient(app)


# 🔹 Fixtures
@pytest.fixture
def registered_user():
    """Register a new user to act as project owner."""
    email = f"{uuid4().hex[:8]}@example.com"
    password = "secure123"
    response = client.post("/auth/register", json={
        "name": "Registered Owner",
        "email": email,
        "password": password
    })
    assert response.status_code == 200
    return {"email": email, "password": password}


@pytest.fixture
def registered_collaborator():
    """Register a new user to be invited as collaborator."""
    email = f"{uuid4().hex[:8]}@example.com"
    password = "secure123"
    response = client.post("/auth/register", json={
        "name": "Registered Collaborator",
        "email": email,
        "password": password
    })
    assert response.status_code == 200
    return {"email": email, "password": password}


# 🔹 Helper functions
def login_and_get_token(email: str, password: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def get_user_id_from_token(token: str) -> int:
    decoded = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    return decoded["sub"]


def create_project(headers: dict, owner_id: int) -> str:
    payload = {
        "project_id": str(uuid4()),
        "title": "Test Project",
        "owner_id": owner_id
    }
    response = client.post("/project/create", json=payload, headers=headers)
    assert response.status_code == 200
    return payload["project_id"]


# 🔹 Tests
def test_invite_collaborator_success(registered_user, registered_collaborator):
    """Owner can successfully invite a valid user with a valid role."""
    owner_token = login_and_get_token(registered_user["email"], registered_user["password"])
    owner_id = get_user_id_from_token(owner_token)
    headers = {"Authorization": f"Bearer {owner_token}"}

    collab_token = login_and_get_token(registered_collaborator["email"], registered_collaborator["password"])
    collaborator_id = get_user_id_from_token(collab_token)

    project_id = create_project(headers, owner_id)

    payload = {"user_id": collaborator_id, "role": "viewer"}
    response = client.post(f"/project/{project_id}/invite", json=payload, headers=headers)
    print("[LOG] invite response:", response.status_code, response.text)
    assert response.status_code == 204


def test_invite_collaborator_invalid_role(registered_user, registered_collaborator):
    """Reject invitation if role is invalid."""
    owner_token = login_and_get_token(registered_user["email"], registered_user["password"])
    owner_id = get_user_id_from_token(owner_token)
    headers = {"Authorization": f"Bearer {owner_token}"}

    collab_token = login_and_get_token(registered_collaborator["email"], registered_collaborator["password"])
    collaborator_id = get_user_id_from_token(collab_token)

    project_id = create_project(headers, owner_id)

    for invalid_role in ["admin", "owner", "", None]:
        print(f"[LOG] Testing invalid role: {invalid_role}")
        payload = {"user_id": collaborator_id, "role": invalid_role}
        response = client.post(f"/project/{project_id}/invite", json=payload, headers=headers)
        print("[LOG] status:", response.status_code, response.text)
        assert response.status_code == 422
        assert "role" in response.text.lower()


def test_invite_collaborator_user_not_found(registered_user):
    """Reject invitation if target user does not exist."""
    owner_token = login_and_get_token(registered_user["email"], registered_user["password"])
    owner_id = get_user_id_from_token(owner_token)
    headers = {"Authorization": f"Bearer {owner_token}"}

    project_id = create_project(headers, owner_id)

    payload = {"user_id": 999999, "role": "editor"}
    response = client.post(f"/project/{project_id}/invite", json=payload, headers=headers)
    print("[LOG] status:", response.status_code, response.text)
    assert response.status_code == 404
    assert "not found" in response.text.lower()


def test_invite_collaborator_forbidden(registered_user, registered_collaborator):
    """Reject invitation if requester is not the project owner."""
    owner_token = login_and_get_token(registered_user["email"], registered_user["password"])
    owner_id = get_user_id_from_token(owner_token)
    headers = {"Authorization": f"Bearer {owner_token}"}
    project_id = create_project(headers, owner_id)

    collab_token = login_and_get_token(registered_collaborator["email"], registered_collaborator["password"])
    invite_headers = {"Authorization": f"Bearer {collab_token}"}

    payload = {"user_id": owner_id, "role": "editor"}
    response = client.post(f"/project/{project_id}/invite", json=payload, headers=invite_headers)
    print("[LOG] status:", response.status_code, response.text)
    assert response.status_code == 403
    error_text = response.text.lower()
    assert "permission" in error_text or "not allowed" in error_text or "not the owner" in error_text

def test_list_collaborators_success(registered_user, registered_collaborator):
    """Owner can list collaborators after inviting them."""
    # 🔹 Login como owner
    owner_token = login_and_get_token(registered_user["email"], registered_user["password"])
    owner_id = get_user_id_from_token(owner_token)
    headers = {"Authorization": f"Bearer {owner_token}"}

    # 🔹 Login como colaborador
    collab_token = login_and_get_token(registered_collaborator["email"], registered_collaborator["password"])
    collaborator_id = get_user_id_from_token(collab_token)

    # 🔹 Crear proyecto
    project_id = create_project(headers, owner_id)

    # 🔹 Invitar colaborador
    invite_payload = {"user_id": collaborator_id, "role": "viewer"}
    invite_response = client.post(f"/project/{project_id}/invite", json=invite_payload, headers=headers)
    print("[LOG] invite response:", invite_response.status_code, invite_response.text)
    assert invite_response.status_code == 204

    # 🔹 Listar colaboradores
    list_response = client.get(f"/project/{project_id}/collaborators", headers=headers)
    print("[LOG] list response:", list_response.status_code, list_response.json())
    assert list_response.status_code == 200
    collaborators = list_response.json()
    assert isinstance(collaborators, list)
    assert any(c["user_id"] == collaborator_id for c in collaborators)


# 🔧 Helpers

def login_and_get_token(email: str, password: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": password})
    print(f"[LOG] login {email}:", response.status_code, response.text)
    assert response.status_code == 200
    return response.json()["access_token"]

def get_user_id_from_token(token: str) -> int:
    payload = jwt.decode(token, settings.auth.jwt_secret, algorithms=["HS256"])
    return int(payload["sub"])

def create_project(headers: dict, owner_id: int) -> UUID:
    project_payload = {
        "title": "E2E Project",
        "description": "Created via TestClient",
        "endpoints": {"api": "https://example.com"},
        "settings": {"theme": "dark"},
        "image_url": "https://cdn.example.com/image.png",
        "phase_id": 1,
        "license_id": 1,
        "priority_id": 1
    }
    response = client.post("/projects", json=project_payload, headers=headers)
    print("[LOG] project creation:", response.status_code, response.text)
    assert response.status_code == 201
    return UUID(response.json()["project_id"])
