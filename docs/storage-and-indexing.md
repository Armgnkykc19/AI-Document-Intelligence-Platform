# Storage and Indexing

## Overview

The platform uses persistent document indexing so uploaded PDFs can be processed once and reused for future retrieval and question-answering requests.

Each indexed document is represented by:

- a persistent document identifier,
- a FAISS vector index,
- a JSON metadata file,
- a SQLite document registry record.

This design avoids repeated PDF processing and allows indexed documents to survive application restarts.

---

## Persistent Document Indexing

Documents are indexed through:

```text
POST /documents/index
```

The indexing workflow is:

```text
PDF Upload
    │
    ▼
PDF Validation
    │
    ▼
Page-Level Text Extraction
    │
    ▼
Text Chunking
    │
    ▼
Chunk Quality Filtering
    │
    ▼
Embedding Generation
    │
    ▼
FAISS Index Creation
    │
    ▼
Metadata Persistence
    │
    ▼
SQLite Registry Entry
    │
    ▼
Persistent document_id
```

The returned `document_id` can be reused for:

- retrieval,
- single-document question answering,
- multi-document question answering,
- document inspection,
- document deletion.

The original PDF does not need to be uploaded again for each question.

---

## Stored Artifacts

Persisted vector artifacts are stored under:

```text
backend/storage/vector_indexes/
```

Each indexed document produces:

```text
<document_id>.faiss
<document_id>.json
```

The FAISS file stores the vector index.

The JSON file stores the information required to restore and validate the index.

This includes:

- document identifier,
- filename,
- extracted chunks,
- page numbers,
- chunk indexes,
- chunk metadata,
- embedding model,
- embedding dimension,
- similarity metric,
- storage schema version.

---

## SQLite Document Registry

Document-level metadata is stored in SQLite under:

```text
backend/storage/database/
```

The registry stores information such as:

- document identifier,
- filename,
- page count,
- extracted text length,
- chunk count,
- embedding dimension,
- vector index path,
- metadata path,
- indexing status,
- creation timestamp.

The SQLite registry is used to:

- list indexed documents,
- retrieve document metadata,
- resolve document IDs,
- locate persisted vector files,
- remove document records.

---

## In-Memory Document Sessions

Loaded vector stores can also be cached in memory through the document session service.

This reduces repeated disk loading during active application usage.

If a requested document is not available in memory, the platform can restore the session from persisted FAISS and metadata files.

The in-memory session layer is temporary and does not replace persistent storage.

---

## Page-Aware Metadata

Text extraction and chunking preserve page-level information.

Each indexed chunk can contain:

- page number,
- chunk index,
- filename,
- document identifier,
- chunk text.

This metadata supports:

- page-level source reporting,
- citation generation,
- retrieved evidence visualization,
- document-specific ranking diagnostics.

---

## Automatic Index Migration

Persisted vector metadata records the storage and retrieval configuration used when the index was created.

Compatibility checks include:

- schema version,
- similarity metric,
- embedding model,
- embedding dimension.

When an older or incompatible index is loaded, the platform can rebuild it using the current embedding and retrieval configuration.

The migration workflow reuses the stored text chunks, generates new embeddings, and writes a compatible FAISS index and metadata file.

This prevents vectors from incompatible embedding spaces from being searched together.

---

## Document Deletion

Document deletion removes all platform-managed resources related to the document.

The deletion workflow includes:

- SQLite registry record removal,
- in-memory session removal,
- FAISS index deletion,
- JSON metadata deletion.

The endpoint is:

```text
DELETE /documents/{document_id}
```

If the document does not exist, the API returns a not-found response.

---

## Storage Layout

Runtime storage uses the following structure:

```text
backend/storage/
├── database/
│   ├── .gitkeep
│   └── documents.db
└── vector_indexes/
    ├── .gitkeep
    ├── <document_id>.faiss
    └── <document_id>.json
```

Runtime database and vector index files are ignored by Git.

Only placeholder files are version-controlled so the required directory structure remains available after cloning the repository.

---

## Centralized Storage Configuration

Filesystem paths are centralized in:

```text
backend/app/core/settings.py
```

The settings module defines:

- backend directory,
- storage directory,
- database directory,
- database path,
- vector index directory.

Centralized path management prevents duplicated hardcoded filesystem locations across backend services.

---

## Operational Notes

Persistent storage is currently designed for local, single-instance deployment.

The current implementation does not provide:

- distributed vector storage,
- shared network storage,
- multi-instance synchronization,
- cloud object storage integration.

These can be introduced later without changing the public document API.
