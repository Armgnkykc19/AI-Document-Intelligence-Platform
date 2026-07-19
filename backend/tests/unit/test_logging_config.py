import logging

from app.core import logging_config


def test_get_log_level_returns_default_when_not_configured(monkeypatch):
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    assert logging_config.get_log_level() == "INFO"


def test_get_log_level_returns_configured_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "debug")

    assert logging_config.get_log_level() == "DEBUG"


def test_get_log_level_returns_default_for_invalid_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "invalid")

    assert logging_config.get_log_level() == "INFO"


def test_configure_logging_uses_selected_level(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "WARNING")

    logging_config.configure_logging()

    root_logger = logging.getLogger()

    assert root_logger.level == logging.WARNING
    assert root_logger.handlers


def test_get_logger_returns_named_logger():
    logger = logging_config.get_logger("test.logger")

    assert isinstance(logger, logging.Logger)
    assert logger.name == "test.logger"
