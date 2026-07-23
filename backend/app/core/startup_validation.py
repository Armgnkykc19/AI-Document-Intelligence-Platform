from app.core.logging_config import get_logger
from app.services.database_service import DatabaseService


logger = get_logger(__name__)


class StartupValidationError(RuntimeError):
    """
    Raised when the application cannot complete startup validation.
    """


def validate_startup() -> None:
    """
    Prepare and validate resources required by the application.

    Raises:
        StartupValidationError:
            If the database cannot be initialized or queried.
    """
    logger.info("Starting application resource validation")

    try:
        DatabaseService.DATABASE_PATH.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        DatabaseService.initialize_database()

    except Exception as exc:
        logger.exception("Database initialization failed")

        raise StartupValidationError(
            "Application database could not be initialized."
        ) from exc

    logger.info("Application resource validation completed")
