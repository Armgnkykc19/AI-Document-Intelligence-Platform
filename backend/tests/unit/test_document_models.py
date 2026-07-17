import pytest
from pydantic import ValidationError

from app.models.document_models import DocumentQuestionRequest


def test_request_accepts_single_document() -> None:
    request = DocumentQuestionRequest(
        document_ids=["document-1"],
        question="What does the document say?"
    )

    assert request.document_ids == ["document-1"]
    assert request.question == "What does the document say?"


def test_request_accepts_multiple_documents() -> None:
    request = DocumentQuestionRequest(
        document_ids=[
            "document-1",
            "document-2"
        ],
        question="Compare the documents."
    )

    assert request.document_ids == [
        "document-1",
        "document-2"
    ]


def test_request_removes_duplicate_document_ids() -> None:
    request = DocumentQuestionRequest(
        document_ids=[
            "document-1",
            "document-2",
            "document-1"
        ],
        question="Compare them."
    )

    assert request.document_ids == [
        "document-1",
        "document-2"
    ]


def test_request_strips_document_ids() -> None:
    request = DocumentQuestionRequest(
        document_ids=[
            " document-1 ",
            " document-2 "
        ],
        question="Ask a question."
    )

    assert request.document_ids == [
        "document-1",
        "document-2"
    ]


def test_request_removes_empty_document_ids() -> None:
    request = DocumentQuestionRequest(
        document_ids=[
            "",
            "   ",
            "document-1"
        ],
        question="Ask a question."
    )

    assert request.document_ids == [
        "document-1"
    ]


def test_request_rejects_empty_document_list() -> None:
    with pytest.raises(ValidationError):
        DocumentQuestionRequest(
            document_ids=[],
            question="Ask a question."
        )


def test_request_rejects_list_with_only_empty_ids() -> None:
    with pytest.raises(ValidationError):
        DocumentQuestionRequest(
            document_ids=[
                "",
                "   "
            ],
            question="Ask a question."
        )


def test_request_strips_question() -> None:
    request = DocumentQuestionRequest(
        document_ids=["document-1"],
        question="  What is discipline?  "
    )

    assert request.question == "What is discipline?"


def test_request_rejects_empty_question() -> None:
    with pytest.raises(ValidationError):
        DocumentQuestionRequest(
            document_ids=["document-1"],
            question=""
        )


def test_request_rejects_whitespace_only_question() -> None:
    with pytest.raises(ValidationError):
        DocumentQuestionRequest(
            document_ids=["document-1"],
            question="   "
        )