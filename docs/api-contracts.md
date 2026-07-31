# API Contracts

## Overview

The AI Document Intelligence Platform exposes its functionality through a REST API built with FastAPI.

The project follows an API contract approach to ensure that internal implementation changes do not unintentionally affect external consumers. The API contract defines the public interface of the application, including available endpoints, request models, response models, and documented error responses.

Frontend applications, external services, automation tools, and future integrations should rely only on this public contract rather than the internal implementation.

Although the project includes internal components such as retrieval evaluation and benchmarking utilities, these are not part of the public API contract. This document covers only the REST API exposed by the FastAPI application.

---

# Why API Contracts Matter

Backend implementations evolve over time.

Business logic may be refactored, services may be reorganized, storage mechanisms may change, and internal optimizations may be introduced. Without a stable API contract, these changes could unintentionally introduce breaking changes for existing clients.

Typical examples include:

- Removing an endpoint
- Renaming response fields
- Changing JSON structures
- Returning inconsistent error messages
- Exposing internal implementation details

A well-defined API contract separates the public interface from the internal implementation and allows the backend to evolve safely.

---

# Request Models

Incoming HTTP requests are validated using Pydantic request models.

Request validation ensures that:

- Required fields are present
- Data types are validated
- Invalid requests are rejected before reaching the service layer
- Generated API documentation remains accurate

Because validation occurs at the API boundary, internal services can assume that incoming data is already valid.

---

# Response Models

Every public endpoint returns a dedicated Pydantic response model instead of arbitrary dictionaries.

Examples include:

- `IndexDocumentResponse`
- `RetrieveDocumentResponse`
- `AskDocumentsResponse`
- `DocumentResponse`
- `DocumentListResponse`
- `DocumentDeleteResponse`

Using explicit response models provides several advantages.

## Stable API

Clients always receive a predictable response structure regardless of internal implementation changes.

## Automatic Documentation

FastAPI automatically includes response models in the generated OpenAPI specification.

## Type Safety

Developers can clearly understand which fields belong to every response.

## Separation of Responsibilities

The service layer focuses on business logic while the route layer exposes a stable public interface.

---

# Error Responses

The project defines a shared `ErrorResponse` model for common API failures.

Typical documented responses include:

- 400 Bad Request
- 404 Not Found
- 502 Bad Gateway
- 503 Service Unavailable

FastAPI validation errors continue to use the framework's standard `422 Unprocessable Entity` response schema.

Using a shared error model provides a consistent experience for API consumers.

---

# OpenAPI Specification

FastAPI automatically generates an OpenAPI specification from the application's routes and models.

The generated specification contains:

- Endpoints
- HTTP methods
- Request models
- Response models
- Parameters
- Error responses
- Schema definitions

The generated schema is stored at:

```text
backend/docs/openapi.json
```

Versioning this file makes API changes visible during code review and allows external tools to inspect the API without running the application.

---

# OpenAPI Export

The project includes a dedicated export script:

```text
backend/scripts/export_openapi.py
```

Generate the schema from the backend directory:

```bash
python scripts/export_openapi.py
```

The script:

1. Imports the FastAPI application.
2. Generates the OpenAPI schema.
3. Creates the documentation directory if necessary.
4. Writes the generated schema to `backend/docs/openapi.json`.

---

# Contract Testing

The project includes dedicated OpenAPI contract tests located at:

```text
backend/tests/unit/test_openapi_contract.py
```

Unlike functional tests, contract tests verify the public API definition rather than business logic.

These tests validate:

- Endpoint existence
- Request model references
- Response model references
- Documented status codes
- Schema components
- Expected response definitions

This helps detect breaking API changes before they affect API consumers.

---

# Contract Tests vs Functional Tests

Functional tests answer the question:

> Does the application work?

Contract tests answer a different question:

> Does the public interface remain compatible?

Both forms of testing are necessary.

Functional tests validate application behavior, while contract tests protect external compatibility.

---

# Continuous Integration

The repository includes a GitHub Actions workflow for backend validation.

Workflow location:

```text
.github/workflows/backend-tests.yml
```

Each workflow execution performs the following steps:

1. Check out the repository.
2. Install Python.
3. Install project dependencies.
4. Execute the backend test suite.
5. Execute the retrieval evaluation suite.
6. Generate the OpenAPI specification.

Running these steps inside a clean environment helps ensure consistent builds and prevents environment-specific issues.

---

# Updating the API Contract

Whenever a public endpoint changes, follow this process:

1. Update the request model if necessary.
2. Update the response model.
3. Modify the route declaration.
4. Update the corresponding contract tests.
5. Execute the backend test suite.
6. Execute the retrieval evaluation suite.
7. Regenerate the OpenAPI schema.
8. Review the generated changes before committing.

Recommended commands:

```bash
cd backend

pytest

python -m scripts.evaluate_retrieval

python scripts/export_openapi.py
```

Keeping implementation, tests, exported schema, and documentation synchronized helps maintain a reliable API contract.

---

# Design Principles

The API contract follows these principles throughout the project.

- Public interfaces should remain stable.
- Internal implementation should remain independent from external consumers.
- Request validation should occur at the API boundary.
- Response structures should be explicitly defined.
- Error responses should remain consistent.
- API documentation should be generated from the implementation.
- Contract verification should be automated through testing.
- Continuous integration should validate both behavior and interface compatibility.
- Retrieval quality should be validated independently through the project's evaluation framework.
