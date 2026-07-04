from typing import List


class TextChunkService:

    @staticmethod
    def split_text(
        text: str,
        chunk_size: int = 4000,
        overlap: int = 300
    ) -> List[str]:

        chunks = []

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunks.append(text[start:end])

            start += chunk_size - overlap

        return chunks
