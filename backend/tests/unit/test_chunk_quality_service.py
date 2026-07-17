from app.services.chunk_quality_service import (
    ChunkQualityService,
)


def build_text(
    word_count: int,
    with_sentence_ending: bool = True,
) -> str:
    words = [f"word{i}" for i in range(word_count)]
    text = " ".join(words)

    if with_sentence_ending:
        text += "."

    return text


def test_empty_text_is_not_indexable() -> None:
    assert (
        ChunkQualityService.is_indexable("")
        is False
    )


def test_whitespace_only_text_is_not_indexable() -> None:
    assert (
        ChunkQualityService.is_indexable("   \n\t  ")
        is False
    )


def test_text_below_minimum_characters_is_not_indexable() -> None:
    text = "short text."

    assert (
        ChunkQualityService.is_indexable(text)
        is False
    )


def test_text_below_minimum_words_is_not_indexable() -> None:
    words = [
        f"verylongword{i}"
        for i in range(
            ChunkQualityService.MIN_WORDS - 1
        )
    ]

    text = " ".join(words) + "."

    assert len(text) >= ChunkQualityService.MIN_CHARACTERS
    assert len(text.split()) < ChunkQualityService.MIN_WORDS

    assert (
        ChunkQualityService.is_indexable(text)
        is False
    )


def test_text_with_sentence_ending_is_indexable() -> None:
    text = build_text(
        ChunkQualityService.MIN_WORDS,
        with_sentence_ending=True,
    )

    assert len(text) >= ChunkQualityService.MIN_CHARACTERS

    assert (
        ChunkQualityService.is_indexable(text)
        is True
    )


def test_text_without_sentence_and_too_few_words_is_not_indexable() -> None:
    text = build_text(
        ChunkQualityService.MIN_WORDS_WITHOUT_SENTENCE - 1,
        with_sentence_ending=False,
    )

    assert (
        ChunkQualityService.is_indexable(text)
        is False
    )


def test_text_without_sentence_at_minimum_word_limit_is_indexable() -> None:
    text = build_text(
        ChunkQualityService.MIN_WORDS_WITHOUT_SENTENCE,
        with_sentence_ending=False,
    )

    assert (
        ChunkQualityService.is_indexable(text)
        is True
    )


def test_multiple_whitespace_is_normalized() -> None:
    words = [
        f"word{i}"
        for i in range(
            ChunkQualityService.MIN_WORDS
        )
    ]

    text = "   \n\t".join(words) + "."

    assert (
        ChunkQualityService.is_indexable(text)
        is True
    )


def test_exclamation_mark_counts_as_sentence_ending() -> None:
    text = build_text(
        ChunkQualityService.MIN_WORDS,
        with_sentence_ending=False,
    ) + "!"

    assert (
        ChunkQualityService.is_indexable(text)
        is True
    )


def test_question_mark_counts_as_sentence_ending() -> None:
    text = build_text(
        ChunkQualityService.MIN_WORDS,
        with_sentence_ending=False,
    ) + "?"

    assert (
        ChunkQualityService.is_indexable(text)
        is True
    )
