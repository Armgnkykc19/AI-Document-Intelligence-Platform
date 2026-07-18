import pytest
from fastapi import HTTPException

import app.routes.document_routes as routes_module
from app.services.gemini_service import AIServiceError


def test_validate_pdf_accepts_pdf(
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    routes_module.validate_pdf(file)


def test_validate_pdf_rejects_non_pdf(
    non_pdf_upload,
):
    with pytest.raises(HTTPException) as exc_info:
        routes_module.validate_pdf(non_pdf_upload)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "Only PDF files are supported."
    )


@pytest.mark.asyncio
async def test_upload_document_returns_file_information(
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        content=b"123456",
        filename="report.pdf",
    )

    result = await routes_module.upload_document(file)

    assert result == {
        "filename": "report.pdf",
        "content_type": "application/pdf",
        "size_bytes": 6,
        "message": "PDF file uploaded successfully.",
    }


@pytest.mark.asyncio
async def test_extract_text_returns_analysis(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        content=b"pdf-content",
        filename="report.pdf",
    )

    captured = {}

    def fake_analyze_uploaded_pdf(file_content):
        captured["file_content"] = file_content

        return {
            "page_count": 3,
            "text_preview": "Preview",
            "text_length": 1200,
        }

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf",
        fake_analyze_uploaded_pdf,
    )

    result = await routes_module.extract_text(file)

    assert captured["file_content"] == b"pdf-content"
    assert result == {
        "filename": "report.pdf",
        "page_count": 3,
        "text_preview": "Preview",
        "text_length": 1200,
    }


def test_test_ai_connection_returns_message(
    monkeypatch,
):
    class FakeGeminiService:
        def test_connection(self):
            return "Gemini connection successful."

    monkeypatch.setattr(
        routes_module,
        "GeminiService",
        FakeGeminiService,
    )

    result = routes_module.test_ai_connection()

    assert result == {
        "message": "Gemini connection successful.",
    }


def test_test_ai_connection_converts_service_error(
    monkeypatch,
):
    class FakeGeminiService:
        def test_connection(self):
            raise AIServiceError(
                "Gemini is unavailable."
            )

    monkeypatch.setattr(
        routes_module,
        "GeminiService",
        FakeGeminiService,
    )

    with pytest.raises(HTTPException) as exc_info:
        routes_module.test_ai_connection()

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == (
        "Gemini is unavailable."
    )


@pytest.mark.asyncio
async def test_summarize_document_returns_result(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        content=b"pdf",
        filename="summary.pdf",
    )

    monkeypatch.setattr(
        routes_module,
        "summarize_uploaded_pdf",
        lambda file_bytes: {
            "page_count": 2,
            "text_length": 500,
            "chunk_count": 3,
            "summary": "Document summary",
        },
    )

    result = await routes_module.summarize_document(
        file
    )

    assert result == {
        "filename": "summary.pdf",
        "page_count": 2,
        "text_length": 500,
        "chunk_count": 3,
        "summary": "Document summary",
    }


@pytest.mark.asyncio
async def test_summarize_document_converts_ai_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_ai_error(file_bytes):
        raise AIServiceError(
            "Summary generation failed."
        )

    monkeypatch.setattr(
        routes_module,
        "summarize_uploaded_pdf",
        raise_ai_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.summarize_document(file)

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == (
        "Summary generation failed."
    )


@pytest.mark.asyncio
async def test_summarize_document_converts_value_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_value_error(file_bytes):
        raise ValueError(
            "No extractable text found."
        )

    monkeypatch.setattr(
        routes_module,
        "summarize_uploaded_pdf",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.summarize_document(file)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "No extractable text found."
    )


@pytest.mark.asyncio
async def test_analyze_document_returns_result(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory(
        filename="analysis.pdf",
    )

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf_structure",
        lambda file_bytes: {
            "page_count": 4,
            "text_length": 900,
            "analysis": {
                "title": "Test document",
            },
        },
    )

    result = await routes_module.analyze_document(
        file
    )

    assert result == {
        "filename": "analysis.pdf",
        "page_count": 4,
        "text_length": 900,
        "analysis": {
            "title": "Test document",
        },
    }


@pytest.mark.asyncio
async def test_analyze_document_converts_ai_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_ai_error(file_bytes):
        raise AIServiceError(
            "Analysis failed."
        )

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf_structure",
        raise_ai_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.analyze_document(file)

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == (
        "Analysis failed."
    )


@pytest.mark.asyncio
async def test_analyze_document_converts_value_error(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    def raise_value_error(file_bytes):
        raise ValueError(
            "Invalid PDF."
        )

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf_structure",
        raise_value_error,
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.analyze_document(file)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Invalid PDF."


@pytest.mark.asyncio
async def test_chunks_returns_chunk_information(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf",
        lambda file_bytes: {
            "text": "A" * 700,
            "page_count": 2,
            "text_length": 700,
        },
    )

    monkeypatch.setattr(
        routes_module.TextChunkService,
        "split_text",
        lambda text: [
            "A" * 600,
            "B" * 200,
        ],
    )

    result = await routes_module.test_chunks(file)

    assert result == {
        "page_count": 2,
        "text_length": 700,
        "chunk_count": 2,
        "first_chunk_preview": "A" * 500,
        "last_chunk_preview": "B" * 200,
    }


@pytest.mark.asyncio
async def test_chunks_rejects_empty_chunk_list(
    monkeypatch,
    pdf_upload_factory,
):
    file = pdf_upload_factory()

    monkeypatch.setattr(
        routes_module,
        "analyze_uploaded_pdf",
        lambda file_bytes: {
            "text": "Text",
            "page_count": 1,
            "text_length": 4,
        },
    )

    monkeypatch.setattr(
        routes_module.TextChunkService,
        "split_text",
        lambda text: [],
    )

    with pytest.raises(HTTPException) as exc_info:
        await routes_module.test_chunks(file)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == (
        "No text chunks were created."
    )
