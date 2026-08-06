from pathlib import Path

from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"

config = dotenv_values(ENV_PATH)


class ConfigService:
    @staticmethod
    def get_gemini_api_key() -> str:
        api_key = config.get("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. "
                f"Expected .env path: {ENV_PATH}"
            )

        return api_key

    @staticmethod
    def get_gemini_model() -> str:
        return config.get("GEMINI_MODEL", "gemini-2.5-flash")
