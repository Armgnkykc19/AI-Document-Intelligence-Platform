from io import BytesIO

import pytest
from fastapi import UploadFile
from starlette.datastructures import Headers


@pytest.fixture
def pdf_upload_factory():
    def factory(
        content: bytes = b"fake-pdf",
        filename: str = "document.pdf",
    ) -> UploadFile:
        return UploadFile(
            filename=filename,
            file=BytesIO(content),
            headers=Headers({
                "content-type": "application/pdf",
            }),
        )

    return factory


@pytest.fixture
def non_pdf_upload() -> UploadFile:
    return UploadFile(
        filename="document.txt",
        file=BytesIO(b"text"),
        headers=Headers({
            "content-type": "text/plain",
        }),
    )
