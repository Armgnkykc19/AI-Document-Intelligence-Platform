from unittest.mock import MagicMock, call, patch

import pytest

import app.services.document_service as document_service
from app.services.document_service import (
    answer_question_from_multiple_documents,
)


def test_answer_question_from_multiple_documents_rejects_empty_document_ids(
) -> None:
    with pytest.raises(
        ValueError,
        match="At least one document ID is required.",
    ):
        answer_question_from_multiple_documents(
            document_ids=[],
            question="What do the documents explain?",
        )


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
        "\n\t",
    ],
)
def test_answer_question_from_multiple_documents_rejects_empty_question(
    question: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="Question cannot be empty.",
    ):
        answer_question_from_multiple_documents(
            document_ids=["doc-1"],
            question=question,
        )


def test_answer_question_from_multiple_documents_rejects_unknown_document(
) -> None:
    with patch(
        "app.services.document_service.DatabaseService.get_document",
        return_value=None,
    ) as get_document_mock:
        with pytest.raises(
            ValueError,
            match="Document not found: missing-doc",
        ):
            answer_question_from_multiple_documents(
                document_ids=["missing-doc"],
                question="Explain the document.",
            )

    get_document_mock.assert_called_once_with(
        "missing-doc"
    )


def test_answer_question_from_multiple_documents_answers_successfully(
) -> None:
    document_1 = {
        "document_id": "doc-1",
        "filename": "network.pdf",
    }

    document_2 = {
        "document_id": "doc-2",
        "filename": "database.pdf",
    }

    vector_store_1 = MagicMock()
    vector_store_2 = MagicMock()

    session_1 = {
        "vector_store": vector_store_1,
        "metadata": {
            "filename": "network.pdf",
        },
    }

    session_2 = {
        "vector_store": vector_store_2,
        "metadata": {
            "filename": "database.pdf",
        },
    }

    document_1_results = [
        {
            "text": "Network chunk",
            "similarity": 0.80,
        },
        {
            "text": "Weaker network chunk",
            "similarity": 0.50,
        },
    ]

    document_2_results = [
        {
            "text": "Database chunk",
            "similarity": 0.95,
        }
    ]

    ranked_results = [
        {
            "text": "Database chunk",
            "similarity": 0.95,
            "document_id": "doc-2",
            "filename": "database.pdf",
        },
        {
            "text": "Network chunk",
            "similarity": 0.80,
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
    ]

    enriched_results = [
        {
            "source_id": "S1",
            "text": "Database chunk",
            "document_id": "doc-2",
            "filename": "database.pdf",
        },
        {
            "source_id": "S2",
            "text": "Network chunk",
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
    ]

    source_map = {
        "S1": {
            "document_id": "doc-2",
            "filename": "database.pdf",
        },
        "S2": {
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
    }

    citations = [
        {
            "source_id": "S1",
            "document_id": "doc-2",
            "filename": "database.pdf",
        }
    ]

    with (
        patch(
            "app.services.document_service.DatabaseService.get_document",
            side_effect=[
                document_1,
                document_2,
            ],
        ) as get_document_mock,
        patch(
            "app.services.document_service.DocumentSessionService.get_session",
            side_effect=[
                session_1,
                session_2,
            ],
        ) as get_session_mock,
        patch(
            "app.services.document_service.VectorStoreService.load_from_disk"
        ) as load_from_disk_mock,
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ) as restore_session_mock,
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=ranked_results,
        ) as prepare_context_mock,
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                source_map,
                enriched_results,
            ),
        ) as build_context_mock,
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_service_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=citations,
        ) as extract_citations_mock,
    ):
        indexing_service_1 = MagicMock()
        indexing_service_2 = MagicMock()

        indexing_service_1.search_text.return_value = (
            document_1_results
        )
        indexing_service_2.search_text.return_value = (
            document_2_results
        )

        indexing_service_cls.side_effect = [
            indexing_service_1,
            indexing_service_2,
        ]

        gemini_service = gemini_service_cls.return_value
        gemini_service.answer_question_with_citations.return_value = (
            "Combined answer [S1]."
        )

        result = answer_question_from_multiple_documents(
            document_ids=[
                "doc-1",
                "doc-2",
            ],
            question="Compare the documents.",
        )

    assert indexing_service_1.vector_store is vector_store_1
    assert indexing_service_2.vector_store is vector_store_2

    assert get_document_mock.call_args_list == [
        call("doc-1"),
        call("doc-2"),
    ]

    assert get_session_mock.call_args_list == [
        call("doc-1"),
        call("doc-2"),
    ]

    load_from_disk_mock.assert_not_called()
    restore_session_mock.assert_not_called()

    indexing_service_1.search_text.assert_called_once_with(
        query="Compare the documents.",
        top_k=(
            document_service
            .RetrievalConfig
            .CANDIDATE_TOP_K
        ),
    )

    indexing_service_2.search_text.assert_called_once_with(
        query="Compare the documents.",
        top_k=(
            document_service
            .RetrievalConfig
            .CANDIDATE_TOP_K
        ),
    )

    candidates = prepare_context_mock.call_args.kwargs[
        "candidates"
    ]

    assert prepare_context_mock.call_args.kwargs[
        "question"
    ] == "Compare the documents."

    assert candidates == [
        {
            "text": "Database chunk",
            "similarity": 0.95,
            "document_id": "doc-2",
            "filename": "database.pdf",
        },
        {
            "text": "Network chunk",
            "similarity": 0.80,
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
        {
            "text": "Weaker network chunk",
            "similarity": 0.50,
            "document_id": "doc-1",
            "filename": "network.pdf",
        },
    ]

    build_context_mock.assert_called_once_with(
        retrieved_chunks=ranked_results,
    )

    gemini_service.answer_question_with_citations.assert_called_once_with(
        question="Compare the documents.",
        citation_context="Citation context",
    )

    extract_citations_mock.assert_called_once_with(
        answer="Combined answer [S1].",
        source_map=source_map,
    )

    assert result == {
        "question": "Compare the documents.",
        "documents": [
            {
                "document_id": "doc-1",
                "filename": "network.pdf",
            },
            {
                "document_id": "doc-2",
                "filename": "database.pdf",
            },
        ],
        "retrieved_chunks": enriched_results,
        "citations": citations,
        "answer": "Combined answer [S1].",
    }


def test_answer_question_from_multiple_documents_removes_duplicate_ids(
) -> None:
    document = {
        "document_id": "doc-1",
        "filename": "network.pdf",
    }

    session = {
        "vector_store": MagicMock(),
        "metadata": {
            "filename": "network.pdf",
        },
    }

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
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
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
        ) as gemini_service_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=[],
        ),
    ):
        indexing_service_cls.return_value.search_text.return_value = [
            {
                "text": "Chunk",
                "similarity": 0.90,
            }
        ]

        gemini_service_cls.return_value.answer_question_with_citations.return_value = (
            "Answer"
        )

        result = answer_question_from_multiple_documents(
            document_ids=[
                "doc-1",
                "doc-1",
                "doc-1",
            ],
            question="Explain.",
        )

    get_document_mock.assert_called_once_with("doc-1")
    get_session_mock.assert_called_once_with("doc-1")

    assert result["documents"] == [
        {
            "document_id": "doc-1",
            "filename": "network.pdf",
        }
    ]


def test_answer_question_from_multiple_documents_restores_missing_session(
) -> None:
    document = {
        "document_id": "doc-1",
        "filename": "network.pdf",
    }

    vector_store = MagicMock()

    metadata = {
        "filename": "network.pdf",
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
        ) as load_from_disk_mock,
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ) as restore_session_mock,
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_service_cls,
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
        ) as gemini_service_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=[],
        ),
    ):
        indexing_service_cls.return_value.search_text.return_value = [
            {
                "text": "Chunk",
                "similarity": 0.90,
            }
        ]

        gemini_service_cls.return_value.answer_question_with_citations.return_value = (
            "Answer"
        )

        result = answer_question_from_multiple_documents(
            document_ids=["doc-1"],
            question="Explain.",
        )

    assert get_session_mock.call_count == 2

    load_from_disk_mock.assert_called_once_with(
        "doc-1"
    )

    restore_session_mock.assert_called_once_with(
        document_id="doc-1",
        vector_store=vector_store,
        metadata=metadata,
    )

    assert result["documents"] == [
        {
            "document_id": "doc-1",
            "filename": "network.pdf",
        }
    ]


def test_answer_question_from_multiple_documents_rejects_failed_restore(
) -> None:
    document = {
        "document_id": "doc-1",
        "filename": "network.pdf",
    }

    vector_store = MagicMock()

    metadata = {
        "filename": "network.pdf",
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
        ) as get_session_mock,
        patch(
            "app.services.document_service.VectorStoreService.load_from_disk",
            return_value=(
                vector_store,
                metadata,
            ),
        ) as load_from_disk_mock,
        patch(
            "app.services.document_service.DocumentSessionService.restore_session"
        ) as restore_session_mock,
    ):
        with pytest.raises(
            ValueError,
            match=(
                "Document session could not be restored: "
                "doc-1"
            ),
        ):
            answer_question_from_multiple_documents(
                document_ids=["doc-1"],
                question="Explain.",
            )

    assert get_session_mock.call_count == 2

    load_from_disk_mock.assert_called_once_with(
        "doc-1"
    )

    restore_session_mock.assert_called_once_with(
        document_id="doc-1",
        vector_store=vector_store,
        metadata=metadata,
    )
