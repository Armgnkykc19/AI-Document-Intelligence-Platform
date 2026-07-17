from unittest.mock import MagicMock

import numpy as np
import pytest

import app.services.embedding_service as embedding_module
from app.services.embedding_service import EmbeddingService


@pytest.fixture
def mock_sentence_transformer(monkeypatch):
    model_mock = MagicMock()

    transformer_mock = MagicMock(
        return_value=model_mock
    )

    monkeypatch.setattr(
        embedding_module,
        "SentenceTransformer",
        transformer_mock,
    )

    return transformer_mock, model_mock


def test_initializes_expected_model(
    mock_sentence_transformer,
) -> None:
    transformer_mock, _ = mock_sentence_transformer

    service = EmbeddingService()

    transformer_mock.assert_called_once_with(
        EmbeddingService.MODEL_NAME
    )

    assert service.model is (
        transformer_mock.return_value
    )


def test_embed_text_rejects_empty_text(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer
    service = EmbeddingService()

    with pytest.raises(
        ValueError,
        match="Text cannot be empty",
    ):
        service.embed_text("")

    model_mock.encode.assert_not_called()


def test_embed_text_rejects_whitespace_only_text(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer
    service = EmbeddingService()

    with pytest.raises(
        ValueError,
        match="Text cannot be empty",
    ):
        service.embed_text("   \n\t  ")

    model_mock.encode.assert_not_called()


def test_embed_text_strips_text_before_encoding(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer

    model_mock.encode.return_value = np.array(
        [1.0, 2.0, 3.0],
        dtype=np.float64,
    )

    service = EmbeddingService()

    service.embed_text("   example text   ")

    model_mock.encode.assert_called_once_with(
        "example text",
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )


def test_embed_text_returns_float32_array(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer

    model_mock.encode.return_value = np.array(
        [1.0, 2.0, 3.0],
        dtype=np.float64,
    )

    service = EmbeddingService()

    result = service.embed_text("example")

    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float32

    np.testing.assert_array_equal(
        result,
        np.array(
            [1.0, 2.0, 3.0],
            dtype=np.float32,
        ),
    )


def test_embed_texts_rejects_empty_sequence(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer
    service = EmbeddingService()

    with pytest.raises(
        ValueError,
        match="At least one non-empty text is required",
    ):
        service.embed_texts([])

    model_mock.encode.assert_not_called()


def test_embed_texts_rejects_only_empty_values(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer
    service = EmbeddingService()

    with pytest.raises(
        ValueError,
        match="At least one non-empty text is required",
    ):
        service.embed_texts([
            "",
            "   ",
            "\n\t",
        ])

    model_mock.encode.assert_not_called()


def test_embed_texts_removes_invalid_and_empty_values(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer

    model_mock.encode.return_value = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
        ],
        dtype=np.float32,
    )

    service = EmbeddingService()

    result = service.embed_texts([
        " first text ",
        "",
        None,
        123,
        "   ",
        "second text",
    ])

    model_mock.encode.assert_called_once_with(
        [
            "first text",
            "second text",
        ],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    assert result.shape == (2, 2)


def test_embed_texts_returns_float32_array(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer

    model_mock.encode.return_value = np.array(
        [
            [1.0, 2.0],
            [3.0, 4.0],
        ],
        dtype=np.float64,
    )

    service = EmbeddingService()

    result = service.embed_texts([
        "first",
        "second",
    ])

    assert result.dtype == np.float32

    np.testing.assert_array_equal(
        result,
        np.array(
            [
                [1.0, 2.0],
                [3.0, 4.0],
            ],
            dtype=np.float32,
        ),
    )


def test_embed_texts_accepts_tuple(
    mock_sentence_transformer,
) -> None:
    _, model_mock = mock_sentence_transformer

    model_mock.encode.return_value = np.array(
        [
            [1.0, 0.0],
            [0.0, 1.0],
        ],
        dtype=np.float32,
    )

    service = EmbeddingService()

    result = service.embed_texts(
        (
            "first",
            "second",
        )
    )

    model_mock.encode.assert_called_once_with(
        [
            "first",
            "second",
        ],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    assert result.shape == (2, 2)