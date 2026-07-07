import faiss
import numpy as np


class VectorStoreService:
    def __init__(self, dimension: int):
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.chunks = []

    def add_embeddings(self, embeddings, chunks):
        vectors = np.array(embeddings).astype("float32")

        self.index.add(vectors)
        self.chunks.extend(chunks)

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

            results.append({
                "chunk": self.chunks[index],
                "distance": float(distance),
                "index": int(index)
            })

        return results
