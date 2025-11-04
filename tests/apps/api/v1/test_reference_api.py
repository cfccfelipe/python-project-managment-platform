import pytest
from fastapi.testclient import TestClient
from apps.api.v1.main import app  # Ajusta si usas un router separado

client = TestClient(app)

@pytest.mark.parametrize("endpoint", [
    "phases",
    "licenses",
    "priorities",
    "features",
    "techstack",
    "tags",
    "filetypes",
    "storageoptions",
    "accessroles",
])
def test_reference_get_list(endpoint):
    response = client.get(f"/reference/{endpoint}")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_phase():
    payload = {"phase_name": "Prototype", "description": "Initial phase"}
    response = client.post(f"/reference/phases", json=payload)
    assert response.status_code == 201
    assert response.json()["phase_name"] == "Prototype"


def test_create_license():
    payload = {"license_name": "MIT", "description": "Permissive license"}
    response = client.post(f"/reference/licenses", json=payload)
    assert response.status_code == 201
    assert response.json()["license_name"] == "MIT"


def test_create_priority():
    payload = {"priority_name": "High"}
    response = client.post(f"/reference/priorities", json=payload)
    assert response.status_code == 201
    assert response.json()["priority_name"] == "High"


def test_create_feature():
    payload = {"feature": "Analytics"}
    response = client.post(f"/reference/features", json=payload)
    assert response.status_code == 201
    assert response.json()["feature"] == "Analytics"


def test_create_tech_stack():
    payload = {"technology": "FastAPI"}
    response = client.post(f"/reference/techstack", json=payload)
    assert response.status_code == 201
    assert response.json()["technology"] == "FastAPI"


def test_create_tag():
    payload = {"tag": "AI", "category": "Domain"}
    response = client.post(f"/reference/tags", json=payload)
    assert response.status_code == 201
    assert response.json()["tag"] == "AI"


def test_create_filetype():
    payload = {
        "extension": "csv",
        "mime_type": "text/csv",
        "description": "Comma-separated values"
    }
    response = client.post(f"/reference/filetypes", json=payload)
    assert response.status_code == 201
    assert response.json()["extension"] == "csv"


def test_create_storage():
    payload = {
        "provider": "AWS S3",
        "location": "us-east-1",
        "retention_policy": "30 days"
    }
    response = client.post(f"/reference/storageoptions", json=payload)
    assert response.status_code == 201
    assert response.json()["provider"] == "AWS S3"


def test_create_access_role():
    payload = {
        "role": "Editor",
        "capabilities": "Can edit and comment"
    }
    response = client.post(f"/reference/accessroles", json=payload)
    assert response.status_code == 201
    assert response.json()["role"] == "Editor"
