\# API Contracts



\## Overview



The AI Document Intelligence Platform exposes its functionality through a REST API built with FastAPI. As the project evolves, new features, refactoring efforts, and internal implementation changes should not unexpectedly change the interface that clients rely on.



For this reason, the project follows an API contract approach.



An API contract defines the public behavior of the application rather than its internal implementation. It specifies which endpoints exist, which request models they accept, which response models they return, and which HTTP status codes can be produced.



By treating the API as a contract, frontend applications, external integrations, automated tools, and future services can interact with the backend without depending on its internal code structure.



\---



\# Why API Contracts Matter



A backend implementation changes frequently during development. Internal services may be reorganized, business logic may be optimized, and storage mechanisms may evolve.



Without an explicit API contract, even a small refactor could unintentionally introduce breaking changes such as:



\- removing an endpoint;

\- renaming a response field;

\- changing the structure of a JSON response;

\- returning inconsistent error messages;

\- exposing internal implementation details.



These issues are often difficult to notice during development because the application may still appear to function correctly.



An explicit API contract reduces this risk by defining a stable public interface that remains independent from internal implementation details.



\---



\# Request Models



Incoming HTTP requests are validated using Pydantic request models.



Request models ensure that:



\- required fields are present;

\- data types are validated;

\- invalid requests are rejected before reaching the business logic;

\- automatically generated API documentation remains accurate.



Because validation occurs at the API boundary, service functions can assume they receive valid data rather than repeatedly validating the same information.



\---



\# Response Models



Every public endpoint returns a typed response model.



Instead of returning arbitrary dictionaries, route handlers serialize their output through dedicated Pydantic models.



Examples include:



\- `IndexDocumentResponse`

\- `RetrieveDocumentResponse`

\- `AskDocumentsResponse`

\- `DocumentResponse`

\- `DocumentListResponse`

\- `DocumentDeleteResponse`



Using explicit response models provides several advantages.



\## Stable API



Clients always receive the same response structure.



Internal changes inside the service layer do not automatically affect the public API.



\## Automatic Documentation



FastAPI includes every response model in the generated OpenAPI schema.



This keeps the documentation synchronized with the implementation.



\## Type Safety



Developers can clearly understand which fields belong to each response.



Unexpected fields are excluded automatically.



\## Separation of Responsibilities



The service layer focuses on business logic.



The route layer is responsible for exposing that data through the documented API contract.



This separation creates a clean boundary between internal implementation and external communication.



\---



\# Error Responses



Successful responses are only one part of an API contract.



Error responses must also remain predictable.



The project defines a shared `ErrorResponse` model that documents the structure of common API failures.



Typical error responses include:



\- 400 Bad Request

\- 404 Not Found

\- 502 Bad Gateway

\- 503 Service Unavailable



Using a shared error model provides a consistent interface for API consumers.



Instead of handling multiple response formats, client applications can process errors using a single predictable structure.



Framework-generated validation errors (`422 Unprocessable Entity`) continue to use FastAPI's built-in validation schema.



\---



\# OpenAPI Specification



FastAPI automatically generates an OpenAPI specification from the application's routes and models.



The generated specification includes:



\- endpoints;

\- HTTP methods;

\- request models;

\- response models;

\- parameters;

\- documented error responses;

\- schema definitions.



The exported schema represents the public interface of the backend at a specific point in time.



The project stores this schema at:



```text

backend/docs/openapi.json

```



Versioning the generated schema makes API changes visible during code review and allows external tools to inspect the API without running the application.



\---



\# OpenAPI Export



The project includes a dedicated export script:



```text

backend/scripts/export\_openapi.py

```



From the backend directory, the schema can be regenerated with:



```bash

python scripts/export\_openapi.py

```



The script performs the following steps:



1\. imports the FastAPI application;

2\. generates the OpenAPI schema;

3\. creates the documentation directory if necessary;

4\. writes the generated schema to `backend/docs/openapi.json`.



Keeping schema generation independent from the running application allows the API documentation to be regenerated locally and inside CI environments.



\---



\# Contract Testing



Traditional backend tests verify that an endpoint behaves correctly.



For example, they may verify that:



\- a request succeeds;

\- a document is indexed;

\- retrieval returns expected results;

\- a question receives an answer.



These tests verify application behavior.



Contract tests verify something different.



They ensure that the public definition of the API remains unchanged.



The project includes dedicated OpenAPI contract tests located in:



```text

backend/tests/unit/test\_openapi\_contract.py

```



These tests inspect the generated OpenAPI schema instead of calling business logic directly.



They verify items such as:



\- endpoint existence;

\- request model references;

\- response model references;

\- documented status codes;

\- schema components;

\- expected response definitions.



For example, a contract test can detect situations where:



\- an endpoint is accidentally removed;

\- a response model changes unexpectedly;

\- an incorrect schema is returned;

\- an expected error response disappears.



This type of regression may not immediately break functional tests but would still break API consumers.



\---



\# Contract Tests vs Functional Tests



Functional tests answer the question:



> Does the application work?



Contract tests answer a different question:



> Does the public interface remain compatible?



Both forms of testing are necessary.



An endpoint may still return HTTP 200 while exposing an unexpected response structure.



Likewise, an endpoint may continue to function while accidentally removing fields that existing clients depend on.



Contract tests protect against these compatibility issues.



\---



\# Continuous Integration



The repository includes a GitHub Actions workflow responsible for backend validation.



Workflow location:



```text

.github/workflows/backend-tests.yml

```



Every supported push and pull request executes the following steps:



1\. checkout the repository;

2\. install Python;

3\. install backend dependencies;

4\. execute the backend test suite;

5\. generate the OpenAPI schema.



Running these steps inside a clean Linux environment verifies that the project does not depend on machine-specific configuration.



It also ensures that the API documentation can always be regenerated successfully.



\---



\# Updating the API Contract



Whenever a public endpoint changes, the following process should be followed:



1\. Update the request model if necessary.

2\. Update the response model.

3\. Modify the route declaration.

4\. Update the corresponding contract tests.

5\. Execute the complete backend test suite.

6\. Regenerate the OpenAPI schema.

7\. Review the generated changes before committing.



Recommended commands:



```bash

cd backend



pytest



python scripts/export\_openapi.py

```



Updating the implementation, tests, exported schema, and documentation together helps keep the API contract synchronized with the codebase.



\---



\# Design Principles



The API contract follows several core principles throughout the project.



\- Public interfaces should remain stable.

\- Internal implementation should remain independent from external consumers.

\- Request validation should occur at the API boundary.

\- Response structures should be explicitly defined.

\- Error responses should remain consistent.

\- API documentation should be generated from the implementation rather than maintained manually.

\- Contract verification should be automated through testing.

\- Continuous integration should validate both behavior and interface compatibility.



Following these principles allows the backend to evolve internally while preserving a reliable interface for every client that depends on it.

