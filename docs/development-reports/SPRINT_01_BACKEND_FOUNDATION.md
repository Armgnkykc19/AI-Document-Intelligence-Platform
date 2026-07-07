\# Sprint 01 — Backend Foundation



\## Goal



Build the initial backend foundation for the AI Document Intelligence Platform.



\## Implemented Features



\- FastAPI backend setup

\- Modular project structure

\- PDF upload endpoint

\- PDF validation

\- PDF text extraction with PyMuPDF

\- Swagger/OpenAPI documentation

\- Initial Git versioning



\## Key Endpoints



\- `GET /`

\- `POST /documents/upload`

\- `POST /documents/extract-text`



\## Technical Decisions



\### Why FastAPI?



FastAPI was selected because it provides automatic OpenAPI documentation, strong typing with Pydantic, async support, and a clean structure for building production-ready APIs.



\### Why PyMuPDF?



PyMuPDF was selected for PDF text extraction because it is lightweight, fast, and works well for text-based PDFs.



\## Alternatives Considered



\- Flask: Simpler, but less suitable for typed API development and automatic documentation.

\- Django: More complete, but too heavy for this API-focused project.

\- pdfplumber: Good for table extraction, but PyMuPDF is faster and simpler for general text extraction.



\## What I Learned



\- How to structure a FastAPI backend

\- How to handle file uploads

\- How to validate uploaded documents

\- How to extract text from PDF files

\- How to expose and test endpoints through Swagger



\## Interview Explanation



I built the backend foundation using FastAPI and separated routes, services, and models from the beginning. This helped keep the project modular and scalable. PDF parsing was handled with PyMuPDF, and the system was designed so later AI features could reuse the same extracted document text.



\## Status



Completed.

