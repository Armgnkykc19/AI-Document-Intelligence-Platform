from unittest.mock import MagicMock

import numpy as np
import pytest

import app.services.reranker_service as reranker_module
from app.services.reranker_service import RerankerService


@pytest.fixture
def mock_cross_encoder(monkeypatch):
    model_mock = MagicMock()

    cross_encoder_mock = MagicMock(
        return_value=model_mock
    )

    monkeypatch.setattr(
        reranker_module,
        "CrossEncoder",
        cross_encoder_mock,
    )

    return cross_encoder_mock, model_mock


@pytest.fixture
def reranker_service(mock_cross_encoder):
    return RerankerService()


def test_initializes_expected_model(
    mock_cross_encoder,
) -> None:
    cross_encoder_mock, _ = mock_cross_encoder

    service = RerankerService()

    cross_encoder_mock.assert_called_once_with(
        RerankerService.MODEL_NAME
    )

    assert service.model is (
        cross_encoder_mock.return_value
    )


def test_score_pairs_rejects_empty_question(
    reranker_service,
) -> None:
    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        reranker_service.score_pairs(
            question="",
            chunks=["Valid chunk"],
        )


def test_score_pairs_rejects_whitespace_question(
    reranker_service,
) -> None:
    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        reranker_service.score_pairs(
            question="   ",
            chunks=["Valid chunk"],
        )


def test_score_pairs_returns_empty_list_for_no_chunks(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    result = reranker_service.score_pairs(
        question="Valid question",
        chunks=[],
    )

    assert result == []
    model_mock.predict.assert_not_called()


@pytest.mark.parametrize(
    "invalid_chunk",
    [
        "",
        "   ",
        None,
        123,
    ],
)
def test_score_pairs_rejects_invalid_chunks(
    reranker_service,
    invalid_chunk,
) -> None:
    with pytest.raises(
        ValueError,
        match="Every chunk must be a non-empty string",
    ):
        reranker_service.score_pairs(
            question="Valid question",
            chunks=[
                "Valid chunk",
                invalid_chunk,
            ],
        )


def test_score_pairs_builds_sentence_pairs(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [0.8, 0.3],
        dtype=np.float32,
    )

    result = reranker_service.score_pairs(
        question="What is RAG?",
        chunks=[
            "RAG combines retrieval and generation.",
            "Unrelated chunk.",
        ],
    )

    model_mock.predict.assert_called_once_with(
        [
            [
                "What is RAG?",
                "RAG combines retrieval and generation.",
            ],
            [
                "What is RAG?",
                "Unrelated chunk.",
            ],
        ],
        show_progress_bar=False,
    )

    assert result == pytest.approx(
        [0.8, 0.3]
    )


def test_score_pairs_flattens_prediction_output(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [
            [0.7],
            [0.2],
        ],
        dtype=np.float64,
    )

    result = reranker_service.score_pairs(
        question="Question",
        chunks=[
            "Chunk one",
            "Chunk two",
        ],
    )

    assert result == pytest.approx(
        [0.7, 0.2]
    )

    assert all(
        isinstance(score, float)
        for score in result
    )


def test_rerank_returns_empty_list_for_no_candidates(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    result = reranker_service.rerank(
        question="Question",
        candidates=[],
    )

    assert result == []
    model_mock.predict.assert_not_called()


@pytest.mark.parametrize(
    "top_k",
    [
        0,
        -1,
        -10,
    ],
)
def test_rerank_rejects_invalid_top_k(
    reranker_service,
    top_k,
) -> None:
    with pytest.raises(
        ValueError,
        match="top_k must be greater than zero",
    ):
        reranker_service.rerank(
            question="Question",
            candidates=[
                {
                    "chunk": "Candidate chunk",
                    "similarity": 0.5,
                }
            ],
            top_k=top_k,
        )


def test_rerank_sorts_candidates_by_reranker_score(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [0.2, 0.9, 0.5],
        dtype=np.float32,
    )

    candidates = [
        {
            "chunk": "First chunk",
            "similarity": 0.95,
            "page_number": 1,
        },
        {
            "chunk": "Second chunk",
            "similarity": 0.60,
            "page_number": 2,
        },
        {
            "chunk": "Third chunk",
            "similarity": 0.70,
            "page_number": 3,
        },
    ]

    result = reranker_service.rerank(
        question="Question",
        candidates=candidates,
    )

    assert [
        candidate["chunk"]
        for candidate in result
    ] == [
        "Second chunk",
        "Third chunk",
        "First chunk",
    ]

    assert [
        candidate["reranker_score"]
        for candidate in result
    ] == pytest.approx(
        [0.9, 0.5, 0.2]
    )


def test_rerank_preserves_original_candidate_fields(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [0.75],
        dtype=np.float32,
    )

    result = reranker_service.rerank(
        question="Question",
        candidates=[
            {
                "chunk": "Candidate chunk",
                "similarity": 0.88,
                "page_number": 4,
                "document_id": "doc-1",
            }
        ],
    )

    assert result[0]["chunk"] == "Candidate chunk"
    assert result[0]["similarity"] == 0.88
    assert result[0]["page_number"] == 4
    assert result[0]["document_id"] == "doc-1"
    assert result[0]["reranker_score"] == pytest.approx(
        0.75
    )


def test_rerank_applies_top_k_limit(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [0.1, 0.9, 0.5],
        dtype=np.float32,
    )

    candidates = [
        {"chunk": "Chunk one"},
        {"chunk": "Chunk two"},
        {"chunk": "Chunk three"},
    ]

    result = reranker_service.rerank(
        question="Question",
        candidates=candidates,
        top_k=2,
    )

    assert len(result) == 2

    assert [
        item["chunk"]
        for item in result
    ] == [
        "Chunk two",
        "Chunk three",
    ]


def test_rerank_does_not_modify_original_candidates(
    reranker_service,
    mock_cross_encoder,
) -> None:
    _, model_mock = mock_cross_encoder

    model_mock.predict.return_value = np.array(
        [0.6],
        dtype=np.float32,
    )

    candidates = [
        {
            "chunk": "Original chunk",
            "similarity": 0.4,
        }
    ]

    reranker_service.rerank(
        question="Question",
        candidates=candidates,
    )

    assert "reranker_score" not in candidates[0]