from unittest.mock import Mock

import pytest
from fastapi import Request, Response

from app.middleware import request_logging


def create_request(
    request_id: str | None = None,
) -> Request:
    headers = []

    if request_id is not None:
        headers.append(
            (
                b"x-request-id",
                request_id.encode("utf-8"),
            )
        )

    scope = {
        "type": "http",
        "asgi": {
            "version": "3.0",
            "spec_version": "2.3",
        },
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/test",
        "raw_path": b"/test",
        "query_string": b"",
        "root_path": "",
        "headers": headers,
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }

    return Request(scope)


@pytest.mark.asyncio
async def test_dispatch_generates_request_id(monkeypatch):
    request = create_request()
    mocked_logger = Mock()

    monkeypatch.setattr(
        request_logging,
        "logger",
        mocked_logger,
    )

    middleware = request_logging.RequestLoggingMiddleware(
        app=lambda scope, receive, send: None
    )

    async def call_next(_: Request) -> Response:
        return Response(status_code=200)

    response = await middleware.dispatch(
        request,
        call_next,
    )

    request_id = response.headers[
        request_logging.REQUEST_ID_HEADER
    ]

    assert request_id
    assert request.state.request_id == request_id
    assert mocked_logger.info.call_count == 2


@pytest.mark.asyncio
async def test_dispatch_preserves_existing_request_id(
    monkeypatch,
):
    request = create_request("existing-request-id")
    mocked_logger = Mock()

    monkeypatch.setattr(
        request_logging,
        "logger",
        mocked_logger,
    )

    middleware = request_logging.RequestLoggingMiddleware(
        app=lambda scope, receive, send: None
    )

    async def call_next(_: Request) -> Response:
        return Response(status_code=201)

    response = await middleware.dispatch(
        request,
        call_next,
    )

    assert (
        response.headers[
            request_logging.REQUEST_ID_HEADER
        ]
        == "existing-request-id"
    )
    assert (
        request.state.request_id
        == "existing-request-id"
    )


@pytest.mark.asyncio
async def test_dispatch_logs_and_reraises_exception(
    monkeypatch,
):
    request = create_request()
    mocked_logger = Mock()

    monkeypatch.setattr(
        request_logging,
        "logger",
        mocked_logger,
    )

    middleware = request_logging.RequestLoggingMiddleware(
        app=lambda scope, receive, send: None
    )

    async def call_next(_: Request) -> Response:
        raise RuntimeError("Request processing failed")

    with pytest.raises(
        RuntimeError,
        match="Request processing failed",
    ):
        await middleware.dispatch(
            request,
            call_next,
        )

    mocked_logger.exception.assert_called_once()
