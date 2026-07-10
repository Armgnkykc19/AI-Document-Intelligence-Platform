from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.document_models import MultiDocumentQuestionRequest

from app.services.document_service import (
    analyze_uploaded_pdf,
    summarize_uploaded_pdf,
    analyze_uploaded_pdf_structure,
    index_uploaded_pdf,
    retrieve_from_uploaded_pdf,
    answer_question_from_uploaded_pdf,
    answer_question_from_session,
    list_indexed_documents,
    get_indexed_document,
    delete_indexed_document,
    answer_question_from_multiple_documents,
)
from app.services.gemini_service import GeminiService, AIServiceError
from app.services.text_chunk_service import TextChunkService
from app.services.embedding_service import EmbeddingService
from fastapi import Form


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
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = summarize_uploaded_pdf(file_bytes)

        return {
            "filename": file.filename,
            "page_count": result["page_count"],
            "text_length": result["text_length"],
            "chunk_count": result["chunk_count"],
            "summary": result["summary"]
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/analyze")
async def analyze_document(file: UploadFile = File(...)):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = analyze_uploaded_pdf_structure(file_bytes)

        return {
            "filename": file.filename,
            "page_count": result["page_count"],
            "text_length": result["text_length"],
            "analysis": result["analysis"]
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/test-chunks")
async def test_chunks(file: UploadFile = File(...)):
    validate_pdf(file)

    file_bytes = await file.read()
    extracted_data = analyze_uploaded_pdf(file_bytes)

    chunks = TextChunkService.split_text(
        extracted_data["text"]
    )

    return {
        "page_count": extracted_data["page_count"],
        "text_length": extracted_data["text_length"],
        "chunk_count": len(chunks),
        "first_chunk_preview": chunks[0][:500],
        "last_chunk_preview": chunks[-1][:500]
    }


@router.post("/test-embedding")
async def test_embedding(file: UploadFile = File(...)):
    validate_pdf(file)

    file_bytes = await file.read()
    extracted_data = analyze_uploaded_pdf(file_bytes)

    text = extracted_data["text"]

    embedding_service = EmbeddingService()
    embedding = embedding_service.embed_text(text[:1000])

    return {
        "filename": file.filename,
        "text_length": extracted_data["text_length"],
        "embedding_dimension": len(embedding),
        "embedding_preview": embedding[:10].tolist()
    }


@router.post("/index")
async def index_document(file: UploadFile = File(...)):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = index_uploaded_pdf(
            file_bytes=file_bytes,
            filename=file.filename
        )

        return {
            "document_id": result["document_id"],
            "filename": file.filename,
            "page_count": result["page_count"],
            "text_length": result["text_length"],
            "chunk_count": result["chunk_count"],
            "embedding_dimension": result["embedding_dimension"],
            "index_size": result["index_size"],
            "status": result["status"],
            "index_path": result["index_path"],
            "metadata_path": result["metadata_path"],
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/retrieve")
async def retrieve_document(
    file: UploadFile = File(...),
    question: str = Form(...)
):
    validate_pdf(file)

    file_bytes = await file.read()

    result = retrieve_from_uploaded_pdf(
        file_bytes=file_bytes,
        question=question
    )

    clean_results = []

    for rank, item in enumerate(result["retrieved_chunks"], start=1):
        clean_results.append({
            "rank": rank,
            "chunk_index": item["index"],
            "page_number": item.get("page_number"),
            "distance": item["distance"],
            "preview": item["chunk"][:700]
        })

    return {
        "filename": file.filename,
        "retrieved_count": len(clean_results),
        "retrieved_chunks": clean_results
    }


@router.post("/ask")
async def ask_document(
    file: UploadFile = File(...),
    question: str = Form(...)
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = answer_question_from_uploaded_pdf(
            file_bytes=file_bytes,
            question=question
        )

        clean_sources = []

        for rank, item in enumerate(result["retrieved_chunks"], start=1):
            clean_sources.append({
                "rank": rank,
                "chunk_index": item["index"],
                "page_number": item.get("page_number"),
                "distance": item["distance"],
                "preview": item["chunk"][:500]
            })

        return {
            "filename": file.filename,
            "question": question,
            "answer": result["answer"],
            "sources": clean_sources
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/ask-session")
async def ask_document_session(
    document_id: str = Form(...),
    question: str = Form(...)
):
    try:
        result = answer_question_from_session(
            document_id=document_id,
            question=question
        )

        clean_sources = []

        for rank, item in enumerate(result["retrieved_chunks"], start=1):
            clean_sources.append({
                "rank": rank,
                "chunk_index": item["index"],
                "page_number": item.get("page_number"),
                "distance": item["distance"],
                "preview": item["chunk"][:500]
            })

        return {
            "document_id": document_id,
            "filename": result["metadata"]["filename"],
            "question": question,
            "answer": result["answer"],
            "sources": clean_sources
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.get("")
def list_documents():
    return {
        "documents": list_indexed_documents()
    }


@router.get("/{document_id}")
def get_document(document_id: str):
    try:
        return get_indexed_document(document_id)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.delete("/{document_id}")
def delete_document(document_id: str):
    try:
        return delete_indexed_document(document_id)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@router.post("/ask-multiple")
async def ask_multiple_documents(
    request: MultiDocumentQuestionRequest
):
    try:
        result = answer_question_from_multiple_documents(
            document_ids=request.document_ids,
            question=request.question
        )

        clean_sources = []

        for rank, item in enumerate(result["retrieved_chunks"], start=1):
            clean_sources.append({
                "rank": rank,
                "document_id": item["document_id"],
                "filename": item["filename"],
                "chunk_index": item["index"],
                "page_number": item.get("page_number"),
                "distance": item["distance"],
                "preview": item["chunk"][:600]
            })

        return {
            "question": result["question"],
            "documents": result["documents"],
            "answer": result["answer"],
            "sources": clean_sources
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
