import fitz


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    try:
        document = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as error:
        raise ValueError(
            f"Invalid or corrupted PDF file: {error!s}"
        ) from error

    full_text = ""
    pages = []

    try:
        for page_number, page in enumerate(document, start=1):
            page_text = page.get_text().strip()

            pages.append({
                "page": page_number,
                "text": page_text
            })

            full_text += page_text + "\n"

    except Exception as error:
        raise ValueError(
            f"Failed to extract text from PDF: {error!s}"
        ) from error

    cleaned_text = full_text.strip()

    if not cleaned_text:
        raise ValueError(
            "No extractable text found in this PDF. "
            "The document may be scanned or image-based."
        )

    return {
        "page_count": document.page_count,
        "text": cleaned_text,
        "pages": pages
    }
