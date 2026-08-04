# AI Document Intelligence Platform



AI Document Intelligence Platform is a multilingual Retrieval-Augmented Generation application built for persistent PDF indexing, semantic retrieval, multi-document question answering, and citation-grounded AI responses.



The platform allows users to upload and index PDF documents once, then ask unlimited questions across one or multiple indexed documents without uploading the same files again. Answers are generated only from retrieved document evidence and include validated inline citations.



## Project Status

The platform currently provides a complete full-stack document intelligence workflow with the following capabilities:

- responsive React and TypeScript frontend,
- FastAPI backend,
- persistent PDF indexing,
- page-level text extraction,
- multilingual semantic retrieval,
- single-document and multi-document question answering,
- citation-grounded answer generation,
- structured citation metadata,
- retrieved source visualization,
- document upload and indexing interface,
- indexed document library,
- multi-document selection,
- document deletion with confirmation,
- automatic document library refresh,
- question input and grounded answer display,
- loading, empty, success, and error states,
- backend health status display,
- answerability detection,
- configurable retrieval thresholds,
- dynamic context compression,
- automatic legacy index migration,
- SQLite document metadata persistence,
- unified FastAPI endpoints,
- typed API request and response models,
- OpenAPI specification export,
- API contract verification,
- automated retrieval evaluation,
- category-based retrieval metrics,
- per-query retrieval diagnostics,
- semantic retrieval benchmarks,
- acronym and exact-term benchmarks,
- numeric and table retrieval benchmarks,
- cross-language retrieval benchmarks,
- multi-document retrieval benchmarks,
- unit testing,
- integration testing,
- OpenAPI contract testing,
- frontend lint validation,
- frontend production build validation,
- full-stack GitHub Actions continuous integration,
- system architecture documentation,
- API contract documentation,
- retrieval evaluation documentation,
- documented incremental sprint development.

The current implementation combines a responsive full-stack interface, multilingual retrieval, persistent document storage, citation-grounded question answering, centralized configuration, startup validation, structured API contracts, and benchmark-driven retrieval evaluation.

Sprint 16 expanded the retrieval benchmark from 10 to 30 queries across seven evaluation categories and introduced category-level summaries and detailed per-query diagnostics.

The final development phase will focus on repository cleanup, targeted refactoring, performance and latency inspection, documentation restructuring, release validation, and production-readiness improvements.

## Core Features

### Frontend

- Responsive React + TypeScript interface
- PDF upload and document indexing
- Automatic document library refresh
- Indexed document management
- Multi-document selection
- Grounded question answering workspace
- Citation-aware answer presentation
- Retrieved evidence visualization
- Backend health status indicator
- Loading, success, empty, and error states

### Backend

- FastAPI REST API
- Persistent PDF indexing
- Document management
- Semantic retrieval
- Multi-document question answering
- Citation validation
- Structured response models
- OpenAPI schema generation
- Centralized application configuration
- Startup validation

### AI & Retrieval

- Gemini-powered grounded answer generation
- Sentence Transformer embeddings
- FAISS vector search
- Configurable retrieval pipeline
- Dynamic context compression
- Answerability detection
- Automatic index migration
- Retrieval evaluation framework
- Category-based retrieval benchmarking
- Per-query retrieval diagnostics
- Citation-grounded responses

### Document Processing

- PDF text extraction
- Intelligent text chunking
- Metadata persistence
- Page-aware chunk tracking
- Automatic index persistence

### Quality Assurance

- Backend unit tests
- Integration tests
- OpenAPI contract tests
- Retrieval evaluation benchmarks
- Frontend lint validation
- Frontend production build validation
- GitHub Actions Full-Stack CI

## Technology Stack

### Frontend

- React 19
- TypeScript
- Vite
- Fetch API
- CSS3

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic

### Artificial Intelligence

- Google Gemini
- SentenceTransformers

### Retrieval

- FAISS
- Normalized vector embeddings
- Cosine similarity
- Dynamic context compression
- Configurable retrieval thresholds
- Retrieval evaluation framework
- Category-based retrieval benchmarking

### Persistence

- SQLite
- JSON metadata
- FAISS index files

### PDF Processing

- PyMuPDF

### Testing

- Pytest
- Integration Testing
- OpenAPI Contract Testing
- ESLint
- GitHub Actions

### Automated Testing

The backend test suite currently includes:

- Unit Tests
- Integration Tests
- OpenAPI Contract Tests
- Retrieval Evaluation Tests

The complete backend test suite currently contains **347 automated tests**, all passing successfully.

## High-Level Architecture

The primary workflow is:

PDF Upload

&#x20;   ↓

PDF Validation

&#x20;   ↓

Page-Level Text Extraction

&#x20;   ↓

Text Chunking

&#x20;   ↓

Multilingual Embedding Generation

&#x20;   ↓

FAISS Index Creation

&#x20;   ↓

Persistent Document ID

&#x20;   ↓

User Question

&#x20;   ↓

Question Embedding

&#x20;   ↓

Cosine Similarity Retrieval

&#x20;   ↓

Answerability Threshold

&#x20;   ↓

Dynamic Context Compression

&#x20;   ↓

Gemini Answer Generation

&#x20;   ↓

Citation Validation

&#x20;   ↓

Grounded Final Response



## Multilingual Retrieval



The platform uses the following embedding model:



sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2



The model generates 384-dimensional embeddings and supports multilingual semantic similarity.



This enables scenarios such as:



- Turkish question against an English document

- English question against a Turkish document

- Turkish questions across multiple English documents

- same-language answer generation after cross-language retrieval



Both indexed chunk embeddings and query embeddings are normalized before retrieval.



FAISS IndexFlatIP is used because the inner product of normalized vectors is equivalent to cosine similarity.



## Persistent Document Indexing



Documents are indexed once through:



POST /documents/index



The response contains a persistent document identifier:



document\_id



This identifier can be reused for unlimited question-answering requests.



The user does not need to upload the same PDF again for every question.



Persisted document artifacts are stored under:



backend/storage/vector\_indexes/



Each indexed document produces:



<document\_id>.faiss

<document\_id>.json



The FAISS file stores vector data.



The JSON file stores:



- document metadata,

- text chunks,

- page numbers,

- embedding model information,

- metric information,

- storage schema version.



## Automatic Index Migration



The vector storage layer records:



- schema version,

- similarity metric,

- embedding model,

- embedding dimension.



When an older index is loaded, the system verifies whether it is compatible with the current retrieval configuration.



If the schema, metric, or embedding model has changed, the stored chunks are automatically embedded again and the index is rebuilt using the current architecture.



This prevents incompatible embedding spaces from being searched together.



## Unified Question-Answering Endpoint



Question answering is handled through one endpoint:



POST /documents/ask



The endpoint supports both one document and multiple documents.



### Single-Document Request



{

&#x20; "document\_ids": \[

&#x20;   "5ab7013b-6a38-4494-8bd7-0cef072f5f04"

&#x20; ],

&#x20; "question": "Belge disiplin hakkında ne söylüyor?"

}



### Multi-Document Request



{

&#x20; "document\_ids": \[

&#x20;   "5ab7013b-6a38-4494-8bd7-0cef072f5f04",

&#x20;   "13fc76f1-51c6-40cf-934b-3892fc421f0c"

&#x20; ],

&#x20; "question": "Neden UDP yerine TCP tercih edildi?"

}



The same backend path is used in both cases.



The document ID list is validated, cleaned, and deduplicated before retrieval.



## Citation-Grounded Answers



Each context item sent to Gemini receives a source identifier:



S1

S2

S3



Gemini is instructed to support factual claims using inline citations.



Example:



TCP provides reliable and ordered delivery \[S1].



The API response separates two concepts:



sources



These are the retrieved chunks supplied to Gemini.



citations



These are only the sources actually referenced in the final answer.



Example response structure:



{

&#x20; "question": "Neden UDP yerine TCP tercih edildi?",

&#x20; "documents": \[

&#x20;   {

&#x20;     "document\_id": "13fc76f1-51c6-40cf-934b-3892fc421f0c",

&#x20;     "filename": "Presentation\_Study\_Guide.pdf"

&#x20;   }

&#x20; ],

&#x20; "answer": "TCP güvenilir ve sıralı teslimat sağladığı için tercih edilmiştir \[S1].",

&#x20; "citations": \[

&#x20;   {

&#x20;     "source\_id": "S1",

&#x20;     "filename": "Presentation\_Study\_Guide.pdf",

&#x20;     "page\_number": 7,

&#x20;     "chunk\_index": 5

&#x20;   }

&#x20; ],

&#x20; "sources": \[

&#x20;   {

&#x20;     "rank": 1,

&#x20;     "source\_id": "S1",

&#x20;     "filename": "Presentation\_Study\_Guide.pdf",

&#x20;     "page\_number": 7,

&#x20;     "similarity": 0.5975

&#x20;   }

&#x20; ]

}



## Citation Validation



The backend validates AI-generated citation output after answer generation.



Validation rules include:



- every citation must correspond to a retrieved source,

- fabricated source identifiers are rejected,

- duplicate citations are removed,

- supported answers must include at least one citation,

- explicit no-answer messages may contain no citations.



Invalid citation output raises:



CitationValidationError



The API returns HTTP 502 when the AI service produces malformed or unsupported citation output.



## Answerability Detection



The platform checks the strongest cosine similarity score before calling Gemini.



The current production threshold is:



0.445



When the strongest result is below the threshold, the request is rejected before answer generation.



Example unsupported request:



{

&#x20; "document\_ids": \[

&#x20;   "5ab7013b-6a38-4494-8bd7-0cef072f5f04"

&#x20; ],

&#x20; "question": "Yarın hangi hava koşulları bekleniyor?"

}



Expected response:



HTTP 422 Unprocessable Entity



{

&#x20; "detail": "The indexed documents do not contain enough relevant information to answer this question reliably."

}



This mechanism reduces hallucination risk and avoids unnecessary AI service calls.



## Dynamic Context Compression



The platform retrieves a larger candidate pool but does not automatically send every result to Gemini.



Only chunks whose similarity score is sufficiently close to the strongest result are retained.



The current relative score ratio is:



0.75



For example:



Strongest result: 0.60

Relative threshold: 0.60 × 0.75 = 0.45



Only chunks with similarity scores of at least 0.45 are forwarded to Gemini.



This reduces:



- token usage,

- irrelevant context,

- unnecessary citations,

- latency,

- hallucination risk.



## Retrieval Configuration



The current production configuration is:



CANDIDATE\_TOP\_K = 10

FINAL\_TOP\_K = 5

MIN\_ANSWER\_SIMILARITY = 0.445

CONTEXT\_RELATIVE\_SCORE\_RATIO = 0.75

USE\_RERANKER = False



The Cross-Encoder reranker remains in the codebase for experimentation but is disabled in the production path.



## Why the Cross-Encoder Is Disabled



The reranker was evaluated using a bilingual benchmark.



It improved some English retrieval metrics but reduced Turkish retrieval quality.



The Turkish benchmark showed:



- lower precision,

- lower recall,

- lower Mean Reciprocal Rank,

- higher false-positive document rate,

- significantly higher false-reject rate.



Because multilingual support is a primary platform requirement, cosine retrieval was selected as the production configuration.



The reranker implementation remains available for future multilingual reranker experiments.



## Retrieval Evaluation

The project includes an automated retrieval evaluation framework located under:

```text
backend/evaluation/
```

The evaluation framework benchmarks the production retrieval pipeline independently from answer generation.

The benchmark dataset now includes multiple retrieval scenarios covering:

- semantic reasoning,
- acronym understanding,
- exact terminology,
- numerical reasoning,
- table retrieval,
- cross-language retrieval,
- multi-document retrieval.

Run the evaluation from the backend directory:

```bash
python -m scripts.evaluate_retrieval
```

The evaluation reports:

- Hit Rate @1, @3 and @5
- Recall @1, @3 and @5
- Mean Reciprocal Rank (MRR)
- Per-query retrieval diagnostics
- Category-based performance summaries

Evaluation results are stored under:

```text
backend/evaluation/results/
```


## Current Retrieval Performance

The current retrieval benchmark contains **30 evaluation queries** spanning seven retrieval categories.

Current benchmark results:

```text
Hit Rate @1              : 0.967
Hit Rate @3              : 1.000
Hit Rate @5              : 1.000

Recall @1                : 0.933
Recall @3                : 0.983
Recall @5                : 1.000

Mean Reciprocal Rank     : 0.983
```

The benchmark also produces:

- per-query retrieval diagnostics,
- category-level metric summaries,
- retrieval ranking inspection,
- reusable evaluation datasets for future regression testing.

The current benchmark demonstrates excellent semantic retrieval performance while also exposing challenging multi-document retrieval scenarios that can guide future optimization work.


## API Endpoints

The core indexing, retrieval, question-answering, and document-management endpoints expose explicit request and response models through FastAPI.

### Document Processing

POST /documents/upload

Validates and receives a PDF upload.

POST /documents/extract-text

Extracts text and basic document information.

POST /documents/summarize

Generates a document summary.

POST /documents/analyze

Produces structured document analysis.

POST /documents/index

Creates a persistent multilingual FAISS index.

POST /documents/retrieve

Performs direct retrieval testing against an uploaded PDF.


### Question Answering

POST /documents/ask

Answers questions across one or multiple indexed documents.


### Document Management

GET /documents

Lists indexed documents.

GET /documents/{document\_id}

Returns metadata for one indexed document.

DELETE /documents/{document\_id}

Deletes the database record, in-memory session, FAISS index, and metadata file.


### Diagnostic Endpoints

GET /documents/test-ai

Tests the Gemini connection.

POST /documents/test-chunks

Tests text chunking.

POST /documents/test-embedding

Tests embedding generation, dimension, and vector norm.


## HTTP Status Codes

400 – Invalid input or unsupported PDF

404 – Indexed document not found

422 – Insufficient document evidence

502 – Invalid AI citation output

503 – Gemini or network service unavailable


## Project Structure

```text
AI-Document-Intelligence-Platform/
├── .github/
│   └── workflows/
│       └── backend-tests.yml
├── frontend/
│   ├── public/
│   │   ├── favicon.svg
│   │   └── icons.svg
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   ├── documents.ts
│   │   │   └── health.ts
│   │   ├── components/
│   │   │   ├── documents/
│   │   │   │   └── DocumentLibrary.tsx
│   │   │   ├── layout/
│   │   │   │   └── BackendStatus.tsx
│   │   │   ├── question/
│   │   │   │   └── QuestionWorkspace.tsx
│   │   │   └── upload/
│   │   │       └── DocumentUpload.tsx
│   │   ├── types/
│   │   │   └── api.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── .env.example
│   ├── .gitignore
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── tsconfig.app.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── vite.config.ts
├── README.md
├── backend/
│   ├── app/
│   │   ├── config/
│   │   ├── core/
│   │   │   ├── logging_config.py
│   │   │   ├── settings.py
│   │   │   └── startup_validation.py
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── routes/
│   │   └── services/
│   ├── docs/
│   │   ├── api-contracts.md
│   │   ├── architecture.md
│   │   ├── retrieval-evaluation.md
│   │   └── openapi.json
│   ├── evaluation/
│   │   ├── dataset.json
│   │   └── results/
│   ├── scripts/
│   │   ├── evaluate_retrieval.py
│   │   └── export_openapi.py
│   ├── storage/
│   │   ├── database/
│   │   └── vector_indexes/
│   ├── tests/
│   ├── pytest.ini
│   ├── requirements.txt
│   └── requirements-dev.txt
└── docs/
    └── development-reports/
```

## Documentation

Detailed technical documentation is available under:

```text
backend/docs/
```

The documentation currently includes:

- `architecture.md` – Overall backend architecture and component interactions.
- `api-contracts.md` – API request and response contracts.
- `retrieval-evaluation.md` – Retrieval evaluation framework, metrics, and benchmarking workflow.
- `openapi.json` – Generated OpenAPI specification.

The retrieval benchmark dataset is stored at:

```text
backend/evaluation/dataset.json
```

It currently covers:

- semantic retrieval,
- acronym retrieval,
- exact-term retrieval,
- numeric retrieval,
- table retrieval,
- cross-language retrieval,
- multi-document retrieval.

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
```

```bash
cd AI-Document-Intelligence-Platform
```

---

### 2. Backend setup

Enter the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment (Windows):

```bash
venv\Scripts\activate
```

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs both the runtime dependencies and all testing and development tools.

---

### 3. Configure backend environment variables

Create a `.env` file inside the `backend` directory.

Example:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_model_name
```

Do **not** commit the `.env` file.

---

### 4. Frontend setup

Open a new terminal and enter the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file (or copy `.env.example`):

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

---

### 5. Application storage

Runtime data is stored automatically under:

```text
backend/storage/
├── database/
└── vector_indexes/
```

Filesystem paths are managed centrally through:

```text
backend/app/core/settings.py
```

Required storage directories are created automatically when needed.

---

### 6. Start the backend API

```bash
cd backend
```

```bash
venv\Scripts\activate
```

```bash
uvicorn app.main:app --reload
```

Backend API:

```
http://127.0.0.1:8000
```

Swagger UI:

```
http://127.0.0.1:8000/docs
```

---

### 7. Start the frontend

Open a second terminal:

```bash
cd frontend
```

```bash
npm run dev
```

Frontend application:

```
http://127.0.0.1:5173
```

---

### 8. Verify the installation

Backend:

```bash
python -m pytest
```

Frontend:

```bash
npm run lint
```

```bash
npm run build
```

Both the backend and frontend should complete successfully before development begins.



## Basic Usage

### Step 1: Open the frontend

Start both the backend and frontend development servers, then open:

```text
http://127.0.0.1:5173
```

The backend status indicator should confirm that the API is available.

---

### Step 2: Upload and index a PDF

Use the upload panel to select a PDF document.

The frontend sends the document to:

```text
POST /documents/index
```

After indexing completes successfully, the document library refreshes automatically.

---

### Step 3: Select indexed documents

Select one or more documents from the document library.

Selected document IDs are used as the retrieval scope for the question-answering request.

---

### Step 4: Ask a question

Enter a question in the question workspace and submit it.

The frontend sends the request to:

```text
POST /documents/ask
```

Example request:

```json
{
  "document_ids": [
    "document-id-1",
    "document-id-2"
  ],
  "question": "What do the selected documents explain about this topic?"
}
```

---

### Step 5: Review the grounded answer

The frontend displays:

- the generated answer,
- inline citation identifiers,
- documents used,
- retrieved source cards,
- page numbers,
- similarity scores,
- cited-source highlighting.

Only sources referenced by the generated answer are marked as cited.

---

### Step 6: Manage indexed documents

The document library supports:

- automatic refresh,
- multi-document selection,
- document deletion,
- deletion confirmation,
- empty and error states.

Indexed documents can be reused for additional questions without uploading the same PDF again.

---

### API-only usage

The backend can also be used directly through Swagger UI:

```text
http://127.0.0.1:8000/docs
```

The main API workflow is:

1. Upload a PDF to `POST /documents/index`.
2. Receive a persistent `document_id`.
3. Send one or more document IDs to `POST /documents/ask`.
4. Receive a grounded answer with structured citations and retrieved source metadata.



## Development Reports

Detailed sprint reports are stored under:

docs/development-reports/

The reports document the project's incremental development, architectural decisions, implementation changes, tests, and technical outcomes.

Current reports include:

- Sprint 01 – Backend Foundation

- Sprint 02 – RAG Foundation

- Sprint 03 – Document Sessions

- Sprint 04 – SQLite Document Registry

- Sprint 05 – Page-Level Citations

- Sprint 06 – Multi-Document RAG

- Sprint 07 – Retrieval Evaluation and Reranking

- Sprint 08 – Production-Ready Multilingual RAG Pipeline

- Sprint 09 – Test Infrastructure and Code Quality

- Sprint 10 – Complete Backend Test Coverage

- Sprint 11 – Production Readiness Foundation

- Sprint 12 – Operational Readiness and Configuration Centralization

- Sprint 13 – API Contracts and Continuous Integration

- Sprint 14 – Retrieval Evaluation and System Documentation

- Sprint 15 – Frontend Integration and Full Stack User Interface

- Sprint 16 – Retrieval Robustness and Benchmark Expansion

## Current Full-Stack Workflow

```text
Frontend (React + TypeScript)
        │
        ▼
Upload PDF
        │
        ▼
POST /documents/index
        │
        ▼
FastAPI Backend
        │
        ▼
PDF Extraction
        │
        ▼
Text Chunking
        │
        ▼
Embedding Generation
        │
        ▼
FAISS Index
        │
        ▼
SQLite Metadata Storage
        │
        ▼
Document Library Refresh
        │
        ▼
User Selects Documents
        │
        ▼
POST /documents/ask
        │
        ▼
Semantic Retrieval
        │
        ▼
Dynamic Context Compression
        │
        ▼
Answerability Detection
        │
        ▼
Gemini Answer Generation
        │
        ▼
Citation Validation
        │
        ▼
Grounded Response
        │
        ▼
Citation & Evidence Display
```


## Current Limitations

- The current retrieval benchmark contains a limited number of evaluation queries.
- Multi-document retrieval still presents the most challenging retrieval scenario.
- FAISS storage is local and intended for single-instance deployment.
- Authentication and authorization have not yet been implemented.
- Conversation memory is not currently supported.
- Performance and load testing have not yet been implemented.
- Backend and frontend end-to-end browser automation has not yet been implemented.
- Gemini availability depends on external network and DNS reliability.

## Planned Improvements

Potential future improvements include:

- larger retrieval benchmark datasets,
- harder multi-document evaluation scenarios,
- retrieval latency benchmarking,
- answer generation latency metrics,
- Docker and Docker Compose,
- environment-specific configuration,
- authentication,
- rate limiting,
- document ownership,
- document collections,
- metadata filters,
- hybrid dense and lexical retrieval,
- multilingual reranker evaluation,
- conversational memory,
- follow-up questions,
- streaming responses,
- production deployment,
- automated end-to-end browser testing,
- frontend user authentication and authorization.

## API Contracts and Continuous Integration

The backend exposes typed request and response models for document indexing, retrieval, grounded question answering, and document management endpoints.

The OpenAPI specification is automatically generated from the FastAPI application and exported as part of the project documentation.

Dedicated contract tests verify that endpoints, request models, response models, and documented error responses remain compatible across future development.

The GitHub Actions continuous integration workflow validates both backend and frontend changes in a clean environment.

The pipeline currently performs:

- backend dependency installation,
- execution of the complete backend test suite,
- OpenAPI specification generation,
- frontend dependency installation,
- ESLint validation,
- production frontend build verification.

This workflow helps ensure that API contracts, backend functionality, and the React frontend remain synchronized throughout development.

## Development Approach

The platform is developed incrementally through documented sprints.

Each sprint focuses on a specific architectural or product capability.

Major changes are benchmarked and tested before being accepted into the production configuration.

This approach makes technical decisions traceable and prevents retrieval components from being adopted solely because they appear theoretically stronger.


## License

A license has not yet been selected.


## Sprint 10 Update

### Automated Testing

Sprint 10 significantly expanded the automated testing infrastructure introduced in Sprint 09.

The backend now includes:

- Comprehensive unit testing
- Integration testing
- Mock-based testing for external AI services
- Coverage reporting
- Prompt validation
- Error handling verification
- Automated regression testing

### Testing Summary

| Metric | Result          |
|---------|-----------------|
| Total Automated Tests | **272**         |
| Unit Tests | **264**         |
| Integration Tests | **8**           |
| Test Status | **272 Passed**  |
| Statement Coverage | **100%**        |
| Mock-Based Testing | **Implemented** |
| Coverage Reporting | **Enabled**     |

### Coverage Highlights

| Component | Coverage |
|-----------|---------:|
| Retrieval Config | **100%** |
| Main | **100%** |
| Document Models | **100%** |
| Document Routes | **100%** |
| Chunk Quality Service | **100%** |
| Config Service | **100%** |
| Database Service | **100%** |
| Document Service | **100%** |
| Document Session Service | **100%** |
| Embedding Service | **100%** |
| Gemini Service | **100%** |
| Hierarchical Summarizer | **100%** |
| Indexing Service | **100%** |
| PDF Service | **100%** |
| Reranker Service | **100%** |
| Text Chunk Service | **100%** |
| Vector Store Service | **100%** |

At the end of Sprint 10, the backend test suite consisted of **272 automated tests** with **100% statement coverage** across all backend modules included in the coverage scope.

The suite combined:

- comprehensive unit testing,
- integration testing,
- mock-based testing for external services,
- regression verification,
- coverage reporting.

This testing strategy provides a reliable safety net for future development and refactoring while ensuring consistent backend behavior.

### Sprint 10 Achievements

- Expanded the backend test suite from **153** to **272** automated tests.
- Achieved **100% statement coverage** across all backend modules included in the coverage scope.
- Added comprehensive unit tests for `DocumentService`.
- Added comprehensive unit tests for `document_routes.py`.
- Refactored shared testing utilities into reusable `pytest` fixtures.
- Added regression tests covering retrieval, indexing, AI integration, document management, and error handling.
- Verified the complete backend through both unit and integration testing.
- Eliminated duplicated test utilities by introducing shared pytest fixtures.


## Sprint 11 Update

### Production Readiness

Sprint 11 focused on improving the backend's production readiness without introducing new end-user functionality.

The primary objective was to modernize the application lifecycle, improve observability, strengthen error handling, and prepare the project for future deployment and operational monitoring.

### Infrastructure Improvements

Sprint 11 introduced several architectural improvements across the backend:

- FastAPI Lifespan API replaced the deprecated startup event mechanism.
- Centralized logging configuration was introduced across the application.
- Request logging middleware was implemented for every incoming HTTP request.
- Automatic Request ID generation and propagation were added.
- Request duration measurement and response logging were implemented.
- A global exception handler now captures unexpected server errors.
- Internal server error responses now include request metadata for easier debugging.
- Production and development dependencies were separated into dedicated requirement files.
- The testing infrastructure was modernized to eliminate framework deprecation warnings.

### Testing Summary

| Metric | Result |
|---------|--------|
| Total Automated Tests | **283** |
| Test Status | **283 Passed** |
| Statement Coverage | **100%** |
| Warning-Free Test Execution | **Yes** |
| Centralized Logging | **Implemented** |
| Request Logging Middleware | **Implemented** |
| Global Exception Handler | **Implemented** |
| Application Lifecycle Modernization | **Completed** |

The backend test suite now consists of **283 automated tests** with **100% statement coverage** across all backend modules included in the coverage scope.

All automated tests execute successfully without framework deprecation warnings.

### Sprint 11 Achievements

- Migrated the application lifecycle to the FastAPI Lifespan API.
- Added centralized logging configuration.
- Implemented request logging middleware.
- Added automatic Request ID generation and propagation.
- Added request duration measurement.
- Implemented a global exception handler for unexpected server errors.
- Standardized internal server error responses.
- Separated production and development dependencies.
- Modernized the testing infrastructure to ensure compatibility with current FastAPI, Starlette, and HTTP client versions.
- Achieved **283 passing automated tests** with **100% statement coverage**.

## Sprint 12 Update

### Operational Readiness and Configuration Centralization

Sprint 12 focused on improving application startup reliability and centralizing filesystem-related configuration without changing existing storage behavior.

The primary objective was to detect critical operational problems during application startup and eliminate duplicated database and vector index paths across backend services.

### Startup Validation

Sprint 12 introduced startup validation for critical application dependencies.

The validation process now checks:

- Gemini API configuration
- SQLite database availability
- Database storage directory readiness
- Vector index storage directory readiness

Critical configuration and storage problems are detected during application startup instead of appearing later during request processing.

### Centralized Application Settings

A dedicated application settings module was introduced at:

```text
backend/app/core/settings.py
```

The module centralizes filesystem-related application configuration:

- BACKEND_DIR
- STORAGE_DIR
- DATABASE_DIR
- DATABASE_PATH
- VECTOR_INDEX_DIR

API keys, secrets, and environment-specific credentials remain managed separately through environment variables and ConfigService.

### Service Refactoring

The following services were migrated to centralized filesystem configuration:

- DatabaseService
- VectorStoreService

The refactoring removed duplicated hardcoded storage paths while preserving the existing runtime locations:

```text 
backend/storage/database/
backend/storage/vector_indexes/
```

VectorStoreService continues to support custom storage directories when explicitly provided.

### Testing Summary
| Metric | Result |
|--------|--------|
| Total Automated Tests | **294** |
| Test Status | **294 Passed** |
| Startup Validation | **Implemented** |
| Centralized Application Settings | **Implemented** |
| Database Path Migration | **Completed** |
| Vector Storage Path Migration | **Completed** |
| Existing Storage Behavior | **Preserved** |

The complete backend test suite passed successfully after the configuration and storage refactoring.

### Sprint 12 Achievements

- Added startup validation for critical operational dependencies.
- Introduced centralized application filesystem configuration.
- Added centralized database and vector index paths.
- Removed duplicated hardcoded storage paths from backend services.
- Migrated `DatabaseService` to use `DATABASE_PATH`.
- Migrated `VectorStoreService` to use `VECTOR_INDEX_DIR`.
- Preserved support for explicitly supplied custom vector storage paths.
- Preserved the existing `backend/storage/` runtime structure.
- Updated settings and service tests for the new configuration architecture.
- Verified the complete backend with **294 passing automated tests**.

## Sprint 13 Update

### API Contracts and Continuous Integration

Sprint 13 focused on formalizing the backend API contract and introducing automated continuous integration.

The primary objective was to establish explicit response contracts for the core document API, automatically generate the OpenAPI specification, verify API compatibility through dedicated contract tests, and prepare the backend for automated validation in GitHub Actions.

### Typed API Response Models

Sprint 13 introduced explicit response models for the core indexing, retrieval, question-answering, and document-management endpoints.
Dedicated Pydantic response models were added to define consistent response structures for:

- document indexing,
- document retrieval,
- document question answering,
- document listing,
- document metadata retrieval,
- document deletion.

A shared `ErrorResponse` model was also introduced to standardize documented API error responses.

### OpenAPI Contract Verification

The backend now exposes explicit request and response schemas through FastAPI.

A dedicated OpenAPI export script was introduced at:

```text
backend/scripts/export_openapi.py
```

The generated specification is exported to:

```text
backend/docs/openapi.json
```

The exported schema represents the public API contract and is committed to the repository for version tracking and review.

### API Contract Testing

Sprint 13 introduced dedicated OpenAPI contract tests.

The contract test suite validates:

- endpoint availability,
- request model references,
- response model references,
- documented error responses,
- exported schema components.

These tests protect the public API against accidental breaking changes during future development.

### Continuous Integration

A GitHub Actions workflow was introduced to automate backend validation.

The workflow currently performs:

- dependency installation,
- backend test execution,
- OpenAPI schema generation.

This establishes the foundation for automated backend validation on every supported push and pull request.

### Testing Summary

| Metric | Result |
|--------|--------|
| Total Automated Tests | **305** |
| Test Status | **305 Passed** |
| Typed Response Models | **Implemented** |
| OpenAPI Contract Tests | **Implemented** |
| OpenAPI Specification Export | **Implemented** |
| GitHub Actions Workflow | **Implemented** |

The complete backend test suite passed successfully after introducing typed API contracts, OpenAPI schema generation, and automated contract verification.

### Sprint 13 Achievements

- Introduced typed response models for the core indexing, retrieval, question-answering, and document-management endpoints.
- Standardized API responses using dedicated Pydantic response models.
- Added a shared `ErrorResponse` model for documented API errors.
- Documented public endpoint responses through FastAPI `response_model` declarations.
- Expanded the OpenAPI contract test suite to verify endpoint definitions, request models, response models, and documented error responses.
- Added automated OpenAPI schema export through `backend/scripts/export_openapi.py`.
- Introduced version-controlled OpenAPI documentation under `backend/docs/openapi.json`.
- Created dedicated API contract documentation (`api-contracts.md`).
- Added backend architecture documentation (`architecture.md`).
- Implemented GitHub Actions continuous integration for automated backend validation.
- Added automated OpenAPI schema generation to the backend CI workflow.
- Preserved full backend compatibility with **305 passing automated tests**.

## Sprint 14 Update

### Retrieval Evaluation and System Documentation

Sprint 14 introduced a dedicated retrieval evaluation framework for measuring retrieval quality independently from answer generation while expanding the project's technical documentation.

### Retrieval Evaluation

Sprint 14 introduced an automated retrieval evaluation framework that benchmarks the production retrieval pipeline using a predefined evaluation dataset.

The framework reports:

- Hit Rate @1, @3 and @5
- Recall @1, @3 and @5
- Mean Reciprocal Rank (MRR)

### Documentation

Comprehensive technical documentation was added for:

- backend architecture,
- API contracts,
- retrieval evaluation.

### Testing Summary

| Metric | Result |
|--------|--------|
| Total Automated Tests | **338** |
| Test Status | **338 Passed** |
| Retrieval Evaluation | **Implemented** |
| System Documentation | **Expanded** |

The complete backend test suite passed successfully after introducing the retrieval evaluation framework and documentation improvements.

### Sprint 14 Achievements

- Introduced an automated retrieval evaluation framework.
- Added standardized retrieval metrics.
- Added a reusable evaluation dataset.
- Optimized the evaluation pipeline.
- Added retrieval evaluation documentation.
- Updated backend architecture documentation.
- Updated API contract documentation.
- Verified the complete backend with **338 passing automated tests**.
- Added `scripts/evaluate_retrieval.py` for automated retrieval benchmarking.

## Sprint 15 Update

### Full-Stack Frontend Integration

Sprint 15 introduced the first complete React frontend for the platform, transforming the project from a backend-only API into a complete end-to-end document intelligence application.

Users can now upload PDF documents, build persistent vector indexes, browse indexed documents, delete documents, select one or more documents for retrieval, submit grounded questions, and review AI-generated answers together with supporting evidence directly from the web interface.

The frontend communicates exclusively through the documented REST API, keeping all document processing, retrieval, citation validation, and answer generation inside the FastAPI backend.

### Frontend Functionality

The React application now provides:

- PDF upload and document indexing,
- automatic document library refresh,
- indexed document management,
- document selection for retrieval,
- multi-document question answering,
- grounded answer visualization,
- citation highlighting,
- evidence cards with retrieval metadata,
- loading, empty, and error states,
- responsive layout for desktop and mobile devices.

### Continuous Integration

The GitHub Actions workflow was extended from backend validation to full-stack continuous integration.

Every push and pull request now validates:

- backend dependency installation,
- complete backend test execution,
- OpenAPI specification generation,
- frontend dependency installation,
- ESLint validation,
- production frontend build verification.

This ensures that both application layers remain synchronized throughout development.

### Testing Summary

Sprint 15 completed with:

- **338 backend tests passing**
- **Frontend ESLint validation passing**
- **Production frontend build passing**
- **OpenAPI contract verification passing**
- **Manual end-to-end frontend validation completed**

### Sprint 15 Achievements

- Introduced the first production-ready React frontend.
- Implemented complete document upload and indexing workflow.
- Added persistent document library management.
- Implemented multi-document grounded question answering.
- Added citation-aware answer visualization with supporting evidence.
- Improved API response models for structured citations.
- Added responsive frontend layout.
- Extended GitHub Actions to full-stack continuous integration.
- Verified the complete backend and frontend integration through end-to-end testing.

## Sprint 16 Update

### Retrieval Robustness and Benchmark Expansion

Sprint 16 focused on strengthening the retrieval evaluation framework by expanding the benchmark dataset, improving evaluation reporting, and introducing broader retrieval scenarios representative of real-world document intelligence workloads.

The primary objective was to move beyond basic semantic evaluation and establish a reusable benchmark capable of measuring retrieval quality across multiple query types while providing more detailed diagnostic information for future optimization.

### Retrieval Benchmark Expansion

The evaluation dataset was expanded from **10** to **30** benchmark queries.

The benchmark now evaluates retrieval performance across seven categories:

- semantic retrieval,
- acronym retrieval,
- exact-term retrieval,
- numeric retrieval,
- table retrieval,
- cross-language retrieval,
- multi-document retrieval.

These categories provide broader coverage of realistic retrieval scenarios while making benchmark results easier to interpret.

### Evaluation Reporting

The retrieval evaluation framework now reports:

- overall retrieval metrics,
- category-level metric summaries,
- per-query retrieval diagnostics,
- retrieved document rankings for every benchmark query.

These diagnostics simplify retrieval debugging and help identify category-specific weaknesses during future development.

### Testing Summary

| Metric | Result          |
|--------|-----------------|
| Total Automated Tests | **347 Passed**  |
| Retrieval Benchmark Queries | **30**          |
| Evaluation Categories | **7**           |
| Category-Level Reporting | **Implemented** |
| Per-Query Diagnostics | **Implemented** |

The complete backend test suite passed successfully after expanding the retrieval benchmark and evaluation reporting.

### Sprint 16 Achievements

- Expanded the retrieval benchmark dataset from **10** to **30** evaluation queries.
- Added numeric retrieval evaluation scenarios.
- Added table retrieval evaluation scenarios.
- Added cross-language retrieval evaluation scenarios.
- Added multi-document retrieval evaluation scenarios.
- Introduced category-based retrieval summaries.
- Added per-query retrieval diagnostics.
- Improved evaluation reporting for retrieval debugging.
- Updated retrieval evaluation documentation.
- Verified the complete backend with **347 passing automated tests**.
