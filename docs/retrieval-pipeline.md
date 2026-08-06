# Retrieval Pipeline

## Overview

The platform uses a multilingual semantic retrieval pipeline to identify relevant document evidence before generating an AI response.

The production retrieval path combines:

- multilingual embeddings,
- normalized vector search,
- FAISS similarity retrieval,
- answerability detection,
- dynamic context compression,
- multi-document support,
- grounded Gemini answer generation.

The retrieval pipeline is designed to reduce irrelevant context, avoid unsupported answers, and preserve citation traceability.

---

## Retrieval Workflow

The production workflow is:

```text
Indexed Documents
        │
        ▼
User Question
        │
        ▼
Question Validation
        │
        ▼
Question Embedding
        │
        ▼
FAISS Similarity Search
        │
        ▼
Candidate Retrieval
        │
        ▼
Answerability Check
        │
        ▼
Dynamic Context Compression
        │
        ▼
Grounded Answer Generation
        │
        ▼
Citation Validation
        │
        ▼
Final Response
```

For multi-document requests, the platform searches across all selected document indexes, combines the retrieved candidates, ranks them by similarity, and prepares a shared context for answer generation.

---

## Multilingual Retrieval

The platform uses:

```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

The model generates 384-dimensional embeddings and supports multilingual semantic similarity.

This enables scenarios such as:

- Turkish questions against English documents,
- English questions against Turkish documents,
- cross-language retrieval across multiple documents,
- same-language answer generation after multilingual retrieval.

Both indexed chunk embeddings and question embeddings are normalized before retrieval.

FAISS `IndexFlatIP` is used because the inner product of normalized vectors is equivalent to cosine similarity.

---

## Retrieval Configuration

The production retrieval configuration is centralized in:

```text
backend/app/config/retrieval_config.py
```

The current configuration includes:

```text
CANDIDATE_TOP_K = 10
FINAL_TOP_K = 5
MIN_ANSWER_SIMILARITY = 0.445
CONTEXT_RELATIVE_SCORE_RATIO = 0.75
USE_RERANKER = False
```

Configuration responsibilities:

- `CANDIDATE_TOP_K` controls the initial retrieval pool.
- `FINAL_TOP_K` limits the maximum number of final sources.
- `MIN_ANSWER_SIMILARITY` defines the minimum evidence score required for answer generation.
- `CONTEXT_RELATIVE_SCORE_RATIO` removes candidates that are weak relative to the strongest result.
- `USE_RERANKER` determines whether Cross-Encoder reranking is enabled.

---

## Answerability Detection

Before calling Gemini, the platform checks the strongest retrieval score.

If the highest similarity score is below the configured threshold, the request is rejected before answer generation.

Current threshold:

```text
0.445
```

Example unsupported request:

```json
{
  "document_ids": [
    "document-id"
  ],
  "question": "What weather conditions are expected tomorrow?"
}
```

Expected response:

```text
HTTP 422 Unprocessable Entity
```

```json
{
  "detail": "The indexed documents do not contain enough relevant information to answer this question reliably."
}
```

This mechanism reduces hallucination risk and avoids unnecessary AI service calls.

---

## Dynamic Context Compression

The platform retrieves a larger candidate pool but does not automatically send every retrieved chunk to Gemini.

The strongest similarity score is used to calculate a relative context threshold.

Current relative score ratio:

```text
0.75
```

Example:

```text
Strongest score: 0.60
Relative ratio: 0.75
Context threshold: 0.45
```

Only chunks scoring at least `0.45` are retained.

This reduces:

- irrelevant context,
- token usage,
- unnecessary citations,
- answer latency,
- hallucination risk.

The number of retained chunks is also limited by `FINAL_TOP_K`.

---

## Multi-Document Retrieval

The question-answering endpoint accepts one or multiple document identifiers.

Example:

```json
{
  "document_ids": [
    "document-id-1",
    "document-id-2"
  ],
  "question": "What do these documents explain about the topic?"
}
```

The document identifiers are:

- validated,
- cleaned,
- deduplicated,
- resolved through persistent document metadata.

Retrieval is then performed across every selected document.

The final candidate pool is ranked globally rather than independently per document.

This allows evidence from multiple knowledge sources to appear in the same grounded answer.

---

## Unified Question-Answering Endpoint

Question answering is handled through:

```text
POST /documents/ask
```

The same endpoint supports both single-document and multi-document requests.

Single-document example:

```json
{
  "document_ids": [
    "document-id-1"
  ],
  "question": "What does the document explain?"
}
```

Multi-document example:

```json
{
  "document_ids": [
    "document-id-1",
    "document-id-2"
  ],
  "question": "How do the selected documents compare?"
}
```

The endpoint returns:

- the original question,
- selected document metadata,
- the grounded answer,
- validated citations,
- ranked source metadata.

Detailed request and response contracts are documented in:

```text
docs/api-contracts.md
```

---

## Reranker Evaluation

The project includes a Cross-Encoder reranker implementation for experimentation.

The reranker was evaluated using bilingual benchmark data.

Although reranking improved some English retrieval cases, it reduced Turkish retrieval quality and increased false rejection risk.

Observed weaknesses included:

- lower Turkish precision,
- lower Turkish recall,
- lower Turkish Mean Reciprocal Rank,
- higher false-positive document rate,
- higher false-reject rate.

Because multilingual retrieval is a primary platform requirement, normalized cosine retrieval remains the production configuration.

The experimental reranker workflow is preserved under:

```text
backend/evaluation/experiments/reranker_comparison/
```

---

## Retrieval Evaluation

The production retrieval path is evaluated independently from answer generation.

The current benchmark covers:

- semantic retrieval,
- acronym retrieval,
- exact-term retrieval,
- numeric retrieval,
- table retrieval,
- cross-language retrieval,
- multi-document retrieval.

Run the benchmark from the backend directory:

```bash
python -m scripts.evaluate_retrieval
```

Detailed evaluation documentation is available in:

```text
docs/retrieval-evaluation.md
```
