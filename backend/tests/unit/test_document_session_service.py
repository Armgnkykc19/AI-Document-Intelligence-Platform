import pytest

from app.services.document_session_service import (
    DocumentSessionService,
)


@pytest.fixture(autouse=True)
def clear_sessions():
    DocumentSessionService._documents.clear()

    yield

    DocumentSessionService._documents.clear()


def test_create_session_returns_document_id() -> None:
    document_id = DocumentSessionService.create_session(
        vector_store="vector-store",
        metadata={"filename": "sample.pdf"},
    )

    assert isinstance(document_id, str)
    assert document_id


def test_create_session_stores_vector_store_and_metadata() -> None:
    vector_store = object()
    metadata = {"filename": "sample.pdf"}

    document_id = DocumentSessionService.create_session(
        vector_store=vector_store,
        metadata=metadata,
    )

    session = DocumentSessionService.get_session(
        document_id
    )

    assert session is not None
    assert session["vector_store"] is vector_store
    assert session["metadata"] == metadata


def test_created_document_ids_are_unique() -> None:
    first_id = DocumentSessionService.create_session(
        vector_store="first",
        metadata={},
    )

    second_id = DocumentSessionService.create_session(
        vector_store="second",
        metadata={},
    )

    assert first_id != second_id


def test_get_missing_session_returns_none() -> None:
    session = DocumentSessionService.get_session(
        "missing-id"
    )

    assert session is None


def test_session_exists_returns_true_for_existing_session() -> None:
    document_id = DocumentSessionService.create_session(
        vector_store="vector-store",
        metadata={},
    )

    assert (
        DocumentSessionService.session_exists(
            document_id
        )
        is True
    )


def test_session_exists_returns_false_for_missing_session() -> None:
    assert (
        DocumentSessionService.session_exists(
            "missing-id"
        )
        is False
    )


def test_restore_session_adds_existing_document_id() -> None:
    vector_store = object()
    metadata = {"filename": "restored.pdf"}

    DocumentSessionService.restore_session(
        document_id="restored-id",
        vector_store=vector_store,
        metadata=metadata,
    )

    session = DocumentSessionService.get_session(
        "restored-id"
    )

    assert session is not None
    assert session["vector_store"] is vector_store
    assert session["metadata"] == metadata


def test_restore_session_replaces_existing_session() -> None:
    DocumentSessionService.restore_session(
        document_id="document-id",
        vector_store="old-store",
        metadata={"version": 1},
    )

    DocumentSessionService.restore_session(
        document_id="document-id",
        vector_store="new-store",
        metadata={"version": 2},
    )

    session = DocumentSessionService.get_session(
        "document-id"
    )

    assert session == {
        "vector_store": "new-store",
        "metadata": {"version": 2},
    }


def test_delete_session_returns_true_and_removes_session() -> None:
    document_id = DocumentSessionService.create_session(
        vector_store="vector-store",
        metadata={},
    )

    deleted = DocumentSessionService.delete_session(
        document_id
    )

    assert deleted is True
    assert (
        DocumentSessionService.get_session(
            document_id
        )
        is None
    )


def test_delete_missing_session_returns_false() -> None:
    deleted = DocumentSessionService.delete_session(
        "missing-id"
    )

    assert deleted is False