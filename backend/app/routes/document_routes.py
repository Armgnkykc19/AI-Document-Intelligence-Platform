from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.document_service import analyze_uploaded_pdf
from app.services.gemini_service import GeminiService
from app.services.document_service import summarize_uploaded_pdf

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


def validate_pdf(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    validate_pdf(file)

    file_content = await file.read()
    file_size = len(file_content)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": file_size,
        "message": "PDF file uploaded successfully."
    }


@router.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    validate_pdf(file)

    file_content = await file.read()
    result = analyze_uploaded_pdf(file_content)

    return {
        "filename": file.filename,
        "page_count": result["page_count"],
        "text_preview": result["text_preview"],
        "text_length": result["text_length"]
    }

@router.get("/test-ai")
def test_ai_connection():
    gemini_service = GeminiService()

    return {
        "message": gemini_service.test_connection()
    }

@router.post("/summarize")
async def summarize_document(file: UploadFile = File(...)):
    file_bytes = await file.read()

    result = summarize_uploaded_pdf(file_bytes)

    return {
        "filename": file.filename,
        "page_count": result["page_count"],
        "text_length": result["text_length"],
        "summary": result["summary"]
    }
