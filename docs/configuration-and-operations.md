# Configuration and Operations

## Overview

The platform centralizes runtime configuration, startup validation, logging, and operational behavior to improve reliability, maintainability, and production readiness.

Application configuration is separated into:

- environment variables,
- centralized filesystem settings,
- retrieval configuration,
- runtime validation.

---

## Environment Configuration

Runtime secrets are supplied through environment variables.

Backend configuration includes:

```text
GEMINI_API_KEY
GEMINI_MODEL
```

Frontend configuration includes:

```text
VITE_API_BASE_URL
```

Sensitive configuration is intentionally excluded from version control.

Example configuration files are provided through:

```text
backend/.env.example
frontend/.env.example
```

---

## Centralized Filesystem Settings

Filesystem paths are managed through:

```text
backend/app/core/settings.py
```

The settings module centralizes:

- backend directory,
- storage directory,
- database directory,
- database path,
- vector index directory.

This removes duplicated hardcoded paths across backend services.

---

## Startup Validation

Critical dependencies are verified during application startup.

Validation currently includes:

- Gemini API configuration,
- SQLite database availability,
- database storage directory,
- vector index storage directory.

Configuration problems are detected before the application begins serving requests.

---

## Logging

The backend uses centralized logging configuration.

Application logs include information such as:

- startup events,
- request processing,
- unexpected errors,
- operational diagnostics.

Centralized logging provides consistent formatting across all backend components.

---

## Request Tracking

Every incoming request receives a unique request identifier.

The request lifecycle includes:

- request ID generation,
- request duration measurement,
- request logging,
- response logging.

Request identifiers simplify troubleshooting and log correlation.

---

## Global Exception Handling

Unexpected server errors are handled through a centralized exception handler.

The handler:

- logs the exception,
- records the request identifier,
- returns a standardized error response,
- prevents internal implementation details from being exposed.

This provides more consistent behavior across the API.

---

## Runtime Storage

Runtime data is stored under:

```text
backend/storage/
```

The storage layer contains:

```text
database/
vector_indexes/
```

Required directories are created automatically when necessary.

Runtime-generated files are excluded from version control.

---

## OpenAPI Specification

The public API contract is automatically exported through:

```bash
python scripts/export_openapi.py
```

The generated specification is stored at:

```text
backend/docs/openapi.json
```

Dedicated contract tests ensure that request models, response models, and documented endpoints remain synchronized with the implementation.

---

## Continuous Integration

GitHub Actions validates both backend and frontend changes.

The workflow currently performs:

- backend dependency installation,
- complete backend test execution,
- OpenAPI export,
- frontend dependency installation,
- ESLint validation,
- production frontend build verification.

This helps ensure that application behavior, API contracts, and frontend integration remain consistent throughout development.

---

## Operational Design Goals

The operational architecture emphasizes:

- centralized configuration,
- predictable startup behavior,
- standardized logging,
- consistent error handling,
- automated validation,
- maintainable deployment.
