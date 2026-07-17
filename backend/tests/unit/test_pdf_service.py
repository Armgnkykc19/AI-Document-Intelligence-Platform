import pytest

import app.services.pdf_service as pdf_module
from app.services.pdf_service import extract_text_from_pdf


class FakePage:
    def __init__(self, text):
        self._text = text

    def get_text(self):
        return self._text


class BrokenPage:
    def get_text(self):
        raise RuntimeError("page failure")


class FakeDocument:
    def __init__(self, pages):
        self._pages = pages
        self.page_count = len(pages)

    def __iter__(self):
        return iter(self._pages)


def test_extract_single_page(monkeypatch):
    document = FakeDocument(
        [
            FakePage("Hello World")
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    result = extract_text_from_pdf(b"pdf")

    assert result["page_count"] == 1
    assert result["text"] == "Hello World"
    assert result["pages"] == [
        {
            "page": 1,
            "text": "Hello World",
        }
    ]


def test_extract_multiple_pages(monkeypatch):
    document = FakeDocument(
        [
            FakePage("First"),
            FakePage("Second"),
            FakePage("Third"),
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    result = extract_text_from_pdf(b"pdf")

    assert result["page_count"] == 3
    assert result["text"] == "First\nSecond\nThird"
    assert len(result["pages"]) == 3


def test_page_numbers_are_preserved(monkeypatch):
    document = FakeDocument(
        [
            FakePage("A"),
            FakePage("B"),
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    result = extract_text_from_pdf(b"x")

    assert result["pages"][0]["page"] == 1
    assert result["pages"][1]["page"] == 2


def test_whitespace_is_trimmed(monkeypatch):
    document = FakeDocument(
        [
            FakePage("  Hello  "),
            FakePage("\nWorld\n"),
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    result = extract_text_from_pdf(b"x")

    assert result["text"] == "Hello\nWorld"


def test_invalid_pdf_is_wrapped(monkeypatch):
    def fake_open(**kwargs):
        raise RuntimeError("invalid pdf")

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        fake_open,
    )

    with pytest.raises(
        ValueError,
        match="Invalid or corrupted PDF file",
    ):
        extract_text_from_pdf(b"x")


def test_page_read_failure_is_wrapped(monkeypatch):
    document = FakeDocument(
        [
            BrokenPage(),
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    with pytest.raises(
        ValueError,
        match="Failed to extract text from PDF",
    ):
        extract_text_from_pdf(b"x")


def test_empty_pdf_is_rejected(monkeypatch):
    document = FakeDocument(
        [
            FakePage(""),
            FakePage("   "),
        ]
    )

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        lambda **kwargs: document,
    )

    with pytest.raises(
        ValueError,
        match="No extractable text",
    ):
        extract_text_from_pdf(b"x")


def test_fitz_open_receives_expected_arguments(monkeypatch):
    captured = {}

    document = FakeDocument(
        [
            FakePage("Hello"),
        ]
    )

    def fake_open(**kwargs):
        captured.update(kwargs)
        return document

    monkeypatch.setattr(
        pdf_module.fitz,
        "open",
        fake_open,
    )

    extract_text_from_pdf(b"abc")

    assert captured["stream"] == b"abc"
    assert captured["filetype"] == "pdf"