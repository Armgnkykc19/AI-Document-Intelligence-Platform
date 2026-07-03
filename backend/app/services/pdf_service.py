import fitz


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as error:
        raise ValueError(f"Invalid or corrupted PDF file: {str(error)}")

    full_text = ""

    try:
        for page in document:
            full_text += page.get_text()
    except Exception as error:
        raise ValueError(f"Failed to extract text from PDF: {str(error)}")

    cleaned_text = full_text.strip()

    if not cleaned_text:
        raise ValueError(
            "No extractable text found in this PDF. The document may be scanned or image-based."
        )

    return {
        "page_count": document.page_count,
        "text": cleaned_text
    }
