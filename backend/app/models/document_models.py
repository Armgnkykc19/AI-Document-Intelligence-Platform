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
        )
    )

    question: str = Field(
        ...,
        min_length=1,
        description="Question to answer from the documents."
    )

    @field_validator("document_ids")
    @classmethod
    def validate_document_ids(
        cls,
        document_ids: list[str]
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
        question: str
    ) -> str:
        cleaned_question = question.strip()

        if not cleaned_question:
            raise ValueError(
                "Question cannot be empty."
            )

        return cleaned_question
