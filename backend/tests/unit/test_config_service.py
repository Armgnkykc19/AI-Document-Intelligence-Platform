import pytest

import app.services.config_service as config_module
from app.services.config_service import ConfigService


@pytest.fixture(autouse=True)
def isolate_config(monkeypatch):
    monkeypatch.setattr(
        config_module,
        "config",
        {},
    )


def test_get_gemini_api_key_returns_configured_key(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        config_module,
        "config",
        {
            "GEMINI_API_KEY": "test-api-key",
        },
    )

    result = ConfigService.get_gemini_api_key()

    assert result == "test-api-key"


def test_get_gemini_api_key_rejects_missing_key() -> None:
    with pytest.raises(
        ValueError,
        match="GEMINI_API_KEY not found",
    ):
        ConfigService.get_gemini_api_key()


@pytest.mark.parametrize(
    "invalid_key",
    [
        "",
        None,
    ],
)
def test_get_gemini_api_key_rejects_empty_key(
    monkeypatch,
    invalid_key,
) -> None:
    monkeypatch.setattr(
        config_module,
        "config",
        {
            "GEMINI_API_KEY": invalid_key,
        },
    )

    with pytest.raises(
        ValueError,
        match="GEMINI_API_KEY not found",
    ):
        ConfigService.get_gemini_api_key()


def test_missing_api_key_error_contains_env_path() -> None:
    with pytest.raises(ValueError) as exception_info:
        ConfigService.get_gemini_api_key()

    assert str(config_module.ENV_PATH) in str(
        exception_info.value
    )


def test_get_gemini_model_returns_configured_model(
    monkeypatch,
) -> None:
    monkeypatch.setattr(
        config_module,
        "config",
        {
            "GEMINI_MODEL": "gemini-custom-model",
        },
    )

    result = ConfigService.get_gemini_model()

    assert result == "gemini-custom-model"


def test_get_gemini_model_returns_default_model() -> None:
    result = ConfigService.get_gemini_model()

    assert result == "gemini-2.5-flash"