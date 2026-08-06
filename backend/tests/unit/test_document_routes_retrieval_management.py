import numpy as np
import pytest
from fastapi import HTTPException

import app.routes.document_routes as routes_module
from app.models.document_models import DocumentQuestionRequest
from app.services.document_service import (
    CitationValidationError,
)
from app.services.gemini_service import AIServiceError


@pytest.mark.asyncio
async def test_embedding_returns_embedding_information(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        content=b"pdf-content",
        filename="embedding.pdf",
    )

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf",
        lambda file_bytes: {
            "text": "A" * 1500,
            "text_length": 1500,
        },
    )

    class FakeEmbeddingService:
        MODEL_NAME = "fake-embedding-model"

        def embed_text(self, text):
            assert text == "A" * 1000

            return np.array(
                [3.0, 4.0, 0.0],
                dtype=np.float32,
            )

    monkeypatch.setattr(
        routes_module,
        "EmbeddingService",
        FakeEmbeddingService,
    )

    result = await routes_module.test_embedding(
        file
    )

    assert result == {
        "filename": "embedding.pdf",
        "text_length": 1500,
        "embedding_model": "fake-embedding-model",
        "embedding_dimension": 3,
        "embedding_norm": 5.0,
        "embedding_preview": [
            3.0,
            4.0,
            0.0,
        ],
    }


@pytest.mark.asyncio
async def test_embedding_converts_value_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_value_error(file_bytes):
        raise ValueError(
            "Text extraction failed."
        )

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.test_embedding(file)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "Text extraction failed."
    )


@pytest.mark.asyncio
async def test_index_document_returns_index_information(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        content=b"pdf-content",
        filename="indexed.pdf",
    )

    captured = {}

    def fake_index_uploaded_pdf(
        file_bytes,
        filename,
    ):
        captured["file_bytes"] = file_bytes
        captured["filename"] = filename

        return {
            "document_id": "doc-123",
            "filename": "indexed.pdf",
            "page_count": 4,
            "text_length": 2500,
            "chunk_count": 8,
            "embedding_dimension": 384,
            "index_size": 8,
            "status": "indexed",
            "index_path": "indexes/doc-123.faiss",
            "metadata_path": "indexes/doc-123.json",
        }

    monkeypatch.setattr(
        routes_module,
        "index_uploaded_pdf",
        fake_index_uploaded_pdf,
    )

    result = await routes_module.index_document(
        file
    )

    assert captured == {
        "file_bytes": b"pdf-content",
        "filename": "indexed.pdf",
    }

    assert result == {
        "document_id": "doc-123",
        "filename": "indexed.pdf",
        "page_count": 4,
        "text_length": 2500,
        "chunk_count": 8,
        "embedding_dimension": 384,
        "index_size": 8,
        "status": "indexed",
        "index_path": "indexes/doc-123.faiss",
        "metadata_path": "indexes/doc-123.json",
    }


@pytest.mark.asyncio
async def test_index_document_converts_value_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_value_error(
        file_bytes,
        filename,
    ):
        raise ValueError(
            "Document could not be indexed."
        )

    monkeypatch.setattr(
        routes_module,
        "index_uploaded_pdf",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.index_document(file)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "Document could not be indexed."
    )


@pytest.mark.asyncio
async def test_retrieve_document_returns_clean_results(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        filename="retrieval.pdf",
    )

    monkeypatch.setattr(
        routes_module,
        "retrieve_from_uploaded_pdf",
        lambda file_bytes, question: {
            "metric": "cosine_similarity",
            "retrieved_chunks": [
                {
                    "index": 4,
                    "page_number": 2,
                    "similarity": 0.91,
                    "distance": 0.09,
                    "chunk": "A" * 800,
                },
                {
                    "index": 7,
                    "similarity": 0.82,
                    "distance": 0.18,
                    "chunk": "Second result",
                },
            ],
        },
    )

    result = await routes_module.retrieve_document(
        file=file,
        question="What is the result?",
    )

    assert result == {
        "filename": "retrieval.pdf",
        "metric": "cosine_similarity",
        "retrieved_count": 2,
        "retrieved_chunks": [
            {
                "rank": 1,
                "chunk_index": 4,
                "page_number": 2,
                "similarity": 0.91,
                "distance": 0.09,
                "preview": "A" * 700,
            },
            {
                "rank": 2,
                "chunk_index": 7,
                "page_number": None,
                "similarity": 0.82,
                "distance": 0.18,
                "preview": "Second result",
            },
        ],
    }


@pytest.mark.asyncio
async def test_retrieve_document_converts_value_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_value_error(
        file_bytes,
        question,
    ):
        raise ValueError(
            "Question cannot be empty."
        )

    monkeypatch.setattr(
        routes_module,
        "retrieve_from_uploaded_pdf",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.retrieve_document(
            file=file,
            question="Question",
        )

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "Question cannot be empty."
    )


@pytest.mark.asyncio
async def test_ask_documents_returns_clean_sources(
    monkeypatch,
):
    request = DocumentQuestionRequest(
        document_ids=[
            "doc-1",
            "doc-2",
        ],
        question="What happened?",
    )

    monkeypatch.setattr(
        routes_module,
        "answer_question_from_multiple_documents",
        lambda document_ids, question: {
            "question": question,
            "documents": [
                {
                    "document_id": "doc-1",
                    "filename": "first.pdf",
                },
                {
                    "document_id": "doc-2",
                    "filename": "second.pdf",
                },
            ],
            "answer": "The answer [S1].",
            "citations": [
                {
                    "source_id": "S1",
                    "document_id": "doc-1",
                    "filename": "first.pdf",
                    "page_number": 2,
                    "chunk_index": 3,
                    "similarity": 0.95,
                    "reranker_score": 8.7,
                    "preview": "A" * 500,
                },
            ],
            "retrieved_chunks": [
                {
                    "source_id": "S1",
                    "document_id": "doc-1",
                    "filename": "first.pdf",
                    "index": 3,
                    "page_number": 2,
                    "similarity": 0.95,
                    "distance": 0.05,
                    "reranker_score": 8.7,
                    "chunk": "A" * 700,
                },
                {
                    "source_id": "S2",
                    "document_id": "doc-2",
                    "filename": "second.pdf",
                    "index": 5,
                    "similarity": 0.88,
                    "distance": 0.12,
                    "chunk": "Second source",
                },
            ],
        },
    )

    result = await routes_module.ask_documents(
        request
    )

    assert result == {
        "question": "What happened?",
        "documents": [
            {
                "document_id": "doc-1",
                "filename": "first.pdf",
            },
            {
                "document_id": "doc-2",
                "filename": "second.pdf",
            },
        ],
        "answer": "The answer [S1].",
        "citations": [
            {
                "source_id": "S1",
                "document_id": "doc-1",
                "filename": "first.pdf",
                "page_number": 2,
                "chunk_index": 3,
                "similarity": 0.95,
                "reranker_score": 8.7,
                "preview": "A" * 500,
            },
        ],
        "sources": [
            {
                "rank": 1,
                "source_id": "S1",
                "document_id": "doc-1",
                "filename": "first.pdf",
                "chunk_index": 3,
                "page_number": 2,
                "similarity": 0.95,
                "distance": 0.05,
                "reranker_score": 8.7,
                "preview": "A" * 600,
            },
            {
                "rank": 2,
                "source_id": "S2",
                "document_id": "doc-2",
                "filename": "second.pdf",
                "chunk_index": 5,
                "page_number": None,
                "similarity": 0.88,
                "distance": 0.12,
                "reranker_score": None,
                "preview": "Second source",
            },
        ],
    }


@pytest.mark.asyncio
async def test_ask_documents_converts_citation_error(
    monkeypatch,
):
    request = DocumentQuestionRequest(
        document_ids=["doc-1"],
        question="Question",
    )

    def raise_citation_error(
        document_ids,
        question,
    ):
        raise CitationValidationError(
            "Invalid citation."
        )

    monkeypatch.setattr(
        routes_module,
        "answer_question_from_multiple_documents",
        raise_citation_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.ask_documents(request)

    assert exc_info.value.status_code == 502
    assert exc_info.value.detail == (
        "Invalid citation."
    )


@pytest.mark.asyncio
async def test_ask_documents_converts_ai_error(
    monkeypatch,
):
    request = DocumentQuestionRequest(
        document_ids=["doc-1"],
        question="Question",
    )

    def raise_ai_error(
        document_ids,
        question,
    ):
        raise AIServiceError(
            "AI failed."
        )

    monkeypatch.setattr(
        routes_module,
        "answer_question_from_multiple_documents",
        raise_ai_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.ask_documents(request)

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == "AI failed."


@pytest.mark.asyncio
async def test_ask_documents_returns_404_for_missing_document(
    monkeypatch,
):
    request = DocumentQuestionRequest(
        document_ids=["missing"],
        question="Question",
    )

    def raise_value_error(
        document_ids,
        question,
    ):
        raise ValueError(
            "Document not found: missing"
        )

    monkeypatch.setattr(
        routes_module,
        "answer_question_from_multiple_documents",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.ask_documents(request)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == (
        "Document not found: missing"
    )


@pytest.mark.asyncio
async def test_ask_documents_returns_422_for_other_value_error(
    monkeypatch,
):
    request = DocumentQuestionRequest(
        document_ids=["doc-1"],
        question="Question",
    )

    def raise_value_error(
        document_ids,
        question,
    ):
        raise ValueError(
            "Question is invalid."
        )

    monkeypatch.setattr(
        routes_module,
        "answer_question_from_multiple_documents",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.ask_documents(request)

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail == (
        "Question is invalid."
    )


def test_list_documents_returns_documents(
    monkeypatch,
):
    monkeypatch.setattr(
        routes_module,
        "list_indexed_documents",
        lambda: [
            {
                "document_id": "doc-1",
                "filename": "file.pdf",
            }
        ],
    )

    result = routes_module.list_documents()

    assert result == {
        "documents": [
            {
                "document_id": "doc-1",
                "filename": "file.pdf",
            }
        ],
    }


def test_get_document_returns_document(
    monkeypatch,
):
    monkeypatch.setattr(
        routes_module,
        "get_indexed_document",
        lambda document_id: {
            "document_id": document_id,
            "filename": "file.pdf",
        },
    )

    result = routes_module.get_document(
        "doc-1"
    )

    assert result == {
        "document_id": "doc-1",
        "filename": "file.pdf",
    }


def test_get_document_converts_value_error(
    monkeypatch,
):
    def raise_value_error(document_id):
        raise ValueError(
            "Document not found."
        )

    monkeypatch.setattr(
        routes_module,
        "get_indexed_document",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        routes_module.get_document("missing")

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == (
        "Document not found."
    )


def test_delete_document_returns_result(
    monkeypatch,
):
    monkeypatch.setattr(
        routes_module,
        "delete_indexed_document",
        lambda document_id: {
            "document_id": document_id,
            "status": "deleted",
        },
    )

    result = routes_module.delete_document(
        "doc-1"
    )

    assert result == {
        "document_id": "doc-1",
        "status": "deleted",
    }


def test_delete_document_converts_value_error(
    monkeypatch,
):
    def raise_value_error(document_id):
        raise ValueError(
            "Document not found."
        )

    monkeypatch.setattr(
        routes_module,
        "delete_indexed_document",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        routes_module.delete_document("missing")

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == (
        "Document not found."
    )
