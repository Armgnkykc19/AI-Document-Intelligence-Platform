from unittest.mock import MagicMock, patch

import pytest

import app.services.document_service as document_service
from app.services.document_service import (
    analyze_uploaded_pdf,
    analyze_uploaded_pdf_structure,
    answer_question_from_uploaded_pdf,
    retrieve_from_uploaded_pdf,
    summarize_uploaded_pdf,
)


def test_analyze_uploaded_pdf_returns_pdf_information() -> None:
    text = "A" * 1200

    extracted_data = {
        "text": text,
        "page_count": 4,
        "pages": [],
    }

    with patch(
        "app.services.document_service.extract_text_from_pdf",
        return_value=extracted_data,
    ) as extract_mock:
        result = analyze_uploaded_pdf(
            b"pdf-bytes"
        )

    extract_mock.assert_called_once_with(
        b"pdf-bytes"
    )

    assert result == {
        "page_count": 4,
        "text": text,
        "text_length": 1200,
        "text_preview": "A" * 1000,
    }


def test_analyze_uploaded_pdf_propagates_extraction_error() -> None:
    with patch(
        "app.services.document_service.extract_text_from_pdf",
        side_effect=RuntimeError(
            "PDF extraction error"
        ),
    ):
        with pytest.raises(
            RuntimeError,
            match="PDF extraction error",
        ):
            analyze_uploaded_pdf(
                b"invalid-pdf"
            )


def test_summarize_uploaded_pdf_returns_summary() -> None:
    extracted_data = {
        "text": "Long document text",
        "page_count": 3,
        "pages": [],
    }

    summary_result = {
        "chunk_count": 5,
        "final_summary": "Document summary",
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.HierarchicalSummarizer"
        ) as summarizer_cls,
    ):
        summarizer = summarizer_cls.return_value
        summarizer.summarize_long_text.return_value = (
            summary_result
        )

        result = summarize_uploaded_pdf(
            b"pdf-bytes"
        )

    summarizer.summarize_long_text.assert_called_once_with(
        "Long document text"
    )

    assert result == {
        "page_count": 3,
        "text_length": len(
            "Long document text"
        ),
        "chunk_count": 5,
        "summary": "Document summary",
    }


def test_summarize_uploaded_pdf_propagates_summarizer_error() -> None:
    extracted_data = {
        "text": "Long document text",
        "page_count": 3,
        "pages": [],
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.HierarchicalSummarizer"
        ) as summarizer_cls,
    ):
        summarizer_cls.return_value.summarize_long_text.side_effect = (
            RuntimeError("Summary error")
        )

        with pytest.raises(
            RuntimeError,
            match="Summary error",
        ):
            summarize_uploaded_pdf(
                b"pdf-bytes"
            )


def test_analyze_uploaded_pdf_structure_returns_validated_analysis() -> None:
    extracted_data = {
        "text": "Structured document text",
        "page_count": 2,
        "pages": [],
    }

    raw_response = (
        '{"title": "Example", '
        '"document_type": "Report", '
        '"language": "English", '
        '"summary": "Example summary", '
        '"sections": [], '
        '"key_topics": []}'
    )

    validated_analysis = MagicMock()

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.DocumentAnalysis",
            return_value=validated_analysis,
        ) as document_analysis_mock,
    ):
        gemini = gemini_cls.return_value
        gemini.analyze_document_structure.return_value = (
            raw_response
        )

        result = analyze_uploaded_pdf_structure(
            b"pdf-bytes"
        )

    gemini.analyze_document_structure.assert_called_once_with(
        "Structured document text"
    )

    document_analysis_mock.assert_called_once_with(
        title="Example",
        document_type="Report",
        language="English",
        summary="Example summary",
        sections=[],
        key_topics=[],
    )

    assert result == {
        "page_count": 2,
        "text_length": len(
            "Structured document text"
        ),
        "analysis": validated_analysis,
    }


def test_analyze_uploaded_pdf_structure_rejects_invalid_json() -> None:
    extracted_data = {
        "text": "Structured document text",
        "page_count": 2,
        "pages": [],
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
    ):
        gemini_cls.return_value.analyze_document_structure.return_value = (
            "not-valid-json"
        )

        with pytest.raises(
            ValueError,
            match=(
                "AI response could not be parsed "
                "as valid JSON."
            ),
        ):
            analyze_uploaded_pdf_structure(
                b"pdf-bytes"
            )


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
        "\n\t",
    ],
)
def test_retrieve_from_uploaded_pdf_rejects_empty_question(
    question: str,
) -> None:
    with pytest.raises(
        ValueError,
        match="Question cannot be empty.",
    ):
        retrieve_from_uploaded_pdf(
            file_bytes=b"pdf-bytes",
            question=question,
        )


def test_retrieve_from_uploaded_pdf_returns_retrieval_result() -> None:
    extracted_data = {
        "text": "Document text",
        "page_count": 2,
        "pages": [
            {
                "page_number": 1,
                "text": "Page one",
            },
            {
                "page_number": 2,
                "text": "Page two",
            },
        ],
    }

    index_result = {
        "chunk_count": 4,
        "embedding_dimension": 384,
        "metric": "cosine",
    }

    retrieved_chunks = [
        {
            "text": "Relevant chunk",
            "similarity": 0.91,
        }
    ]

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ) as extract_mock,
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_cls,
    ):
        indexing = indexing_cls.return_value

        indexing.index_pages.return_value = (
            index_result
        )
        indexing.search_text.return_value = (
            retrieved_chunks
        )

        result = retrieve_from_uploaded_pdf(
            file_bytes=b"pdf-bytes",
            question="What is discussed?",
        )

    extract_mock.assert_called_once_with(
        b"pdf-bytes"
    )

    indexing.index_pages.assert_called_once_with(
        extracted_data["pages"]
    )

    indexing.search_text.assert_called_once_with(
        query="What is discussed?",
        top_k=(
            document_service
            .RetrievalConfig
            .CANDIDATE_TOP_K
        ),
    )

    assert result == {
        "page_count": 2,
        "text_length": len(
            "Document text"
        ),
        "chunk_count": 4,
        "embedding_dimension": 384,
        "metric": "cosine",
        "retrieved_chunks": retrieved_chunks,
    }


def test_retrieve_from_uploaded_pdf_propagates_indexing_error() -> None:
    extracted_data = {
        "text": "Document text",
        "page_count": 1,
        "pages": [
            {
                "page_number": 1,
                "text": "Page one",
            }
        ],
    }

    with (
        patch(
            "app.services.document_service.extract_text_from_pdf",
            return_value=extracted_data,
        ),
        patch(
            "app.services.document_service.IndexingService"
        ) as indexing_cls,
    ):
        indexing_cls.return_value.index_pages.side_effect = (
            RuntimeError("Indexing error")
        )

        with pytest.raises(
            RuntimeError,
            match="Indexing error",
        ):
            retrieve_from_uploaded_pdf(
                file_bytes=b"pdf-bytes",
                question="Explain.",
            )


def test_answer_question_from_uploaded_pdf_returns_answer() -> None:
    retrieved_result = {
        "page_count": 3,
        "text_length": 4500,
        "chunk_count": 6,
        "retrieved_chunks": [
            {
                "text": "Candidate chunk",
                "similarity": 0.93,
            }
        ],
    }

    prepared_chunks = [
        {
            "text": "Prepared chunk",
            "similarity": 0.93,
        }
    ]

    enriched_chunks = [
        {
            "source_id": "S1",
            "text": "Prepared chunk",
            "filename": "sample.pdf",
        }
    ]

    source_map = {
        "S1": {
            "filename": "sample.pdf",
        }
    }

    citations = [
        {
            "source_id": "S1",
            "filename": "sample.pdf",
        }
    ]

    with (
        patch(
            "app.services.document_service.retrieve_from_uploaded_pdf",
            return_value=retrieved_result,
        ) as retrieve_mock,
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=prepared_chunks,
        ) as prepare_mock,
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                source_map,
                enriched_chunks,
            ),
        ) as build_mock,
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=citations,
        ) as extract_mock,
    ):
        gemini = gemini_cls.return_value
        gemini.answer_question_with_citations.return_value = (
            "Generated answer [S1]."
        )

        result = answer_question_from_uploaded_pdf(
            file_bytes=b"pdf-bytes",
            question="What is explained?",
            filename="sample.pdf",
        )

    retrieve_mock.assert_called_once_with(
        file_bytes=b"pdf-bytes",
        question="What is explained?",
    )

    prepare_mock.assert_called_once_with(
        question="What is explained?",
        candidates=retrieved_result[
            "retrieved_chunks"
        ],
    )

    build_mock.assert_called_once_with(
        retrieved_chunks=prepared_chunks,
        default_filename="sample.pdf",
    )

    gemini.answer_question_with_citations.assert_called_once_with(
        question="What is explained?",
        citation_context="Citation context",
    )

    extract_mock.assert_called_once_with(
        answer="Generated answer [S1].",
        source_map=source_map,
    )

    assert result == {
        "page_count": 3,
        "text_length": 4500,
        "chunk_count": 6,
        "retrieved_chunks": enriched_chunks,
        "citations": citations,
        "answer": "Generated answer [S1].",
    }


def test_answer_question_from_uploaded_pdf_allows_missing_filename() -> None:
    retrieved_result = {
        "page_count": 1,
        "text_length": 100,
        "chunk_count": 1,
        "retrieved_chunks": [],
    }

    with (
        patch(
            "app.services.document_service.retrieve_from_uploaded_pdf",
            return_value=retrieved_result,
        ),
        patch(
            "app.services.document_service.prepare_retrieved_context",
            return_value=[],
        ),
        patch(
            "app.services.document_service.build_citation_context",
            return_value=(
                "Citation context",
                {},
                [],
            ),
        ) as build_mock,
        patch(
            "app.services.document_service.GeminiService"
        ) as gemini_cls,
        patch(
            "app.services.document_service.extract_used_citations",
            return_value=[],
        ),
    ):
        gemini_cls.return_value.answer_question_with_citations.return_value = (
            "Answer"
        )

        answer_question_from_uploaded_pdf(
            file_bytes=b"pdf-bytes",
            question="Explain.",
        )

    build_mock.assert_called_once_with(
        retrieved_chunks=[],
        default_filename=None,
    )
