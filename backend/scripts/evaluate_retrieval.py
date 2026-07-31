from pathlib import Path

from app.services.document_service import (
    list_indexed_documents,
    retrieve_from_multiple_documents,
)
from app.services.evaluation_service import (
    EvaluationService,
)
from app.services.indexing_service import (
    IndexingService,
)

indexing_service = IndexingService()


def retrieval_function(
    question: str,
) -> list[dict]:
    documents = list_indexed_documents()

    unique_document_ids: list[str] = []
    seen_filenames: set[str] = set()

    for document in documents:
        filename = document["filename"].strip()
        normalized_filename = filename.lower()

        if normalized_filename in seen_filenames:
            continue

        seen_filenames.add(normalized_filename)

        unique_document_ids.append(
            document["document_id"]
        )

    return retrieve_from_multiple_documents(
        document_ids=unique_document_ids,
        question=question,
        indexing_service=indexing_service,
    )


def main():
    dataset_path = (
        Path(__file__)
        .resolve()
        .parents[1]
        / "evaluation"
        / "dataset.json"
    )

    service = EvaluationService(
        retrieval_function=retrieval_function,
    )

    report = service.evaluate_dataset(
        dataset_path,
    )

    print()

    print("=" * 60)
    print("Retrieval Evaluation")
    print("=" * 60)

    print(f"Queries : {report.query_count}")
    print(f"Hit@1   : {report.hit_rate_at_1:.3f}")
    print(f"Hit@3   : {report.hit_rate_at_3:.3f}")
    print(f"Hit@5   : {report.hit_rate_at_5:.3f}")

    print()

    print(f"Recall@1 : {report.recall_at_1:.3f}")
    print(f"Recall@3 : {report.recall_at_3:.3f}")
    print(f"Recall@5 : {report.recall_at_5:.3f}")

    print()

    print(
        f"MRR : {report.mean_reciprocal_rank:.3f}"
    )


if __name__ == "__main__":
    main()
