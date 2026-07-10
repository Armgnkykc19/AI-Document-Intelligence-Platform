\# Sprint 04 — SQLite Document Registry



\## Goal



Introduce a persistent document registry so indexed documents can be listed, inspected, and deleted reliably.



\## Implemented Features



\- SQLite database integration

\- Automatic database initialization

\- Persistent document metadata storage

\- Document listing endpoint

\- Document detail endpoint

\- Document deletion endpoint

\- Coordinated cleanup across SQLite, FAISS files, metadata files, and RAM sessions



\## New Endpoints



\- `GET /documents`

\- `GET /documents/{document\_id}`

\- `DELETE /documents/{document\_id}`



\## Stored Metadata



\- document\_id

\- filename

\- page\_count

\- text\_length

\- chunk\_count

\- embedding\_dimension

\- index\_path

\- metadata\_path

\- status

\- created\_at



\## Architecture



PDF Upload  

→ Text Extraction  

→ Chunking  

→ Embedding Generation  

→ FAISS Index  

→ Disk Persistence  

→ SQLite Metadata Record



\## Document Lifecycle



\### Create



Indexing a document now creates:



\- a FAISS index file

\- a JSON metadata/chunk file

\- a SQLite document record

\- an in-memory session



\### Read



Documents can be listed and retrieved by `document\_id`.



\### Delete



Deleting a document removes:



\- the SQLite record

\- the FAISS index file

\- the JSON metadata file

\- the RAM session



\## Why SQLite?



SQLite was selected because it provides:



\- zero-configuration local persistence

\- transactional metadata storage

\- simple integration with Python

\- an appropriate foundation before moving to PostgreSQL in production



\## Alternatives Considered



\- JSON-only metadata storage

\- PostgreSQL

\- MongoDB

\- Qdrant metadata

\- ChromaDB persistence



SQLite was chosen for the current stage because it is lightweight, reliable, and sufficient for local development and single-node deployment.



\## What I Learned



\- SQLite integration in a FastAPI application

\- Database initialization during application startup

\- Persistent document registries

\- Coordinated resource deletion

\- Separation between vector storage and relational metadata



\## Interview Explanation



The FAISS index stores vectors efficiently, but it is not a complete document management database. I added SQLite as a metadata registry to track each indexed document and its storage paths. This allowed the API to support document listing, detail retrieval, and full lifecycle deletion while keeping vector search and relational metadata responsibilities separate.



\## Current Limitations



\- No database migrations

\- No user ownership or authentication

\- No pagination

\- No PostgreSQL support

\- No orphan-file cleanup automation yet



\## Status



Completed.

