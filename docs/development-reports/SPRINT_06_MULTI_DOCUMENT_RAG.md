# Sprint 06 — Multi-Document RAG

## Goal

Enable the platform to answer questions using multiple indexed PDF documents within a single Retrieval-Augmented Generation (RAG) pipeline.

---

## Implemented Features

- Multi-document question request model
- Multi-document question answering endpoint
- Selection of multiple indexed documents using document IDs
- Automatic loading of FAISS indexes from RAM or disk
- Semantic retrieval from every selected document
- Global ranking of retrieved chunks
- Combined context generation
- Gemini answer generation across multiple documents
- Document-aware and page-aware citations
- Initial relevance filtering using L2 distance

---

## New Endpoint

```
POST /documents/ask-multiple
```

---

## Request Example

```json
{
  "document_ids": [
    "document-id-1",
    "document-id-2"
  ],
  "question": "What does the document say about discipline?"
}
```

---

## Processing Pipeline

```
Selected Documents
        │
        ▼
Load FAISS Indexes
        │
        ▼
Generate Query Embedding
        │
        ▼
Retrieve Candidate Chunks Per Document
        │
        ▼
Merge Retrieved Chunks
        │
        ▼
Global Distance Ranking
        │
        ▼
Relevance Filtering
        │
        ▼
Combined Context Construction
        │
        ▼
Gemini Answer Generation
        │
        ▼
Return Document & Page Citations
```

---

## Returned Source Structure

Each returned source contains:

- rank
- document_id
- filename
- chunk_index
- page_number
- distance
- preview

---

## Technical Decisions

### Why search each document separately?

Each indexed document currently owns an independent FAISS index. Searching each document independently preserves the storage architecture while avoiding rebuilding a global vector index for every request.

### Why perform global ranking?

Each document produces its own candidate chunks. Global ranking compares all retrieved chunks together and keeps only the strongest evidence across the selected document collection.

### Why allow some selected documents to contribute nothing?

A selected document may simply not contain relevant information. A multi-document RAG system should not force every selected document into the final answer.

### Why keep the current distance threshold?

The current threshold is only an initial heuristic.

Changing it after observing a single test case would be poor engineering practice because it could improve one scenario while hurting many others.

Proper threshold calibration requires a representative evaluation dataset.

---

## Test Result

The system was tested using:

- Manifesto.pdf
- Presentation_Study_Guide.pdf

Question:

> What does the document say about discipline?

Observed behavior:

- The generated answer relied almost entirely on Manifesto.pdf.
- Page-level citations correctly pointed to the relevant pages.
- The second document did not influence the generated answer.
- One weak candidate from the second document still appeared in the retrieved source list because it passed the temporary L2 threshold.

Overall, the multi-document retrieval pipeline behaved correctly.

---

## Current Retrieval Limitation

The current retrieval system uses:

- all-MiniLM-L6-v2 embeddings
- FAISS IndexFlatL2
- Raw L2 distance
- Manual distance threshold

Raw L2 distance is not an ideal confidence score.

Weakly related chunks may occasionally survive the filtering stage.

---

## Planned Retrieval Improvements

- Normalize document embeddings
- Normalize query embeddings
- Replace raw L2 comparison with cosine similarity
- Calibrate relevance thresholds using evaluation data
- Introduce score-gap filtering
- Add optional Cross-Encoder reranking
- Measure retrieval quality using Precision@K and Recall@K

---

## What I Learned

- Multi-index semantic retrieval
- Global ranking across multiple FAISS indexes
- Context aggregation for LLM prompting
- Multi-document source attribution
- Retrieval filtering
- Why nearest-neighbor search is not equivalent to semantic relevance
- Why retrieval systems must be evaluated using representative datasets

---

## Interview Explanation

I extended the existing RAG pipeline to support querying multiple indexed PDF documents simultaneously.

Each selected document is loaded from its own persistent FAISS index. Candidate chunks are retrieved independently, merged into a common candidate pool, globally ranked, filtered by relevance, and finally provided to Gemini as a unified context.

Each returned source preserves its originating document, page number, chunk index, and retrieval distance, allowing generated answers to remain transparent and verifiable.

During testing I also identified one important retrieval-quality limitation: raw L2 distance is not a calibrated confidence metric. Rather than tuning thresholds based on a single example, I documented normalization, cosine similarity, reranking, and evaluation metrics as the next engineering improvements.

---

## Status

**Completed**