from unittest.mock import MagicMock, patch

import pytest

from app.services.document_service import (
    delete_indexed_document,
    get_indexed_document,
    list_indexed_documents,
)


def test_list_indexed_documents_returns_database_documents() -> None:
    documents = [
        {
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
        {
            "document_id": "doc-2",
            "filename": "database.pdf",
        },
    ]

    with patch(
        "app.services.document_service.DatabaseService.list_documents",
        return_value=documents,
    ) as list_documents_mock:
        result = list_indexed_documents()

    assert result == documents
    list_documents_mock.assert_called_once_with()


def test_list_indexed_documents_propagates_database_error() -> None:
    with patch(
        "app.services.document_service.DatabaseService.list_documents",
        side_effect=RuntimeError("Database unavailable"),
    ) as list_documents_mock:
        with pytest.raises(
            RuntimeError,
            match="Database unavailable",
        ):
            list_indexed_documents()

    list_documents_mock.assert_called_once_with()


def test_get_indexed_document_returns_document() -> None:
    document = {
        "document_id": "doc-1",
        "filename": "network.pdf",
        "page_count": 42,
    }

    with patch(
        "app.services.document_service.DatabaseService.get_document",
        return_value=document,
    ) as get_document_mock:
        result = get_indexed_document("doc-1")

    assert result == document
    get_document_mock.assert_called_once_with("doc-1")


def test_get_indexed_document_rejects_unknown_document() -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        return_value=None,
    ) as get_document_mock:
        with pytest.raises(
            ValueError,
            match="Document not found.",
        ):
            get_indexed_document("missing-doc")

    get_document_mock.assert_called_once_with("missing-doc")


def test_get_indexed_document_propagates_database_error() -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        side_effect=RuntimeError("Database unavailable"),
    ) as get_document_mock:
        with pytest.raises(
            RuntimeError,
            match="Database unavailable",
        ):
            get_indexed_document("doc-1")

    get_document_mock.assert_called_once_with("doc-1")


def test_delete_indexed_document_deletes_document_and_files() -> None:
    document = {
        "filename": "network.pdf",
        "index_path": "index.faiss",
        "metadata_path": "metadata.pkl",
    }

    index_path = MagicMock()
    metadata_path = MagicMock()

    index_path.exists.return_value = True
    metadata_path.exists.return_value = True

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.Path",
            side_effect=[index_path, metadata_path],
        ),
        patch(
            "app.services.document_service.DocumentSessionService.delete_session"
        ) as delete_session_mock,
        patch(
            "app.services.document_service.DatabaseService.delete_document"
        ) as delete_document_mock,
    ):
        result = delete_indexed_document("doc-1")

    index_path.unlink.assert_called_once_with()
    metadata_path.unlink.assert_called_once_with()

    delete_session_mock.assert_called_once_with("doc-1")
    delete_document_mock.assert_called_once_with("doc-1")

    assert result == {
        "document_id": "doc-1",
        "filename": "network.pdf",
        "status": "Document deleted successfully.",
    }


def test_delete_indexed_document_skips_missing_files() -> None:
    document = {
        "filename": "network.pdf",
        "index_path": "index.faiss",
        "metadata_path": "metadata.pkl",
    }

    index_path = MagicMock()
    metadata_path = MagicMock()

    index_path.exists.return_value = False
    metadata_path.exists.return_value = False

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.Path",
            side_effect=[index_path, metadata_path],
        ),
        patch(
            "app.services.document_service.DocumentSessionService.delete_session"
        ),
        patch(
            "app.services.document_service.DatabaseService.delete_document"
        ),
    ):
        delete_indexed_document("doc-1")

    index_path.unlink.assert_not_called()
    metadata_path.unlink.assert_not_called()


def test_delete_indexed_document_rejects_unknown_document() -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        return_value=None,
    ):
        with pytest.raises(
            ValueError,
            match="Document not found.",
        ):
            delete_indexed_document("missing")


def test_delete_indexed_document_propagates_database_error() -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        side_effect=RuntimeError("Database unavailable"),
    ):
        with pytest.raises(
            RuntimeError,
            match="Database unavailable",
        ):
            delete_indexed_document("doc-1")


def test_delete_indexed_document_stops_when_session_delete_fails() -> None:
    document = {
        "filename": "network.pdf",
        "index_path": "index.faiss",
        "metadata_path": "metadata.pkl",
    }

    index_path = MagicMock()
    metadata_path = MagicMock()

    index_path.exists.return_value = False
    metadata_path.exists.return_value = False

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.Path",
            side_effect=[index_path, metadata_path],
        ),
        patch(
            "app.services.document_service.DocumentSessionService.delete_session",
            side_effect=RuntimeError("Session error"),
        ),
        patch(
            "app.services.document_service.DatabaseService.delete_document"
        ) as delete_document_mock,
    ):
        with pytest.raises(
            RuntimeError,
            match="Session error",
        ):
            delete_indexed_document("doc-1")

    delete_document_mock.assert_not_called()
