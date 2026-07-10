import json

from app.models.document_models import DocumentAnalysis
from app.services.pdf_service import extract_text_from_pdf
from app.services.gemini_service import GeminiService
from app.services.hierarchical_summarizer import HierarchicalSummarizer
from app.services.indexing_service import IndexingService
from app.services.document_session_service import DocumentSessionService
from app.services.vector_store_service import VectorStoreService
from app.services.database_service import DatabaseService
from pathlib import Path


def analyze_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    return {
        "page_count": extracted_data["page_count"],
        "text": text,
        "text_length": len(text),
        "text_preview": text[:1000]
    }


def summarize_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    summarizer = HierarchicalSummarizer()
    summary_result = summarizer.summarize_long_text(text)

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": summary_result["chunk_count"],
        "summary": summary_result["final_summary"]
    }


def analyze_uploaded_pdf_structure(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    gemini_service = GeminiService()
    raw_response = gemini_service.analyze_document_structure(text)

    try:
        parsed_response = json.loads(raw_response)
    except json.JSONDecodeError:
        raise ValueError("AI response could not be parsed as valid JSON.")

    validated_analysis = DocumentAnalysis(**parsed_response)

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "analysis": validated_analysis
    }


def index_uploaded_pdf(file_bytes: bytes, filename: str) -> dict:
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
        "embedding_dimension": index_result["embedding_dimension"],
    }

    document_id = DocumentSessionService.create_session(
        vector_store=index_result["vector_store"],
        metadata=metadata,
    )

    saved_paths = index_result["vector_store"].save_to_disk(
        document_id=document_id,
        metadata=metadata,
    )

    document_record = {
        "document_id": document_id,
        "filename": filename,
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": index_result["embedding_dimension"],
        "index_path": saved_paths["index_path"],
        "metadata_path": saved_paths["metadata_path"],
        "status": index_result["status"],
        "index_size": index_result["index_size"],
    }

    DatabaseService.create_document(document_record)

    return document_record


def retrieve_from_uploaded_pdf(file_bytes: bytes, question: str) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    indexing_service = IndexingService()
    index_result = indexing_service.index_pages(
        extracted_data["pages"]
    )

    retrieved_chunks = indexing_service.search_text(
        query=question,
        top_k=5
    )

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": index_result["embedding_dimension"],
        "retrieved_chunks": retrieved_chunks
    }


def answer_question_from_uploaded_pdf(file_bytes: bytes, question: str) -> dict:
    retrieved_result = retrieve_from_uploaded_pdf(
        file_bytes=file_bytes,
        question=question
    )

    retrieved_chunks = retrieved_result["retrieved_chunks"]

    context = "\n\n".join(
        [item["chunk"] for item in retrieved_chunks]
    )

    gemini_service = GeminiService()
    answer = gemini_service.answer_question_with_context(
        question=question,
        context=context
    )

    return {
        "page_count": retrieved_result["page_count"],
        "text_length": retrieved_result["text_length"],
        "chunk_count": retrieved_result["chunk_count"],
        "retrieved_chunks": retrieved_chunks,
        "answer": answer
    }


def answer_question_from_session(document_id: str, question: str) -> dict:
    session = DocumentSessionService.get_session(document_id)

    if session is None:
        vector_store, metadata = VectorStoreService.load_from_disk(document_id)

        DocumentSessionService.restore_session(
            document_id=document_id,
            vector_store=vector_store,
            metadata=metadata
        )

        session = DocumentSessionService.get_session(document_id)

    vector_store = session["vector_store"]
    metadata = session["metadata"]

    indexing_service = IndexingService()
    indexing_service.vector_store = vector_store

    retrieved_chunks = indexing_service.search_text(
        query=question,
        top_k=5
    )

    context = "\n\n".join(
        [item["chunk"] for item in retrieved_chunks]
    )

    gemini_service = GeminiService()
    answer = gemini_service.answer_question_with_context(
        question=question,
        context=context
    )

    return {
        "document_id": document_id,
        "metadata": metadata,
        "retrieved_chunks": retrieved_chunks,
        "answer": answer
    }


def list_indexed_documents() -> list[dict]:
    return DatabaseService.list_documents()


def get_indexed_document(document_id: str) -> dict:
    document = DatabaseService.get_document(document_id)

    if document is None:
        raise ValueError("Document not found.")

    return document


def delete_indexed_document(document_id: str) -> dict:
    document = DatabaseService.get_document(document_id)

    if document is None:
        raise ValueError("Document not found.")

    index_path = Path(document["index_path"])
    metadata_path = Path(document["metadata_path"])

    if index_path.exists():
        index_path.unlink()

    if metadata_path.exists():
        metadata_path.unlink()

    DocumentSessionService.delete_session(document_id)
    DatabaseService.delete_document(document_id)

    return {
        "document_id": document_id,
        "filename": document["filename"],
        "status": "Document deleted successfully."
    }


def answer_question_from_multiple_documents(
    document_ids: list[str],
    question: str,
    top_k_per_document: int = 5,
    final_top_k: int = 6,
    max_distance: float = 1.45
) -> dict:
    if not document_ids:
        raise ValueError("At least one document ID is required.")

    all_results = []
    used_documents = []

    for document_id in document_ids:
        document = DatabaseService.get_document(document_id)

        if document is None:
            raise ValueError(f"Document not found: {document_id}")

        session = DocumentSessionService.get_session(document_id)

        if session is None:
            vector_store, metadata = VectorStoreService.load_from_disk(
                document_id
            )

            DocumentSessionService.restore_session(
                document_id=document_id,
                vector_store=vector_store,
                metadata=metadata
            )

            session = DocumentSessionService.get_session(document_id)

        indexing_service = IndexingService()
        indexing_service.vector_store = session["vector_store"]

        retrieved_chunks = indexing_service.search_text(
            query=question,
            top_k=top_k_per_document
        )

        for item in retrieved_chunks:
            all_results.append({
                **item,
                "document_id": document_id,
                "filename": document["filename"]
            })

        used_documents.append({
            "document_id": document_id,
            "filename": document["filename"]
        })

    sorted_results = sorted(
        all_results,
        key=lambda item: item["distance"]
    )

    ranked_results = [
        item
        for item in sorted_results
        if item["distance"] <= max_distance
    ][:final_top_k]

    if not ranked_results:
        raise ValueError(
            "No sufficiently relevant document context was found for this question."
        )

    context_parts = []

    for item in ranked_results:
        source_header = (
            f"Document: {item['filename']} | "
            f"Page: {item.get('page_number')}"
        )

        context_parts.append(
            f"{source_header}\n{item['chunk']}"
        )

    context = "\n\n---\n\n".join(context_parts)

    gemini_service = GeminiService()
    answer = gemini_service.answer_question_with_context(
        question=question,
        context=context
    )

    return {
        "question": question,
        "documents": used_documents,
        "retrieved_chunks": ranked_results,
        "answer": answer
    }
