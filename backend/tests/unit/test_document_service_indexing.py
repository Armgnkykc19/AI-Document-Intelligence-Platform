from unittest.mock import MagicMock, patch

import pytest

from app.services.document_service import index_uploaded_pdf


def test_index_uploaded_pdf_success() -> None:
    extracted_data = {
        "text": "Hello World",
        "pages": ["Page 1"],
        "page_count": 1,
    }

    vector_store = MagicMock()

    vector_store.save_to_disk.return_value = {
        "index_path": "index.faiss",
        "metadata_path": "metadata.pkl",
    }

    index_result = {
        "chunk_count": 3,
        "embedding_dimension": 384,
        "metric": "cosine",
        "status": "indexed",
        "index_size": 123,
        "vector_store": vector_store,
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
        patch(
            "app.services.document_service.DocumentSessionService.create_session",
            return_value="doc-123",
        ),
        patch(
            "app.services.document_service.DatabaseService.create_document"
        ) as create_document_mock,
    ):
        indexing_service_cls.return_value.index_pages.return_value = (
            index_result
        )

        result = index_uploaded_pdf(
            b"pdf-bytes",
            "sample.pdf",
        )

    assert result["document_id"] == "doc-123"
    assert result["filename"] == "sample.pdf"
    assert result["chunk_count"] == 3

    create_document_mock.assert_called_once()
    vector_store.save_to_disk.assert_called_once()


def test_index_uploaded_pdf_propagates_pdf_extraction_error() -> None:
    with patch(
        "app.services.document_service.extract_text_from_pdf",
        side_effect=RuntimeError("PDF error"),
    ):
        with pytest.raises(
            RuntimeError,
            match="PDF error",
        ):
            index_uploaded_pdf(
                b"pdf",
                "sample.pdf",
            )


def test_index_uploaded_pdf_propagates_indexing_error() -> None:
    extracted_data = {
        "text": "Hello",
        "pages": ["Page"],
        "page_count": 1,
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
    ):
        indexing_service_cls.return_value.index_pages.side_effect = (
            RuntimeError("Index error")
        )

        with pytest.raises(
            RuntimeError,
            match="Index error",
        ):
            index_uploaded_pdf(
                b"pdf",
                "sample.pdf",
            )


def test_index_uploaded_pdf_propagates_session_creation_error() -> None:
    extracted_data = {
        "text": "Hello",
        "pages": ["Page"],
        "page_count": 1,
    }

    vector_store = MagicMock()

    index_result = {
        "chunk_count": 3,
        "embedding_dimension": 384,
        "metric": "cosine",
        "status": "indexed",
        "index_size": 123,
        "vector_store": vector_store,
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
        patch(
            "app.services.document_service.DocumentSessionService.create_session",
            side_effect=RuntimeError("Session error"),
        ),
    ):
        indexing_service_cls.return_value.index_pages.return_value = (
            index_result
        )

        with pytest.raises(
            RuntimeError,
            match="Session error",
        ):
            index_uploaded_pdf(
                b"pdf",
                "sample.pdf",
            )


def test_index_uploaded_pdf_propagates_save_error() -> None:
    extracted_data = {
        "text": "Hello",
        "pages": ["Page"],
        "page_count": 1,
    }

    vector_store = MagicMock()

    vector_store.save_to_disk.side_effect = RuntimeError(
        "Save error"
    )

    index_result = {
        "chunk_count": 3,
        "embedding_dimension": 384,
        "metric": "cosine",
        "status": "indexed",
        "index_size": 123,
        "vector_store": vector_store,
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
        patch(
            "app.services.document_service.DocumentSessionService.create_session",
            return_value="doc-123",
        ),
    ):
        indexing_service_cls.return_value.index_pages.return_value = (
            index_result
        )

        with pytest.raises(
            RuntimeError,
            match="Save error",
        ):
            index_uploaded_pdf(
                b"pdf",
                "sample.pdf",
            )


def test_index_uploaded_pdf_propagates_database_error() -> None:
    extracted_data = {
        "text": "Hello",
        "pages": ["Page"],
        "page_count": 1,
    }

    vector_store = MagicMock()

    vector_store.save_to_disk.return_value = {
        "index_path": "index.faiss",
        "metadata_path": "metadata.pkl",
    }

    index_result = {
        "chunk_count": 3,
        "embedding_dimension": 384,
        "metric": "cosine",
        "status": "indexed",
        "index_size": 123,
        "vector_store": vector_store,
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
        patch(
            "app.services.document_service.DocumentSessionService.create_session",
            return_value="doc-123",
        ),
        patch(
            "app.services.document_service.DatabaseService.create_document",
            side_effect=RuntimeError("Database error"),
        ),
    ):
        indexing_service_cls.return_value.index_pages.return_value = (
            index_result
        )

        with pytest.raises(
            RuntimeError,
            match="Database error",
        ):
            index_uploaded_pdf(
                b"pdf",
                "sample.pdf",
            )


