import json
from pathlib import Path

import faiss
import numpy as np


class VectorStoreService:
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.chunks = []
        self.chunk_metadata = []

    def add_embeddings(self, embeddings, chunks, metadata=None):
        vectors = np.array(embeddings).astype("float32")

        self.index.add(vectors)
        self.chunks.extend(chunks)

        if metadata is None:
            metadata = [{} for _ in chunks]

        self.chunk_metadata.extend(metadata)

        return {
            "index_size": self.index.ntotal,
            "dimension": self.dimension
        }

    def search(self, query_embedding, top_k: int = 5):
        query_vector = np.array([query_embedding]).astype("float32")

        distances, indices = self.index.search(query_vector, top_k)

        results = []

        for distance, index in zip(distances[0], indices[0]):
            if index == -1:
                continue

            metadata = self.chunk_metadata[index] if index < len(self.chunk_metadata) else {}

            results.append({
                "chunk": self.chunks[index],
                "distance": float(distance),
                "index": int(index),
                "page_number": metadata.get("page_number")
            })

        return results

    def save_to_disk(
        self,
        document_id: str,
        metadata: dict,
        storage_dir: str = "storage/vector_indexes"
    ):
        storage_path = Path(storage_dir)
        storage_path.mkdir(parents=True, exist_ok=True)

        index_path = storage_path / f"{document_id}.faiss"
        metadata_path = storage_path / f"{document_id}.json"

        faiss.write_index(self.index, str(index_path))

        payload = {
            "metadata": metadata,
            "chunks": self.chunks,
            "chunk_metadata": self.chunk_metadata
        }

        with open(metadata_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

        return {
            "index_path": str(index_path),
            "metadata_path": str(metadata_path)
        }

    @classmethod
    def load_from_disk(
        cls,
        document_id: str,
        storage_dir: str = "storage/vector_indexes"
    ):
        storage_path = Path(storage_dir)

        index_path = storage_path / f"{document_id}.faiss"
        metadata_path = storage_path / f"{document_id}.json"

        if not index_path.exists() or not metadata_path.exists():
            raise ValueError("Persisted document index not found.")

        index = faiss.read_index(str(index_path))

        with open(metadata_path, "r", encoding="utf-8") as file:
            payload = json.load(file)

        vector_store = cls(dimension=index.d)
        vector_store.index = index
        vector_store.chunks = payload["chunks"]

        vector_store.chunk_metadata = payload.get(
            "chunk_metadata",
            [{} for _ in vector_store.chunks]
        )

        return vector_store, payload["metadata"]
