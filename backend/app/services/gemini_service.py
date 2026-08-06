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

    def generate(
        self,
        prompt: str,
        max_retries: int = 3,
    ) -> str:
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                )

                if not response.text:
                    raise AIServiceError(
                        "AI service returned an empty response."
                    )

                return response.text.strip()

            except errors.ServerError as error:
                if attempt == max_retries - 1:
                    raise AIServiceError(
                        "AI service is temporarily unavailable. "
                        "Please try again later."
                    ) from error

                time.sleep(5 * (attempt + 1))

            except errors.ClientError as error:
                raise AIServiceError(
                    f"AI service request failed: {error!s}"
                ) from error

            except httpx.ConnectError as error:
                if attempt == max_retries - 1:
                    raise AIServiceError(
                        "Unable to connect to the AI service. "
                        "Please check your internet or DNS settings."
                    ) from error

                time.sleep(5 * (attempt + 1))

        raise AIServiceError(
            "AI service failed to produce a response."
        )

    def test_connection(self) -> str:
        return self.generate(
            "Reply with only this text: "
            "Gemini connection successful."
        )

    def summarize_document(
        self,
        text: str,
    ) -> str:
        prompt = f"""
You are an AI document analysis assistant.

Summarize the following document clearly and professionally.

Document text:
{text[:1000]}
"""

        return self.generate(prompt)

    def analyze_document_structure(
        self,
        text: str,
    ) -> str:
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

    def answer_question_with_context(
        self,
        question: str,
        context: str,
    ) -> str:
        prompt = f"""
You are an AI document question-answering assistant.

Answer the user's question using ONLY the provided document context.

Rules:
- Do not use outside knowledge.
- If the answer is not in the context, say exactly:
  "The document does not provide enough information to answer this question."
- Be clear and concise.
- Mention that the answer is based on the retrieved document context.

Question:
{question}

Document context:
{context}
"""

        return self.generate(prompt)

    def answer_question_with_citations(
        self,
        question: str,
        citation_context: str,
    ) -> str:
        prompt = f"""
You are a grounded document question-answering assistant.

Your task is to answer the user's question using ONLY the supplied sources.

Grounding rules:
- Do not use outside knowledge.
- Do not make assumptions that are not directly supported by the sources.
- If the sources do not contain enough information, say exactly:
  "The documents do not provide enough information to answer this question."
- If the sources conflict, explicitly state
  that the sources provide conflicting information.
- Do not mention retrieval, chunks,
  embeddings, similarity scores,
  or internal system details.

Citation rules:
- Every factual claim must be supported by at least one inline citation.
- Use only the exact source identifiers provided below.
- Valid formats: [S1], [S2], [S1][S3].
- Never invent a citation identifier.
- Use the minimum number of citations necessary for each claim.
- Do not cite a source unless it directly supports the claim.
- Place citations immediately after the supported sentence.
- Do not add a separate references or sources section.

Answer style:
- Answer in the same language as the user's question.
- Be concise but complete.
- Avoid repeating the same information.
- For a simple factual or explanatory question, answer in 2 to 5 sentences.
- Keep simple answers under approximately 150 words.
- Provide more detail only when the user explicitly asks for a detailed explanation.
- Prioritize the most directly relevant information before secondary details.
- Use a short paragraph for simple questions.
- Use bullets only when the question clearly asks for multiple points.
- For comparisons, organize the answer by the compared items.
- Do not begin with phrases such as:
  "Based on the retrieved context"
  or
  "According to the provided sources"
  unless this clarification is genuinely necessary.

Question:
{question}

Sources:
{citation_context}
"""

        return self.generate(prompt)
