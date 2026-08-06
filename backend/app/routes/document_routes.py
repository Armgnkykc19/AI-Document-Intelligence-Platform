from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    UploadFile,
)

from app.models.document_models import (
    AskDocumentsResponse,
    DocumentDeleteResponse,
    DocumentListResponse,
    DocumentQuestionRequest,
    DocumentResponse,
    ErrorResponse,
    IndexDocumentResponse,
    RetrieveDocumentResponse,
)
from app.services.document_service import (
    CitationValidationError,
    analyze_uploaded_pdf,
    analyze_uploaded_pdf_structure,
    answer_question_from_multiple_documents,
    delete_indexed_document,
    get_indexed_document,
    index_uploaded_pdf,
    list_indexed_documents,
    retrieve_from_uploaded_pdf,
    summarize_uploaded_pdf,
)
from app.services.embedding_service import EmbeddingService
from app.services.gemini_service import (
    AIServiceError,
    GeminiService,
)
from app.services.text_chunk_service import TextChunkService

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


def validate_pdf(file: UploadFile) -> None:
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    file_content = await file.read()
    file_size = len(file_content)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": file_size,
        "message": "PDF file uploaded successfully.",
    }


@router.post("/extract-text")
async def extract_text(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    file_content = await file.read()
    result = analyze_uploaded_pdf(file_content)

    return {
        "filename": file.filename,
        "page_count": result["page_count"],
        "text_preview": result["text_preview"],
        "text_length": result["text_length"],
    }


@router.get("/test-ai")
def test_ai_connection():
    gemini_service = GeminiService()

    try:
        return {
            "message": gemini_service.test_connection(),
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error


@router.post("/summarize")
async def summarize_document(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = summarize_uploaded_pdf(file_bytes)

        return {
            "filename": file.filename,
            "page_count": result["page_count"],
            "text_length": result["text_length"],
            "chunk_count": result["chunk_count"],
            "summary": result["summary"],
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        result = analyze_uploaded_pdf_structure(
            file_bytes
        )

        return {
            "filename": file.filename,
            "page_count": result["page_count"],
            "text_length": result["text_length"],
            "analysis": result["analysis"],
        }

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post("/test-chunks")
async def test_chunks(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        extracted_data = analyze_uploaded_pdf(
            file_bytes
        )

        chunks = TextChunkService.split_text(
            extracted_data["text"]
        )

        if not chunks:
            raise ValueError(
                "No text chunks were created."
            )

        return {
            "page_count": extracted_data[
                "page_count"
            ],
            "text_length": extracted_data[
                "text_length"
            ],
            "chunk_count": len(chunks),
            "first_chunk_preview": (
                chunks[0][:500]
            ),
            "last_chunk_preview": (
                chunks[-1][:500]
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post("/test-embedding")
async def test_embedding(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()
        extracted_data = analyze_uploaded_pdf(
            file_bytes
        )

        text = extracted_data["text"]

        embedding_service = EmbeddingService()
        embedding = embedding_service.embed_text(
            text[:1000]
        )

        embedding_norm = float(
            (embedding ** 2).sum() ** 0.5
        )

        return {
            "filename": file.filename,
            "text_length": extracted_data[
                "text_length"
            ],
            "embedding_model": (
                EmbeddingService.MODEL_NAME
            ),
            "embedding_dimension": len(
                embedding
            ),
            "embedding_norm": embedding_norm,
            "embedding_preview": (
                embedding[:10].tolist()
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post(
    "/index",
    response_model=IndexDocumentResponse,
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Invalid document.",
        },
    },
)
async def index_document(
    file: UploadFile = File(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()

        result = index_uploaded_pdf(
            file_bytes=file_bytes,
            filename=file.filename,
        )

        return {
            "document_id": result[
                "document_id"
            ],
            "filename": result["filename"],
            "page_count": result[
                "page_count"
            ],
            "text_length": result[
                "text_length"
            ],
            "chunk_count": result[
                "chunk_count"
            ],
            "embedding_dimension": result[
                "embedding_dimension"
            ],
            "index_size": result[
                "index_size"
            ],
            "status": result["status"],
            "index_path": result[
                "index_path"
            ],
            "metadata_path": result[
                "metadata_path"
            ],
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post(
    "/retrieve",
    response_model=RetrieveDocumentResponse,
    responses={
        400: {
            "description": "Invalid retrieval request.",
            "model": ErrorResponse,
        },
    },
)
async def retrieve_document(
    file: UploadFile = File(...),
    question: str = Form(...),
):
    validate_pdf(file)

    try:
        file_bytes = await file.read()

        result = retrieve_from_uploaded_pdf(
            file_bytes=file_bytes,
            question=question,
        )

        clean_results = []

        for rank, item in enumerate(
            result["retrieved_chunks"],
            start=1,
        ):
            clean_results.append({
                "rank": rank,
                "chunk_index": item["index"],
                "page_number": item.get(
                    "page_number"
                ),
                "similarity": item[
                    "similarity"
                ],
                "distance": item["distance"],
                "preview": item["chunk"][
                    :700
                ],
            })

        return {
            "filename": file.filename,
            "metric": result["metric"],
            "retrieved_count": len(
                clean_results
            ),
            "retrieved_chunks": (
                clean_results
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.post(
    "/ask",
    response_model=AskDocumentsResponse,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Document not found.",
        },
        502: {
            "model": ErrorResponse,
            "description": "Citation validation failed.",
        },
        503: {
            "model": ErrorResponse,
            "description": "AI service unavailable.",
        },
    },
)
async def ask_documents(
    request: DocumentQuestionRequest,
):
    try:
        result = (
            answer_question_from_multiple_documents(
                document_ids=(
                    request.document_ids
                ),
                question=request.question,
            )
        )

        clean_sources = []

        for rank, item in enumerate(
            result["retrieved_chunks"],
            start=1,
        ):
            clean_sources.append({
                "rank": rank,
                "source_id": item[
                    "source_id"
                ],
                "document_id": item[
                    "document_id"
                ],
                "filename": item["filename"],
                "chunk_index": item["index"],
                "page_number": item.get(
                    "page_number"
                ),
                "similarity": item[
                    "similarity"
                ],
                "distance": item["distance"],
                "reranker_score": item.get(
                    "reranker_score"
                ),
                "preview": item["chunk"][
                    :600
                ],
            })

        return {
            "question": result["question"],
            "documents": result[
                "documents"
            ],
            "answer": result["answer"],
            "citations": result[
                "citations"
            ],
            "sources": clean_sources,
        }

    except CitationValidationError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error

    except AIServiceError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except ValueError as error:
        error_message = str(error)

        status_code = (
            404
            if error_message.startswith(
                "Document not found:"
            )
            else 422
        )

        raise HTTPException(
            status_code=status_code,
            detail=error_message,
        ) from error


@router.get(
    "",
    response_model=DocumentListResponse,
)
def list_documents():
    return {
        "documents": list_indexed_documents(),
    }


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    responses={
        404: {
            "description": "Document not found.",
            "model": ErrorResponse,
        },
    },
)
def get_document(
    document_id: str,
):
    try:
        return get_indexed_document(
            document_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
    responses={
        404: {
            "description": "Document not found.",
            "model": ErrorResponse,
        },
    },
)
def delete_document(
    document_id: str,
):
    try:
        return delete_indexed_document(
            document_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error
