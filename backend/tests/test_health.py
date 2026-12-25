import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.main import app


class WorkingSession:
    def execute(self, statement):
        return None


class BrokenSession:
    def execute(self, statement):
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))


@pytest.fixture
def client():
    app.dependency_overrides[get_settings] = lambda: Settings(
        app_name="Test App",
        environment="test",
        database_url="postgresql+psycopg://unused",
    )
    app.dependency_overrides[get_db] = lambda: WorkingSession()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_returns_ok_when_database_works(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app_name": "Test App",
        "environment": "test",
        "database": "connected",
    }


def test_health_returns_503_when_database_is_down(client):
    app.dependency_overrides[get_db] = lambda: BrokenSession()

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["database"] == "unavailable"


def test_health_rejects_post(client):
    response = client.post("/api/v1/health")

    assert response.status_code == 405
