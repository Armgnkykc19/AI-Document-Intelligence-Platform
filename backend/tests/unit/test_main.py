from fastapi.testclient import TestClient

import app.main as main_module


def test_root_endpoint():
    client = TestClient(main_module.app)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "AI Document Intelligence Platform API is running."
    }


def test_startup_event_initializes_database(monkeypatch):
    called = {}

    monkeypatch.setattr(
        main_module.DatabaseService,
        "initialize_database",
        lambda: called.setdefault("initialized", True),
    )

    main_module.startup_event()

    assert called["initialized"] is True
