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

    def analyze_document_structure(self, text: str) -> str:
        prompt = f"""
You are an AI document intelligence assistant.

Analyze the following document and return ONLY valid JSON.

Do not include markdown.
Do not include explanations outside JSON.
Do not wrap the JSON in code fences.

Required JSON schema:
{{
  "title": "string",
  "document_type": "string",
  "summary": "string",
  "key_points": ["string"],
  "keywords": ["string"],
  "estimated_reading_time": "string"
}}

Rules:
- title should be short and descriptive.
- document_type should classify the document.
- summary should be clear and professional.
- key_points should contain 5 to 8 important points.
- keywords should contain 5 to 10 relevant keywords.
- estimated_reading_time should be based on the document length.

Document text:
{text[:30000]}
"""

        return self.generate(prompt)

    def answer_question_with_context(self, question: str, context: str) -> str:
        prompt = f"""
You are an AI document question-answering assistant.

Answer the user's question using ONLY the provided document context.

Rules:
- Do not use outside knowledge.
- If the answer is not in the context, say: "The document does not provide enough information to answer this question."
- Be clear and concise.
- Mention that the answer is based on the retrieved document context.

Question:
{question}

Document context:
{context}
"""

        return self.generate(prompt)

