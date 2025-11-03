from fastapi.testclient import TestClient
from apps.api.v1.main import app
from uuid import uuid4

client = TestClient(app)

# ✅ Email dinámico compartido
email = f"{uuid4().hex[:8]}@example.com"
password = "secure123"

def test_register_user_duplicate_email():
    # Primer registro
    response1 = client.post("/auth/register", json={
        "name": "From API",
        "email": email,
        "password": password
    })
    assert response1.status_code == 200
    assert response1.json()["email"] == email

    # Segundo registro con el mismo email
    response2 = client.post("/auth/register", json={
        "name": "Test Again",
        "email": email,
        "password": "secure456"
    })
    assert response2.status_code == 400
    assert response2.json() == {
        "detail": "Email already exists",
        "code": "EMAIL_ALREADY_REGISTERED"
    }

def test_login_user():
    response = client.post("/auth/login", json={
        "email": email,
        "password": password
    })

    print(response.json())

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["access_token"].count(".") == 2  # JWT format

def test_logout_user():
    # Login para obtener token
    login = client.post("/auth/login", json={
        "email": email,
        "password": password
    })
    assert login.status_code == 200
    token = login.json()["access_token"]

    # Logout usando el token
    response = client.post("/auth/logout", json={"token": token})
    assert response.status_code == 200
    assert response.json()["detail"].startswith("Logged out")
