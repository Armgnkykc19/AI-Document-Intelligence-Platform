from app.services.pdf_service import extract_text_from_pdf


def analyze_uploaded_pdf(file_bytes: bytes) -> dict:
    extracted_data = extract_text_from_pdf(file_bytes)

    text = extracted_data["text"]

    return {
        "page_count": extracted_data["page_count"],
        "text": text,
        "text_length": len(text),
        "text_preview": text[:1000]
    }
