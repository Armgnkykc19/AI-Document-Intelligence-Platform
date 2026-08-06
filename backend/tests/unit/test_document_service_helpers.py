from unittest.mock import Mock, patch

import pytest

from app.services.document_service import (
    CitationValidationError,
    build_citation_context,
    compress_retrieved_context,
    extract_used_citations,
    get_reranker_service,
    prepare_retrieved_context,
)


def test_extract_used_citations_returns_valid_sources() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
        "S2": {"source_id": "S2"},
    }

    result = extract_used_citations(
        answer=(
            "Discipline becomes part of identity [S1]. "
            "Consistency reinforces it [S2]."
        ),
        source_map=source_map,
    )

    assert result == [
        {"source_id": "S1"},
        {"source_id": "S2"},
    ]


def test_extract_used_citations_removes_duplicates() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
    }

    result = extract_used_citations(
        answer=(
            "First claim [S1]. "
            "Second claim [S1]."
        ),
        source_map=source_map,
    )

    assert result == [
        {"source_id": "S1"},
    ]


def test_extract_used_citations_preserves_first_seen_order() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
        "S2": {"source_id": "S2"},
    }

    result = extract_used_citations(
        answer=(
            "Second source first [S2]. "
            "First source second [S1]."
        ),
        source_map=source_map,
    )

    assert result == [
        {"source_id": "S2"},
        {"source_id": "S1"},
    ]


def test_extract_used_citations_rejects_invalid_identifier() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
    }

    with pytest.raises(
        CitationValidationError,
        match="invalid citation identifiers",
    ):
        extract_used_citations(
            answer="Unsupported claim [S9].",
            source_map=source_map,
        )


def test_extract_used_citations_rejects_answer_without_citations() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
    }

    with pytest.raises(
        CitationValidationError,
        match="did not include any valid citations",
    ):
        extract_used_citations(
            answer="Discipline is important.",
            source_map=source_map,
        )


def test_extract_used_citations_allows_no_answer_message() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
    }

    result = extract_used_citations(
        answer=(
            "The documents do not provide enough information "
            "to answer this question."
        ),
        source_map=source_map,
    )

    assert result == []


def test_compress_retrieved_context_removes_weak_chunks() -> None:
    candidates = [
        {"chunk": "A", "similarity": 0.512},
        {"chunk": "B", "similarity": 0.464},
        {"chunk": "C", "similarity": 0.458},
        {"chunk": "D", "similarity": 0.355},
        {"chunk": "E", "similarity": 0.349},
    ]

    result = compress_retrieved_context(
        candidates
    )

    assert [item["chunk"] for item in result] == [
        "A",
        "B",
        "C",
    ]


def test_compress_retrieved_context_sorts_candidates() -> None:
    candidates = [
        {"chunk": "C", "similarity": 0.458},
        {"chunk": "A", "similarity": 0.512},
        {"chunk": "B", "similarity": 0.464},
    ]

    result = compress_retrieved_context(
        candidates
    )

    assert [item["chunk"] for item in result] == [
        "A",
        "B",
        "C",
    ]


def test_compress_retrieved_context_keeps_strongest_chunk() -> None:
    candidates = [
        {"chunk": "A", "similarity": 0.80},
        {"chunk": "B", "similarity": 0.20},
    ]

    result = compress_retrieved_context(
        candidates
    )

    assert result == [
        {"chunk": "A", "similarity": 0.80},
    ]


def test_compress_retrieved_context_rejects_empty_candidates() -> None:
    with pytest.raises(
        ValueError,
        match="No retrieved context is available",
    ):
        compress_retrieved_context([])


def test_build_citation_context_creates_context_and_source_map() -> None:
    retrieved_chunks = [
        {
            "chunk": "TCP provides reliable delivery.",
            "document_id": "doc-1",
            "filename": "network.pdf",
            "page_number": 7,
            "index": 4,
            "similarity": 0.81,
            "reranker_score": 0.92,
        },
        {
            "chunk": "UDP does not guarantee delivery.",
            "document_id": "doc-2",
            "filename": "transport.pdf",
            "page_number": 3,
            "index": 2,
            "similarity": 0.73,
        },
    ]

    citation_context, source_map, enriched_chunks = (
        build_citation_context(retrieved_chunks)
    )

    assert "[S1]" in citation_context
    assert "[S2]" in citation_context
    assert "Document: network.pdf" in citation_context
    assert "Page: 7" in citation_context
    assert "Content:\nTCP provides reliable delivery." in citation_context
    assert "\n\n---\n\n" in citation_context

    assert source_map["S1"] == {
        "source_id": "S1",
        "document_id": "doc-1",
        "filename": "network.pdf",
        "page_number": 7,
        "chunk_index": 4,
        "similarity": 0.81,
        "reranker_score": 0.92,
        "preview": "TCP provides reliable delivery.",
    }

    assert source_map["S2"]["source_id"] == "S2"
    assert source_map["S2"]["reranker_score"] is None

    assert enriched_chunks[0]["source_id"] == "S1"
    assert enriched_chunks[1]["source_id"] == "S2"
    assert enriched_chunks[0]["chunk"] == (
        "TCP provides reliable delivery."
    )


def test_build_citation_context_uses_default_document_values() -> None:
    retrieved_chunks = [
        {
            "chunk": "Default metadata should be used.",
            "page_number": 2,
            "index": 1,
            "similarity": 0.75,
        }
    ]

    citation_context, source_map, enriched_chunks = (
        build_citation_context(
            retrieved_chunks=retrieved_chunks,
            default_document_id="default-doc",
            default_filename="default.pdf",
        )
    )

    assert "Document: default.pdf" in citation_context
    assert source_map["S1"]["document_id"] == "default-doc"
    assert source_map["S1"]["filename"] == "default.pdf"
    assert enriched_chunks[0]["source_id"] == "S1"


def test_build_citation_context_uses_unknown_labels_for_missing_metadata() -> None:
    retrieved_chunks = [
        {
            "chunk": "Chunk without page and filename.",
            "similarity": 0.70,
        }
    ]

    citation_context, source_map, _ = build_citation_context(
        retrieved_chunks
    )

    assert "Document: Uploaded document" in citation_context
    assert "Page: Unknown" in citation_context
    assert source_map["S1"]["filename"] is None
    assert source_map["S1"]["page_number"] is None
    assert source_map["S1"]["chunk_index"] is None


def test_build_citation_context_truncates_preview_to_500_characters() -> None:
    long_chunk = "A" * 700

    _, source_map, _ = build_citation_context([
        {
            "chunk": long_chunk,
            "similarity": 0.80,
        }
    ])

    assert source_map["S1"]["preview"] == "A" * 500
    assert len(source_map["S1"]["preview"]) == 500


def test_build_citation_context_rejects_empty_chunks() -> None:
    with pytest.raises(
        ValueError,
        match="Citation context cannot be created",
    ):
        build_citation_context([])


def test_prepare_retrieved_context_rejects_empty_question() -> None:
    candidates = [
        {
            "chunk": "Relevant chunk",
            "similarity": 0.80,
        }
    ]

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        prepare_retrieved_context(
            question="   ",
            candidates=candidates,
        )


def test_prepare_retrieved_context_rejects_empty_candidates() -> None:
    with pytest.raises(
        ValueError,
        match="No relevant document context was found",
    ):
        prepare_retrieved_context(
            question="Why was TCP selected?",
            candidates=[],
        )


def test_prepare_retrieved_context_rejects_low_similarity() -> None:
    candidates = [
        {
            "chunk": "Weak result",
            "similarity": 0.20,
        },
        {
            "chunk": "Another weak result",
            "similarity": 0.10,
        },
    ]

    with pytest.raises(
        ValueError,
        match="do not contain enough relevant information",
    ):
        prepare_retrieved_context(
            question="Why was TCP selected?",
            candidates=candidates,
        )


def test_prepare_retrieved_context_sorts_and_compresses_candidates(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "USE_RERANKER",
        False,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "MIN_ANSWER_SIMILARITY",
        0.40,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "CONTEXT_RELATIVE_SCORE_RATIO",
        0.75,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "FINAL_TOP_K",
        5,
    )

    candidates = [
        {"chunk": "Weak", "similarity": 0.40},
        {"chunk": "Strongest", "similarity": 0.80},
        {"chunk": "Strong", "similarity": 0.65},
        {"chunk": "Boundary", "similarity": 0.61},
    ]

    result = prepare_retrieved_context(
        question="Why was TCP selected?",
        candidates=candidates,
    )

    assert [item["chunk"] for item in result] == [
        "Strongest",
        "Strong",
        "Boundary",
    ]


def test_prepare_retrieved_context_uses_reranker_when_enabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    candidates = [
        {"chunk": "Second", "similarity": 0.70},
        {"chunk": "First", "similarity": 0.90},
    ]

    reranked_candidates = [
        {
            "chunk": "Second",
            "similarity": 0.70,
            "reranker_score": 0.98,
        }
    ]

    reranker_mock = Mock()
    reranker_mock.rerank.return_value = reranked_candidates

    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "USE_RERANKER",
        True,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "MIN_ANSWER_SIMILARITY",
        0.40,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "FINAL_TOP_K",
        5,
    )

    with patch(
        "app.services.document_service.get_reranker_service",
        return_value=reranker_mock,
    ) as get_reranker_mock:
        result = prepare_retrieved_context(
            question="Why was TCP selected?",
            candidates=candidates,
        )

    assert result == reranked_candidates

    get_reranker_mock.assert_called_once_with()
    reranker_mock.rerank.assert_called_once_with(
        question="Why was TCP selected?",
        candidates=[
            {"chunk": "First", "similarity": 0.90},
            {"chunk": "Second", "similarity": 0.70},
        ],
        top_k=5,
    )


@pytest.mark.parametrize(
    "answer",
    ["", "   ", "\n\t"],
)
def test_extract_used_citations_rejects_empty_answer(
    answer: str,
) -> None:
    with pytest.raises(
        CitationValidationError,
        match="AI answer cannot be empty",
    ):
        extract_used_citations(
            answer=answer,
            source_map={
                "S1": {"source_id": "S1"}
            },
        )


def test_extract_used_citations_allows_singular_no_answer_message() -> None:
    result = extract_used_citations(
        answer=(
            "The document does not provide enough information "
            "to answer this question."
        ),
        source_map={
            "S1": {"source_id": "S1"}
        },
    )

    assert result == []


def test_extract_used_citations_supports_adjacent_citations() -> None:
    source_map = {
        "S1": {"source_id": "S1"},
        "S2": {"source_id": "S2"},
    }

    result = extract_used_citations(
        answer="The claim is supported by both sources [S1][S2].",
        source_map=source_map,
    )

    assert result == [
        {"source_id": "S1"},
        {"source_id": "S2"},
    ]


def test_compress_retrieved_context_respects_final_top_k(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "FINAL_TOP_K",
        3,
    )
    monkeypatch.setattr(
        "app.services.document_service.RetrievalConfig."
        "CONTEXT_RELATIVE_SCORE_RATIO",
        0.50,
    )

    candidates = [
        {"chunk": "A", "similarity": 0.90},
        {"chunk": "B", "similarity": 0.85},
        {"chunk": "C", "similarity": 0.80},
        {"chunk": "D", "similarity": 0.75},
        {"chunk": "E", "similarity": 0.70},
    ]

    result = compress_retrieved_context(candidates)

    assert [item["chunk"] for item in result] == [
        "A",
        "B",
        "C",
    ]


def test_get_reranker_service_is_cached() -> None:
    get_reranker_service.cache_clear()

    with patch(
        "app.services.document_service.RerankerService"
    ) as reranker_cls:
        instance = reranker_cls.return_value

        first = get_reranker_service()
        second = get_reranker_service()

    reranker_cls.assert_called_once_with()

    assert first is instance
    assert second is instance

    get_reranker_service.cache_clear()
