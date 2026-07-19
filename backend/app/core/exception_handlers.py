from datetime import datetime, timezone
from uuid import uuid4

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.logging_config import get_logger
from app.middleware.request_logging import REQUEST_ID_HEADER


logger = get_logger(__name__)

INTERNAL_SERVER_ERROR_MESSAGE = "Internal server error."


async def unhandled_exception_handler(
    request: Request,
    error: Exception,
) -> JSONResponse:
    request_id = getattr(
        request.state,
        "request_id",
        str(uuid4()),
    )

    timestamp = datetime.now(timezone.utc).isoformat()

    logger.error(
        (
            "Unhandled exception | request_id=%s | "
            "method=%s | path=%s"
        ),
        request_id,
        request.method,
        request.url.path,
        exc_info=error,
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": INTERNAL_SERVER_ERROR_MESSAGE,
            "request_id": request_id,
            "timestamp": timestamp,
            "path": request.url.path,
        },
        headers={
            REQUEST_ID_HEADER: request_id,
        },
    )
