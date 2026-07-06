import time
import httpx
from google import genai
from google.genai import errors

from app.services.config_service import ConfigService


class AIServiceError(Exception):
    pass


class GeminiService:
    def __init__(self):
        self.client = genai.Client(
            api_key=ConfigService.get_gemini_api_key()
        )
        self.model = ConfigService.get_gemini_model()

    def generate(self, prompt: str, max_retries: int = 3) -> str:
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                return response.text

            except errors.ServerError:
                if attempt == max_retries - 1:
                    raise AIServiceError(
                        "AI service is temporarily unavailable. Please try again later."
                    )

                time.sleep(5 * (attempt + 1))

            except errors.ClientError as error:
                raise AIServiceError(f"AI service request failed: {str(error)}")

            except httpx.ConnectError:
                if attempt == max_retries - 1:
                    raise AIServiceError(
                        "Unable to connect to the AI service. Please check your internet or DNS settings."
                    )

                time.sleep(5 * (attempt + 1))

    def test_connection(self) -> str:
        return self.generate(
            "Reply with only this text: Gemini connection successful."
        )

    def summarize_document(self, text: str) -> str:
        prompt = f"""
You are an AI document analysis assistant.

Summarize the following document clearly and professionally.

Document text:
{text[:1000]}
"""
        return self.generate(prompt)
