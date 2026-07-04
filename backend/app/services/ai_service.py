from abc import ABC, abstractmethod


class AIService(ABC):
    @abstractmethod
    def summarize(self, text: str) -> str:
        pass

    @abstractmethod
    def extract_key_points(self, text: str):
        pass

    @abstractmethod
    def answer_question(self, text: str, question: str):
        pass
