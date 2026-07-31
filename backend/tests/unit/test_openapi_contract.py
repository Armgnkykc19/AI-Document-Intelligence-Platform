from app.main import app


def get_schema():
    return app.openapi()


def test_expected_endpoints_exist():
    schema = get_schema()

    paths = schema["paths"]

    assert "/documents/ask" in paths
    assert "/documents/index" in paths
    assert "/documents/retrieve" in paths
    assert "/documents" in paths
    assert "/documents/{document_id}" in paths


def test_ask_endpoint_uses_document_question_request():
    schema = get_schema()

    request_schema = (
        schema["paths"]["/documents/ask"]
        ["post"]["requestBody"]
        ["content"]["application/json"]
        ["schema"]
    )

    assert request_schema["$ref"] == (
        "#/components/schemas/DocumentQuestionRequest"
    )


def test_ask_endpoint_uses_response_model():
    schema = get_schema()

    response_schema = (
        schema["paths"]["/documents/ask"]
        ["post"]["responses"]["200"]
        ["content"]["application/json"]
        ["schema"]
    )

    assert response_schema["$ref"] == (
        "#/components/schemas/AskDocumentsResponse"
    )


def test_index_endpoint_uses_response_model():
    schema = get_schema()

    response_schema = (
        schema["paths"]["/documents/index"]
        ["post"]["responses"]["200"]
        ["content"]["application/json"]
        ["schema"]
    )

    assert response_schema["$ref"] == (
        "#/components/schemas/IndexDocumentResponse"
    )


def test_retrieve_endpoint_uses_response_model():
    schema = get_schema()

    response_schema = (
        schema["paths"]["/documents/retrieve"]
        ["post"]["responses"]["200"]
        ["content"]["application/json"]
        ["schema"]
    )

    assert response_schema["$ref"] == (
        "#/components/schemas/RetrieveDocumentResponse"
    )


def test_response_models_exist():
    schema = get_schema()

    models = schema["components"]["schemas"]

    assert "AskDocumentsResponse" in models
    assert "IndexDocumentResponse" in models
    assert "RetrieveDocumentResponse" in models
    assert "DocumentQuestionRequest" in models


def test_ask_documents_response_properties():
    schema = get_schema()

    properties = (
        schema["components"]["schemas"]
        ["AskDocumentsResponse"]
        ["properties"]
    )

    assert "question" in properties
    assert "documents" in properties
    assert "answer" in properties
    assert "citations" in properties
    assert "sources" in properties


def test_ask_endpoint_documents_error_responses():
    schema = app.openapi()

    responses = schema["paths"]["/documents/ask"]["post"]["responses"]

    assert "404" in responses
    assert "502" in responses
    assert "503" in responses

    assert (
        responses["404"]["content"]["application/json"]["schema"]["$ref"]
        == "#/components/schemas/ErrorResponse"
    )

    assert (
        responses["502"]["content"]["application/json"]["schema"]["$ref"]
        == "#/components/schemas/ErrorResponse"
    )

    assert (
        responses["503"]["content"]["application/json"]["schema"]["$ref"]
        == "#/components/schemas/ErrorResponse"
    )


def test_index_endpoint_documents_error_responses():
    schema = app.openapi()

    responses = schema["paths"]["/documents/index"]["post"]["responses"]

    assert "400" in responses

    assert (
        responses["400"]["content"]["application/json"]["schema"]["$ref"]
        == "#/components/schemas/ErrorResponse"
    )


def test_list_documents_response_model():
    ...


def test_delete_document_response_model():
    ...
