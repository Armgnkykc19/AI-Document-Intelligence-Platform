from app.services.embedding_service import EmbeddingService
from app.services.text_chunk_service import TextChunkService
from app.services.vector_store_service import VectorStoreService
from app.services.chunk_quality_service import ChunkQualityService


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
        skipped_chunk_count = 0

        for page in pages:
            page_text = page.get("text", "").strip()

            if not page_text:
                continue

            page_chunks = TextChunkService.split_text(
                page_text,
                chunk_size=1500,
                overlap=200
            )

            for chunk in page_chunks:
                if not ChunkQualityService.is_indexable(chunk):
                    skipped_chunk_count += 1
                    continue

                chunks.append(chunk)
                chunk_metadata.append({
                    "page_number": page["page"]
                })

        index_result = self._create_index(
            chunks=chunks,
            metadata=chunk_metadata
        )

        index_result["skipped_chunk_count"] = skipped_chunk_count

        return index_result

    def _create_index(
        self,
        chunks: list[str],
        metadata: list[dict]
    ) -> dict:
        if not chunks:
            raise ValueError("No text chunks were created.")

        if len(chunks) != len(metadata):
            raise ValueError(
                "Chunk count must match metadata count."
            )

        # Bütün chunk'ları tek batch içinde embed eder.
        embeddings = self.embedding_service.embed_texts(chunks)

        embedding_dimension = embeddings.shape[1]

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
            "metric": index_info["metric"],
            "vector_store": self.vector_store,
            "status": "Indexed successfully"
        }

    def search_text(
        self,
        query: str,
        top_k: int = 5
    ) -> list[dict]:
        if self.vector_store is None:
            raise ValueError(
                "Vector store is not initialized. "
                "Index a document first."
            )

        query_embedding = self.embedding_service.embed_text(query)

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k
        )
