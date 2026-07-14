class RetrievalConfig:
    CANDIDATE_TOP_K = 10
    FINAL_TOP_K = 5

    MIN_ANSWER_SIMILARITY = 0.445

    # Only chunks whose cosine score is at least 75% of
    # the strongest result are sent to the language model.
    CONTEXT_RELATIVE_SCORE_RATIO = 0.75

    USE_RERANKER = False
