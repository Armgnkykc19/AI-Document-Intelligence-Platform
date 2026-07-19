from collections.abc import Awaitable, Callable
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging_config import get_logger


REQUEST_ID_HEADER = "X-Request-ID"

logger = get_logger(__name__)

CallNext = Callable[[Request], Awaitable[Response]]


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: CallNext,
    ) -> Response:
        request_id = (
            request.headers.get(REQUEST_ID_HEADER)
            or str(uuid4())
        )

        request.state.request_id = request_id
        start_time = perf_counter()

        logger.info(
            "Request started | request_id=%s | method=%s | path=%s",
            request_id,
            request.method,
            request.url.path,
        )

        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (perf_counter() - start_time) * 1000

            logger.exception(
                (
                    "Request failed | request_id=%s | "
                    "method=%s | path=%s | duration_ms=%.2f"
                ),
                request_id,
                request.method,
                request.url.path,
                duration_ms,
            )
            raise

        duration_ms = (perf_counter() - start_time) * 1000
        response.headers[REQUEST_ID_HEADER] = request_id

        logger.info(
            (
                "Request completed | request_id=%s | "
                "method=%s | path=%s | status_code=%s | "
                "duration_ms=%.2f"
            ),
            request_id,
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )

        return response
