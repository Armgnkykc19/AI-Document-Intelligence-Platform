from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.exception_handlers import (
    unhandled_exception_handler,
)
from app.core.logging_config import (
    configure_logging,
    get_logger,
)
from app.core.startup_validation import (
    validate_startup,
)
from app.middleware.request_logging import (
    RequestLoggingMiddleware,
)
from app.routes.document_routes import (
    router as document_router,
)
from app.routes.health_routes import (
    router as health_router,
)


logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(
    _: FastAPI,
) -> AsyncIterator[None]:
    configure_logging()
    logger.info("Application startup")

    validate_startup()

    yield

    logger.info("Application shutdown")


app = FastAPI(
    title=(
        "AI Document Intelligence Platform"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_exception_handler(
    Exception,
    unhandled_exception_handler,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    RequestLoggingMiddleware,
)

app.include_router(health_router)
app.include_router(document_router)


@app.get("/")
def root():
    return {
        "message": (
            "AI Document Intelligence "
            "Platform API is running."
        ),
    }
