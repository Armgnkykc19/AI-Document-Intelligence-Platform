from google import genai

from app.services.config_service import ConfigService


class GeminiService:
    def __init__(self):
        self.client = genai.Client(
            api_key=ConfigService.get_gemini_api_key()
        )

        self.model = ConfigService.get_gemini_model()

    def test_connection(self) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents="Reply with only this text: Gemini connection successful."
        )

        return response.text

    def summarize_document(self, text: str) -> str:
        prompt = f"""
You are an AI document analysis assistant.

Summarize the following document clearly and professionally.

Requirements:
- Write a concise but informative summary.
- Identify the main topic.
- Highlight the most important arguments or points.
- Avoid unnecessary details.
- Use clear language.

Document text:
{text[:1000]}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt
        )

        return response.text
