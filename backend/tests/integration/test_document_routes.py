import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200


def test_list_documents_endpoint(client):
    response = client.get("/documents")

    assert response.status_code == 200

    body = response.json()

    assert "documents" in body
    assert isinstance(body["documents"], list)


def test_get_missing_document(client):
    response = client.get("/documents/non-existing-id")

    assert response.status_code == 404


def test_delete_missing_document(client):
    response = client.delete("/documents/non-existing-id")

    assert response.status_code == 404
