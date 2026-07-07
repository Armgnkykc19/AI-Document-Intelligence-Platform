from app.services.embedding_service import EmbeddingService
from app.services.text_chunk_service import TextChunkService
from app.services.vector_store_service import VectorStoreService


class IndexingService:
    def __init__(self):
        self.embedding_service = EmbeddingService()

    def index_text(self, text: str) -> dict:
        chunks = TextChunkService.split_text(
            text,
            chunk_size=1500,
            overlap=200
        )

        embeddings = []

        for chunk in chunks:
            embedding = self.embedding_service.embed_text(chunk)
            embeddings.append(embedding)

        embedding_dimension = len(embeddings[0])

        vector_store = VectorStoreService(dimension=embedding_dimension)

        index_info = vector_store.add_embeddings(
            embeddings=embeddings,
            chunks=chunks
        )

        return {
            "chunk_count": len(chunks),
            "embedding_dimension": embedding_dimension,
            "index_size": index_info["index_size"],
            "status": "Indexed successfully"
        }
