\# Sprint 05 — Page-Level Citations



\## Goal



Improve RAG answer transparency by connecting retrieved text chunks to their original PDF page numbers.



\## Implemented Features



\- Page-aware PDF extraction

\- Per-page text preservation

\- Page-based chunk generation

\- Chunk metadata support

\- FAISS persistence with chunk metadata

\- Page numbers in retrieval responses

\- Page numbers in RAG answer sources

\- Backward-compatible loading for older persisted indexes



\## Architecture



PDF  

→ Per-page text extraction  

→ Page-aware chunking  

→ Embedding generation  

→ FAISS indexing  

→ Chunk metadata persistence  

→ Semantic retrieval  

→ Answer generation  

→ Page-level citations



\## Citation Structure



Each retrieved source now contains:



\- rank

\- chunk\_index

\- page\_number

\- distance

\- preview



\## Why Page-Level Citations Matter



Page-level citations improve trust and usability by allowing users to verify generated answers against the original document.



They also prepare the platform for future features such as:



\- PDF page navigation

\- source highlighting

\- citation links

\- answer verification

\- evidence panels



\## Technical Decisions



\### Why preserve page boundaries before chunking?



Chunking the full document text would lose the relationship between a chunk and its original page. By extracting and chunking each page independently, every chunk retains reliable page metadata.



\### Why store chunk metadata separately?



FAISS stores vectors but does not manage application-level metadata. Chunk metadata is therefore persisted alongside chunk text in the JSON storage layer.



\## Backward Compatibility



Older FAISS indexes without page metadata can still be loaded. Their `page\_number` values may be null, while newly indexed documents contain full page references.



\## What I Learned



\- Page-aware document parsing

\- Metadata preservation through a RAG pipeline

\- Citation-oriented retrieval design

\- Backward-compatible storage evolution

\- Separation between vectors, text, and metadata



\## Interview Explanation



I extended the RAG pipeline to preserve PDF page boundaries before chunking. Each chunk now stores its originating page number, and this metadata is persisted alongside the FAISS index. Retrieval and question-answering endpoints return page-level citations, allowing users to verify answers directly against the source document.



\## Current Limitations



\- Citations identify pages but not exact bounding boxes

\- No highlighted text in a PDF viewer

\- No sentence-level citation mapping

\- Retrieval confidence is still represented using raw L2 distance

\- Older indexes may return null page numbers



\## Status



Completed.

