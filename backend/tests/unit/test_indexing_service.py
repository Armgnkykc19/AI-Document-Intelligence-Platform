from unittest.mock import MagicMock

import numpy as np
import pytest

import app.services.indexing_service as indexing_module
from app.services.indexing_service import IndexingService


class FakeEmbeddingService:
    def __init__(self):
        self.embed_texts_calls = []
        self.embed_text_calls = []

    def embed_texts(self, texts):
        self.embed_texts_calls.append(texts)

        return np.array(
            [
                [1.0, 0.0, 0.0]
                for _ in texts
            ],
            dtype=np.float32,
        )

    def embed_text(self, text):
        self.embed_text_calls.append(text)

        return np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32,
        )


class FakeVectorStore:
    created_dimensions = []

    def __init__(self, dimension):
        self.dimension = dimension
        self.add_embeddings_calls = []
        self.search_calls = []

        self.created_dimensions.append(dimension)

    def add_embeddings(
        self,
        embeddings,
        chunks,
        metadata,
    ):
        self.add_embeddings_calls.append({
            "embeddings": embeddings,
            "chunks": chunks,
            "metadata": metadata,
        })

        return {
            "index_size": len(chunks),
            "metric": "cosine",
        }

    def search(
        self,
        query_embedding,
        top_k,
    ):
        self.search_calls.append({
            "query_embedding": query_embedding,
            "top_k": top_k,
        })

        return [
            {
                "chunk": "Best matching chunk",
                "similarity": 0.90,
                "distance": 0.10,
                "index": 0,
                "page_number": 1,
            }
        ]


@pytest.fixture
def indexing_service(monkeypatch):
    FakeVectorStore.created_dimensions.clear()

    monkeypatch.setattr(
        indexing_module,
        "EmbeddingService",
        FakeEmbeddingService,
    )

    monkeypatch.setattr(
        indexing_module,
        "VectorStoreService",
        FakeVectorStore,
    )

    return IndexingService()


def test_create_index_rejects_empty_chunks(
    indexing_service,
):
    with pytest.raises(
        ValueError,
        match="No text chunks were created",
    ):
        indexing_service._create_index(
            chunks=[],
            metadata=[],
        )


def test_create_index_rejects_metadata_count_mismatch(
    indexing_service,
):
    with pytest.raises(
        ValueError,
        match="Chunk count must match metadata count",
    ):
        indexing_service._create_index(
            chunks=["Chunk A", "Chunk B"],
            metadata=[{}],
        )


def test_create_index_embeds_all_chunks_in_one_batch(
    indexing_service,
):
    chunks = [
        "Chunk A",
        "Chunk B",
    ]

    indexing_service._create_index(
        chunks=chunks,
        metadata=[
            {"page_number": 1},
            {"page_number": 2},
        ],
    )

    assert (
        indexing_service
        .embedding_service
        .embed_texts_calls
    ) == [chunks]


def test_create_index_uses_embedding_dimension(
    indexing_service,
):
    result = indexing_service._create_index(
        chunks=["Chunk A"],
        metadata=[{"page_number": 1}],
    )

    assert result["embedding_dimension"] == 3
    assert FakeVectorStore.created_dimensions == [3]


def test_create_index_returns_expected_metadata(
    indexing_service,
):
    result = indexing_service._create_index(
        chunks=[
            "Chunk A",
            "Chunk B",
        ],
        metadata=[
            {"page_number": 1},
            {"page_number": 2},
        ],
    )

    assert result["chunk_count"] == 2
    assert result["index_size"] == 2
    assert result["metric"] == "cosine"
    assert result["status"] == "Indexed successfully"
    assert result["vector_store"] is (
        indexing_service.vector_store
    )


def test_index_text_uses_expected_chunk_settings(
    indexing_service,
    monkeypatch,
):
    split_mock = MagicMock(
        return_value=[
            "Chunk A",
            "Chunk B",
        ]
    )

    monkeypatch.setattr(
        indexing_module.TextChunkService,
        "split_text",
        split_mock,
    )

    result = indexing_service.index_text(
        "Example document text."
    )

    split_mock.assert_called_once_with(
        "Example document text.",
        chunk_size=1500,
        overlap=200,
    )

    assert result["chunk_count"] == 2


def test_index_pages_skips_empty_pages(
    indexing_service,
    monkeypatch,
):
    split_mock = MagicMock(
        return_value=["Valid chunk"]
    )

    monkeypatch.setattr(
        indexing_module.TextChunkService,
        "split_text",
        split_mock,
    )

    monkeypatch.setattr(
        indexing_module.ChunkQualityService,
        "is_indexable",
        lambda chunk: True,
    )

    result = indexing_service.index_pages([
        {
            "page": 1,
            "text": "",
        },
        {
            "page": 2,
            "text": "   ",
        },
        {
            "page": 3,
            "text": "Valid page text.",
        },
    ])

    assert split_mock.call_count == 1
    assert result["chunk_count"] == 1


def test_index_pages_filters_low_quality_chunks(
    indexing_service,
    monkeypatch,
):
    monkeypatch.setattr(
        indexing_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: [
            "Good chunk",
            "Bad chunk",
        ],
    )

    monkeypatch.setattr(
        indexing_module.ChunkQualityService,
        "is_indexable",
        lambda chunk: chunk == "Good chunk",
    )

    result = indexing_service.index_pages([
        {
            "page": 7,
            "text": "Page content.",
        }
    ])

    assert result["chunk_count"] == 1
    assert result["skipped_chunk_count"] == 1

    add_call = (
        indexing_service
        .vector_store
        .add_embeddings_calls[0]
    )

    assert add_call["chunks"] == [
        "Good chunk"
    ]

    assert add_call["metadata"] == [
        {
            "page_number": 7
        }
    ]


def test_index_pages_preserves_page_metadata(
    indexing_service,
    monkeypatch,
):
    monkeypatch.setattr(
        indexing_module.TextChunkService,
        "split_text",
        lambda text, **kwargs: [
            f"Chunk from {text}"
        ],
    )

    monkeypatch.setattr(
        indexing_module.ChunkQualityService,
        "is_indexable",
        lambda chunk: True,
    )

    result = indexing_service.index_pages([
        {
            "page": 2,
            "text": "Page two",
        },
        {
            "page": 5,
            "text": "Page five",
        },
    ])

    add_call = (
        indexing_service
        .vector_store
        .add_embeddings_calls[0]
    )

    assert result["chunk_count"] == 2

    assert add_call["metadata"] == [
        {
            "page_number": 2
        },
        {
            "page_number": 5
        },
    ]


def test_search_text_rejects_uninitialized_store(
    indexing_service,
):
    with pytest.raises(
        ValueError,
        match="Vector store is not initialized",
    ):
        indexing_service.search_text(
            query="test query"
        )


def test_search_text_embeds_query_and_searches_store(
    indexing_service,
):
    indexing_service._create_index(
        chunks=["Chunk A"],
        metadata=[{"page_number": 1}],
    )

    result = indexing_service.search_text(
        query="What is the answer?",
        top_k=3,
    )

    assert (
        indexing_service
        .embedding_service
        .embed_text_calls
    ) == [
        "What is the answer?"
    ]

    search_call = (
        indexing_service
        .vector_store
        .search_calls[0]
    )

    assert search_call["top_k"] == 3

    np.testing.assert_array_equal(
        search_call["query_embedding"],
        np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32,
        ),
    )

    assert result[0]["chunk"] == (
        "Best matching chunk"
    )