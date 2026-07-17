import pytest

import app.services.hierarchical_summarizer as summarizer_module
from app.services.hierarchical_summarizer import HierarchicalSummarizer


class FakeGeminiService:
    def __init__(self):
        self.prompts = []
        self.responses = []

    def generate(self, prompt):
        self.prompts.append(prompt)

        if self.responses:
            return self.responses.pop(0)

        return "generated summary"


@pytest.fixture
def summarizer(monkeypatch):
    fake_gemini = FakeGeminiService()

    monkeypatch.setattr(
        summarizer_module,
        "GeminiService",
        lambda: fake_gemini,
    )

    service = HierarchicalSummarizer()
    service.fake_gemini = fake_gemini

    return service


def test_initializes_gemini_service(summarizer):
    assert isinstance(
        summarizer.gemini_service,
        FakeGeminiService,
    )


def test_summarize_long_text_uses_expected_chunk_settings(
    summarizer,
    monkeypatch,
):
    captured = {}

    def fake_split_text(text, chunk_size, overlap):
        captured["text"] = text
        captured["chunk_size"] = chunk_size
        captured["overlap"] = overlap
        return ["chunk"]

    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        fake_split_text,
    )

    summarizer.fake_gemini.responses = [
        "chunk summary",
        "final summary",
    ]

    summarizer.summarize_long_text("document text")

    assert captured["text"] == "document text"
    assert captured["chunk_size"] == 15000
    assert captured["overlap"] == 500


def test_summarize_long_text_returns_expected_structure(
    summarizer,
    monkeypatch,
):
    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: [
            "first chunk",
            "second chunk",
        ],
    )

    summarizer.fake_gemini.responses = [
        "first summary",
        "second summary",
        "final summary",
    ]

    result = summarizer.summarize_long_text("long text")

    assert result == {
        "chunk_count": 2,
        "chunk_summaries": [
            "first summary",
            "second summary",
        ],
        "final_summary": "final summary",
    }


def test_summarizes_every_chunk(
    summarizer,
    monkeypatch,
):
    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: [
            "chunk one",
            "chunk two",
            "chunk three",
        ],
    )

    summarizer.fake_gemini.responses = [
        "summary one",
        "summary two",
        "summary three",
        "combined summary",
    ]

    result = summarizer.summarize_long_text("text")

    assert result["chunk_count"] == 3
    assert result["chunk_summaries"] == [
        "summary one",
        "summary two",
        "summary three",
    ]

    assert len(summarizer.fake_gemini.prompts) == 4


def test_chunk_prompt_contains_chunk_text(
    summarizer,
):
    summarizer.fake_gemini.responses = [
        "summary",
    ]

    result = summarizer._summarize_chunk(
        chunk="Important document content",
        chunk_index=1,
        total_chunks=3,
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert result == "summary"
    assert "Important document content" in prompt


def test_chunk_prompt_contains_chunk_position(
    summarizer,
):
    summarizer._summarize_chunk(
        chunk="text",
        chunk_index=2,
        total_chunks=5,
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert "part 2 of 5" in prompt


def test_chunk_prompt_contains_grounding_rules(
    summarizer,
):
    summarizer._summarize_chunk(
        chunk="text",
        chunk_index=1,
        total_chunks=1,
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert "Preserve important facts" in prompt
    assert "Do not add information" in prompt
    assert "Keep the summary concise" in prompt


def test_combined_summary_prompt_contains_all_summaries(
    summarizer,
):
    summarizer.fake_gemini.responses = [
        "final result",
    ]

    result = summarizer._summarize_combined_summaries(
        [
            "First summary",
            "Second summary",
        ]
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert result == "final result"
    assert "First summary" in prompt
    assert "Second summary" in prompt


def test_combined_summary_prompt_labels_summaries(
    summarizer,
):
    summarizer._summarize_combined_summaries(
        [
            "Summary A",
            "Summary B",
            "Summary C",
        ]
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert "Chunk 1 Summary:" in prompt
    assert "Chunk 2 Summary:" in prompt
    assert "Chunk 3 Summary:" in prompt


def test_combined_summary_prompt_contains_final_summary_rules(
    summarizer,
):
    summarizer._summarize_combined_summaries(
        ["summary"]
    )

    prompt = summarizer.fake_gemini.prompts[0]

    assert "Create one coherent final summary" in prompt
    assert "Remove repetition" in prompt
    assert "structured, and professional" in prompt


def test_chunk_summaries_are_generated_in_order(
    summarizer,
    monkeypatch,
):
    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: [
            "first",
            "second",
        ],
    )

    summarizer.fake_gemini.responses = [
        "summary first",
        "summary second",
        "final",
    ]

    result = summarizer.summarize_long_text("text")

    assert result["chunk_summaries"] == [
        "summary first",
        "summary second",
    ]

    assert "first" in summarizer.fake_gemini.prompts[0]
    assert "second" in summarizer.fake_gemini.prompts[1]


def test_final_summary_is_generated_after_chunk_summaries(
    summarizer,
    monkeypatch,
):
    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: [
            "first",
            "second",
        ],
    )

    summarizer.fake_gemini.responses = [
        "summary one",
        "summary two",
        "final summary",
    ]

    result = summarizer.summarize_long_text("text")

    final_prompt = summarizer.fake_gemini.prompts[-1]

    assert result["final_summary"] == "final summary"
    assert "summary one" in final_prompt
    assert "summary two" in final_prompt


def test_single_chunk_still_generates_final_summary(
    summarizer,
    monkeypatch,
):
    monkeypatch.setattr(
        summarizer_module.TextChunkService,
        "split_text",
        lambda *args, **kwargs: ["only chunk"],
    )

    summarizer.fake_gemini.responses = [
        "chunk summary",
        "final summary",
    ]

    result = summarizer.summarize_long_text("text")

    assert result["chunk_count"] == 1
    assert result["chunk_summaries"] == [
        "chunk summary"
    ]
    assert result["final_summary"] == "final summary"
    assert len(summarizer.fake_gemini.prompts) == 2