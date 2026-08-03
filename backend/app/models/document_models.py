from pydantic import BaseModel, Field, field_validator


class DocumentAnalysis(BaseModel):
    title: str
    document_type: str
    summary: str
    key_points: list[str]
    keywords: list[str]
    estimated_reading_time: str


class DocumentAnalysisResponse(BaseModel):
    filename: str
    page_count: int
    text_length: int
    chunk_count: int
    analysis: DocumentAnalysis


class DocumentQuestionRequest(BaseModel):
    document_ids: list[str] = Field(
        ...,
        min_length=1,
        description=(
            "One or more indexed document IDs to search."
        ),
    )

    question: str = Field(
        ...,
        min_length=1,
        description=(
            "Question to answer from the documents."
        ),
    )

    @field_validator("document_ids")
    @classmethod
    def validate_document_ids(
        cls,
        document_ids: list[str],
    ) -> list[str]:
        cleaned_ids = [
            document_id.strip()
            for document_id in document_ids
            if isinstance(document_id, str)
            and document_id.strip()
        ]

        unique_ids = list(
            dict.fromkeys(cleaned_ids)
        )

        if not unique_ids:
            raise ValueError(
                "At least one valid document ID is required."
            )

        return unique_ids

    @field_validator("question")
    @classmethod
    def validate_question(
        cls,
        question: str,
    ) -> str:
        cleaned_question = question.strip()

        if not cleaned_question:
            raise ValueError(
                "Question cannot be empty."
            )

        return cleaned_question


class IndexDocumentResponse(BaseModel):
    document_id: str
    filename: str
    page_count: int
    text_length: int
    chunk_count: int
    embedding_dimension: int
    index_size: int
    status: str
    index_path: str
    metadata_path: str


class RetrievedChunkResponse(BaseModel):
    rank: int
    chunk_index: int
    page_number: int | None = None
    similarity: float
    distance: float
    preview: str


class RetrieveDocumentResponse(BaseModel):
    filename: str
    metric: str
    retrieved_count: int
    retrieved_chunks: list[
        RetrievedChunkResponse
    ]


class DocumentReference(BaseModel):
    document_id: str
    filename: str


class DocumentSourceResponse(BaseModel):
    rank: int
    source_id: str
    document_id: str
    filename: str
    chunk_index: int
    page_number: int | None = None
    similarity: float
    distance: float
    reranker_score: float | None = None
    preview: str


class CitationResponse(BaseModel):
    source_id: str
    document_id: str | None = None
    filename: str | None = None
    page_number: int | None = None
    chunk_index: int | None = None
    similarity: float | None = None
    reranker_score: float | None = None
    preview: str | None = None


class AskDocumentsResponse(BaseModel):
    question: str
    documents: list[DocumentReference]
    answer: str
    citations: list[CitationResponse]
    sources: list[DocumentSourceResponse]


class ErrorResponse(BaseModel):
    detail: str


class DocumentResponse(BaseModel):
    document_id: str
    filename: str


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


class DocumentDeleteResponse(BaseModel):
    document_id: str
    status: str
