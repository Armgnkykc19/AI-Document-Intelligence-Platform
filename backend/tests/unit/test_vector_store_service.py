import tempfile
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

from app.services.vector_store_service import VectorStoreService


def test_add_embeddings_updates_index() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
    ], dtype=np.float32)

    result = store.add_embeddings(
        embeddings=embeddings,
        chunks=["A", "B"],
        metadata=[
            {"page_number": 1},
            {"page_number": 2},
        ],
    )

    assert result["index_size"] == 2
    assert store.index.ntotal == 2


def test_search_returns_best_match() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
    ], dtype=np.float32)

    store.add_embeddings(
        embeddings,
        ["Chunk A", "Chunk B"],
    )

    result = store.search(
        np.array([1.0, 0.0, 0.0], dtype=np.float32),
        top_k=1,
    )

    assert result[0]["chunk"] == "Chunk A"


def test_search_empty_index_returns_empty_list() -> None:
    store = VectorStoreService(dimension=3)

    result = store.search(
        np.array([1.0, 0.0, 0.0], dtype=np.float32)
    )

    assert result == []


def test_save_and_load_roundtrip() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array([
        [1.0, 0.0, 0.0],
    ], dtype=np.float32)

    store.add_embeddings(
        embeddings,
        ["Chunk A"],
        [{"page_number": 7}],
    )

    with tempfile.TemporaryDirectory() as tmp:
        store.save_to_disk(
            document_id="test-doc",
            metadata={
                "filename": "demo.pdf"
            },
            storage_dir=tmp,
        )

        loaded_store, metadata = (
            VectorStoreService.load_from_disk(
                document_id="test-doc",
                storage_dir=tmp,
            )
        )

        assert loaded_store.index.ntotal == 1
        assert metadata["filename"] == "demo.pdf"

        result = loaded_store.search(
            np.array(
                [1.0, 0.0, 0.0],
                dtype=np.float32,
            )
        )

        assert result[0]["chunk"] == "Chunk A"


def test_invalid_dimension_raises_error() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [[1.0, 2.0]],
        dtype=np.float32,
    )

    with pytest.raises(ValueError):
        store.add_embeddings(
            embeddings,
            ["Chunk"],
        )


def test_constructor_rejects_zero_dimension() -> None:
    with pytest.raises(
        ValueError,
        match="Embedding dimension must be greater than zero.",
    ):
        VectorStoreService(dimension=0)


def test_constructor_rejects_negative_dimension() -> None:
    with pytest.raises(
        ValueError,
        match="Embedding dimension must be greater than zero.",
    ):
        VectorStoreService(dimension=-3)


def test_add_embeddings_rejects_one_dimensional_array() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [1.0, 2.0, 3.0],
        dtype=np.float32,
    )

    with pytest.raises(
        ValueError,
        match="Embeddings must be a two-dimensional array.",
    ):
        store.add_embeddings(
            embeddings=embeddings,
            chunks=["Chunk"],
        )


def test_add_embeddings_rejects_embedding_count_mismatch() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    with pytest.raises(
        ValueError,
        match="Embedding count must match chunk count.",
    ):
        store.add_embeddings(
            embeddings=embeddings,
            chunks=["Only one chunk"],
        )


def test_add_embeddings_rejects_wrong_embedding_dimension() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [[1.0, 2.0]],
        dtype=np.float32,
    )

    with pytest.raises(
        ValueError,
        match=(
            "Expected embedding dimension 3, "
            "received 2."
        ),
    ):
        store.add_embeddings(
            embeddings=embeddings,
            chunks=["Chunk"],
        )


def test_add_embeddings_rejects_empty_chunks() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.empty(
        (0, 3),
        dtype=np.float32,
    )

    with pytest.raises(
        ValueError,
        match="At least one chunk is required.",
    ):
        store.add_embeddings(
            embeddings=embeddings,
            chunks=[],
        )


def test_add_embeddings_creates_default_metadata() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    result = store.add_embeddings(
        embeddings=embeddings,
        chunks=["Chunk A", "Chunk B"],
    )

    assert result["index_size"] == 2
    assert result["dimension"] == 3
    assert result["metric"] == "cosine"
    assert store.chunk_metadata == [{}, {}]


def test_add_embeddings_rejects_metadata_count_mismatch() -> None:
    store = VectorStoreService(dimension=3)

    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    with pytest.raises(
        ValueError,
        match="Metadata count must match chunk count.",
    ):
        store.add_embeddings(
            embeddings=embeddings,
            chunks=["Chunk A", "Chunk B"],
            metadata=[
                {"page_number": 1},
            ],
        )


def test_search_rejects_non_positive_top_k() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk"],
    )

    with pytest.raises(
        ValueError,
        match="top_k must be greater than zero.",
    ):
        store.search(
            query_embedding=np.array(
                [1.0, 0.0, 0.0],
                dtype=np.float32,
            ),
            top_k=0,
        )


def test_search_rejects_wrong_query_dimension() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk"],
    )

    with pytest.raises(
        ValueError,
        match=(
            "Expected query dimension 3, "
            "received 2."
        ),
    ):
        store.search(
            query_embedding=np.array(
                [1.0, 0.0],
                dtype=np.float32,
            ),
        )


def test_search_limits_top_k_to_index_size() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
            ],
            dtype=np.float32,
        ),
        chunks=["Chunk A", "Chunk B"],
    )

    result = store.search(
        query_embedding=np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32,
        ),
        top_k=10,
    )

    assert len(result) == 2
    assert {
        item["chunk"]
        for item in result
    } == {
        "Chunk A",
        "Chunk B",
    }


def test_search_returns_page_number_and_distance() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk A"],
        metadata=[
            {"page_number": 7},
        ],
    )

    result = store.search(
        query_embedding=np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32,
        ),
    )

    assert len(result) == 1

    item = result[0]

    assert item["chunk"] == "Chunk A"
    assert item["index"] == 0
    assert item["page_number"] == 7
    assert item["similarity"] == pytest.approx(1.0)
    assert item["distance"] == pytest.approx(0.0)


def test_search_uses_empty_metadata_when_metadata_is_missing() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk A"],
    )

    store.chunk_metadata = []

    result = store.search(
        query_embedding=np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32,
        ),
    )

    assert result[0]["page_number"] is None


def test_load_from_disk_rejects_missing_files() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        with pytest.raises(
            ValueError,
            match="Persisted document index not found.",
        ):
            VectorStoreService.load_from_disk(
                document_id="missing",
                storage_dir=tmp,
            )


def test_load_from_disk_rejects_empty_chunks() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        metadata = Path(tmp) / "doc.json"
        index = Path(tmp) / "doc.faiss"

        metadata.write_text(
            '{"chunks":[]}',
            encoding="utf-8",
        )

        index.touch()

        with pytest.raises(
            ValueError,
            match="Persisted document contains no chunks.",
        ):
            VectorStoreService.load_from_disk(
                "doc",
                storage_dir=tmp,
            )


def test_load_from_disk_rejects_chunk_metadata_mismatch() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        metadata = Path(tmp) / "doc.json"
        index = Path(tmp) / "doc.faiss"

        payload = {
            "chunks": ["A", "B"],
            "chunk_metadata": [{}],
        }

        metadata.write_text(
            __import__("json").dumps(payload),
            encoding="utf-8",
        )

        index.touch()

        with pytest.raises(
            ValueError,
            match="Persisted chunk metadata count does not match chunk count.",
        ):
            VectorStoreService.load_from_disk(
                "doc",
                storage_dir=tmp,
            )


def test_load_from_disk_migrates_old_index() -> None:
    payload = {
        "schema_version": 1,
        "metric": "l2",
        "embedding_model": "old-model",
        "metadata": {
            "filename": "demo.pdf",
        },
        "chunks": [
            "Chunk A",
            "Chunk B",
        ],
        "chunk_metadata": [
            {"page_number": 1},
            {"page_number": 2},
        ],
    }

    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ],
        dtype=np.float32,
    )

    with tempfile.TemporaryDirectory() as tmp:
        metadata = Path(tmp) / "doc.json"
        metadata.write_text(
            __import__("json").dumps(payload),
            encoding="utf-8",
        )

        (Path(tmp) / "doc.faiss").touch()

        with (
            patch(
                "app.services.vector_store_service.EmbeddingService"
            ) as embedding_cls,
            patch.object(
                VectorStoreService,
                "save_to_disk",
            ) as save_mock,
        ):
            embedding_cls.return_value.embed_texts.return_value = (
                embeddings
            )

            store, metadata = (
                VectorStoreService.load_from_disk(
                    "doc",
                    storage_dir=tmp,
                )
            )

        assert store.index.ntotal == 2

        assert metadata["filename"] == "demo.pdf"
        assert metadata["metric"] == "cosine"
        assert (
            metadata["embedding_dimension"]
            == 3
        )

        save_mock.assert_called_once()


def test_search_rejects_non_two_dimensional_query_array() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk"],
    )

    invalid_query_vector = np.array(
        [1.0, 0.0, 0.0],
        dtype=np.float32,
    )

    with patch(
        "app.services.vector_store_service.np.asarray",
        return_value=invalid_query_vector,
    ):
        with pytest.raises(
            ValueError,
            match=(
                "Query embedding must be a "
                "two-dimensional array."
            ),
        ):
            store.search(
                query_embedding=[
                    1.0,
                    0.0,
                    0.0,
                ],
            )


def test_search_skips_invalid_faiss_index() -> None:
    store = VectorStoreService(dimension=3)

    store.add_embeddings(
        embeddings=np.array(
            [[1.0, 0.0, 0.0]],
            dtype=np.float32,
        ),
        chunks=["Chunk"],
    )

    with patch.object(
        store.index,
        "search",
        return_value=(
            np.array(
                [[0.0]],
                dtype=np.float32,
            ),
            np.array(
                [[-1]],
                dtype=np.int64,
            ),
        ),
    ):
        result = store.search(
            query_embedding=np.array(
                [1.0, 0.0, 0.0],
                dtype=np.float32,
            ),
        )

    assert result == []
