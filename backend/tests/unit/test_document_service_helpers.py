import pytest

from app.services.document_service import (
    CitationValidationError,
    compress_retrieved_context,
    extract_used_citations,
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