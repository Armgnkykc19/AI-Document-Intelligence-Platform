import pytest

from app.services.text_chunk_service import (
    TextChunkService,
)


def test_split_empty_text_returns_empty_list():
    chunks = TextChunkService.split_text("")

    assert chunks == []


def test_split_short_text_returns_single_chunk():
    text = "Hello World"

    chunks = TextChunkService.split_text(
        text,
        chunk_size=100,
        overlap=10,
    )

    assert chunks == [text]


def test_split_exact_chunk_size_returns_single_chunk():
    text = "A" * 100

    chunks = TextChunkService.split_text(
        text,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) == 1
    assert chunks[0] == text


def test_split_large_text_creates_multiple_chunks():
    text = "A" * 1000

    chunks = TextChunkService.split_text(
        text,
        chunk_size=300,
        overlap=50,
    )

    assert len(chunks) > 1


def test_chunks_have_expected_overlap():
    text = "".join(str(i % 10) for i in range(1000))

    chunks = TextChunkService.split_text(
        text,
        chunk_size=200,
        overlap=50,
    )

    assert chunks[0][-50:] == chunks[1][:50]


def test_last_chunk_is_not_larger_than_chunk_size():
    text = "A" * 950

    chunks = TextChunkService.split_text(
        text,
        chunk_size=200,
        overlap=50,
    )

    assert len(chunks[-1]) <= 200


def test_split_text_rejects_non_positive_chunk_size():
    with pytest.raises(
        ValueError,
        match="chunk_size must be greater than zero.",
    ):
        TextChunkService.split_text(
            "Hello",
            chunk_size=0,
            overlap=0,
        )


def test_split_text_rejects_negative_overlap():
    with pytest.raises(
        ValueError,
        match="overlap cannot be negative.",
    ):
        TextChunkService.split_text(
            "Hello",
            chunk_size=10,
            overlap=-1,
        )


def test_split_text_rejects_overlap_not_smaller_than_chunk_size():
    with pytest.raises(
        ValueError,
        match="overlap must be smaller than chunk_size.",
    ):
        TextChunkService.split_text(
            "Hello",
            chunk_size=10,
            overlap=10,
        )


def test_split_text_rejects_overlap_larger_than_chunk_size():
    with pytest.raises(
        ValueError,
        match="overlap must be smaller than chunk_size.",
    ):
        TextChunkService.split_text(
            "Hello",
            chunk_size=10,
            overlap=15,
        )
