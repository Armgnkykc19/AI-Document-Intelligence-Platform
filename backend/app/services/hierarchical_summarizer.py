
from app.services.gemini_service import GeminiService
from app.services.text_chunk_service import TextChunkService


class HierarchicalSummarizer:
    def __init__(self):
        self.gemini_service = GeminiService()

    def summarize_long_text(self, text: str) -> dict:
        chunks = TextChunkService.split_text(
            text,
            chunk_size=15000,
            overlap=500
        )

        chunk_summaries = []

        for index, chunk in enumerate(chunks, start=1):
            summary = self._summarize_chunk(chunk, index, len(chunks))
            chunk_summaries.append(summary)

        final_summary = self._summarize_combined_summaries(chunk_summaries)

        return {
            "chunk_count": len(chunks),
            "chunk_summaries": chunk_summaries,
            "final_summary": final_summary
        }

    def _summarize_chunk(self, chunk: str, chunk_index: int, total_chunks: int) -> str:
        prompt = f"""
You are an AI document analysis assistant.

You are summarizing part {chunk_index} of {total_chunks} from a longer document.

Your task:
- Summarize this chunk clearly.
- Preserve important facts, arguments, and conclusions.
- Do not add information that is not present.
- Keep the summary concise but informative.

Chunk text:
{chunk}
"""

        return self.gemini_service.generate(prompt)

    def _summarize_combined_summaries(self, summaries: list[str]) -> str:
        combined_text = "\n\n".join(
            f"Chunk {index + 1} Summary:\n{summary}"
            for index, summary in enumerate(
                summaries
            )
        )

        prompt = f"""
You are an AI document analysis assistant.

You are given summaries of multiple chunks from the same document.

Your task:
- Create one coherent final summary.
- Identify the main topic of the full document.
- Highlight the most important ideas.
- Remove repetition between chunk summaries.
- Keep the final summary clear, structured, and professional.

Chunk summaries:
{combined_text}
"""

        return self.gemini_service.generate(prompt)
