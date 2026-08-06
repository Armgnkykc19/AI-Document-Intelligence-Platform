import json
import sys
from itertools import pairwise
from pathlib import Path
from statistics import mean
from typing import Any

BACKEND_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.database_service import DatabaseService
from app.services.embedding_service import EmbeddingService
from app.services.reranker_service import RerankerService
from app.services.vector_store_service import VectorStoreService

EVALUATION_DIRECTORY = Path(__file__).resolve().parent
BENCHMARK_PATH = EVALUATION_DIRECTORY / "retrieval_benchmark.json"
RESULTS_DIRECTORY = EVALUATION_DIRECTORY / "results"
RESULTS_PATH = RESULTS_DIRECTORY / "retrieval_report.json"

RETRIEVAL_CANDIDATE_K = 10
FINAL_TOP_K = 5
SUPPORTED_LANGUAGES = {"en", "tr"}


def load_benchmark() -> list[dict[str, Any]]:
    if not BENCHMARK_PATH.exists():
        raise FileNotFoundError(
            f"Benchmark file not found: {BENCHMARK_PATH}"
        )

    with BENCHMARK_PATH.open("r", encoding="utf-8") as file:
        benchmark = json.load(file)

    if not isinstance(benchmark, list) or not benchmark:
        raise ValueError("Benchmark must contain a non-empty JSON list.")

    required_fields = {
        "id",
        "language",
        "question",
        "expected_filename",
        "expected_pages",
    }
    seen_ids: set[str] = set()

    for item in benchmark:
        if not isinstance(item, dict):
            raise ValueError("Every benchmark item must be a JSON object.")

        missing = required_fields - item.keys()
        if missing:
            raise ValueError(
                f"Benchmark item is missing fields: {sorted(missing)}"
            )

        benchmark_id = item["id"]
        if not isinstance(benchmark_id, str) or not benchmark_id.strip():
            raise ValueError("Every benchmark item must have a non-empty ID.")
        if benchmark_id in seen_ids:
            raise ValueError(f"Duplicate benchmark ID: {benchmark_id}")
        seen_ids.add(benchmark_id)

        language = item["language"]
        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Unsupported language '{language}' in {benchmark_id}"
            )

        question = item["question"]
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"Question is empty in {benchmark_id}")

        expected_filename = item["expected_filename"]
        expected_pages = item["expected_pages"]

        if expected_filename is not None and not isinstance(
            expected_filename, str
        ):
            raise ValueError(
                f"expected_filename must be string or null in {benchmark_id}"
            )

        if not isinstance(expected_pages, list):
            raise ValueError(
                f"expected_pages must be a list in {benchmark_id}"
            )

        if not all(
            isinstance(page, int) and page > 0
            for page in expected_pages
        ):
            raise ValueError(
                f"expected_pages must contain positive integers in "
                f"{benchmark_id}"
            )

        if expected_filename is None and expected_pages:
            raise ValueError(
                f"No-answer item cannot contain pages: {benchmark_id}"
            )

        if expected_filename is not None and not expected_pages:
            raise ValueError(
                f"Answerable item must contain pages: {benchmark_id}"
            )

    return benchmark


def load_document_indexes(
    benchmark: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    filenames = sorted({
        item["expected_filename"]
        for item in benchmark
        if item["expected_filename"] is not None
    })

    loaded_documents: dict[str, dict[str, Any]] = {}

    for filename in filenames:
        document = DatabaseService.get_latest_document_by_filename(filename)

        if document is None:
            raise ValueError(
                f"No indexed document found for filename: {filename}"
            )

        vector_store, metadata = VectorStoreService.load_from_disk(
            document["document_id"]
        )

        loaded_documents[filename] = {
            "document_id": document["document_id"],
            "filename": filename,
            "metadata": metadata,
            "vector_store": vector_store,
        }

    if not loaded_documents:
        raise ValueError("No indexed benchmark documents were loaded.")

    return loaded_documents


def retrieve_across_documents(
    question: str,
    loaded_documents: dict[str, dict[str, Any]],
    embedding_service: EmbeddingService,
    candidate_k: int,
) -> list[dict[str, Any]]:
    query_embedding = embedding_service.embed_text(question)
    candidates: list[dict[str, Any]] = []

    for filename, document_data in loaded_documents.items():
        results = document_data["vector_store"].search(
            query_embedding=query_embedding,
            top_k=candidate_k,
        )

        for result in results:
            candidates.append({
                **result,
                "document_id": document_data["document_id"],
                "filename": filename,
            })

    return sorted(
        candidates,
        key=lambda item: item["similarity"],
        reverse=True,
    )[:candidate_k]


def rerank_results(
    question: str,
    candidates: list[dict[str, Any]],
    reranker_service: RerankerService,
    top_k: int,
) -> list[dict[str, Any]]:
    if not candidates:
        return []

    return reranker_service.rerank(
        question=question,
        candidates=candidates,
        top_k=top_k,
    )


def is_expected_result(
    result: dict[str, Any],
    expected_filename: str,
    expected_pages: set[int],
) -> bool:
    return (
        result["filename"] == expected_filename
        and result.get("page_number") in expected_pages
    )


def get_score(result: dict[str, Any], score_field: str) -> float:
    if score_field not in result:
        raise ValueError(
            f"Result does not contain score field: {score_field}"
        )
    return float(result[score_field])


def clean_results(
    results: list[dict[str, Any]],
    expected_filename: str | None,
    expected_pages: set[int],
    score_field: str,
) -> list[dict[str, Any]]:
    cleaned = []

    for rank, result in enumerate(results, start=1):
        expected = (
            expected_filename is not None
            and is_expected_result(
                result,
                expected_filename,
                expected_pages,
            )
        )

        item = {
            "rank": rank,
            "filename": result["filename"],
            "document_id": result["document_id"],
            "page_number": result.get("page_number"),
            "chunk_index": result["index"],
            "similarity": float(result["similarity"]),
            "distance": float(result["distance"]),
            "primary_score": get_score(result, score_field),
            "is_expected": expected,
            "preview": result["chunk"][:250],
        }

        if "reranker_score" in result:
            item["reranker_score"] = float(result["reranker_score"])

        cleaned.append(item)

    return cleaned


def evaluate_query(
    benchmark_item: dict[str, Any],
    results: list[dict[str, Any]],
    score_field: str,
) -> dict[str, Any]:
    expected_filename = benchmark_item["expected_filename"]
    expected_pages = set(benchmark_item["expected_pages"])
    query_type = (
        "no_answer"
        if expected_filename is None
        else "answerable"
    )

    top_1_score = (
        get_score(results[0], score_field)
        if results
        else float("-inf")
    )

    score_gap = 0.0
    if len(results) >= 2:
        score_gap = (
            get_score(results[0], score_field)
            - get_score(results[1], score_field)
        )

    report: dict[str, Any] = {
        "id": benchmark_item["id"],
        "language": benchmark_item["language"],
        "question": benchmark_item["question"],
        "notes": benchmark_item.get("notes"),
        "query_type": query_type,
        "expected_filename": expected_filename,
        "expected_pages": sorted(expected_pages),
        "score_field": score_field,
        "top_1_score": top_1_score,
        "top_1_top_2_score_gap": score_gap,
        "results": clean_results(
            results,
            expected_filename,
            expected_pages,
            score_field,
        ),
    }

    if query_type == "no_answer":
        report.update({
            "expected_filename": None,
            "expected_pages": [],
            "hit_at_k": None,
            "document_hit_at_k": None,
            "precision_at_k": None,
            "recall_at_k": None,
            "reciprocal_rank": None,
            "false_positive_document_rate": None,
        })
        return report

    matching_ranks: list[int] = []
    retrieved_expected_pages: set[int] = set()
    false_positive_document_count = 0

    for rank, result in enumerate(results, start=1):
        if result["filename"] != expected_filename:
            false_positive_document_count += 1

        if is_expected_result(
            result,
            expected_filename,
            expected_pages,
        ):
            matching_ranks.append(rank)
            retrieved_expected_pages.add(result["page_number"])

    report.update({
        "hit_at_k": int(bool(matching_ranks)),
        "document_hit_at_k": int(any(
            result["filename"] == expected_filename
            for result in results
        )),
        "precision_at_k": (
            len(matching_ranks) / len(results)
            if results
            else 0.0
        ),
        "recall_at_k": (
            len(retrieved_expected_pages) / len(expected_pages)
            if expected_pages
            else 0.0
        ),
        "reciprocal_rank": (
            1 / matching_ranks[0]
            if matching_ranks
            else 0.0
        ),
        "false_positive_document_rate": (
            false_positive_document_count / len(results)
            if results
            else 0.0
        ),
    })

    return report


def calculate_summary(
    query_reports: list[dict[str, Any]],
    pipeline_name: str,
    scope: str,
) -> dict[str, Any]:
    answerable = [
        report
        for report in query_reports
        if report["query_type"] == "answerable"
    ]
    no_answer = [
        report
        for report in query_reports
        if report["query_type"] == "no_answer"
    ]

    if not answerable:
        raise ValueError(
            f"No answerable queries available for scope: {scope}"
        )

    answerable_scores = [
        report["top_1_score"]
        for report in answerable
    ]
    no_answer_scores = [
        report["top_1_score"]
        for report in no_answer
    ]

    return {
        "pipeline": pipeline_name,
        "scope": scope,
        "query_count": len(query_reports),
        "answerable_query_count": len(answerable),
        "no_answer_query_count": len(no_answer),
        "top_k": FINAL_TOP_K,
        "hit_rate_at_k": mean(
            report["hit_at_k"]
            for report in answerable
        ),
        "document_hit_rate_at_k": mean(
            report["document_hit_at_k"]
            for report in answerable
        ),
        "mean_precision_at_k": mean(
            report["precision_at_k"]
            for report in answerable
        ),
        "mean_recall_at_k": mean(
            report["recall_at_k"]
            for report in answerable
        ),
        "mean_reciprocal_rank": mean(
            report["reciprocal_rank"]
            for report in answerable
        ),
        "mean_false_positive_document_rate": mean(
            report["false_positive_document_rate"]
            for report in answerable
        ),
        "mean_answerable_top_1_score": mean(answerable_scores),
        "minimum_answerable_top_1_score": min(answerable_scores),
        "maximum_answerable_top_1_score": max(answerable_scores),
        "mean_no_answer_top_1_score": (
            mean(no_answer_scores)
            if no_answer_scores
            else None
        ),
        "minimum_no_answer_top_1_score": (
            min(no_answer_scores)
            if no_answer_scores
            else None
        ),
        "maximum_no_answer_top_1_score": (
            max(no_answer_scores)
            if no_answer_scores
            else None
        ),
        "mean_top_1_top_2_score_gap": mean(
            report["top_1_top_2_score_gap"]
            for report in query_reports
        ),
    }


def threshold_candidates(
    query_reports: list[dict[str, Any]],
) -> list[float]:
    scores = sorted({
        float(report["top_1_score"])
        for report in query_reports
    })

    if not scores:
        raise ValueError("No scores available for threshold analysis.")

    candidates = [scores[0] - 0.000001]

    for left, right in pairwise(scores):
        candidates.append((left + right) / 2)

    candidates.append(scores[-1] + 0.000001)
    return candidates


def evaluate_thresholds(
    query_reports: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    answerable = [
        report
        for report in query_reports
        if report["query_type"] == "answerable"
    ]
    no_answer = [
        report
        for report in query_reports
        if report["query_type"] == "no_answer"
    ]

    if not answerable or not no_answer:
        raise ValueError(
            "Threshold analysis requires answerable and no-answer queries."
        )

    reports = []

    for threshold in threshold_candidates(query_reports):
        true_accept = sum(
            report["top_1_score"] >= threshold
            for report in answerable
        )
        false_reject = len(answerable) - true_accept
        true_reject = sum(
            report["top_1_score"] < threshold
            for report in no_answer
        )
        false_accept = len(no_answer) - true_reject

        answerable_accept_rate = true_accept / len(answerable)
        no_answer_reject_rate = true_reject / len(no_answer)
        false_reject_rate = false_reject / len(answerable)
        false_accept_rate = false_accept / len(no_answer)

        reports.append({
            "threshold": threshold,
            "true_accept_count": true_accept,
            "false_reject_count": false_reject,
            "true_reject_count": true_reject,
            "false_accept_count": false_accept,
            "answerable_accept_rate": answerable_accept_rate,
            "no_answer_reject_rate": no_answer_reject_rate,
            "false_reject_rate": false_reject_rate,
            "false_accept_rate": false_accept_rate,
            "balanced_accuracy": (
                answerable_accept_rate
                + no_answer_reject_rate
            ) / 2,
        })

    return reports


def select_best_threshold(
    reports: list[dict[str, Any]],
) -> dict[str, Any]:
    return max(
        reports,
        key=lambda report: (
            report["balanced_accuracy"],
            -report["false_accept_rate"],
            -report["false_reject_rate"],
            report["threshold"],
        ),
    )


def build_evaluation(
    pipeline_name: str,
    query_reports: list[dict[str, Any]],
    scope: str,
) -> dict[str, Any]:
    threshold_reports = evaluate_thresholds(query_reports)

    return {
        "summary": calculate_summary(
            query_reports,
            pipeline_name,
            scope,
        ),
        "recommended_threshold": select_best_threshold(
            threshold_reports
        ),
        "threshold_analysis": threshold_reports,
        "queries": query_reports,
    }


def build_by_language(
    pipeline_name: str,
    query_reports: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    result = {}

    for language in sorted(SUPPORTED_LANGUAGES):
        language_reports = [
            report
            for report in query_reports
            if report["language"] == language
        ]
        result[language] = build_evaluation(
            pipeline_name,
            language_reports,
            language,
        )

    return result


def print_summary(evaluation: dict[str, Any]) -> None:
    summary = evaluation["summary"]
    threshold = evaluation["recommended_threshold"]

    print(
        f"\n{summary['pipeline']} Evaluation "
        f"[{summary['scope'].upper()}]"
    )
    print("-" * 70)
    print(f"Queries: {summary['query_count']}")
    print(
        f"Answerable: {summary['answerable_query_count']} | "
        f"No-answer: {summary['no_answer_query_count']}"
    )
    print(f"Hit Rate@5: {summary['hit_rate_at_k']:.3f}")
    print(
        "Document Hit Rate@5: "
        f"{summary['document_hit_rate_at_k']:.3f}"
    )
    print(
        f"Mean Precision@5: "
        f"{summary['mean_precision_at_k']:.3f}"
    )
    print(
        f"Mean Recall@5: "
        f"{summary['mean_recall_at_k']:.3f}"
    )
    print(f"MRR: {summary['mean_reciprocal_rank']:.3f}")
    print(
        "False Positive Document Rate: "
        f"{summary['mean_false_positive_document_rate']:.3f}"
    )
    print(
        "Mean Answerable Top-1 Score: "
        f"{summary['mean_answerable_top_1_score']:.3f}"
    )
    print(
        "Mean No-Answer Top-1 Score: "
        f"{summary['mean_no_answer_top_1_score']:.3f}"
    )
    print(
        f"Best Threshold: {threshold['threshold']:.3f}"
    )
    print(
        "Balanced Accuracy: "
        f"{threshold['balanced_accuracy']:.3f}"
    )
    print(
        "False Reject Rate: "
        f"{threshold['false_reject_rate']:.3f}"
    )
    print(
        "False Accept Rate: "
        f"{threshold['false_accept_rate']:.3f}"
    )


def print_comparison(
    cosine: dict[str, Any],
    reranked: dict[str, Any],
) -> None:
    cosine_summary = cosine["summary"]
    reranked_summary = reranked["summary"]
    cosine_threshold = cosine["recommended_threshold"]
    reranked_threshold = reranked["recommended_threshold"]

    print(
        "\nCosine vs Cross-Encoder Comparison "
        f"[{cosine_summary['scope'].upper()}]"
    )
    print("-" * 90)
    print(
        f"{'Metric':<38}"
        f"{'Cosine':<20}"
        f"{'Reranked':<20}"
    )
    print("-" * 90)

    rows = [
        (
            "Hit Rate@5",
            cosine_summary["hit_rate_at_k"],
            reranked_summary["hit_rate_at_k"],
        ),
        (
            "Document Hit Rate@5",
            cosine_summary["document_hit_rate_at_k"],
            reranked_summary["document_hit_rate_at_k"],
        ),
        (
            "Mean Precision@5",
            cosine_summary["mean_precision_at_k"],
            reranked_summary["mean_precision_at_k"],
        ),
        (
            "Mean Recall@5",
            cosine_summary["mean_recall_at_k"],
            reranked_summary["mean_recall_at_k"],
        ),
        (
            "MRR",
            cosine_summary["mean_reciprocal_rank"],
            reranked_summary["mean_reciprocal_rank"],
        ),
        (
            "False Positive Document Rate",
            cosine_summary[
                "mean_false_positive_document_rate"
            ],
            reranked_summary[
                "mean_false_positive_document_rate"
            ],
        ),
        (
            "Threshold Balanced Accuracy",
            cosine_threshold["balanced_accuracy"],
            reranked_threshold["balanced_accuracy"],
        ),
        (
            "Threshold False Reject Rate",
            cosine_threshold["false_reject_rate"],
            reranked_threshold["false_reject_rate"],
        ),
        (
            "Threshold False Accept Rate",
            cosine_threshold["false_accept_rate"],
            reranked_threshold["false_accept_rate"],
        ),
    ]

    for name, cosine_value, reranked_value in rows:
        print(
            f"{name:<38}"
            f"{cosine_value:<20.3f}"
            f"{reranked_value:<20.3f}"
        )

    print("-" * 90)


def save_report(
    cosine_overall: dict[str, Any],
    reranked_overall: dict[str, Any],
    cosine_by_language: dict[str, dict[str, Any]],
    reranked_by_language: dict[str, dict[str, Any]],
    benchmark_results: list[dict[str, Any]],
) -> None:
    report = {
        "configuration": {
            "retrieval_candidate_k": RETRIEVAL_CANDIDATE_K,
            "final_top_k": FINAL_TOP_K,
            "embedding_pipeline": "normalized cosine similarity",
            "embedding_model": EmbeddingService.MODEL_NAME,
            "reranker_model": RerankerService.MODEL_NAME,
            "languages": sorted(SUPPORTED_LANGUAGES),
        },
        "overall": {
            "cosine": cosine_overall,
            "reranked": reranked_overall,
        },
        "by_language": {
            language: {
                "cosine": cosine_by_language[language],
                "reranked": reranked_by_language[language],
            }
            for language in sorted(SUPPORTED_LANGUAGES)
        },
        "benchmark_comparison": benchmark_results,
    }

    RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=2,
        )


def main() -> None:
    DatabaseService.initialize_database()
    benchmark = load_benchmark()

    print("Loading embedding model...")
    embedding_service = EmbeddingService()

    print("Loading reranker model...")
    reranker_service = RerankerService()

    print("Loading document indexes...")
    loaded_documents = load_document_indexes(benchmark)

    cosine_reports = []
    reranked_reports = []
    benchmark_results = []

    for index, benchmark_item in enumerate(benchmark, start=1):
        print(
            f"[{index}/{len(benchmark)}] "
            f"{benchmark_item['id']}"
        )

        cosine_candidates = retrieve_across_documents(
            benchmark_item["question"],
            loaded_documents,
            embedding_service,
            RETRIEVAL_CANDIDATE_K,
        )

        cosine_top = cosine_candidates[:FINAL_TOP_K]

        reranked_top = rerank_results(
            benchmark_item["question"],
            cosine_candidates,
            reranker_service,
            FINAL_TOP_K,
        )

        cosine_report = evaluate_query(
            benchmark_item,
            cosine_top,
            "similarity",
        )
        reranked_report = evaluate_query(
            benchmark_item,
            reranked_top,
            "reranker_score",
        )

        cosine_reports.append(cosine_report)
        reranked_reports.append(reranked_report)

        benchmark_results.append({
            "id": benchmark_item["id"],
            "language": benchmark_item["language"],
            "question": benchmark_item["question"],
            "query_type": cosine_report["query_type"],
            "cosine": cosine_report,
            "reranked": reranked_report,
        })

    cosine_overall = build_evaluation(
        "Cosine Retrieval",
        cosine_reports,
        "overall",
    )
    reranked_overall = build_evaluation(
        "Cosine + Cross-Encoder Reranking",
        reranked_reports,
        "overall",
    )
    cosine_by_language = build_by_language(
        "Cosine Retrieval",
        cosine_reports,
    )
    reranked_by_language = build_by_language(
        "Cosine + Cross-Encoder Reranking",
        reranked_reports,
    )

    save_report(
        cosine_overall,
        reranked_overall,
        cosine_by_language,
        reranked_by_language,
        benchmark_results,
    )

    print_summary(cosine_overall)
    print_summary(reranked_overall)
    print_comparison(cosine_overall, reranked_overall)

    for language in sorted(SUPPORTED_LANGUAGES):
        print_summary(cosine_by_language[language])
        print_summary(reranked_by_language[language])
        print_comparison(
            cosine_by_language[language],
            reranked_by_language[language],
        )

    print(f"\nDetailed report: {RESULTS_PATH}")


if __name__ == "__main__":
    main()
