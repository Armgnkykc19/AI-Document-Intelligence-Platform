# Backend Architecture

## Overview

The AI Document Intelligence Platform follows a layered architecture that separates HTTP handling, business logic, document processing, retrieval, AI integration, and evaluation into independent components.

Each layer has a single responsibility and communicates through well-defined interfaces. This separation improves maintainability, testability, and extensibility while reducing coupling between different parts of the system.

The overall request flow is illustrated below.

```text
Client
   │
   ▼
FastAPI Routes
   │
   ▼
Application Services
   │
   ├──────────────► Database
   │
   ├──────────────► Vector Store
   │
   ├──────────────► Embedding Service
   │
   ├──────────────► Retrieval Evaluation
   │
   └──────────────► AI Provider
   │
   ▼
Response Models
   │
   ▼
HTTP Response
```

---

# Route Layer

The route layer exposes the public REST API of the application.

Routes are located in:

```text
backend/app/routes/
```

Their responsibilities include:

- Receiving HTTP requests
- Validating request models
- Invoking application services
- Converting exceptions into HTTP responses
- Returning typed response models

Business logic is intentionally excluded from route handlers.

---

# Service Layer

Application behavior is implemented inside the service layer.

Services are located in:

```text
backend/app/services/
```

Major responsibilities include:

- Document indexing
- Semantic retrieval
- Multi-document retrieval
- Question answering
- Summarization
- Citation validation
- Metadata management
- Embedding generation
- Retrieval evaluation
- External AI communication

Because services are independent from FastAPI, they can be reused by HTTP endpoints, CLI tools, automated evaluation scripts, or future background workers.

---

# Data Models

Application models are implemented using Pydantic.

Models are located in:

```text
backend/app/models/
```

They define:

- Request models
- Response models
- Document metadata
- Retrieved chunks
- Citation structures
- Error responses

Using explicit models creates a stable interface between the internal implementation and external API consumers.

---

# Document Processing Pipeline

Documents follow a processing pipeline before becoming searchable.

```text
Uploaded Document
        │
        ▼
PDF Processing
        │
        ▼
Text Extraction
        │
        ▼
Cleaning
        │
        ▼
Chunk Generation
        │
        ▼
Embedding Generation
        │
        ▼
Vector Index
        │
        ▼
Metadata Storage
```

Each stage performs one specific task and can evolve independently.

---

# Embedding Layer

Both document chunks and user queries are converted into dense vector embeddings.

This enables semantic search rather than simple keyword matching.

The embedding implementation is isolated so that providers or embedding models can be replaced without affecting the rest of the application.

---

# Vector Store

The vector store manages semantic document search.

During retrieval the application:

1. Generates an embedding for the user query.
2. Searches the vector index.
3. Retrieves the most relevant chunks.
4. Optionally reranks the results.
5. Builds the context used for answer generation.

Vector indexes are runtime artifacts and are excluded from version control.

---

# Retrieval Pipeline

The retrieval pipeline is responsible for identifying the most relevant document content.

The pipeline consists of:

```text
User Question
        │
        ▼
Embedding Generation
        │
        ▼
Similarity Search
        │
        ▼
Candidate Chunks
        │
        ▼
Optional Reranking
        │
        ▼
Context Selection
        │
        ▼
Answer Generation
```

Separating retrieval from answer generation allows each stage to evolve independently.

---

# Retrieval Evaluation

The project includes an independent retrieval evaluation framework.

Unlike the question answering pipeline, retrieval evaluation measures only retrieval quality and excludes AI-generated responses.

The evaluation workflow consists of:

```text
Evaluation Dataset
        │
        ▼
Retrieval Pipeline
        │
        ▼
Retrieved Documents
        │
        ▼
Metric Calculation
```

The framework reports:

- Hit Rate
- Recall
- Mean Reciprocal Rank (MRR)

This allows retrieval improvements to be benchmarked independently from language model performance.

---

# Database Layer

Persistent application metadata is stored separately from vector indexes.

Typical records include:

- Document identifiers
- Filenames
- Upload metadata
- Index information
- Processing status

Database access remains isolated from the HTTP layer.

Runtime database files are excluded from version control.

---

# AI Integration

All communication with the language model is isolated inside dedicated services.

Responsibilities include:

- Question answering
- Document summarization
- Document analysis
- Citation-aware generation

Keeping provider-specific logic isolated simplifies testing and future provider replacement.

---

# Response Models

Every public endpoint returns a dedicated response model.

Response models provide:

- Stable JSON structures
- Automatic serialization
- OpenAPI documentation
- Type validation
- Consistent API contracts

---

# Error Handling

Application services raise exceptions whenever an operation cannot be completed.

The route layer converts these exceptions into documented HTTP responses.

Typical failures include:

- Invalid requests
- Missing documents
- Retrieval failures
- AI provider failures
- Citation validation failures

---

# Testing Strategy

Testing is organized into multiple layers.

```text
backend/tests/

├── unit/
└── integration/
```

The project currently includes:

- Unit tests
- Integration tests
- OpenAPI contract tests
- Retrieval evaluation tests

Each layer validates a different aspect of the system.

---

# Continuous Integration

Every supported push and pull request executes the backend validation workflow.

The workflow verifies that:

- Dependencies install successfully
- The application imports correctly
- Backend tests pass
- Retrieval evaluation executes successfully
- OpenAPI documentation can be generated

These checks ensure that both functionality and retrieval quality remain stable over time.

---

# Design Principles

The backend architecture follows these principles.

- Clear separation of responsibilities
- Layered architecture
- Strong typing with Pydantic
- Independent business logic
- Modular retrieval pipeline
- Isolated AI integrations
- Automated API documentation
- Contract verification through testing
- Retrieval quality validation
- Continuous integration and automated verification
