from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert (
        response.json()["message"]
        == "AI Document Intelligence Platform API is running."
    )


def test_list_documents_endpoint():
    response = client.get("/documents")

    assert response.status_code == 200
    assert "documents" in response.json()


def test_get_missing_document():
    response = client.get(
        "/documents/non-existing-id"
    )

    assert response.status_code == 404


def test_delete_missing_document():
    response = client.delete(
        "/documents/non-existing-id"
    )

    assert response.status_code == 404


def test_ask_requires_question():
    response = client.post(
        "/documents/ask",
        json={
            "document_ids": ["abc"]
        },
    )

    assert response.status_code == 422


def test_ask_requires_document_ids():
    response = client.post(
        "/documents/ask",
        json={
            "question": "test"
        },
    )

    assert response.status_code == 422


def test_ask_rejects_empty_document_ids():
    response = client.post(
        "/documents/ask",
        json={
            "document_ids": [],
            "question": "hello",
        },
    )

    assert response.status_code == 422


def test_ask_rejects_empty_question():
    response = client.post(
        "/documents/ask",
        json={
            "document_ids": ["abc"],
            "question": "",
        },
    )

    assert response.status_code == 422