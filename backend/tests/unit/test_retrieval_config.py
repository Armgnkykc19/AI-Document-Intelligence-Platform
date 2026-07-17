from app.config.retrieval_config import RetrievalConfig


def test_candidate_count_is_not_smaller_than_final_count() -> None:
    assert (
        RetrievalConfig.CANDIDATE_TOP_K
        >= RetrievalConfig.FINAL_TOP_K
    )


def test_top_k_values_are_positive_integers() -> None:
    assert isinstance(
        RetrievalConfig.CANDIDATE_TOP_K,
        int,
    )
    assert isinstance(
        RetrievalConfig.FINAL_TOP_K,
        int,
    )

    assert RetrievalConfig.CANDIDATE_TOP_K > 0
    assert RetrievalConfig.FINAL_TOP_K > 0


def test_minimum_answer_similarity_is_valid_ratio() -> None:
    assert (
        0.0
        <= RetrievalConfig.MIN_ANSWER_SIMILARITY
        <= 1.0
    )


def test_context_relative_score_ratio_is_valid() -> None:
    assert (
        0.0
        < RetrievalConfig.CONTEXT_RELATIVE_SCORE_RATIO
        <= 1.0
    )


def test_reranker_flag_is_boolean() -> None:
    assert isinstance(
        RetrievalConfig.USE_RERANKER,
        bool,
    )


def test_current_retrieval_configuration_values() -> None:
    assert RetrievalConfig.CANDIDATE_TOP_K == 10
    assert RetrievalConfig.FINAL_TOP_K == 5
    assert RetrievalConfig.MIN_ANSWER_SIMILARITY == 0.445
    assert (
        RetrievalConfig.CONTEXT_RELATIVE_SCORE_RATIO
        == 0.75
    )
    assert RetrievalConfig.USE_RERANKER is False
