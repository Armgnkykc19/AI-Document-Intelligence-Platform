import pytest

from app.core.startup_validation import (
    StartupValidationError,
    validate_startup,
)
from app.services.database_service import DatabaseService


def test_validate_startup_initializes_database(
    monkeypatch,
):
    calls = {
        "initialize_database": 0,
    }

    def initialize_database():
        calls["initialize_database"] += 1

    monkeypatch.setattr(
        DatabaseService,
        "initialize_database",
        initialize_database,
    )

    validate_startup()

    assert calls == {
        "initialize_database": 1,
    }


def test_validate_startup_raises_error_when_initialization_fails(
    monkeypatch,
):
    def initialize_database():
        raise OSError("Database directory is not writable.")

    monkeypatch.setattr(
        DatabaseService,
        "initialize_database",
        initialize_database,
    )

    with pytest.raises(
        StartupValidationError,
        match="Application database could not be initialized.",
    ):
        validate_startup()
