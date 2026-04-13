from fastapi.testclient import TestClient

from src.infrastructure.api.main import app


client = TestClient(app)


def test_root_returns_advanced_features() -> None:
    response = client.get("/")
    assert response.status_code == 200
    payload = response.json()
    assert "auth-jwt" in payload["features"]


def test_health_returns_timestamp() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
