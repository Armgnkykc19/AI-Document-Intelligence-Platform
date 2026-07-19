from unittest.mock import Mock

import pytest
from fastapi import Request

from app.core import exception_handlers
from app.middleware.request_logging import REQUEST_ID_HEADER

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.request_logging import (
    REQUEST_ID_HEADER,
    RequestLoggingMiddleware,
)


def create_request(
    path: str = "/test-error",
) -> Request:
    scope = {
        "type": "http",
        "asgi": {
            "version": "3.0",
            "spec_version": "2.3",
        },
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("utf-8"),
        "query_string": b"",
        "root_path": "",
        "headers": [],
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }

    return Request(scope)


@pytest.mark.asyncio
async def test_unhandled_exception_handler_uses_request_id(
    monkeypatch,
):
    request = create_request()
    request.state.request_id = "existing-request-id"

    mocked_logger = Mock()

    monkeypatch.setattr(
        exception_handlers,
        "logger",
        mocked_logger,
    )

    response = (
        await exception_handlers.unhandled_exception_handler(
            request,
            RuntimeError("Unexpected failure"),
        )
    )

    assert response.status_code == 500
    assert (
        response.headers[REQUEST_ID_HEADER]
        == "existing-request-id"
    )

    body = response.body.decode("utf-8")

    assert '"detail":"Internal server error."' in body
    assert '"request_id":"existing-request-id"' in body
    assert '"path":"/test-error"' in body
    assert '"timestamp":' in body

    mocked_logger.error.assert_called_once()


@pytest.mark.asyncio
async def test_unhandled_exception_handler_generates_request_id(
    monkeypatch,
):
    request = create_request("/without-request-id")
    mocked_logger = Mock()

    monkeypatch.setattr(
        exception_handlers,
        "logger",
        mocked_logger,
    )

    response = (
        await exception_handlers.unhandled_exception_handler(
            request,
            ValueError("Unexpected value"),
        )
    )

    generated_request_id = response.headers[
        REQUEST_ID_HEADER
    ]

    assert generated_request_id
    assert generated_request_id in response.body.decode(
        "utf-8"
    )


def test_unhandled_exception_handler_in_application():
    test_app = FastAPI()

    test_app.add_exception_handler(
        Exception,
        exception_handlers.unhandled_exception_handler,
    )

    test_app.add_middleware(RequestLoggingMiddleware)

    @test_app.get("/failure")
    def failure_endpoint():
        raise RuntimeError("Sensitive internal error")

    with TestClient(
        test_app,
        raise_server_exceptions=False,
    ) as client:
        response = client.get(
            "/failure",
            headers={
                REQUEST_ID_HEADER: "integration-request-id",
            },
        )

    assert response.status_code == 500
    assert (
        response.headers[REQUEST_ID_HEADER]
        == "integration-request-id"
    )

    body = response.json()

    assert body["detail"] == "Internal server error."
    assert body["request_id"] == "integration-request-id"
    assert body["path"] == "/failure"
    assert body["timestamp"]
    assert "Sensitive internal error" not in response.text
