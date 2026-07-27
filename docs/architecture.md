\# Backend Architecture



\## Overview



The backend follows a layered architecture that separates HTTP handling, business logic, data persistence, document processing, retrieval, and AI integration into independent components.



Each layer has a single responsibility and communicates only through well-defined interfaces.



This approach makes the system easier to understand, maintain, test, and extend while reducing coupling between different parts of the application.



The overall request flow is:



```text

Client

&#x20;   │

&#x20;   ▼

FastAPI Routes

&#x20;   │

&#x20;   ▼

Application Services

&#x20;   │

&#x20;   ├──────────────► Database

&#x20;   │

&#x20;   ├──────────────► Vector Store

&#x20;   │

&#x20;   ├──────────────► Embedding Service

&#x20;   │

&#x20;   └──────────────► AI Provider

&#x20;   │

&#x20;   ▼

Response Models

&#x20;   │

&#x20;   ▼

HTTP Response

```



\---



\# Route Layer



The route layer represents the public HTTP interface of the application.



Routes are located under:



```text

backend/app/routes/

```



The primary document endpoints are implemented in:



```text

backend/app/routes/document\_routes.py

```



Routes are responsible for:



\- receiving HTTP requests;

\- validating incoming request models;

\- calling the appropriate service functions;

\- translating application exceptions into HTTP responses;

\- returning typed response models.



Routes intentionally remain lightweight.



Business logic should never be implemented directly inside route handlers.



Keeping routes focused on HTTP concerns improves readability and simplifies testing.



\---



\# Service Layer



Application behavior is implemented inside the service layer.



Service modules are located under:



```text

backend/app/services/

```



Services perform the core document intelligence operations, including:



\- document indexing;

\- document retrieval;

\- question answering;

\- summarization;

\- citation validation;

\- metadata management;

\- embedding generation;

\- retrieval ranking;

\- communication with external AI services.



Because services are independent from FastAPI, they can be tested without creating HTTP requests.



This separation also allows future interfaces such as CLI tools, background workers, or scheduled jobs to reuse the same business logic.



\---



\# Data Models



Pydantic models define the application's public data structures.



Model definitions are located under:



```text

backend/app/models/

```



Document-related models are primarily implemented in:



```text

backend/app/models/document\_models.py

```



These models define:



\- request bodies;

\- response bodies;

\- document metadata;

\- retrieved chunks;

\- document references;

\- standardized error responses.



Using explicit models creates a stable boundary between internal Python objects and externally exposed JSON.



\---



\# Document Processing Pipeline



Before documents become searchable, they pass through a processing pipeline.



The pipeline consists of several independent stages:



```text

Uploaded Document

&#x20;       │

&#x20;       ▼

Text Extraction

&#x20;       │

&#x20;       ▼

Cleaning

&#x20;       │

&#x20;       ▼

Chunk Generation

&#x20;       │

&#x20;       ▼

Embedding Generation

&#x20;       │

&#x20;       ▼

Vector Index

&#x20;       │

&#x20;       ▼

Metadata Storage

```



Each stage performs a single task.



This modular structure allows individual components to evolve without affecting the rest of the pipeline.



\---



\# Text Chunking



Large documents cannot be processed efficiently as a single block of text.



Instead, documents are divided into smaller chunks.



Chunking provides several benefits:



\- improves retrieval precision;

\- reduces embedding size;

\- produces more relevant AI prompts;

\- allows answers to reference specific document sections.



Chunk quality directly affects retrieval quality.



For this reason, invalid or empty chunks are filtered before indexing.



\---



\# Embedding Layer



Embeddings convert natural language into numerical vector representations.



Instead of searching documents using only exact keywords, semantic similarity can be used.



Both document chunks and user questions are converted into embeddings.



The embedding layer remains isolated from the rest of the application so that providers or models can be replaced without affecting routes or services.



\---



\# Vector Store



The vector store is responsible for semantic search.



Indexed document chunks are stored together with their embeddings.



When a user submits a question, the system performs the following operations:



1\. generate an embedding for the question;

2\. search for similar document embeddings;

3\. retrieve the most relevant chunks;

4\. optionally rerank the results;

5\. provide the selected context to the language model.



The vector index is runtime data and is therefore excluded from version control.



\---



\# Retrieval and Reranking



Similarity search identifies candidate document chunks.



These candidates may not always represent the strongest evidence.



An optional reranking stage evaluates retrieved chunks again using a more precise scoring strategy.



The highest-ranked chunks are selected as context for answer generation.



Separating retrieval from reranking allows each component to improve independently.



\---



\# Database Layer



Persistent application data is stored separately from vector indexes.



Typical database records include:



\- document identifiers;

\- filenames;

\- upload metadata;

\- indexing status;

\- processing information.



Database access remains isolated from HTTP routes.



This allows storage implementations to change without affecting API behavior.



Runtime database files are intentionally ignored by Git.



\---



\# AI Integration



The language model is accessed through a dedicated service layer.



The AI provider is responsible for tasks such as:



\- answer generation;

\- summarization;

\- document analysis;

\- natural language reasoning.



Routes never communicate directly with external AI services.



Keeping provider-specific code isolated provides several advantages:



\- easier testing;

\- simpler provider replacement;

\- centralized error handling;

\- cleaner application architecture.



External failures are converted into documented HTTP responses before reaching clients.



\---



\# Response Models



Every public endpoint returns a typed response model.



Response models provide:



\- consistent JSON structures;

\- automatic serialization;

\- OpenAPI documentation;

\- type validation;

\- stable API contracts.



Returning explicit models instead of raw dictionaries prevents accidental exposure of internal implementation details.



\---



\# Error Handling



Application services raise exceptions whenever an operation cannot be completed.



The route layer converts these exceptions into appropriate HTTP responses.



Examples include:



\- invalid request;

\- document not found;

\- retrieval failure;

\- AI provider unavailable;

\- citation validation failure.



Documented error responses ensure clients always receive predictable error structures.



\---



\# Testing Strategy



Testing is organized into multiple levels.



```text

backend/tests/



├── unit/

└── integration/

```



Unit tests validate individual components independently.



Integration tests verify interaction between multiple components through the FastAPI application.



OpenAPI contract tests verify the public API definition separately from functional behavior.



Each testing level protects a different aspect of the application.



\---



\# Continuous Integration



Every supported push and pull request triggers the backend CI workflow.



The workflow verifies that:



\- dependencies install successfully;

\- the application imports correctly;

\- all backend tests pass;

\- the OpenAPI schema can be generated.



Running these checks inside a clean environment reduces the likelihood of machine-specific issues entering the repository.



\---



\# Design Principles



The backend architecture follows several guiding principles.



\- Clear separation of responsibilities.

\- Small, focused modules.

\- Explicit API boundaries.

\- Strong typing through Pydantic models.

\- Independent business logic.

\- Isolated external integrations.

\- Automatically generated documentation.

\- Automated contract verification.

\- Continuous validation through CI.



These principles allow the platform to scale while keeping the codebase maintainable and predictable for future development.

