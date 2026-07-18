from unittest.mock import MagicMock, patch

import pytest

from app.services.document_service import (
    answer_question_from_session,
)


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
        "\n\t",
    ],
)
def test_answer_question_from_session_rejects_empty_question(
    question: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="Question cannot be empty.",
    ):
        answer_question_from_session(
            document_id="doc-1",
            question=question,
        )


def test_answer_question_from_session_rejects_unknown_document() -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        return_value=None,
    ) as get_document_mock:
        with pytest.raises(
            ValueError,
            match="Document not found.",
        ):
            answer_question_from_session(
                document_id="missing",
                question="What is this document?",
            )

    get_document_mock.assert_called_once_with("missing")


def test_answer_question_from_session_uses_existing_session() -> None:
    document = {
        "document_id": "doc-1",
        "filename": "database.pdf",
    }

    vector_store = MagicMock()

    metadata = {
        "filename": "metadata.pdf",
        "page_count": 5,
    }

    session = {
        "vector_store": vector_store,
        "metadata": metadata,
    }

    candidates = [
        {
            "text": "Chunk",
            "similarity": 0.95,
        }
    ]

    retrieved_chunks = [
        {
            "text": "Chunk",
            "similarity": 0.95,
        }
    ]

    enriched_chunks = [
        {
            "source_id": "S1",
            "text": "Chunk",
        }
    ]

    source_map = {
        "S1": {
            "document_id": "doc-1",
            "filename": "metadata.pdf",
        }
    }

    citations = [
        {
            "source_id": "S1",
            "document_id": "doc-1",
        }
    ]

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ) as get_document_mock,
        patch(
            "app.services.document_service.DocumentSessionService.get_session",
            return_value=session,
        ) as get_session_mock,
        patch(
            "app.services.document_service.VectorStoreService.load_from_disk"
        ) as load_mock,
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ) as restore_mock,
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_cls,
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=retrieved_chunks,
        ) as prepare_mock,
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                source_map,
                enriched_chunks,
            ),
        ) as build_mock,
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=citations,
        ) as extract_mock,
    ):
        indexing = indexing_cls.return_value
        indexing.search_text.return_value = candidates

        gemini = gemini_cls.return_value
        gemini.answer_question_with_citations.return_value = (
            "Answer [S1]"
        )

        result = answer_question_from_session(
            document_id="doc-1",
            question="What is this document?",
        )

    assert indexing.vector_store is vector_store

    get_document_mock.assert_called_once_with("doc-1")
    get_session_mock.assert_called_once_with("doc-1")

    load_mock.assert_not_called()
    restore_mock.assert_not_called()

    indexing.search_text.assert_called_once_with(
        query="What is this document?",
        top_k=10,
    )

    prepare_mock.assert_called_once_with(
        question="What is this document?",
        candidates=candidates,
    )

    build_mock.assert_called_once_with(
        retrieved_chunks=retrieved_chunks,
        default_document_id="doc-1",
        default_filename="metadata.pdf",
    )

    gemini.answer_question_with_citations.assert_called_once_with(
        question="What is this document?",
        citation_context="Citation context",
    )

    extract_mock.assert_called_once_with(
        answer="Answer [S1]",
        source_map=source_map,
    )

    assert result == {
        "document_id": "doc-1",
        "metadata": metadata,
        "retrieved_chunks": enriched_chunks,
        "citations": citations,
        "answer": "Answer [S1]",
    }


def test_answer_question_from_session_restores_missing_session() -> None:
    document = {
        "document_id": "doc-1",
        "filename": "database.pdf",
    }

    vector_store = MagicMock()

    metadata = {
        "filename": "restored.pdf",
    }

    restored_session = {
        "vector_store": vector_store,
        "metadata": metadata,
    }

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.DocumentSessionService.get_session",
            side_effect=[
                None,
                restored_session,
            ],
        ) as get_session_mock,
        patch(
            "app.services.document_service.VectorStoreService.load_from_disk",
            return_value=(
                vector_store,
                metadata,
            ),
        ) as load_mock,
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ) as restore_mock,
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_cls,
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=[],
        ),
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                {},
                [],
            ),
        ),
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=[],
        ),
    ):
        indexing_cls.return_value.search_text.return_value = [
            {
                "text": "Chunk",
                "similarity": 0.90,
            }
        ]

        gemini_cls.return_value.answer_question_with_citations.return_value = (
            "Answer"
        )

        result = answer_question_from_session(
            document_id="doc-1",
            question="Explain",
        )

    assert get_session_mock.call_count == 2

    load_mock.assert_called_once_with("doc-1")

    restore_mock.assert_called_once_with(
        document_id="doc-1",
        vector_store=vector_store,
        metadata=metadata,
    )

    assert result["document_id"] == "doc-1"


def test_answer_question_from_session_rejects_failed_restore() -> None:
    document = {
        "document_id": "doc-1",
        "filename": "database.pdf",
    }

    vector_store = MagicMock()

    metadata = {
        "filename": "database.pdf",
    }

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.DocumentSessionService.get_session",
            side_effect=[
                None,
                None,
            ],
        ),
        patch(
            "app.services.document_service.VectorStoreService.load_from_disk",
            return_value=(
                vector_store,
                metadata,
            ),
        ),
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ),
    ):
        with pytest.raises(
            ValueError,
            match="Document session could not be restored.",
        ):
            answer_question_from_session(
                document_id="doc-1",
                question="Explain",
            )


def test_answer_question_from_session_uses_document_filename_fallback() -> None:
    document = {
        "document_id": "doc-1",
        "filename": "fallback.pdf",
    }

    session = {
        "vector_store": MagicMock(),
        "metadata": {
            "page_count": 3,
        },
    }

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            return_value=document,
        ),
        patch(
            "app.services.document_service.DocumentSessionService.get_session",
            return_value=session,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_cls,
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=[],
        ),
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                {},
                [],
            ),
        ) as build_mock,
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=[],
        ),
    ):
        indexing_cls.return_value.search_text.return_value = [
            {
                "text": "Chunk",
                "similarity": 0.90,
            }
        ]

        gemini_cls.return_value.answer_question_with_citations.return_value = (
            "Answer"
        )

        answer_question_from_session(
            document_id="doc-1",
            question="Explain",
        )

    build_mock.assert_called_once_with(
        retrieved_chunks=[],
        default_document_id="doc-1",
        default_filename="fallback.pdf",
    )
