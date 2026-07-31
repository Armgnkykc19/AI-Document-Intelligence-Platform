# Retrieval Evaluation

## Overview

The AI Document Intelligence Platform includes a retrieval evaluation framework for measuring the quality of the document retrieval pipeline independently of answer generation.

The evaluation process executes the same retrieval pipeline used by the application, compares the retrieved documents against a ground-truth dataset, and reports standard information retrieval metrics. This makes it possible to benchmark retrieval quality, detect regressions, and evaluate future retrieval improvements.

---

# Architecture

The evaluation workflow is illustrated below.

```
Evaluation Dataset
        │
        ▼
Question
        │
        ▼
Retrieval Pipeline
        │
        ▼
Top-K Retrieved Results
        │
        ▼
Filename Matching
        │
        ▼
Evaluation Metrics
```

The evaluation process intentionally excludes AI answer generation. Only retrieval performance is measured.

---

# Components

The evaluation module consists of the following components.

| Component | Purpose |
|----------|---------|
| `evaluation/dataset.json` | Ground-truth evaluation dataset |
| `EvaluationService` | Executes evaluation and calculates metrics |
| `scripts/evaluate_retrieval.py` | Command-line evaluation script |
| `tests/unit/test_evaluation_service.py` | Unit tests for the evaluation framework |

---

# Dataset Format

Evaluation cases are stored in:

```
evaluation/dataset.json
```

Each evaluation case follows the structure below.

```json
{
    "id": "query-001",
    "question": "Example question",
    "relevant_documents": [
        "example.pdf"
    ]
}
```

### Fields

| Field | Description |
|------|-------------|
| `id` | Unique evaluation identifier |
| `question` | Natural language query |
| `relevant_documents` | Expected document filename(s) |

Multiple relevant documents are supported.

---

# Evaluation Metrics

The framework calculates three standard retrieval metrics.

## Hit Rate

Determines whether at least one relevant document appears within the first *K* retrieved results.

Reported values:

- Hit@1
- Hit@3
- Hit@5

---

## Recall

Measures how many expected relevant documents are successfully retrieved within the first *K* results.

Reported values:

- Recall@1
- Recall@3
- Recall@5

---

## Mean Reciprocal Rank (MRR)

Measures how early the first relevant document appears in the ranked retrieval results.

A value closer to **1.0** indicates better retrieval quality.

---

# Evaluation Workflow

The evaluation process performs the following steps.

1. Load the evaluation dataset.
2. Execute the retrieval pipeline for every query.
3. Collect the retrieved document filenames.
4. Compare retrieved filenames with the expected filenames.
5. Calculate retrieval metrics.
6. Generate the final evaluation report.

---

# Running the Evaluation

Run the evaluation from the backend directory.

```bash
python -m scripts.evaluate_retrieval
```

Example output:

```text
============================================================
Retrieval Evaluation
============================================================
Queries : 10

Hit@1   : 1.000
Hit@3   : 1.000
Hit@5   : 1.000

Recall@1 : 1.000
Recall@3 : 1.000
Recall@5 : 1.000

MRR : 1.000
```

---

# Design Decisions

The retrieval evaluation framework is designed with the following principles.

- Retrieval is evaluated independently from answer generation.
- The same retrieval pipeline used by the application is reused during evaluation.
- Duplicate filenames are ignored before evaluation.
- Multiple relevant documents are supported.
- Standard retrieval metrics are used for benchmarking.
- The evaluation script reuses a single `IndexingService` instance to avoid repeated embedding model initialization.

---

# Future Improvements

Possible future enhancements include:

- Precision@K
- Normalized Discounted Cumulative Gain (NDCG)
- Larger benchmark datasets
- Domain-specific evaluation datasets
- Automatic regression comparison between evaluation runs
