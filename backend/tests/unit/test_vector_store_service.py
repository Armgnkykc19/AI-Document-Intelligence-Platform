import tempfile
from pathlib import Path

import numpy as np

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

    embeddings = np.array([
        [1.0, 2.0],
    ], dtype=np.float32)

    try:
        store.add_embeddings(
            embeddings,
            ["Chunk"],
        )
        assert False
    except ValueError:
        assert True