from typing import Any, ClassVar
from uuid import uuid4


class DocumentSessionService:
    _documents: ClassVar[
        dict[str, dict[str, Any]]
    ] = {}

    @classmethod
    def create_session(
        cls,
        vector_store: Any,
        metadata: Any,
    ) -> str:
        document_id = str(uuid4())

        cls._documents[document_id] = {
            "vector_store": vector_store,
            "metadata": metadata,
        }

        return document_id

    @classmethod
    def get_session(
        cls,
        document_id: str,
    ) -> dict[str, Any] | None:
        return cls._documents.get(document_id)

    @classmethod
    def session_exists(
        cls,
        document_id: str,
    ) -> bool:
        return document_id in cls._documents

    @classmethod
    def restore_session(
        cls,
        document_id: str,
        vector_store: Any,
        metadata: Any,
    ) -> None:
        cls._documents[document_id] = {
            "vector_store": vector_store,
            "metadata": metadata,
        }

    @classmethod
    def delete_session(
        cls,
        document_id: str,
    ) -> bool:
        return (
            cls._documents.pop(
                document_id,
                None,
            )
            is not None
        )
