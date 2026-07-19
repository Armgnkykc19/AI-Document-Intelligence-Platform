from fastapi.testclient import TestClient

import app.main as main_module

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.request_logging import RequestLoggingMiddleware


def test_root_endpoint():
    with TestClient(main_module.app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "AI Document Intelligence Platform API is running."
    }
    assert response.headers["X-Request-ID"]


def test_lifespan_initializes_database(monkeypatch):
    called = {}

    monkeypatch.setattr(
        main_module.DatabaseService,
        "initialize_database",
        lambda: called.setdefault("initialized", True),
    )

    with TestClient(main_module.app):
        pass

    assert called["initialized"] is True


