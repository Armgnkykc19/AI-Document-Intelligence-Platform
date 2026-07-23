import sqlite3
from app.core.settings import DATABASE_PATH as SETTINGS_DATABASE_PATH
from typing import Optional


class DatabaseService:
    DATABASE_PATH = SETTINGS_DATABASE_PATH

    @classmethod
    def get_connection(cls) -> sqlite3.Connection:
        cls.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

        connection = sqlite3.connect(cls.DATABASE_PATH)
        connection.row_factory = sqlite3.Row

        return connection

    @classmethod
    def initialize_database(cls) -> None:
        with cls.get_connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    page_count INTEGER NOT NULL,
                    text_length INTEGER NOT NULL,
                    chunk_count INTEGER NOT NULL,
                    embedding_dimension INTEGER NOT NULL,
                    index_path TEXT NOT NULL,
                    metadata_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            connection.commit()

    @classmethod
    def create_document(cls, document: dict) -> None:
        with cls.get_connection() as connection:
            connection.execute(
                """
                INSERT INTO documents (
                    document_id,
                    filename,
                    page_count,
                    text_length,
                    chunk_count,
                    embedding_dimension,
                    index_path,
                    metadata_path,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    document["document_id"],
                    document["filename"],
                    document["page_count"],
                    document["text_length"],
                    document["chunk_count"],
                    document["embedding_dimension"],
                    document["index_path"],
                    document["metadata_path"],
                    document["status"],
                ),
            )

            connection.commit()

    @classmethod
    def get_document(cls, document_id: str) -> Optional[dict]:
        with cls.get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM documents
                WHERE document_id = ?
                """,
                (document_id,),
            ).fetchone()

        return dict(row) if row else None

    @classmethod
    def list_documents(cls) -> list[dict]:
        with cls.get_connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM documents
                ORDER BY created_at DESC
                """
            ).fetchall()

        return [dict(row) for row in rows]

    @classmethod
    def delete_document(cls, document_id: str) -> bool:
        with cls.get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM documents
                WHERE document_id = ?
                """,
                (document_id,),
            )

            connection.commit()

        return cursor.rowcount > 0

    @classmethod
    def get_latest_document_by_filename(cls, filename: str) -> Optional[dict]:
        with cls.get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM documents
                WHERE filename = ?
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (filename,),
            ).fetchone()

        return dict(row) if row else None


    @classmethod
    def is_database_available(cls) -> bool:
        """
        Check whether the database can be reached and queried successfully.
        """
        try:
            with cls.get_connection() as connection:
                connection.execute("SELECT 1").fetchone()

            return True

        except sqlite3.Error:
            return False
