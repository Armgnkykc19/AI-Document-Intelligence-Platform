# Sprint 07 --- Retrieval Evaluation and Reranking

## 1. Sprint Overview

Sprint 07 transformed the retrieval layer from a working prototype into
a benchmark-driven hybrid retrieval pipeline. The focus of this sprint
was not only to improve retrieval quality, but also to make retrieval
measurable, reproducible, and safer against hallucinations.

### Objectives

-   Replace Euclidean distance with cosine similarity.
-   Normalize embeddings.
-   Migrate legacy FAISS indexes.
-   Add persistent index metadata.
-   Introduce page-level chunk metadata.
-   Filter low-information chunks.
-   Build an automated retrieval benchmark.
-   Separate answerable and no-answer evaluation.
-   Calibrate a confidence threshold.
-   Integrate Cross-Encoder reranking.
-   Prevent unsupported answers from reaching Gemini.

------------------------------------------------------------------------

## 2. Architecture Evolution

### Before Sprint 07

``` text
Question
→ Embedding
→ FAISS (L2)
→ Top-K Chunks
→ Gemini
```

Problems:

-   Euclidean distance for semantic retrieval.
-   No benchmark.
-   No threshold calibration.
-   Weak chunks could reach Gemini.
-   Manual evaluation only.

### After Sprint 07

``` text
Question
→ Normalized Embedding
→ Cosine Retrieval (FAISS)
→ Candidate Pool
→ Similarity Threshold
→ Cross-Encoder Reranking
→ Final Context
→ Gemini
```

------------------------------------------------------------------------

## 3. Retrieval Improvements

### Cosine Similarity

The vector index was migrated from **IndexFlatL2** to **IndexFlatIP**
using normalized embeddings, making inner product equivalent to cosine
similarity.

### Embedding Normalization

All document and query embeddings are normalized before indexing and
querying.

Verified using:

``` json
{
  "embedding_norm": 1.0
}
```

### Persistent Metadata

Each saved index now stores:

-   schema version
-   retrieval metric
-   embedding model

allowing future compatibility and automatic migrations.

### Legacy Migration

Older indexes are automatically rebuilt as cosine indexes while
preserving document IDs.

------------------------------------------------------------------------

## 4. Chunk Quality Filtering

A dedicated `chunk_quality_service.py` was introduced.

The filter removes chunks that contain little or no semantic
information, such as:

-   empty pages
-   titles only
-   extremely short fragments
-   incomplete text blocks

Measured improvement:

  Metric                           Before   After
  ------------------------------ -------- -------
  MRR                               0.861   0.917
  False Positive Document Rate      0.017   0.000

------------------------------------------------------------------------

## 5. Retrieval Benchmark

A benchmark containing **18 queries** was created.

### Answerable

12 questions covering:

-   discipline
-   future self
-   dream life
-   transformation agreement
-   Pub/Sub
-   TCP
-   threading
-   security
-   testing
-   limitations

### No-Answer

6 intentionally unsupported questions including:

-   database technology
-   budget
-   weather
-   PostgreSQL replication
-   salary
-   programming language

This benchmark enables objective regression testing after future
changes.

------------------------------------------------------------------------

## 6. Evaluation Metrics

The evaluator reports:

-   Hit Rate@K
-   Document Hit Rate@K
-   Precision@K
-   Recall@K
-   Mean Reciprocal Rank (MRR)
-   False Positive Document Rate
-   Similarity distributions
-   Threshold analysis

------------------------------------------------------------------------

## 7. Final Cosine Retrieval Results

  Metric                           Value
  ------------------------------ -------
  Hit Rate@5                       1.000
  Document Hit Rate@5              1.000
  Precision@5                      0.383
  Recall@5                         0.778
  MRR                              0.917
  False Positive Document Rate     0.000

The benchmark showed overlap between answerable and no-answer similarity
scores, making threshold calibration necessary.

------------------------------------------------------------------------

## 8. Threshold Calibration

Multiple thresholds were evaluated.

Final production threshold:

``` text
0.339
```

Configuration:

``` python
CANDIDATE_TOP_K = 10
FINAL_TOP_K = 5
MIN_ANSWER_SIMILARITY = 0.339
USE_RERANKER = True
```

This value minimizes false acceptance while maintaining strong retrieval
performance.

------------------------------------------------------------------------

## 9. Score-Gap Analysis

The difference between Top-1 and Top-2 similarity scores was evaluated
as an additional confidence signal.

Result:

-   no measurable improvement
-   identical balanced accuracy
-   higher rejection of valid questions

Therefore, score-gap filtering was intentionally **not** included in
production.

------------------------------------------------------------------------

## 10. Cross-Encoder Reranking

Model:

    cross-encoder/ms-marco-MiniLM-L6-v2

Responsibilities:

-   rerank cosine candidates
-   improve final context ordering
-   provide higher-quality evidence to Gemini

The model is cached using `@lru_cache(maxsize=1)` to avoid repeated
loading.

------------------------------------------------------------------------

## 11. Cosine vs Hybrid Retrieval

### Cosine

-   Precision@5: **0.383**
-   Recall@5: **0.778**
-   MRR: **0.917**

### Cosine + Cross Encoder

-   Precision@5: **0.417**
-   Recall@5: **0.778**
-   MRR: **0.889**

Interpretation:

-   better context ranking
-   higher precision
-   unchanged recall
-   reranker is **not** used for answer/no-answer decisions

------------------------------------------------------------------------

## 12. Final Hybrid Pipeline

Cosine similarity determines whether sufficient evidence exists.

Cross-Encoder determines which retrieved chunks are most relevant.

Gemini only receives reranked context when the cosine confidence exceeds
the calibrated threshold.

``` text
Question
→ Embedding
→ Cosine Retrieval
→ Top-10 Candidates
→ Similarity Threshold
→ Reject if below threshold
→ Cross-Encoder
→ Top-5 Chunks
→ Gemini
```

------------------------------------------------------------------------

## 13. API Improvements

Returned sources now include both retrieval signals:

``` json
{
  "similarity": 0.3767,
  "distance": 0.6232,
  "reranker_score": -3.3545
}
```

Additionally:

-   insufficient evidence → **422 Unprocessable Entity**
-   missing document → **404 Not Found**

------------------------------------------------------------------------

## 14. Validation

Verified successfully:

-   Answerable single-document query
-   No-answer single-document query
-   Answerable multi-document query
-   No-answer multi-document query

The system now refuses unsupported questions before invoking Gemini.

------------------------------------------------------------------------

## 15. Files Added

-   retrieval_config.py
-   chunk_quality_service.py
-   reranker_service.py
-   retrieval_benchmark.json
-   retrieval_evaluator.py

## Files Updated

-   embedding_service.py
-   vector_store_service.py
-   indexing_service.py
-   database_service.py
-   document_service.py
-   document_routes.py

------------------------------------------------------------------------

## 16. Sprint Outcome

Sprint 07 introduced a complete hybrid retrieval architecture featuring:

-   cosine similarity retrieval
-   normalized embeddings
-   versioned indexes
-   benchmark-driven evaluation
-   threshold calibration
-   Cross-Encoder reranking
-   no-answer protection
-   measurable retrieval quality

The retrieval layer is now significantly more robust, reproducible, and
production-ready than the previous implementation.

------------------------------------------------------------------------

## 17. Future Work

Planned improvements include:

-   larger benchmark datasets
-   Turkish benchmark questions
-   hard-negative examples
-   metadata-aware retrieval
-   hybrid dense + keyword retrieval
-   latency benchmarking
-   CI regression tests
-   embedding and reranker model comparison

------------------------------------------------------------------------

## Status

**Sprint 07: Completed**