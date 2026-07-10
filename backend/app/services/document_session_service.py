from uuid import uuid4


class DocumentSessionService:
    _documents = {}

    @classmethod
    def create_session(cls, vector_store, metadata):
        document_id = str(uuid4())

        cls._documents[document_id] = {
            "vector_store": vector_store,
            "metadata": metadata
        }

        return document_id

    @classmethod
    def get_session(cls, document_id):
        return cls._documents.get(document_id)

    @classmethod
    def session_exists(cls, document_id):
        return document_id in cls._documents

    @classmethod
    def restore_session(cls, document_id, vector_store, metadata):
        cls._documents[document_id] = {
            "vector_store": vector_store,
            "metadata": metadata
        }

    @classmethod
    def delete_session(cls, document_id: str) -> bool:
        if document_id not in cls._documents:
            return False

        del cls._documents[document_id]
        return True

