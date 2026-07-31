from pathlib import Path

import pytest

from app.services.database_service import DatabaseService


@pytest.fixture
def temp_database(tmp_path):
    original_path = DatabaseService.DATABASE_PATH

    DatabaseService.DATABASE_PATH = (
        tmp_path / "test_documents.db"
    )

    DatabaseService.initialize_database()

    yield DatabaseService.DATABASE_PATH

    DatabaseService.DATABASE_PATH = original_path


def sample_document(document_id="doc-1"):
    return {
        "document_id": document_id,
        "filename": "sample.pdf",
        "page_count": 10,
        "text_length": 5000,
        "chunk_count": 20,
        "embedding_dimension": 384,
        "index_path": "storage/index.faiss",
        "metadata_path": "storage/index.json",
        "status": "READY",
    }


def test_initialize_database_creates_file(
    temp_database,
):
    assert temp_database.exists()


def test_create_and_get_document(
    temp_database,
):
    document = sample_document()

    DatabaseService.create_document(
        document
    )

    loaded = DatabaseService.get_document(
        "doc-1"
    )

    assert loaded is not None
    assert loaded["filename"] == "sample.pdf"
    assert loaded["chunk_count"] == 20


def test_get_document_returns_none(
    temp_database,
):
    assert (
        DatabaseService.get_document(
            "missing"
        )
        is None
    )


def test_list_documents(
    temp_database,
):
    DatabaseService.create_document(
        sample_document("doc1")
    )

    DatabaseService.create_document(
        sample_document("doc2")
    )

    documents = (
        DatabaseService.list_documents()
    )

    assert len(documents) == 2


def test_delete_document(
    temp_database,
):
    DatabaseService.create_document(
        sample_document()
    )

    deleted = (
        DatabaseService.delete_document(
            "doc-1"
        )
    )

    assert deleted is True

    assert (
        DatabaseService.get_document(
            "doc-1"
        )
        is None
    )


def test_delete_missing_document(
    temp_database,
):
    deleted = (
        DatabaseService.delete_document(
            "missing"
        )
    )

    assert deleted is False


def test_get_latest_document_by_filename(
    temp_database,
):
    DatabaseService.create_document(
        sample_document("doc1")
    )

    DatabaseService.create_document(
        sample_document("doc2")
    )

    latest = (
        DatabaseService
        .get_latest_document_by_filename(
            "sample.pdf"
        )
    )

    assert latest is not None
    assert latest["filename"] == "sample.pdf"


def test_get_latest_document_returns_none(
    temp_database,
):
    latest = (
        DatabaseService
        .get_latest_document_by_filename(
            "unknown.pdf"
        )
    )

    assert latest is None


def test_is_database_available_returns_true_when_query_succeeds(
    monkeypatch,
):
    class FakeConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def execute(self, query):
            assert query == "SELECT 1"
            return self

        def fetchone(self):
            return (1,)

    monkeypatch.setattr(
        DatabaseService,
        "get_connection",
        lambda: FakeConnection(),
    )

    assert DatabaseService.is_database_available() is True
