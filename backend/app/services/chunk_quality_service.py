import re


class ChunkQualityService:
    MIN_CHARACTERS = 100
    MIN_WORDS = 18
    MIN_WORDS_WITHOUT_SENTENCE = 60

    @classmethod
    def is_indexable(cls, text: str) -> bool:
        if not text or not text.strip():
            return False

        cleaned_text = re.sub(r"\s+", " ", text).strip()
        words = cleaned_text.split()

        if len(cleaned_text) < cls.MIN_CHARACTERS:
            return False

        if len(words) < cls.MIN_WORDS:
            return False

        sentence_ending_count = sum(
            cleaned_text.count(symbol)
            for symbol in (".", "!", "?")
        )

        # Kısa ve hiçbir tam cümle içermeyen başlık/kapak bloklarını eler.
        if (
            sentence_ending_count == 0
            and len(words) < cls.MIN_WORDS_WITHOUT_SENTENCE
        ):
            return False

        return True
