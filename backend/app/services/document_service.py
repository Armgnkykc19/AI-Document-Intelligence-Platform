import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.config.retrieval_config import RetrievalConfig
from app.models.document_models import DocumentAnalysis
from app.services.database_service import DatabaseService
from app.services.document_session_service import DocumentSessionService
from app.services.gemini_service import GeminiService
from app.services.hierarchical_summarizer import HierarchicalSummarizer
from app.services.indexing_service import (
    IndexingService,
)
from app.services.pdf_service import extract_text_from_pdf
from app.services.reranker_service import RerankerService
from app.services.vector_store_service import VectorStoreService


class CitationValidationError(Exception):
    """Raised when the AI response contains invalid citation output."""


@lru_cache(maxsize=1)
def get_reranker_service() -> RerankerService:
    """
    Cross-Encoder modelini uygulama süreci boyunca yalnızca bir kez yükler.
    """
    return RerankerService()


def build_citation_context(
    retrieved_chunks: list[dict[str, Any]],
    default_document_id: str | None = None,
    default_filename: str | None = None,
) -> tuple[
    str,
    dict[str, dict[str, Any]],
    list[dict[str, Any]]
]:
    if not retrieved_chunks:
        raise ValueError(
            "Citation context cannot be created "
            "without retrieved chunks."
        )

    context_parts = []
    source_map = {}
    enriched_chunks = []

    for position, item in enumerate(
        retrieved_chunks,
        start=1
    ):
        source_id = f"S{position}"

        document_id = item.get(
            "document_id",
            default_document_id
        )

        filename = item.get(
            "filename",
            default_filename
        )

        page_number = item.get("page_number")
        chunk_index = item.get("index")

        page_label = (
            str(page_number)
            if page_number is not None
            else "Unknown"
        )

        filename_label = (
            filename
            if filename
            else "Uploaded document"
        )

        source_map[source_id] = {
            "source_id": source_id,
            "document_id": document_id,
            "filename": filename,
            "page_number": page_number,
            "chunk_index": chunk_index,
            "similarity": item.get("similarity"),
            "reranker_score": item.get(
                "reranker_score"
            ),
            "preview": item["chunk"][:500],
        }

        enriched_chunks.append({
            **item,
            "source_id": source_id,
        })

        context_parts.append(
            f"[{source_id}]\n"
            f"Document: {filename_label}\n"
            f"Page: {page_label}\n"
            f"Content:\n{item['chunk']}"
        )

    citation_context = "\n\n---\n\n".join(
        context_parts
    )

    return (
        citation_context,
        source_map,
        enriched_chunks
    )


def extract_used_citations(
    answer: str,
    source_map: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    if not answer or not answer.strip():
        raise CitationValidationError(
            "AI answer cannot be empty."
        )

    cited_source_ids = re.findall(
        r"\[(S\d+)\]",
        answer
    )

    unique_source_ids = list(
        dict.fromkeys(cited_source_ids)
    )

    invalid_source_ids = [
        source_id
        for source_id in unique_source_ids
        if source_id not in source_map
    ]

    if invalid_source_ids:
        raise CitationValidationError(
            "AI answer contains invalid citation identifiers: "
            + ", ".join(invalid_source_ids)
        )

    no_answer_messages = {
        (
            "The document does not provide enough "
            "information to answer this question."
        ),
        (
            "The documents do not provide enough "
            "information to answer this question."
        ),
    }

    normalized_answer = answer.strip()

    if normalized_answer in no_answer_messages:
        return []

    if not unique_source_ids:
        raise CitationValidationError(
            "AI answer did not include any valid citations."
        )

    return [
        source_map[source_id]
        for source_id in unique_source_ids
    ]


def compress_retrieved_context(
    candidates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Removes weak trailing chunks before the context is sent to Gemini.

    The confidence threshold determines whether the question is
    answerable. This function performs a different task: it keeps
    only chunks that are sufficiently close to the strongest result.
    """
    if not candidates:
        raise ValueError(
            "No retrieved context is available for compression."
        )

    sorted_candidates = sorted(
        candidates,
        key=lambda item: item["similarity"],
        reverse=True,
    )

    strongest_similarity = float(
        sorted_candidates[0]["similarity"]
    )

    relative_threshold = (
        strongest_similarity
        * RetrievalConfig.CONTEXT_RELATIVE_SCORE_RATIO
    )

    compressed_candidates = [
        item
        for item in sorted_candidates
        if float(item["similarity"]) >= relative_threshold
    ]

    return compressed_candidates[
        :RetrievalConfig.FINAL_TOP_K
    ]


def prepare_retrieved_context(
    question: str,
    candidates: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Cosine retrieval sonuçlarını doğrular ve gerekiyorsa reranker ile sıralar.

    Karar mekanizması:
    1. Aday yoksa cevap üretme.
    2. En yüksek cosine similarity güven eşiğinin altındaysa cevap üretme.
    3. Yeterli bağlam varsa Cross-Encoder ile yeniden sırala.
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not candidates:
        raise ValueError(
            "No relevant document context was found."
        )

    cosine_candidates = sorted(
        candidates,
        key=lambda item: item["similarity"],
        reverse=True,
    )

    strongest_similarity = float(
        cosine_candidates[0]["similarity"]
    )

    if (
        strongest_similarity
        < RetrievalConfig.MIN_ANSWER_SIMILARITY
    ):
        raise ValueError(
            "The indexed documents do not contain enough "
            "relevant information to answer this question reliably."
        )

    if RetrievalConfig.USE_RERANKER:
        reranker_service = get_reranker_service()

        reranked_candidates = reranker_service.rerank(
            question=question,
            candidates=cosine_candidates,
            top_k=RetrievalConfig.FINAL_TOP_K,
        )

        return reranked_candidates

    return compress_retrieved_context(
        cosine_candidates
    )


def analyze_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    return {
        "page_count": extracted_data["page_count"],
        "text": text,
        "text_length": len(text),
        "text_preview": text[:1000],
    }


def summarize_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    summarizer = HierarchicalSummarizer()
    summary_result = summarizer.summarize_long_text(
        text
    )

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": summary_result["chunk_count"],
        "summary": summary_result["final_summary"],
    }


def analyze_uploaded_pdf_structure(
    file_bytes: bytes,
) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    gemini_service = GeminiService()
    raw_response = (
        gemini_service.analyze_document_structure(
            text
        )
    )

    try:
        parsed_response = json.loads(raw_response)
    except json.JSONDecodeError as error:
        raise ValueError(
            "AI response could not be parsed as valid JSON."
        ) from error

    validated_analysis = DocumentAnalysis(
        **parsed_response
    )

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "analysis": validated_analysis,
    }


def index_uploaded_pdf(
    file_bytes: bytes,
    filename: str,
) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    indexing_service = IndexingService()

    index_result = indexing_service.index_pages(
        extracted_data["pages"]
    )

    metadata = {
        "filename": filename,
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": (
            index_result["embedding_dimension"]
        ),
        "metric": index_result["metric"],
    }

    document_id = (
        DocumentSessionService.create_session(
            vector_store=index_result[
                "vector_store"
            ],
            metadata=metadata,
        )
    )

    saved_paths = (
        index_result["vector_store"].save_to_disk(
            document_id=document_id,
            metadata=metadata,
        )
    )

    document_record = {
        "document_id": document_id,
        "filename": filename,
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": (
            index_result["embedding_dimension"]
        ),
        "index_path": saved_paths["index_path"],
        "metadata_path": saved_paths[
            "metadata_path"
        ],
        "status": index_result["status"],
        "index_size": index_result["index_size"],
    }

    DatabaseService.create_document(
        document_record
    )

    return document_record


def retrieve_from_uploaded_pdf(
    file_bytes: bytes,
    question: str,
) -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    extracted_data = extract_text_from_pdf(
        file_bytes
    )

    text = extracted_data["text"]

    indexing_service = IndexingService()

    index_result = indexing_service.index_pages(
        extracted_data["pages"]
    )

    retrieved_chunks = (
        indexing_service.search_text(
            query=question,
            top_k=(
                RetrievalConfig.CANDIDATE_TOP_K
            ),
        )
    )

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": (
            index_result["embedding_dimension"]
        ),
        "metric": index_result["metric"],
        "retrieved_chunks": retrieved_chunks,
    }


def answer_question_from_uploaded_pdf(
    file_bytes: bytes,
    question: str,
    filename: str | None = None,
) -> dict:
    retrieved_result = retrieve_from_uploaded_pdf(
        file_bytes=file_bytes,
        question=question,
    )

    retrieved_chunks = prepare_retrieved_context(
        question=question,
        candidates=retrieved_result[
            "retrieved_chunks"
        ],
    )

    (
        citation_context,
        source_map,
        enriched_chunks
    ) = build_citation_context(
        retrieved_chunks=retrieved_chunks,
        default_filename=filename,
    )

    gemini_service = GeminiService()

    answer = (
        gemini_service.answer_question_with_citations(
            question=question,
            citation_context=citation_context,
        )
    )

    citations = extract_used_citations(
        answer=answer,
        source_map=source_map,
    )

    return {
        "page_count": retrieved_result[
            "page_count"
        ],
        "text_length": retrieved_result[
            "text_length"
        ],
        "chunk_count": retrieved_result[
            "chunk_count"
        ],
        "retrieved_chunks": enriched_chunks,
        "citations": citations,
        "answer": answer,
    }


def answer_question_from_session(
    document_id: str,
    question: str,
) -> dict:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    document = DatabaseService.get_document(
        document_id
    )

    if document is None:
        raise ValueError("Document not found.")

    session = DocumentSessionService.get_session(
        document_id
    )

    if session is None:
        vector_store, metadata = (
            VectorStoreService.load_from_disk(
                document_id
            )
        )

        DocumentSessionService.restore_session(
            document_id=document_id,
            vector_store=vector_store,
            metadata=metadata,
        )

        session = (
            DocumentSessionService.get_session(
                document_id
            )
        )

    if session is None:
        raise ValueError(
            "Document session could not be restored."
        )

    vector_store = session["vector_store"]
    metadata = session["metadata"]

    indexing_service = IndexingService()
    indexing_service.vector_store = vector_store

    candidates = indexing_service.search_text(
        query=question,
        top_k=RetrievalConfig.CANDIDATE_TOP_K,
    )

    retrieved_chunks = prepare_retrieved_context(
        question=question,
        candidates=candidates,
    )

    (
        citation_context,
        source_map,
        enriched_chunks
    ) = build_citation_context(
        retrieved_chunks=retrieved_chunks,
        default_document_id=document_id,
        default_filename=metadata.get(
            "filename",
            document["filename"]
        ),
    )

    gemini_service = GeminiService()

    answer = (
        gemini_service.answer_question_with_citations(
            question=question,
            citation_context=citation_context,
        )
    )

    citations = extract_used_citations(
        answer=answer,
        source_map=source_map,
    )

    return {
        "document_id": document_id,
        "metadata": metadata,
        "retrieved_chunks": enriched_chunks,
        "citations": citations,
        "answer": answer,
    }


def list_indexed_documents() -> list[dict]:
    return DatabaseService.list_documents()


def get_indexed_document(document_id: str,) -> dict:
    document = DatabaseService.get_document(
        document_id
    )
    if document is None:
        raise ValueError("Document not found.")

    return document


def delete_indexed_document(
    document_id: str,
) -> dict:
    document = DatabaseService.get_document(
        document_id
    )

    if document is None:
        raise ValueError("Document not found.")

    index_path = Path(document["index_path"])
    metadata_path = Path(
        document["metadata_path"]
    )

    if index_path.exists():
        index_path.unlink()

    if metadata_path.exists():
        metadata_path.unlink()

    DocumentSessionService.delete_session(
        document_id
    )

    DatabaseService.delete_document(
        document_id
    )

    return {
        "document_id": document_id,
        "filename": document["filename"],
        "status": (
            "Document deleted successfully."
        ),
    }


def retrieve_from_multiple_documents(
    document_ids: list[str],
    question: str,
    indexing_service: IndexingService | None = None,
) -> list[dict]:
    """
    Retrieves and ranks chunks across multiple indexed documents
    without generating an AI answer.

    Duplicate database records with the same filename are ignored.
    The first occurrence of each filename is used.
    """

    if not document_ids:
        raise ValueError(
            "At least one document ID is required."
        )

    if not question or not question.strip():
        raise ValueError(
            "Question cannot be empty."
        )

    if indexing_service is None:
        indexing_service = IndexingService()

    unique_document_ids = list(
        dict.fromkeys(document_ids)
    )

    unique_documents: list[dict] = []
    seen_filenames: set[str] = set()

    for document_id in unique_document_ids:
        document = DatabaseService.get_document(
            document_id
        )

        if document is None:
            raise ValueError(
                f"Document not found: {document_id}"
            )

        filename = document["filename"].strip()
        normalized_filename = filename.lower()

        if normalized_filename in seen_filenames:
            continue

        seen_filenames.add(normalized_filename)
        unique_documents.append(document)

    if not unique_documents:
        raise ValueError(
            "No indexed documents are available for retrieval."
        )

    all_results: list[dict] = []

    for document in unique_documents:
        document_id = document["document_id"]

        session = DocumentSessionService.get_session(
            document_id
        )

        if session is None:
            vector_store, metadata = (
                VectorStoreService.load_from_disk(
                    document_id
                )
            )

            DocumentSessionService.restore_session(
                document_id=document_id,
                vector_store=vector_store,
                metadata=metadata,
            )

            session = DocumentSessionService.get_session(
                document_id
            )

        if session is None:
            raise ValueError(
                "Document session could not be restored: "
                f"{document_id}"
            )

        indexing_service.vector_store = (
            session["vector_store"]
        )

        document_results = indexing_service.search_text(
            query=question,
            top_k=RetrievalConfig.CANDIDATE_TOP_K,
        )

        for item in document_results:
            all_results.append({
                **item,
                "document_id": document_id,
                "filename": document["filename"],
            })

    if not all_results:
        return []

    return sorted(
        all_results,
        key=lambda item: item["similarity"],
        reverse=True,
    )[:RetrievalConfig.CANDIDATE_TOP_K]


def answer_question_from_multiple_documents(
    document_ids: list[str],
    question: str,
) -> dict:
    if not document_ids:
        raise ValueError(
            "At least one document ID is required."
        )

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    unique_document_ids = list(
        dict.fromkeys(document_ids)
    )

    all_results = []
    used_documents = []

    for document_id in unique_document_ids:
        document = DatabaseService.get_document(
            document_id
        )

        if document is None:
            raise ValueError(
                f"Document not found: {document_id}"
            )

        session = (
            DocumentSessionService.get_session(
                document_id
            )
        )

        if session is None:
            vector_store, metadata = (
                VectorStoreService.load_from_disk(
                    document_id
                )
            )

            DocumentSessionService.restore_session(
                document_id=document_id,
                vector_store=vector_store,
                metadata=metadata,
            )

            session = (
                DocumentSessionService.get_session(
                    document_id
                )
            )

        if session is None:
            raise ValueError(
                f"Document session could not be restored: "
                f"{document_id}"
            )

        indexing_service = IndexingService()

        indexing_service.vector_store = (
            session["vector_store"]
        )

        document_results = (
            indexing_service.search_text(
                query=question,
                top_k=(
                    RetrievalConfig.CANDIDATE_TOP_K
                ),
            )
        )

        for item in document_results:
            all_results.append({
                **item,
                "document_id": document_id,
                "filename": document["filename"],
            })

        used_documents.append({
            "document_id": document_id,
            "filename": document["filename"],
        })

        cosine_candidates = sorted(
            all_results,
            key=lambda item: item["similarity"],
            reverse=True,
        )[:RetrievalConfig.CANDIDATE_TOP_K]

    ranked_results = prepare_retrieved_context(
        question=question,
        candidates=cosine_candidates,
    )

    (
        citation_context,
        source_map,
        enriched_results
    ) = build_citation_context(
        retrieved_chunks=ranked_results,
    )

    gemini_service = GeminiService()

    answer = (
        gemini_service.answer_question_with_citations(
            question=question,
            citation_context=citation_context,
        )
    )

    citations = extract_used_citations(
        answer=answer,
        source_map=source_map,
    )

    return {
        "question": question,
        "documents": used_documents,
        "retrieved_chunks": enriched_results,
        "citations": citations,
        "answer": answer,
    }
