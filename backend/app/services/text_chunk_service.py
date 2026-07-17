from typing import List


class TextChunkService:

    @staticmethod
    def split_text(
        text: str,
        chunk_size: int = 4000,
        overlap: int = 300
    ) -> List[str]:

        if not text:
            return []

        if chunk_size <= 0:
            raise ValueError(
                "chunk_size must be greater than zero."
            )

        if overlap < 0:
            raise ValueError(
                "overlap cannot be negative."
            )

        if overlap >= chunk_size:
            raise ValueError(
                "overlap must be smaller than chunk_size."
            )

        chunks = []
        start = 0

        while start < len(text):
            end = min(
                start + chunk_size,
                len(text)
            )

            chunks.append(
                text[start:end]
            )

            if end >= len(text):
                break

            start += chunk_size - overlap

        return chunks
