from app.services.embedding_service import EmbeddingService
from app.services.text_chunk_service import TextChunkService
from app.services.vector_store_service import VectorStoreService


class IndexingService:
    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = None

    def index_text(self, text: str) -> dict:
        chunks = TextChunkService.split_text(
            text,
            chunk_size=1500,
            overlap=200
        )

        return self._create_index(
            chunks=chunks,
            metadata=[{} for _ in chunks]
        )

    def index_pages(self, pages: list[dict]) -> dict:
        chunks = []
        chunk_metadata = []

        for page in pages:
            page_chunks = TextChunkService.split_text(
                page["text"],
                chunk_size=1500,
                overlap=200
            )

            for chunk in page_chunks:
                chunks.append(chunk)
                chunk_metadata.append({
                    "page_number": page["page"]
                })

        return self._create_index(
            chunks=chunks,
            metadata=chunk_metadata
        )

    def _create_index(self, chunks: list[str], metadata: list[dict]) -> dict:
        if not chunks:
            raise ValueError("No text chunks were created.")

        embeddings = [
            self.embedding_service.embed_text(chunk)
            for chunk in chunks
        ]

        embedding_dimension = len(embeddings[0])

        self.vector_store = VectorStoreService(
            dimension=embedding_dimension
        )

        index_info = self.vector_store.add_embeddings(
            embeddings=embeddings,
            chunks=chunks,
            metadata=metadata
        )

        return {
            "chunk_count": len(chunks),
            "embedding_dimension": embedding_dimension,
            "index_size": index_info["index_size"],
            "vector_store": self.vector_store,
            "status": "Indexed successfully"
        }

    def search_text(self, query: str, top_k: int = 5):
        if self.vector_store is None:
            raise ValueError(
                "Vector store is not initialized. Index a document first."
            )

        query_embedding = self.embedding_service.embed_text(query)

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
