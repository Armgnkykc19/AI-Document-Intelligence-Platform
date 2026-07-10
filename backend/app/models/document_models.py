from typing import List
from pydantic import BaseModel


class DocumentAnalysis(BaseModel):
    title: str
    document_type: str
    summary: str
    key_points: List[str]
    keywords: List[str]
    estimated_reading_time: str


class DocumentAnalysisResponse(BaseModel):
    filename: str
    page_count: int
    text_length: int
    chunk_count: int
    analysis: DocumentAnalysis


class MultiDocumentQuestionRequest(BaseModel):
    document_ids: List[str]
    question: str
