import json
from pathlib import Path
from typing import Optional

import faiss
import numpy as np

from app.services.embedding_service import EmbeddingService


class VectorStoreService:
    STORAGE_SCHEMA_VERSION = 3
    METRIC_NAME = "cosine"

    def __init__(
        self,
        dimension: int
    ):
        if dimension <= 0:
            raise ValueError(
                "Embedding dimension must be greater than zero."
            )

        self.dimension = dimension

        # Normalized vectors + inner product = cosine similarity.
        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.chunks: list[str] = []
        self.chunk_metadata: list[dict] = []

    def add_embeddings(
        self,
        embeddings,
        chunks: list[str],
        metadata: Optional[list[dict]] = None
    ) -> dict:
        vectors = np.asarray(
            embeddings,
            dtype="float32"
        )

        if vectors.ndim != 2:
            raise ValueError(
                "Embeddings must be a two-dimensional array."
            )

        if len(vectors) != len(chunks):
            raise ValueError(
                "Embedding count must match chunk count."
            )

        if vectors.shape[1] != self.dimension:
            raise ValueError(
                f"Expected embedding dimension "
                f"{self.dimension}, received "
                f"{vectors.shape[1]}."
            )

        if not chunks:
            raise ValueError(
                "At least one chunk is required."
            )

        # Defensive normalization in case embeddings come
        # from an external or future service.
        faiss.normalize_L2(vectors)

        if metadata is None:
            metadata = [
                {}
                for _ in chunks
            ]

        if len(metadata) != len(chunks):
            raise ValueError(
                "Metadata count must match chunk count."
            )

        self.index.add(vectors)
        self.chunks.extend(chunks)
        self.chunk_metadata.extend(metadata)

        return {
            "index_size": int(
                self.index.ntotal
            ),
            "dimension": self.dimension,
            "metric": self.METRIC_NAME,
            "embedding_model": (
                EmbeddingService.MODEL_NAME
            )
        }

    def search(
        self,
        query_embedding,
        top_k: int = 5
    ) -> list[dict]:
        if self.index.ntotal == 0:
            return []

        if top_k <= 0:
            raise ValueError(
                "top_k must be greater than zero."
            )

        query_vector = np.asarray(
            [query_embedding],
            dtype="float32"
        )

        if query_vector.ndim != 2:
            raise ValueError(
                "Query embedding must be a "
                "two-dimensional array."
            )

        if query_vector.shape[1] != self.dimension:
            raise ValueError(
                f"Expected query dimension "
                f"{self.dimension}, received "
                f"{query_vector.shape[1]}."
            )

        faiss.normalize_L2(
            query_vector
        )

        effective_top_k = min(
            top_k,
            int(self.index.ntotal)
        )

        similarities, indices = (
            self.index.search(
                query_vector,
                effective_top_k
            )
        )

        results = []

        for similarity, index in zip(
            similarities[0],
            indices[0]
        ):
            if index == -1:
                continue

            metadata = (
                self.chunk_metadata[index]
                if index < len(
                    self.chunk_metadata
                )
                else {}
            )

            similarity_score = float(
                similarity
            )

            results.append({
                "chunk": self.chunks[index],
                "similarity": similarity_score,

                # Kept for backward-compatible API output.
                "distance": (
                    1.0 - similarity_score
                ),

                "index": int(index),
                "page_number": metadata.get(
                    "page_number"
                )
            })

        return results

    def save_to_disk(
        self,
        document_id: str,
        metadata: dict,
        storage_dir: str = (
            "storage/vector_indexes"
        )
    ) -> dict:
        storage_path = Path(
            storage_dir
        )

        storage_path.mkdir(
            parents=True,
            exist_ok=True
        )

        index_path = (
            storage_path
            / f"{document_id}.faiss"
        )

        metadata_path = (
            storage_path
            / f"{document_id}.json"
        )

        faiss.write_index(
            self.index,
            str(index_path)
        )

        payload = {
            "schema_version": (
                self.STORAGE_SCHEMA_VERSION
            ),
            "metric": self.METRIC_NAME,
            "embedding_model": (
                EmbeddingService.MODEL_NAME
            ),
            "embedding_dimension": (
                self.dimension
            ),
            "metadata": metadata,
            "chunks": self.chunks,
            "chunk_metadata": (
                self.chunk_metadata
            )
        }

        with metadata_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                payload,
                file,
                ensure_ascii=False,
                indent=2
            )

        return {
            "index_path": str(
                index_path
            ),
            "metadata_path": str(
                metadata_path
            )
        }

    @classmethod
    def load_from_disk(
        cls,
        document_id: str,
        storage_dir: str = (
            "storage/vector_indexes"
        )
    ):
        storage_path = Path(
            storage_dir
        )

        index_path = (
            storage_path
            / f"{document_id}.faiss"
        )

        metadata_path = (
            storage_path
            / f"{document_id}.json"
        )

        if (
            not index_path.exists()
            or not metadata_path.exists()
        ):
            raise ValueError(
                "Persisted document index not found."
            )

        with metadata_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            payload = json.load(file)

        chunks = payload.get(
            "chunks",
            []
        )

        if not chunks:
            raise ValueError(
                "Persisted document contains no chunks."
            )

        chunk_metadata = payload.get(
            "chunk_metadata",
            [
                {}
                for _ in chunks
            ]
        )

        if len(chunk_metadata) != len(chunks):
            raise ValueError(
                "Persisted chunk metadata count "
                "does not match chunk count."
            )

        schema_version = payload.get(
            "schema_version",
            1
        )

        metric = payload.get(
            "metric",
            "l2"
        )

        stored_embedding_model = payload.get(
            "embedding_model"
        )

        current_embedding_model = (
            EmbeddingService.MODEL_NAME
        )

        index_is_current = (
            schema_version
            >= cls.STORAGE_SCHEMA_VERSION
            and metric == cls.METRIC_NAME
            and stored_embedding_model
            == current_embedding_model
        )

        if index_is_current:
            index = faiss.read_index(
                str(index_path)
            )

            vector_store = cls(
                dimension=index.d
            )

            vector_store.index = index
            vector_store.chunks = chunks
            vector_store.chunk_metadata = (
                chunk_metadata
            )

            return (
                vector_store,
                payload["metadata"]
            )

        # Migration is required when:
        # - the schema is old,
        # - the metric is not cosine,
        # - or the embedding model has changed.
        embedding_service = (
            EmbeddingService()
        )

        embeddings = (
            embedding_service.embed_texts(
                chunks
            )
        )

        vector_store = cls(
            dimension=embeddings.shape[1]
        )

        vector_store.add_embeddings(
            embeddings=embeddings,
            chunks=chunks,
            metadata=chunk_metadata
        )

        existing_metadata = payload.get(
            "metadata",
            {}
        )

        updated_metadata = {
            **existing_metadata,
            "embedding_dimension": int(
                embeddings.shape[1]
            ),
            "metric": cls.METRIC_NAME,
            "embedding_model": (
                current_embedding_model
            )
        }

        vector_store.save_to_disk(
            document_id=document_id,
            metadata=updated_metadata,
            storage_dir=storage_dir
        )

        return (
            vector_store,
            updated_metadata
        )
