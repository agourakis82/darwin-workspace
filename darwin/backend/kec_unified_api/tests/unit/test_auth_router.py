from fastapi import FastAPI, status
from fastapi.testclient import TestClient

from app.routers.auth import router as auth_router


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(auth_router, prefix="/api/v1")
    return TestClient(app)


def test_login_succeeds_with_valid_credentials():
    client = _client()
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "test-user", "password": "test-password"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["token_type"] == "bearer"
    assert data["access_token"]


def test_login_rejects_invalid_password():
    client = _client()
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "test-user", "password": "wrong"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid credentials"
