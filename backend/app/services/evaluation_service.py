from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from json import JSONDecodeError
from pathlib import Path
from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)


class EvaluationDatasetError(ValueError):
    """Raised when the retrieval evaluation dataset is invalid."""


class EvaluationServiceError(RuntimeError):
    """Raised when retrieval evaluation cannot be completed."""


class EvaluationCase(BaseModel):
    """Represents one retrieval evaluation query."""

    model_config = ConfigDict(
        extra="forbid"
    )

    id: str = Field(
        min_length=1
    )

    question: str = Field(
        min_length=1
    )

    relevant_documents: list[str] = Field(
        default_factory=list
    )

    language: Literal[
        "en",
        "tr",
        "mixed",
    ] = "en"

    category: Literal[
        "semantic",
        "numeric",
        "exact_term",
        "acronym",
        "table",
        "cross_language",
        "multi_document",
        "negative",
    ] = "semantic"

    @field_validator(
        "id",
        "question",
    )
    @classmethod
    def validate_non_blank_text(
        cls,
        value: str,
    ) -> str:
        cleaned_value = value.strip()

        if not cleaned_value:
            raise ValueError(
                "must not be blank"
            )

        return cleaned_value

    @field_validator(
        "relevant_documents"
    )
    @classmethod
    def validate_relevant_documents(
        cls,
        documents: list[str],
    ) -> list[str]:
        cleaned_documents = [
            document.strip()
            for document in documents
        ]

        if any(
            not document
            for document
            in cleaned_documents
        ):
            raise ValueError(
                "relevant document names "
                "must not be blank"
            )

        return cleaned_documents

    @model_validator(
        mode="after"
    )
    def validate_category_documents(
        self,
    ) -> "EvaluationCase":
        if (
            self.category == "negative"
            and self.relevant_documents
        ):
            raise ValueError(
                "Negative evaluation queries "
                "must not define relevant "
                "documents."
            )

        if (
            self.category != "negative"
            and not self.relevant_documents
        ):
            raise ValueError(
                "Non-negative evaluation "
                "queries must define at least "
                "one relevant document."
            )

        return self


class QueryEvaluationResult(BaseModel):
    """Contains the retrieval metrics for one evaluation query."""

    id: str
    question: str
    language: str
    category: str
    relevant_documents: list[str]
    retrieved_documents: list[str]

    hit_rate_at_1: float
    hit_rate_at_3: float
    hit_rate_at_5: float

    recall_at_1: float
    recall_at_3: float
    recall_at_5: float

    reciprocal_rank: float


class CategoryEvaluationSummary(BaseModel):
    """Contains aggregate metrics for one query category."""

    category: str
    query_count: int

    hit_rate_at_1: float
    hit_rate_at_3: float
    hit_rate_at_5: float

    recall_at_1: float
    recall_at_3: float
    recall_at_5: float

    mean_reciprocal_rank: float


class EvaluationReport(BaseModel):
    """Contains per-query results and aggregate retrieval metrics."""

    query_count: int

    hit_rate_at_1: float
    hit_rate_at_3: float
    hit_rate_at_5: float

    recall_at_1: float
    recall_at_3: float
    recall_at_5: float

    mean_reciprocal_rank: float

    results: list[QueryEvaluationResult]

    by_category: list[
        CategoryEvaluationSummary
    ]


class EvaluationDatasetLoader:
    """Loads and validates retrieval evaluation datasets."""

    @staticmethod
    def load(
        dataset_path: str | Path,
    ) -> list[EvaluationCase]:
        path = Path(dataset_path)

        if not path.exists():
            raise EvaluationDatasetError(
                "Evaluation dataset was not found: "
                f"{path}"
            )

        if not path.is_file():
            raise EvaluationDatasetError(
                "Evaluation dataset path is not "
                f"a file: {path}"
            )

        try:
            raw_data = json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )
        except JSONDecodeError as exc:
            raise EvaluationDatasetError(
                "Evaluation dataset contains "
                "invalid JSON: "
                f"{exc.msg}"
            ) from exc
        except OSError as exc:
            raise EvaluationDatasetError(
                "Evaluation dataset could not "
                f"be read: {path}"
            ) from exc

        if not isinstance(raw_data, list):
            raise EvaluationDatasetError(
                "Evaluation dataset root must "
                "be a JSON array"
            )

        if not raw_data:
            raise EvaluationDatasetError(
                "Evaluation dataset must contain "
                "at least one query"
            )

        evaluation_cases: list[
            EvaluationCase
        ] = []

        for index, item in enumerate(
            raw_data
        ):
            try:
                evaluation_case = (
                    EvaluationCase.model_validate(
                        item
                    )
                )
            except ValidationError as exc:
                raise EvaluationDatasetError(
                    "Invalid evaluation dataset "
                    f"item at index {index}: {exc}"
                ) from exc

            evaluation_cases.append(
                evaluation_case
            )

        return evaluation_cases


class EvaluationMetrics:
    @staticmethod
    def _normalize(
        documents: Sequence[str],
    ) -> list[str]:
        return [
            document.strip().lower()
            for document in documents
        ]

    @classmethod
    def hit_rate_at_k(
        cls,
        retrieved_documents: Sequence[str],
        relevant_documents: Sequence[str],
        k: int,
    ) -> float:
        retrieved = set(
            cls._normalize(
                retrieved_documents[:k]
            )
        )

        relevant = set(
            cls._normalize(
                relevant_documents
            )
        )

        return (
            1.0
            if retrieved.intersection(
                relevant
            )
            else 0.0
        )

    @classmethod
    def recall_at_k(
        cls,
        retrieved_documents: Sequence[str],
        relevant_documents: Sequence[str],
        k: int,
    ) -> float:
        relevant = set(
            cls._normalize(
                relevant_documents
            )
        )

        if not relevant:
            return 0.0

        retrieved = set(
            cls._normalize(
                retrieved_documents[:k]
            )
        )

        return (
            len(
                retrieved.intersection(
                    relevant
                )
            )
            / len(relevant)
        )

    @classmethod
    def reciprocal_rank(
        cls,
        retrieved_documents: Sequence[str],
        relevant_documents: Sequence[str],
    ) -> float:
        relevant = set(
            cls._normalize(
                relevant_documents
            )
        )

        normalized_retrieved = (
            cls._normalize(
                retrieved_documents
            )
        )

        for index, document in enumerate(
            normalized_retrieved,
            start=1,
        ):
            if document in relevant:
                return 1.0 / index

        return 0.0

    @classmethod
    def mean_reciprocal_rank(
        cls,
        reciprocal_ranks: Sequence[float],
    ) -> float:
        if not reciprocal_ranks:
            return 0.0

        return (
            sum(reciprocal_ranks)
            / len(reciprocal_ranks)
        )


class EvaluationService:
    def __init__(
        self,
        retrieval_function: Callable[
            [str],
            list[dict[str, Any]],
        ],
    ):
        self._retrieval_function = (
            retrieval_function
        )

    @staticmethod
    def _extract_unique_filenames(
        retrieved_chunks: list[
            dict[str, Any]
        ],
    ) -> list[str]:
        unique_filenames: list[str] = []
        normalized_filenames: set[str] = set()

        for index, chunk in enumerate(
            retrieved_chunks
        ):
            if not isinstance(
                chunk,
                dict,
            ):
                raise EvaluationServiceError(
                    "Retrieval result at index "
                    f"{index} must be a dictionary."
                )

            filename = chunk.get(
                "filename"
            )

            if (
                not isinstance(
                    filename,
                    str,
                )
                or not filename.strip()
            ):
                raise EvaluationServiceError(
                    "Retrieval result at index "
                    f"{index} does not contain "
                    "a valid filename."
                )

            cleaned_filename = (
                filename.strip()
            )

            normalized_filename = (
                cleaned_filename.lower()
            )

            if (
                normalized_filename
                in normalized_filenames
            ):
                continue

            normalized_filenames.add(
                normalized_filename
            )

            unique_filenames.append(
                cleaned_filename
            )

        return unique_filenames

    @staticmethod
    def _calculate_mean(
        values: Sequence[float],
    ) -> float:
        if not values:
            return 0.0

        return sum(values) / len(values)

    @staticmethod
    def _calculate_query_metrics(
        evaluation_case: EvaluationCase,
        retrieved_documents: list[str],
    ) -> dict[str, float]:
        relevant_documents = (
            evaluation_case.relevant_documents
        )

        if evaluation_case.category == "negative":
            success = (
                1.0
                if not retrieved_documents
                else 0.0
            )

            return {
                "hit_rate_at_1": success,
                "hit_rate_at_3": success,
                "hit_rate_at_5": success,
                "recall_at_1": success,
                "recall_at_3": success,
                "recall_at_5": success,
                "reciprocal_rank": success,
            }

        return {
            "hit_rate_at_1": (
                EvaluationMetrics.hit_rate_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=1,
                )
            ),
            "hit_rate_at_3": (
                EvaluationMetrics.hit_rate_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=3,
                )
            ),
            "hit_rate_at_5": (
                EvaluationMetrics.hit_rate_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=5,
                )
            ),
            "recall_at_1": (
                EvaluationMetrics.recall_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=1,
                )
            ),
            "recall_at_3": (
                EvaluationMetrics.recall_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=3,
                )
            ),
            "recall_at_5": (
                EvaluationMetrics.recall_at_k(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    k=5,
                )
            ),
            "reciprocal_rank": (
                EvaluationMetrics.reciprocal_rank(
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                )
            ),
        }

    @classmethod
    def _build_category_summaries(
        cls,
        query_results: Sequence[
            QueryEvaluationResult
        ],
    ) -> list[
        CategoryEvaluationSummary
    ]:
        grouped_results: dict[
            str,
            list[QueryEvaluationResult],
        ] = {}

        for result in query_results:
            grouped_results.setdefault(
                result.category,
                [],
            ).append(result)

        summaries: list[
            CategoryEvaluationSummary
        ] = []

        for category in sorted(
            grouped_results
        ):
            category_results = (
                grouped_results[category]
            )

            summaries.append(
                CategoryEvaluationSummary(
                    category=category,
                    query_count=len(
                        category_results
                    ),
                    hit_rate_at_1=(
                        cls._calculate_mean(
                            [
                                result.hit_rate_at_1
                                for result
                                in category_results
                            ]
                        )
                    ),
                    hit_rate_at_3=(
                        cls._calculate_mean(
                            [
                                result.hit_rate_at_3
                                for result
                                in category_results
                            ]
                        )
                    ),
                    hit_rate_at_5=(
                        cls._calculate_mean(
                            [
                                result.hit_rate_at_5
                                for result
                                in category_results
                            ]
                        )
                    ),
                    recall_at_1=(
                        cls._calculate_mean(
                            [
                                result.recall_at_1
                                for result
                                in category_results
                            ]
                        )
                    ),
                    recall_at_3=(
                        cls._calculate_mean(
                            [
                                result.recall_at_3
                                for result
                                in category_results
                            ]
                        )
                    ),
                    recall_at_5=(
                        cls._calculate_mean(
                            [
                                result.recall_at_5
                                for result
                                in category_results
                            ]
                        )
                    ),
                    mean_reciprocal_rank=(
                        EvaluationMetrics
                        .mean_reciprocal_rank(
                            [
                                result.reciprocal_rank
                                for result
                                in category_results
                            ]
                        )
                    ),
                )
            )

        return summaries

    def evaluate(
        self,
        evaluation_cases: Sequence[
            EvaluationCase
        ],
    ) -> EvaluationReport:
        query_results: list[
            QueryEvaluationResult
        ] = []

        for evaluation_case in evaluation_cases:
            try:
                retrieved_chunks = (
                    self._retrieval_function(
                        evaluation_case.question
                    )
                )
            except Exception as exc:
                raise EvaluationServiceError(
                    "Retrieval failed for "
                    "evaluation case "
                    f"'{evaluation_case.id}'."
                ) from exc

            if not isinstance(
                retrieved_chunks,
                list,
            ):
                raise EvaluationServiceError(
                    "Retrieval function must "
                    "return a list of chunks."
                )

            retrieved_documents = (
                self._extract_unique_filenames(
                    retrieved_chunks
                )
            )

            relevant_documents = (
                evaluation_case
                .relevant_documents

            )

            query_metrics = (
                self._calculate_query_metrics(
                    evaluation_case=(
                        evaluation_case
                    ),
                    retrieved_documents=(
                        retrieved_documents
                    ),
                )
            )

            query_result = (
                QueryEvaluationResult(
                    id=evaluation_case.id,
                    question=(
                        evaluation_case.question
                    ),
                    language=(
                        evaluation_case.language
                    ),
                    category=(
                        evaluation_case.category
                    ),
                    relevant_documents=(
                        relevant_documents
                    ),
                    retrieved_documents=(
                        retrieved_documents
                    ),
                    hit_rate_at_1=(
                        query_metrics[
                            "hit_rate_at_1"
                        ]
                    ),
                    hit_rate_at_3=(
                        query_metrics[
                            "hit_rate_at_3"
                        ]
                    ),
                    hit_rate_at_5=(
                        query_metrics[
                            "hit_rate_at_5"
                        ]
                    ),
                    recall_at_1=(
                        query_metrics[
                            "recall_at_1"
                        ]
                    ),
                    recall_at_3=(
                        query_metrics[
                            "recall_at_3"
                        ]
                    ),
                    recall_at_5=(
                        query_metrics[
                            "recall_at_5"
                        ]
                    ),
                    reciprocal_rank=(
                        query_metrics[
                            "reciprocal_rank"
                        ]
                    ),
                )
            )

            query_results.append(
                query_result
            )

        return EvaluationReport(
            query_count=len(
                query_results
            ),
            hit_rate_at_1=(
                self._calculate_mean(
                    [
                        result.hit_rate_at_1
                        for result
                        in query_results
                    ]
                )
            ),
            hit_rate_at_3=(
                self._calculate_mean(
                    [
                        result.hit_rate_at_3
                        for result
                        in query_results
                    ]
                )
            ),
            hit_rate_at_5=(
                self._calculate_mean(
                    [
                        result.hit_rate_at_5
                        for result
                        in query_results
                    ]
                )
            ),
            recall_at_1=(
                self._calculate_mean(
                    [
                        result.recall_at_1
                        for result
                        in query_results
                    ]
                )
            ),
            recall_at_3=(
                self._calculate_mean(
                    [
                        result.recall_at_3
                        for result
                        in query_results
                    ]
                )
            ),
            recall_at_5=(
                self._calculate_mean(
                    [
                        result.recall_at_5
                        for result
                        in query_results
                    ]
                )
            ),
            mean_reciprocal_rank=(
                EvaluationMetrics
                .mean_reciprocal_rank(
                    [
                        result.reciprocal_rank
                        for result
                        in query_results
                    ]
                )
            ),
            results=query_results,
            by_category=(
                self._build_category_summaries(
                    query_results
                )
            ),
        )

    def evaluate_dataset(
        self,
        dataset_path: str | Path,
    ) -> EvaluationReport:
        evaluation_cases = (
            EvaluationDatasetLoader.load(
                dataset_path
            )
        )

        return self.evaluate(
            evaluation_cases
        )
