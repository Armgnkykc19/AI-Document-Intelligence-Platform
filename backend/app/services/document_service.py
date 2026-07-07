import json

from app.models.document_models import DocumentAnalysis
from app.services.pdf_service import extract_text_from_pdf
from app.services.gemini_service import GeminiService
from app.services.hierarchical_summarizer import HierarchicalSummarizer
from app.services.indexing_service import IndexingService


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


def index_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)
    text = extracted_data["text"]

    indexing_service = IndexingService()
    index_result = indexing_service.index_text(text)

    return {
        "page_count": extracted_data["page_count"],
        "text_length": len(text),
        "chunk_count": index_result["chunk_count"],
        "embedding_dimension": index_result["embedding_dimension"],
        "index_size": index_result["index_size"],
        "status": index_result["status"]
    }
