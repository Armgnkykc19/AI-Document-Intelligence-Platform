\# Sprint 02 — RAG Foundation



\## Goal



Build the retrieval foundation of the AI Document Intelligence Platform by transforming documents into searchable vector representations.



\## Implemented Features



\- Text chunking service

\- Hierarchical document summarization

\- Structured AI document analysis

\- Sentence Transformer embedding generation

\- FAISS vector indexing

\- Document indexing endpoint



\## New Endpoints



\- POST /documents/test-chunks

\- POST /documents/test-embedding

\- POST /documents/index



\## Architecture



PDF

↓

Extract Text

↓

Chunking

↓

Embedding (all-MiniLM-L6-v2)

↓

FAISS Vector Index



\## Technologies



\- Sentence Transformers

\- all-MiniLM-L6-v2

\- FAISS

\- NumPy



\## Why Sentence Transformers?



We needed a lightweight embedding model that can run locally without requiring API calls for every embedding request. The model produces 384-dimensional semantic vectors suitable for retrieval tasks.



\## Why FAISS?



FAISS provides extremely fast similarity search over vector embeddings and is widely used for Retrieval-Augmented Generation (RAG) systems.



\## Alternatives Considered



\- Pinecone

\- Qdrant

\- Weaviate

\- ChromaDB

\- pgvector



FAISS was selected because it is lightweight, local, free, and ideal for learning and prototyping before moving to distributed vector databases.



\## What I Learned



\- Semantic embeddings

\- Vector similarity search

\- Chunking strategies

\- FAISS indexing

\- RAG architecture fundamentals



\## Interview Explanation



The system no longer relies solely on LLM generation. Instead, uploaded documents are split into chunks, converted into semantic embeddings, and indexed using FAISS. This allows the application to retrieve only the most relevant parts of a document before sending them to the language model, which is the core idea behind Retrieval-Augmented Generation (RAG).



\## Status



Completed.



\## Features Completed



\### Retrieval-Augmented Generation (RAG)



Implemented the first complete Retrieval-Augmented Generation (RAG) pipeline.



Pipeline:



PDF Upload

→ Text Extraction

→ Chunking

→ Embedding Generation

→ FAISS Vector Index

→ Semantic Retrieval

→ Gemini Context-Based Answer Generation



Implemented endpoints:



\- POST /documents/index

\- POST /documents/retrieve

\- POST /documents/ask



Technologies:



\- Sentence Transformers (all-MiniLM-L6-v2)

\- FAISS

\- Google Gemini

\- FastAPI



Current limitations:



\- Vector index exists only during the request.

\- No persistent document storage.

\- Single-document workflow.

\- No page-level citation support yet.



Next Sprint Goals:



\- Persistent document sessions

\- Reusable vector indexes

\- Document IDs

\- Multi-document support

