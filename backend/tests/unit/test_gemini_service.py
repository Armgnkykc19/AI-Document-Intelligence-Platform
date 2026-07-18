import types

import httpx
import pytest

import app.services.gemini_service as gemini_module
from app.services.gemini_service import (
    AIServiceError,
    GeminiService,
)


class FakeServerError(Exception):
    pass


class FakeClientError(Exception):
    pass


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self):
        self.calls = []
        self.responses = []

    def generate_content(self, model, contents):
        self.calls.append(
            {
                "model": model,
                "contents": contents,
            }
        )

        response = self.responses.pop(0)

        if isinstance(response, Exception):
            raise response

        return response


class FakeClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.models = FakeModels()


@pytest.fixture
def service(monkeypatch):
    monkeypatch.setattr(
        gemini_module.ConfigService,
        "get_gemini_api_key",
        lambda: "fake-key",
    )

    monkeypatch.setattr(
        gemini_module.ConfigService,
        "get_gemini_model",
        lambda: "fake-model",
    )

    monkeypatch.setattr(
        gemini_module.genai,
        "Client",
        FakeClient,
    )

    monkeypatch.setattr(
        gemini_module.errors,
        "ServerError",
        FakeServerError,
    )

    monkeypatch.setattr(
        gemini_module.errors,
        "ClientError",
        FakeClientError,
    )

    monkeypatch.setattr(
        gemini_module.time,
        "sleep",
        lambda *_: None,
    )

    return GeminiService()


def test_initializes_client(service):
    assert service.model == "fake-model"
    assert service.client.api_key == "fake-key"


def test_generate_returns_stripped_text(service):
    service.client.models.responses = [
        FakeResponse("  hello world  ")
    ]

    result = service.generate("prompt")

    assert result == "hello world"


def test_generate_rejects_empty_response(service):
    service.client.models.responses = [
        FakeResponse("")
    ]

    with pytest.raises(
        AIServiceError,
        match="empty response",
    ):
        service.generate("prompt")


def test_generate_retries_after_server_error(service):
    service.client.models.responses = [
        FakeServerError(),
        FakeResponse("success"),
    ]

    result = service.generate("prompt")

    assert result == "success"
    assert len(service.client.models.calls) == 2


def test_generate_fails_after_max_server_retries(service):
    service.client.models.responses = [
        FakeServerError(),
        FakeServerError(),
        FakeServerError(),
    ]

    with pytest.raises(
        AIServiceError,
        match="temporarily unavailable",
    ):
        service.generate("prompt")


def test_generate_wraps_client_error(service):
    service.client.models.responses = [
        FakeClientError("bad request"),
    ]

    with pytest.raises(
        AIServiceError,
        match="bad request",
    ):
        service.generate("prompt")


def test_generate_retries_after_connect_error(service):
    service.client.models.responses = [
        httpx.ConnectError("dns"),
        FakeResponse("ok"),
    ]

    assert service.generate("prompt") == "ok"


def test_generate_fails_after_connect_retries(service):
    service.client.models.responses = [
        httpx.ConnectError("dns"),
        httpx.ConnectError("dns"),
        httpx.ConnectError("dns"),
    ]

    with pytest.raises(
        AIServiceError,
        match="internet|DNS",
    ):
        service.generate("prompt")


def test_test_connection_uses_expected_prompt(
    service,
    monkeypatch,
):
    captured = {}

    def fake_generate(prompt, max_retries=3):
        captured["prompt"] = prompt
        return "ok"

    monkeypatch.setattr(
        service,
        "generate",
        fake_generate,
    )

    assert service.test_connection() == "ok"

    assert "Gemini connection successful." in captured["prompt"]


def test_summarize_document_calls_generate(
    service,
    monkeypatch,
):
    captured = {}

    monkeypatch.setattr(
        service,
        "generate",
        lambda prompt: captured.setdefault(
            "prompt",
            prompt,
        )
        or "summary",
    )

    service.summarize_document("abc")

    assert "Summarize the following document" in captured["prompt"]
    assert "abc" in captured["prompt"]


def test_analyze_document_structure_calls_generate(
    service,
    monkeypatch,
):
    captured = {}

    monkeypatch.setattr(
        service,
        "generate",
        lambda prompt: captured.setdefault(
            "prompt",
            prompt,
        )
        or "{}",
    )

    service.analyze_document_structure("text")

    assert "return ONLY valid JSON" in captured["prompt"]
    assert '"title"' in captured["prompt"]


def test_answer_question_with_context_builds_prompt(
    service,
    monkeypatch,
):
    captured = {}

    monkeypatch.setattr(
        service,
        "generate",
        lambda prompt: captured.setdefault(
            "prompt",
            prompt,
        )
        or "answer",
    )

    service.answer_question_with_context(
        "What?",
        "Context",
    )

    assert "Question:" in captured["prompt"]
    assert "Document context:" in captured["prompt"]
    assert "What?" in captured["prompt"]
    assert "Context" in captured["prompt"]


def test_answer_question_with_citations_builds_prompt(
    service,
    monkeypatch,
):
    captured = {}

    monkeypatch.setattr(
        service,
        "generate",
        lambda prompt: captured.setdefault(
            "prompt",
            prompt,
        )
        or "answer",
    )

    service.answer_question_with_citations(
        "Question",
        "[S1] Source",
    )

    assert "Citation rules" in captured["prompt"]
    assert "[S1]" in captured["prompt"]
    assert "Question" in captured["prompt"]


def test_generate_with_zero_max_retries_raises_fallback_error(service):
    with pytest.raises(
        AIServiceError,
        match="failed to produce a response",
    ):
        service.generate(
            "prompt",
            max_retries=0,
        )
