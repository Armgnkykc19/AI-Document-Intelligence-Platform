# AI Document Intelligence Platform

AI Document Intelligence Platform is a multilingual Retrieval-Augmented Generation application built for persistent PDF indexing, semantic retrieval, multi-document question answering, and citation-grounded AI responses.

The platform allows users to upload and index PDF documents once, then ask unlimited questions across one or multiple indexed documents without uploading the same files again. Answers are generated only from retrieved document evidence and include validated inline citations.

## Key Capabilities
- React + FastAPI full-stack architecture
- Persistent PDF indexing
- Multilingual semantic retrieval
- Multi-document question answering
- Citation-grounded AI responses
- Automated retrieval benchmarking
- Comprehensive automated testing

## Table of Contents
- [Project Status](#project-status)
- [Core Features](#core-features)
- [Technology Stack](#technology-stack)
- [High-Level Architecture](#high-level-architecture)
- [API Overview](#api-overview)
- [Project Structure](#project-structure)
- [Documentation](#documentation)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Basic Usage](#basic-usage)
- [Development Reports](#development-reports)
- [Current Limitations](#current-limitations)
- [Planned Improvements](#planned-improvements)
- [License](#license)

## Project Status
The project has reached a stable full-stack milestone with production-oriented architecture, comprehensive automated testing, and documented engineering workflows.

Current quality gates:
- **347 automated backend tests passing**
- **Ruff static analysis passing**
- **OpenAPI contract tests passing**
- **Retrieval benchmark available with 30 queries across 7 categories**
- **Frontend ESLint validation passing**
- **Frontend production build passing**
- **GitHub Actions full-stack CI enabled**

The current implementation supports persistent PDF indexing, multilingual semantic retrieval, single-document and multi-document question answering, citation-grounded AI responses, document management, structured API contracts, and automated retrieval evaluation.

## Core Features

### Frontend
- Responsive React + TypeScript interface
- PDF upload and document indexing
- Multi-document selection
- Citation-aware answer visualization
- Retrieved evidence display

### Backend
- FastAPI REST API
- Persistent document management
- Typed request and response models
- OpenAPI specification generation

### AI & Retrieval
- Gemini-powered grounded answers
- Multilingual semantic retrieval
- FAISS vector search
- Dynamic context compression
- Citation validation

### Document Processing
- PDF text extraction
- Intelligent text chunking
- Persistent vector indexing

### Quality Assurance
- Automated backend testing
- Retrieval benchmarking
- OpenAPI contract verification
- GitHub Actions full-stack CI

## Technology Stack
| Layer | Technologies |
|--------|--------------|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| AI | Google Gemini, SentenceTransformers |
| Retrieval | FAISS, Cosine Similarity Search |
| Storage | SQLite, JSON, FAISS |
| PDF Processing | PyMuPDF |
| Testing | Pytest, ESLint, GitHub Actions |

## High-Level Architecture
```text
PDF Upload
    │
    ▼
PDF Validation
    │
    ▼
Text Extraction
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
Semantic Retrieval
    │
    ▼
Context Compression
    │
    ▼
Gemini
    │
    ▼
Citation Validation
    │
    ▼
Grounded Response
```

The workflow illustrates the complete document processing pipeline, from PDF indexing to citation-grounded answer generation.

## API Overview
The platform exposes REST endpoints for document processing, retrieval, question answering, and document management.

| Category | Endpoints |
|----------|-----------|
| Document Processing | `/documents/index`, `/documents/upload`, `/documents/extract-text`, `/documents/analyze`, `/documents/summarize` |
| Question Answering | `/documents/ask`, `/documents/retrieve` |
| Document Management | `GET /documents`, `GET /documents/{document_id}`, `DELETE /documents/{document_id}` |

The complete API specification is available through Swagger UI and the generated OpenAPI specification.

## Project Structure
```text
AI-Document-Intelligence-Platform/
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── evaluation/
│   ├── storage/
│   └── docs/
│       └── openapi.json
│
├── frontend/
│   └── src/
│
├── docs/
│   ├── development-reports/
│   ├── architecture.md
│   ├── api-contracts.md
│   ├── retrieval-pipeline.md
│   ├── retrieval-evaluation.md
│   ├── citation-system.md
│   ├── storage-and-indexing.md
│   └── configuration-and-operations.md
│
└── README.md
```

## Documentation
Project documentation is located in the `docs/` directory.

| Document | Description |
|----------|-------------|
| architecture.md | System architecture overview |
| api-contracts.md | REST API contracts |
| retrieval-pipeline.md | Retrieval pipeline design |
| retrieval-evaluation.md | Retrieval benchmark and metrics |
| citation-system.md | Citation generation and validation |
| storage-and-indexing.md | Storage architecture and index lifecycle |
| configuration-and-operations.md | Configuration and operational details |
| development-reports/ | Sprint reports and development history |

The generated OpenAPI specification is available at:
```text
backend/docs/openapi.json
```

## Quick Start

Follow these steps to get the application running locally.

### 1. Clone the repository
```bash
git clone https://github.com/Armgnkykc19/AI-Document-Intelligence-Platform.git
cd AI-Document-Intelligence-Platform
```

### 2. Install the backend dependencies
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements-dev.txt
```

### 3. Install the frontend dependencies
Open a second terminal in the project root.

```bash
cd frontend
npm install
```

### 4. Configure the environment
Create the required `.env` files as described in the **Installation** section below.

### 5. Start the application
Backend (Terminal 1):
```bash
cd backend
venv\Scripts\activate
uvicorn app.main:app --reload
```

Frontend (Terminal 2):
```bash
cd frontend
npm run dev
```

### 6. Open the application

| Service | URL |
|----------|-----|
| Frontend | http://127.0.0.1:5173 |
| Backend API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |

## Installation

The **Quick Start** section above is sufficient for running the application.

This section provides additional configuration details, explains the storage layout, and describes how to verify that the installation completed successfully.

### 1. Backend Configuration
Create a `.env` file inside the `backend` directory.
```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=your_model_name
```

Do **not** commit the `.env` file.

---

### 2. Frontend Configuration
Create a `.env` file inside the `frontend` directory (or copy `.env.example`).

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

---

### 3. Application Storage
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

### 4. Verify the Installation

Backend:
```bash
cd backend
python -m pytest
```

Frontend:
```bash
cd frontend
npm run lint
npm run build
```

All commands should complete successfully before development begins.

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
The project was developed incrementally through 17 documented sprints.

Detailed development reports are available under:
```text
docs/development-reports/
```

The reports document architectural decisions, implementation progress, testing, and engineering milestones throughout the project's development.

## Current Limitations
- Authentication and authorization have not yet been implemented.
- Conversation memory is not currently supported.
- FAISS storage is intended for single-instance deployment.
- Performance and load testing have not yet been implemented.
- End-to-end browser automation has not yet been implemented.
- The retrieval benchmark can be expanded with additional evaluation scenarios.
- Multi-document retrieval remains the most challenging retrieval scenario.
- Gemini availability depends on external network and DNS reliability.

## Planned Improvements
Potential future enhancements include:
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

## License
This project is licensed under the Apache License 2.0.

See the [LICENSE](LICENSE) file for details.
