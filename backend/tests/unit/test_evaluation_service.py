import json

import pytest

from app.services.evaluation_service import (
    EvaluationCase,
    EvaluationDatasetError,
    EvaluationDatasetLoader,
    EvaluationMetrics,
    EvaluationService,
    EvaluationServiceError,
)


def test_hit_rate_at_k_returns_one_when_relevant_document_is_first():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=[
            "Manifesto.pdf",
            "Other.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
        k=1,
    )

    assert result == 1.0


def test_hit_rate_at_k_returns_one_when_relevant_document_is_within_k():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=[
            "Other.pdf",
            "Manifesto.pdf",
            "Notes.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
        k=3,
    )

    assert result == 1.0


def test_hit_rate_at_k_returns_zero_when_relevant_document_is_outside_k():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=[
            "Other.pdf",
            "Notes.pdf",
            "Manifesto.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
        k=2,
    )

    assert result == 0.0


def test_hit_rate_at_k_returns_zero_when_no_relevant_document_is_found():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=[
            "Other.pdf",
            "Notes.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
        k=2,
    )

    assert result == 0.0


def test_hit_rate_at_k_is_case_insensitive():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=["manifesto.PDF"],
        relevant_documents=["Manifesto.pdf"],
        k=1,
    )

    assert result == 1.0


def test_hit_rate_at_k_ignores_surrounding_whitespace():
    result = EvaluationMetrics.hit_rate_at_k(
        retrieved_documents=[
            "  Manifesto.pdf  "
        ],
        relevant_documents=["Manifesto.pdf"],
        k=1,
    )

    assert result == 1.0


def test_recall_at_k_returns_one_when_all_relevant_documents_are_found():
    result = EvaluationMetrics.recall_at_k(
        retrieved_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
            "Other.pdf",
        ],
        relevant_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
        ],
        k=3,
    )

    assert result == 1.0


def test_recall_at_k_returns_fraction_when_some_relevant_documents_are_found():
    result = EvaluationMetrics.recall_at_k(
        retrieved_documents=[
            "Manifesto.pdf",
            "Other.pdf",
        ],
        relevant_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
        ],
        k=2,
    )

    assert result == 0.5


def test_recall_at_k_returns_zero_when_no_relevant_documents_are_found():
    result = EvaluationMetrics.recall_at_k(
        retrieved_documents=[
            "Other.pdf",
            "Notes.pdf",
        ],
        relevant_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
        ],
        k=2,
    )

    assert result == 0.0


def test_recall_at_k_returns_zero_when_relevant_documents_are_empty():
    result = EvaluationMetrics.recall_at_k(
        retrieved_documents=[
            "Manifesto.pdf"
        ],
        relevant_documents=[],
        k=1,
    )

    assert result == 0.0


def test_recall_at_k_does_not_count_duplicate_retrieved_documents_twice():
    result = EvaluationMetrics.recall_at_k(
        retrieved_documents=[
            "Manifesto.pdf",
            "Manifesto.pdf",
        ],
        relevant_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
        ],
        k=2,
    )

    assert result == 0.5


def test_reciprocal_rank_returns_one_when_first_document_is_relevant():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[
            "Manifesto.pdf",
            "Other.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
    )

    assert result == 1.0


def test_reciprocal_rank_returns_half_when_second_document_is_relevant():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[
            "Other.pdf",
            "Manifesto.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
    )

    assert result == 0.5


def test_reciprocal_rank_returns_one_third_when_third_document_is_relevant():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[
            "Other.pdf",
            "Notes.pdf",
            "Manifesto.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
    )

    assert result == pytest.approx(1 / 3)


def test_reciprocal_rank_returns_zero_when_no_relevant_document_is_found():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[
            "Other.pdf",
            "Notes.pdf",
        ],
        relevant_documents=["Manifesto.pdf"],
    )

    assert result == 0.0


def test_reciprocal_rank_returns_zero_for_empty_retrieved_documents():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[],
        relevant_documents=["Manifesto.pdf"],
    )

    assert result == 0.0


def test_reciprocal_rank_uses_first_relevant_document():
    result = EvaluationMetrics.reciprocal_rank(
        retrieved_documents=[
            "Other.pdf",
            "Manifesto.pdf",
            "Guide.pdf",
        ],
        relevant_documents=[
            "Manifesto.pdf",
            "Guide.pdf",
        ],
    )

    assert result == 0.5


def test_mean_reciprocal_rank_returns_average():
    result = (
        EvaluationMetrics.mean_reciprocal_rank(
            reciprocal_ranks=[
                1.0,
                0.5,
                0.0,
            ],
        )
    )

    assert result == 0.5


def test_mean_reciprocal_rank_returns_zero_for_empty_input():
    result = (
        EvaluationMetrics.mean_reciprocal_rank(
            reciprocal_ranks=[],
        )
    )

    assert result == 0.0


def write_dataset(tmp_path, content):
    dataset_path = (
        tmp_path / "dataset.json"
    )

    if isinstance(content, str):
        dataset_path.write_text(
            content,
            encoding="utf-8",
        )
    else:
        dataset_path.write_text(
            json.dumps(content),
            encoding="utf-8",
        )

    return dataset_path


def test_dataset_loader_loads_valid_dataset(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [
            {
                "id": "query-001",
                "question": (
                    "What does the manifesto "
                    "emphasize?"
                ),
                "relevant_documents": [
                    "Manifesto.pdf"
                ],
            }
        ],
    )

    result = EvaluationDatasetLoader.load(
        dataset_path
    )

    assert len(result) == 1
    assert result[0].id == "query-001"
    assert (
        result[0].question
        == "What does the manifesto emphasize?"
    )
    assert (
        result[0].relevant_documents
        == ["Manifesto.pdf"]
    )


def test_dataset_loader_strips_surrounding_whitespace(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [
            {
                "id": "  query-001  ",
                "question": (
                    "  What does the manifesto "
                    "emphasize?  "
                ),
                "relevant_documents": [
                    "  Manifesto.pdf  "
                ],
            }
        ],
    )

    result = EvaluationDatasetLoader.load(
        dataset_path
    )

    assert result[0].id == "query-001"
    assert (
        result[0].question
        == "What does the manifesto emphasize?"
    )
    assert (
        result[0].relevant_documents
        == ["Manifesto.pdf"]
    )


def test_dataset_loader_rejects_missing_file(
    tmp_path,
):
    missing_path = (
        tmp_path / "missing.json"
    )

    with pytest.raises(
        EvaluationDatasetError,
        match="was not found",
    ):
        EvaluationDatasetLoader.load(
            missing_path
        )


def test_dataset_loader_rejects_invalid_json(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        "{ invalid json",
    )

    with pytest.raises(
        EvaluationDatasetError,
        match="invalid JSON",
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_dataset_loader_rejects_non_list_root(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        {
            "id": "query-001",
            "question": "Question",
            "relevant_documents": [
                "Manifesto.pdf"
            ],
        },
    )

    with pytest.raises(
        EvaluationDatasetError,
        match="root must be a JSON array",
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_dataset_loader_rejects_empty_dataset(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [],
    )

    with pytest.raises(
        EvaluationDatasetError,
        match="at least one query",
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


@pytest.mark.parametrize(
    "missing_field",
    [
        "id",
        "question",
        "relevant_documents",
    ],
)
def test_dataset_loader_rejects_missing_required_fields(
    tmp_path,
    missing_field,
):
    dataset_item = {
        "id": "query-001",
        "question": (
            "What does the manifesto emphasize?"
        ),
        "relevant_documents": [
            "Manifesto.pdf"
        ],
    }

    dataset_item.pop(missing_field)

    dataset_path = write_dataset(
        tmp_path,
        [dataset_item],
    )

    with pytest.raises(
        EvaluationDatasetError,
        match=(
            "Invalid evaluation dataset item"
        ),
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_dataset_loader_rejects_empty_relevant_documents(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [
            {
                "id": "query-001",
                "question": "Question",
                "relevant_documents": [],
            }
        ],
    )

    with pytest.raises(
        EvaluationDatasetError,
        match=(
            "Invalid evaluation dataset item"
        ),
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_dataset_loader_rejects_blank_document_name(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [
            {
                "id": "query-001",
                "question": "Question",
                "relevant_documents": [
                    "   "
                ],
            }
        ],
    )

    with pytest.raises(
        EvaluationDatasetError,
        match=(
            "Invalid evaluation dataset item"
        ),
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_dataset_loader_rejects_extra_fields(
    tmp_path,
):
    dataset_path = write_dataset(
        tmp_path,
        [
            {
                "id": "query-001",
                "question": "Question",
                "relevant_documents": [
                    "Manifesto.pdf"
                ],
                "unexpected_field": "value",
            }
        ],
    )

    with pytest.raises(
        EvaluationDatasetError,
        match=(
            "Invalid evaluation dataset item"
        ),
    ):
        EvaluationDatasetLoader.load(
            dataset_path
        )


def test_evaluation_service_calculates_query_metrics():
    def retrieval_function(question):
        assert (
            question
            == "What does the manifesto emphasize?"
        )

        return [
            {"filename": "Other.pdf"},
            {"filename": "Manifesto.pdf"},
            {"filename": "Notes.pdf"},
        ]

    service = EvaluationService(
        retrieval_function
    )

    report = service.evaluate(
        [
            EvaluationCase(
                id="query-001",
                question=(
                    "What does the manifesto "
                    "emphasize?"
                ),
                relevant_documents=[
                    "Manifesto.pdf"
                ],
            )
        ]
    )

    result = report.results[0]

    assert report.query_count == 1
    assert result.retrieved_documents == [
        "Other.pdf",
        "Manifesto.pdf",
        "Notes.pdf",
    ]
    assert result.hit_rate_at_1 == 0.0
    assert result.hit_rate_at_3 == 1.0
    assert result.hit_rate_at_5 == 1.0
    assert result.recall_at_1 == 0.0
    assert result.recall_at_3 == 1.0
    assert result.recall_at_5 == 1.0
    assert result.reciprocal_rank == 0.5


def test_evaluation_service_calculates_aggregate_metrics():
    retrieval_results = {
        "First question": [
            {"filename": "First.pdf"},
            {"filename": "Other.pdf"},
        ],
        "Second question": [
            {"filename": "Other.pdf"},
            {"filename": "Second.pdf"},
        ],
    }

    service = EvaluationService(
        lambda question: (
            retrieval_results[question]
        )
    )

    report = service.evaluate(
        [
            EvaluationCase(
                id="query-001",
                question="First question",
                relevant_documents=[
                    "First.pdf"
                ],
            ),
            EvaluationCase(
                id="query-002",
                question="Second question",
                relevant_documents=[
                    "Second.pdf"
                ],
            ),
        ]
    )

    assert report.query_count == 2
    assert report.hit_rate_at_1 == 0.5
    assert report.hit_rate_at_3 == 1.0
    assert report.hit_rate_at_5 == 1.0
    assert report.recall_at_1 == 0.5
    assert report.recall_at_3 == 1.0
    assert report.recall_at_5 == 1.0
    assert (
        report.mean_reciprocal_rank
        == 0.75
    )


def test_evaluation_service_removes_duplicate_document_names():
    service = EvaluationService(
        lambda question: [
            {"filename": "Manifesto.pdf"},
            {"filename": "manifesto.PDF"},
            {"filename": "Guide.pdf"},
        ]
    )

    report = service.evaluate(
        [
            EvaluationCase(
                id="query-001",
                question="Question",
                relevant_documents=[
                    "Guide.pdf"
                ],
            )
        ]
    )

    result = report.results[0]

    assert result.retrieved_documents == [
        "Manifesto.pdf",
        "Guide.pdf",
    ]
    assert result.reciprocal_rank == 0.5


def test_evaluation_service_handles_empty_retrieval_results():
    service = EvaluationService(
        lambda question: []
    )

    report = service.evaluate(
        [
            EvaluationCase(
                id="query-001",
                question="Question",
                relevant_documents=[
                    "Manifesto.pdf"
                ],
            )
        ]
    )

    result = report.results[0]

    assert result.retrieved_documents == []
    assert result.hit_rate_at_1 == 0.0
    assert result.hit_rate_at_3 == 0.0
    assert result.hit_rate_at_5 == 0.0
    assert result.recall_at_1 == 0.0
    assert result.recall_at_3 == 0.0
    assert result.recall_at_5 == 0.0
    assert result.reciprocal_rank == 0.0
    assert (
        report.mean_reciprocal_rank
        == 0.0
    )


def test_evaluation_service_rejects_result_without_filename():
    service = EvaluationService(
        lambda question: [
            {
                "chunk": (
                    "Retrieved content"
                )
            },
        ]
    )

    with pytest.raises(
        EvaluationServiceError,
        match=(
            "does not contain a valid filename"
        ),
    ):
        service.evaluate(
            [
                EvaluationCase(
                    id="query-001",
                    question="Question",
                    relevant_documents=[
                        "Manifesto.pdf"
                    ],
                )
            ]
        )


def test_evaluation_service_wraps_retrieval_errors():
    def failing_retrieval(question):
        raise RuntimeError(
            "Vector store unavailable"
        )

    service = EvaluationService(
        failing_retrieval
    )

    with pytest.raises(
        EvaluationServiceError,
        match="Retrieval failed.*query-001",
    ):
        service.evaluate(
            [
                EvaluationCase(
                    id="query-001",
                    question="Question",
                    relevant_documents=[
                        "Manifesto.pdf"
                    ],
                )
            ]
        )
