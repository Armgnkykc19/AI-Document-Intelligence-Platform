import sqlite3

from fastapi.testclient import TestClient

import app.main as main_module
from app.services.database_service import DatabaseService


def test_health_endpoint_returns_healthy_status():
    with TestClient(main_module.app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
    }
    assert response.headers["X-Request-ID"]


def test_readiness_endpoint_returns_ready_when_database_is_available():
    with TestClient(main_module.app) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {
            "database": True,
        },
    }
    assert response.headers["X-Request-ID"]


def test_readiness_endpoint_returns_503_when_database_is_unavailable(
    monkeypatch,
):
    monkeypatch.setattr(
        DatabaseService,
        "is_database_available",
        lambda: False,
    )

    with TestClient(main_module.app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "not_ready",
        "checks": {
            "database": False,
        },
    }
    assert response.headers["X-Request-ID"]


def test_is_database_available_returns_false_on_database_error(
    monkeypatch,
):
    def raise_database_error():
        raise sqlite3.OperationalError("Database is unavailable.")

    monkeypatch.setattr(
        DatabaseService,
        "get_connection",
        raise_database_error,
    )

    assert DatabaseService.is_database_available() is False
