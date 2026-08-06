from typing import Any

import numpy as np
from sentence_transformers import CrossEncoder


class RerankerService:
    MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L6-v2"

    def __init__(self):
        self.model = CrossEncoder(
            self.MODEL_NAME
        )

    def score_pairs(
        self,
        question: str,
        chunks: list[str],
    ) -> list[float]:
        if not question or not question.strip():
            raise ValueError(
                "Question cannot be empty."
            )

        if not chunks:
            return []

        if any(
            not isinstance(chunk, str)
            or not chunk.strip()
            for chunk in chunks
        ):
            raise ValueError(
                "Every chunk must be a non-empty string."
            )

        sentence_pairs = [
            [question, chunk]
            for chunk in chunks
        ]

        scores = self.model.predict(
            sentence_pairs,
            show_progress_bar=False,
        )

        score_array = np.asarray(
            scores,
            dtype="float32",
        ).reshape(-1)

        return [
            float(score)
            for score in score_array
        ]

    def rerank(
        self,
        question: str,
        candidates: list[dict[str, Any]],
        top_k: int | None = None,
    ) -> list[dict[str, Any]]:
        if not candidates:
            return []

        if top_k is not None and top_k <= 0:
            raise ValueError(
                "top_k must be greater than zero."
            )

        chunks = [
            candidate["chunk"]
            for candidate in candidates
        ]

        reranker_scores = self.score_pairs(
            question=question,
            chunks=chunks,
        )

        reranked_candidates = []

        for candidate, reranker_score in zip(
            candidates,
            reranker_scores,
            strict=True,
        ):
            reranked_candidates.append({
                **candidate,
                "reranker_score": reranker_score,
            })

        reranked_candidates.sort(
            key=lambda item: item["reranker_score"],
            reverse=True,
        )

        if top_k is not None:
            reranked_candidates = (
                reranked_candidates[:top_k]
            )

        return reranked_candidates
