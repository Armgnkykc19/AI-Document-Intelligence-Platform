import logging
import os
from logging.config import dictConfig


DEFAULT_LOG_LEVEL = "INFO"
SUPPORTED_LOG_LEVELS = {
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
}


def get_log_level() -> str:
    configured_level = os.getenv("LOG_LEVEL", DEFAULT_LOG_LEVEL).upper()

    if configured_level not in SUPPORTED_LOG_LEVELS:
        return DEFAULT_LOG_LEVEL

    return configured_level


def configure_logging() -> None:
    log_level = get_log_level()

    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": (
                        "%(asctime)s | %(levelname)s | "
                        "%(name)s | %(message)s"
                    ),
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "standard",
                    "level": log_level,
                },
            },
            "root": {
                "handlers": ["console"],
                "level": log_level,
            },
        }
    )


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
