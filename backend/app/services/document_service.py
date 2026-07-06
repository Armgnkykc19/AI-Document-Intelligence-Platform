from app.services.pdf_service import extract_text_from_pdf
from app.services.gemini_service import GeminiService
from app.services.hierarchical_summarizer import HierarchicalSummarizer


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

