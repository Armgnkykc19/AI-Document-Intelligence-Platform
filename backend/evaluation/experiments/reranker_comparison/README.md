# Reranker Comparison Experiment

This directory contains the experimental retrieval evaluation workflow used to compare normalized cosine retrieval with Cross-Encoder reranking.

The experiment was created before the current production evaluation framework and is preserved for historical analysis and future reranker research.

## Purpose

The experiment evaluates:

- cosine retrieval,
- cosine retrieval followed by Cross-Encoder reranking,
- English and Turkish query performance,
- answerable and no-answer queries,
- retrieval thresholds,
- false acceptance and false rejection rates,
- document-level and page-level retrieval quality.

## Files

- `retrieval_evaluator.py` – Executes the comparison experiment.
- `retrieval_benchmark.json` – Contains the bilingual benchmark dataset used by the experiment.

## Current Production Evaluation

The active production evaluation workflow is located at:

```text
backend/evaluation/dataset.json
backend/app/services/evaluation_service.py
backend/scripts/evaluate_retrieval.py
backend/scripts/evaluate_retrieval.py
```

The production pipeline currently uses normalized cosine similarity without Cross-Encoder reranking.

## Notes

This experiment depends on locally indexed benchmark documents and may download embedding and reranker model weights when executed.

Generated reports are written under:

```text
backend/evaluation/results/
```

Runtime evaluation reports are ignored by Git.
