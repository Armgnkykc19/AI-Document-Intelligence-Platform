from collections.abc import Sequence

import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    MODEL_NAME = (
        "sentence-transformers/"
        "paraphrase-multilingual-MiniLM-L12-v2"
    )

    def __init__(self):
        self.model = SentenceTransformer(
            self.MODEL_NAME
        )

    def embed_text(
        self,
        text: str
    ) -> np.ndarray:
        cleaned_text = text.strip()

        if not cleaned_text:
            raise ValueError(
                "Text cannot be empty."
            )

        return self.model.encode(
            cleaned_text,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        ).astype("float32")

    def embed_texts(
        self,
        texts: Sequence[str]
    ) -> np.ndarray:
        cleaned_texts = [
            text.strip()
            for text in texts
            if isinstance(text, str)
            and text.strip()
        ]

        if not cleaned_texts:
            raise ValueError(
                "At least one non-empty text is required."
            )

        return self.model.encode(
            cleaned_texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        ).astype("float32")
